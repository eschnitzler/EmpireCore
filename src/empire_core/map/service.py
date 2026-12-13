"""
Map areas, kingdom scans, ruins, treasure maps and finding map objects, enemy castles and Berimond towers.

Reading the map moves the session off the castle it had joined, as the
game only reads the map from the world map: a castle-scoped read after a
scan fails with NOT_IN_OWNED_CASTLE until the castle is joined again.
``client.army`` methods join it themselves; anything else castle-scoped
needs ``client.castle.select`` first.
"""

from __future__ import annotations

import threading
from collections.abc import Iterable
from typing import TYPE_CHECKING, TypeVar

from empire_core.enums import GGEError, Kingdom, MapItemType
from empire_core.exceptions import CommandError
from empire_core.map.models.areas import (
    MAX_AREA_SPAN,
    MAX_FINDABLE_ENEMY_INDEX,
    FindNextEnemyCastleRequest,
    FindNextEnemyCastleResponse,
    FindNextMapObjectRequest,
    FindNextMapObjectResponse,
    FindNextTowerRequest,
    FindNextTowerResponse,
    GetMapAreaRequest,
    GetMapAreaResponse,
)
from empire_core.map.models.items import parse_area_rows
from empire_core.map.models.ruins import RememberRuinRequest, RuinInfoRequest, RuinInfoResponse
from empire_core.map.models.treasure_maps import (
    NO_TREASURE_MAP,
    BuyTreasureMapPiecesRequest,
    FinishTreasureMapRequest,
    FinishTreasureMapResponse,
    GetTreasureMapsRequest,
    TreasureMap,
    TreasureMapsResponse,
)
from empire_core.map.models.world import MapSize
from empire_core.map.pacing import MapAreaPacer
from empire_core.map.scanner import ChunkHandler, MapScanner, PositionScanResult, ScanResult
from empire_core.protocol.base import BaseRequest
from empire_core.services.base import BaseService

if TYPE_CHECKING:
    from empire_core.client.client import EmpireClient
    from empire_core.gamedata import TreasureMapId

_F = TypeVar("_F", bound=FindNextMapObjectResponse)


class MapService(BaseService):
    """
    Read the world map: areas, kingdom scans and the nearest object of a type.

    Reached as client.map.
    """

    def __init__(self, client: EmpireClient) -> None:
        super().__init__(client)
        self.pacer = MapAreaPacer(lambda: client.config.map_tiles_per_second)

    def map_size(self, kingdom: Kingdom) -> MapSize:
        """
        ``kingdom``'s map in tiles, which sends nothing: the server names it when the connection opens.

        Raises:
            StateNotLoadedError: Not connected yet
        """
        return self.client.state.get_map_size(kingdom)

    def scan_map_area(
        self, x1: int, y1: int, x2: int, y2: int, kingdom: Kingdom = Kingdom.GREEN, *, timeout: float = 5.0
    ) -> GetMapAreaResponse:
        """
        Scan a specific area of the map.

        As the game client does, a side spanning more than 100 tiles past its
        first corner is cut to 100 tiles: ``x2`` becomes ``x1 + 99``, and ``y2`` the
        same way. The session leaves the castle it had joined; see the module docstring.

        Args:
            x1: Left X coordinate
            y1: Top Y coordinate
            x2: Right X coordinate
            y2: Bottom Y coordinate
            kingdom: Kingdom to scan
            timeout: Timeout in seconds

        Raises:
            CommandError / EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`

        Client: ``CastleWorldmapData.updateAreaRange`` (bundle line 19006)
        """
        if x2 - x1 > MAX_AREA_SPAN:
            x2 = x1 + MAX_AREA_SPAN - 1
        if y2 - y1 > MAX_AREA_SPAN:
            y2 = y1 + MAX_AREA_SPAN - 1
        request = GetMapAreaRequest(kingdom=kingdom, x1=x1, y1=y1, x2=x2, y2=y2)
        self.pacer.wait(request.tiles)
        return self.request(request, GetMapAreaResponse, timeout=timeout)

    def scan_around(
        self,
        x: int,
        y: int,
        radius: int,
        kingdom: Kingdom,
        item_types: list[MapItemType] | None = None,
        *,
        timeout: float = 5.0,
    ) -> ScanResult:
        """
        The map rows within ``radius`` tiles of ``(x, y)``, nearest first.

        A row is kept when :meth:`MapAreaItem.distance_to` the position is at most
        ``radius``; ``item_types`` keeps only those types, None every type, and rows
        without a player owner are kept too. A box up to 101 tiles a side
        (``radius`` 50) is one ``gaa`` request; a larger one is read chunk by chunk
        through :meth:`scan_chunks`, whose chunks that failed are in
        ``failed_chunks``, and which leaves out position-only rows of three fields.
        Either way each read waits on the account's map pacer. The session leaves
        the castle it had joined; see the module docstring.

        Args:
            x: Map x to measure from
            y: Map y to measure from
            radius: Greatest distance in tiles
            kingdom: Kingdom to scan
            item_types: Area types to keep; None for every type
            timeout: Timeout in seconds of each request

        Raises:
            CommandError / EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`,
                for the one request of a small box
        """
        if 2 * radius <= MAX_AREA_SPAN:
            response = self.scan_map_area(x - radius, y - radius, x + radius, y + radius, kingdom, timeout=timeout)
            wanted = set(item_types) if item_types else None
            scan = ScanResult(
                items=[item for item in response.items if wanted is None or item.item_type in wanted],
                owners={owner.owner_id: owner for owner in response.owners if owner.owner_id},
                kingdom=kingdom,
            )
        else:
            scanner = MapScanner(self.client)
            low_x, low_y = scanner.chunk_for_position(x - radius, y - radius)
            high_x, high_y = scanner.chunk_for_position(x + radius, y + radius)
            chunks = [(cx, cy) for cx in range(low_x, high_x + 1) for cy in range(low_y, high_y + 1)]
            scan = scanner.scan_chunks(
                kingdom,
                chunks,
                item_types or [],
                request_timeout=timeout,
                include_unowned_types=set(item_types or MapItemType),
                keep_raw_data=True,
            )
        nearby = sorted(
            (item for item in scan.items if item.distance_to(x, y) <= radius), key=lambda item: item.distance_to(x, y)
        )
        return scan._replace(items=nearby)

    def scan_kingdom(
        self,
        kingdom: Kingdom = Kingdom.GREEN,
        item_types: list[MapItemType] | None = None,
        *,
        request_timeout: float = 5.0,
        chunk_delay: float = 0.0,
        include_unowned_types: set[MapItemType] | None = None,
        cancel: threading.Event | None = None,
        on_chunk: ChunkHandler | None = None,
        keep_raw_data: bool = False,
        timeout: float = 300.0,
    ) -> ScanResult:
        """Scan a kingdom map. See MapScanner.scan_kingdom; the session leaves its castle."""
        return MapScanner(self.client).scan_kingdom(
            kingdom,
            item_types,
            request_timeout=request_timeout,
            chunk_delay=chunk_delay,
            include_unowned_types=include_unowned_types,
            cancel=cancel,
            on_chunk=on_chunk,
            keep_raw_data=keep_raw_data,
            timeout=timeout,
        )

    def scan_positions(
        self,
        kingdom: Kingdom = Kingdom.GREEN,
        *,
        chunks: Iterable[tuple[int, int]] | None = None,
        item_types: list[MapItemType] | None = None,
        timeout: float = 300.0,
        request_timeout: float = 5.0,
        chunk_delay: float = 0.0,
        include_unowned_types: set[MapItemType] | None = None,
        cancel: threading.Event | None = None,
    ) -> PositionScanResult:
        """Collect coordinates, owner ids and types. The session leaves its castle."""
        return MapScanner(self.client).scan_positions(
            kingdom,
            chunks=chunks,
            item_types=item_types,
            timeout=timeout,
            request_timeout=request_timeout,
            chunk_delay=chunk_delay,
            include_unowned_types=include_unowned_types,
            cancel=cancel,
        )

    def scan_chunks(
        self,
        kingdom: Kingdom,
        chunks: list[tuple[int, int]],
        item_types: list[MapItemType] | None = None,
        *,
        request_timeout: float = 5.0,
        chunk_delay: float = 0.0,
        include_unowned_types: set[MapItemType] | None = None,
        cancel: threading.Event | None = None,
        on_chunk: ChunkHandler | None = None,
        keep_raw_data: bool = False,
        timeout: float = 300.0,
    ) -> ScanResult:
        """Scan an explicit chunk list (no BFS). See MapScanner.scan_chunks; the session leaves its castle."""
        return MapScanner(self.client).scan_chunks(
            kingdom,
            chunks,
            item_types,
            request_timeout=request_timeout,
            chunk_delay=chunk_delay,
            include_unowned_types=include_unowned_types,
            cancel=cancel,
            on_chunk=on_chunk,
            keep_raw_data=keep_raw_data,
            timeout=timeout,
        )

    def find_next(
        self,
        area_type: MapItemType,
        kingdom: Kingdom = Kingdom.GREEN,
        *,
        min_level: int = -1,
        max_level: int = -1,
        owner_id: int = -1,
        timeout: float = 5.0,
    ) -> FindNextMapObjectResponse | None:
        """
        Find the nearest map object of an area type, with the map rows around it.

        Args:
            area_type: The area type to look for
            kingdom: The kingdom to look in
            min_level: Lowest level to match, -1 for any
            max_level: Highest level to match, -1 for any
            owner_id: The NPC owner to match, -1 for any
            timeout: Timeout in seconds

        Returns:
            The reply, its rows read in ``kingdom``; None when nothing matches (NO_PLAYER_FOUND)

        Raises:
            CommandError: The server refused for any other reason
        """
        request = FindNextMapObjectRequest(
            area_type=area_type, kingdom=kingdom, min_level=min_level, max_level=max_level, owner_id=owner_id
        )
        return self._find(request, FindNextMapObjectResponse, kingdom, timeout)

    def find_next_enemy_castle(
        self,
        x: int,
        y: int,
        index: int = 0,
        min_level: int = -1,
        max_level: int = -1,
        *,
        kingdom: Kingdom = Kingdom.GREEN,
        timeout: float = 5.0,
    ) -> FindNextEnemyCastleResponse | None:
        """
        Find an enemy castle near a position, with the map rows around it.

        The game's "search enemy" button asks with index 0, 1, 2 ... 9 and
        then 0 again, so each press finds another castle. On a live account
        indexes 0 to 2 found three different players' outposts near the castle
        searched from; the reply also echoes ``N``, which the client does not read.

        Args:
            x: Map x to search from
            y: Map y to search from
            index: Which castle to find, 0 to 9
            min_level: Lowest level to match, -1 for any
            max_level: Highest level to match, -1 for any
            kingdom: The kingdom the rows of the reply are read in; the request names none
            timeout: Timeout in seconds

        Returns:
            The reply; None when nothing matches (NO_PLAYER_FOUND)

        Raises:
            ValueError: ``index`` is not 0 to 9
            CommandError: The server refused for any other reason

        Client: ``C2SFindNextEnemyCastleVO`` (bundle line 55304), sent by
        ``SearchEnemyPanelButton.onButtonClicked`` (bundle line 108075)
        """
        if not 0 <= index <= MAX_FINDABLE_ENEMY_INDEX:
            raise ValueError(f"index must be 0 to {MAX_FINDABLE_ENEMY_INDEX}, got {index}")
        request = FindNextEnemyCastleRequest(x=x, y=y, index=index, min_level=min_level, max_level=max_level)
        return self._find(request, FindNextEnemyCastleResponse, kingdom, timeout)

    def find_next_tower(self, *, timeout: float = 5.0) -> FindNextTowerResponse | None:
        """
        Find the next Berimond tower, with the map rows around it, read in Berimond.

        Returns:
            The reply; None when nothing matches (NO_PLAYER_FOUND)

        Raises:
            CommandError: The server refused for any other reason, for example
                when no Berimond event runs

        Client: ``C2SFindNextTowerVO`` (bundle line 37533), sent by
        ``SearchEnemyPanelButton.onButtonClicked`` (bundle line 108075) in Berimond
        """
        return self._find(FindNextTowerRequest(), FindNextTowerResponse, Kingdom.BERIMOND, timeout)

    def get_ruin_info(self, x: int, y: int, *, timeout: float = 5.0) -> RuinInfoResponse:
        """
        How long the ruin at ``(x, y)`` stays a ruin before a castle can relocate onto it.

        The request names no kingdom.

        Raises:
            CommandError / EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`

        Client: ``C2SRuinInfoVO`` (bundle line 109346), ``RUICommand.executeCommand`` (bundle line 126835)
        """
        return self.request(RuinInfoRequest(x=x, y=y), RuinInfoResponse, timeout=timeout)

    def remember_ruin(self, x: int, y: int) -> None:
        """
        Ask to be reminded when the ruin at ``(x, y)`` frees. The client has no handler for an answer,
        so none is waited for.

        Client: ``CastleRelocateRuinDialog.onClick`` (bundle line 60533)
        """
        self.send(RememberRuinRequest(x=x, y=y))

    @property
    def treasure_maps(self) -> dict[TreasureMapId | int, TreasureMap] | None:
        """
        Your treasure maps by map id, as every ``tmp`` so far left them; None until one arrived.

        The login data brings them, and every treasure map reply updates them.
        """
        return self.client.state.get_treasure_maps()

    @property
    def treasure_hunt_map_id(self) -> TreasureMapId | int | None:
        """The treasure hunt's current map, -1 once no map is left; None until the server named one."""
        return self.client.state.get_treasure_hunt_map_id()

    def get_treasure_maps(
        self, map_id: TreasureMapId | int = NO_TREASURE_MAP, *, timeout: float = 5.0
    ) -> TreasureMapsResponse:
        """
        Ask for your treasure maps; the reply also updates :attr:`treasure_maps`.

        Args:
            map_id: A season's treasure map, as the client sends when it opens that season's
                dialog; ``NO_TREASURE_MAP``, as it sends otherwise
            timeout: Timeout in seconds

        Client: ``C2STreasureMapsVO`` (bundle line 24131), ``TMPCommand`` (bundle line 129103)
        """
        return self.request(GetTreasureMapsRequest(map_id=map_id), TreasureMapsResponse, timeout=timeout)

    def buy_treasure_map_pieces(
        self, map_id: TreasureMapId | int, amount: int, *, spend_rubies: bool = False, timeout: float = 5.0
    ) -> None:
        """
        Buy missing pieces of a treasure map with rubies.

        The server sends the map's new piece count in a ``tmp`` of its own; how many pieces a map
        has and what one costs are its ``GameData.treasure_maps`` row.

        Args:
            map_id: The treasure map
            amount: Pieces to buy, 1 at least
            spend_rubies: Allow the rubies the pieces cost
            timeout: Timeout in seconds

        Raises:
            ValueError: ``amount`` is below 1, or ``spend_rubies`` is False
            CommandError: The server refused the purchase

        Client: ``CastleTreasureBuyPieceDialog`` (bundle lines 67945-67949) charges ``costPiece`` rubies
        a piece and picks 1 at least (``validatePickCount``); ``TBMCommand`` (bundle line 129025)
        """
        if amount < 1:
            raise ValueError(f"Buy 1 piece at least, not {amount}")
        self._require_spend_rubies(spend_rubies, "treasure map pieces cost rubies")
        self.execute(
            BuyTreasureMapPiecesRequest(amount=amount, map_id=map_id), timeout=timeout, spend_rubies=spend_rubies
        )

    def finish_treasure_map(self, map_id: TreasureMapId | int, *, timeout: float = 5.0) -> FinishTreasureMapResponse:
        """
        Close a treasure map whose end node fell, which moves the treasure hunt on to its next map.

        The game client sends this itself as soon as the treasure hunt's map reports
        ``TreasureMapProgress.DESTROYED_END_NODE``, and drops the map; the library leaves both to
        you, so the map stays in :attr:`treasure_maps` until a full list leaves it out.

        Args:
            map_id: The treasure map
            timeout: Timeout in seconds

        Raises:
            CommandError: The server refused it

        Client: ``CastleTreasureMapData.parse_TMP`` (bundle line 140458), ``C2STreasureFinishMap``
        (bundle line 57493), ``TFMCommand`` (bundle line 129053)
        """
        return self.request(FinishTreasureMapRequest(map_id=map_id), FinishTreasureMapResponse, timeout=timeout)

    def _find(self, request: BaseRequest, response_type: type[_F], kingdom: Kingdom, timeout: float) -> _F | None:
        """Send a find-next request; None for NO_PLAYER_FOUND, as ``FNMCommand`` reads it (bundle line 40185)."""
        try:
            response = self.request(request, response_type, timeout=timeout)
        except CommandError as e:
            if e.error is GGEError.NO_PLAYER_FOUND:
                return None
            raise
        response.area.items = parse_area_rows([item.raw_data for item in response.area.items], kingdom)[0]
        return response
