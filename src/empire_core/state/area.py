"""The joined area: the jaa reply, its mines (gsm) and resource carts (rci), slum level (csl),
builder discount (gab) and position (ghw); the hunter (hin), the citizen judgement (sjc, jjc) and the world
map's size (nfo)."""

import logging
import time
from typing import Any

from empire_core.castle.models.actions import SelectCastleResponse
from empire_core.castle.models.collect import (
    CollectMineResourcesResponse,
    CollectResourceCartResponse,
    MineStatus,
    MineStatusList,
    ResourceCart,
    ResourceCartInfo,
)
from empire_core.castle.models.hunter import HunterInfo
from empire_core.castle.models.judgement import JudgementStarted
from empire_core.castle.models.updates import (
    AreaBooster,
    CastleBuildingsPushed,
    JoinedAreaMoved,
    SlumLevel,
)
from empire_core.enums import Kingdom, MapItemType, ResourceCartType, SessionLocation
from empire_core.gamedata import Judgement
from empire_core.map.models.world import MapSize, ServerInfoResponse
from empire_core.protocol.base import read_or_none
from empire_core.state.base import StateBase, loaded, read_section
from empire_core.state.login_data import LoginDataResponse
from empire_core.state.models import JoinedArea

logger = logging.getLogger(__name__)

# CastleResourceCartsData.RESOURCE_TYPE_COUNT (bundle line 28813)
_CART_COUNT = 3


class AreaState(StateBase):
    def _handle_jaa(self, data: Any) -> None:
        """Apply a join's reply: the joined area, its buildings and construction slots, and its mines and resource
        carts when it sends them.

        A reply without ``gsm`` or ``rci`` leaves the mines or carts as they were, as the client does. It
        drops the resource citizen's goods (``CastleResourcePoolData.reset``), and the construction slots when its
        ``gca`` block has none: the client's new area starts with an empty list.

        Client: ``JAACommand.executeCommand`` (split.js line 654202), ``AreaFactory.parseAreaInfo``
        (split.js line 654365), ``AreaDataUpdater.parseJAA`` (split.js line 658985)
        """
        if not isinstance(data, dict):
            return
        reply = read_or_none(SelectCastleResponse.model_validate, data, warn=logger, what="a jaa reply")
        if reply is None:
            return
        self.area_revision += 1
        self._placed_construction_item_sequence = self._packet_sequence
        self.placed_construction_items = reply.buildings.construction_items if reply.buildings is not None else None
        self.construction_list = reply.buildings.construction_list if reply.buildings is not None else None
        self._replace_buildings(reply.buildings)
        self.resource_pool = None
        kingdom = reply.kingdom
        castle_id = x = y = owner_id = occupier_id = None
        area_type = reply.area_type
        if (parsed := reply.area) is not None:
            castle_id, x, y = parsed.location_id, parsed.x, parsed.y
            area_type = area_type or parsed.castle_type
            if area_type is MapItemType.OUTPOST:
                occupier_id = parsed.occupier_id
            else:
                owner_id = parsed.owner_id
            if kingdom is not None:
                kingdom = parsed.kingdom
        if reply.owner is not None:
            owner_id = reply.owner.owner_id
            if owner_id is None:
                logger.warning("Could not read the joined area owner id")
        now = time.time()
        self.session_location = SessionLocation.ISO
        self.joined_area = JoinedArea(
            kingdom_id=kingdom,
            owner_id=owner_id,
            occupier_id=occupier_id,
            area_type=area_type,
            castle_id=castle_id,
            x=x,
            y=y,
            slum_level=reply.slum_level.level if reply.slum_level else -1,
            builder_discount=reply.area_booster.builder_discount if reply.area_booster else 0,
        )
        if reply.slum_level:
            self._packet_times["csl"] = now
        if reply.area_booster:
            self._packet_times["gab"] = now
        if reply.mines is not None:
            self._apply_mines(reply.mines)
        if reply.resource_carts is not None:
            self._apply_resource_carts(reply.resource_carts)
        if reply.hunter is not None:
            self.hunter = reply.hunter
        if reply.crafting_queues is not None:
            self._apply_crafting_queues(reply.crafting_queues.queues)

    def _handle_hin(self, data: Any) -> None:
        """Keep the hunter's values from a ``hin`` reply.

        Client: ``HINCommand.executeCommand`` (split.js line 633713), ``CastleHunterData.parse_HIN``
        (split.js line 133370)
        """
        if (hunter := read_section(HunterInfo, data, "the hunter")) is not None:
            self.hunter = hunter

    def _handle_sjc(self, data: Any) -> None:
        """Keep the citizen judgement that started.

        Client: ``SJCCommand.executeCommand`` (bundle line 124681), ``CastleJudgementData.parse_SJC``
        (bundle line 134465)
        """
        if (started := read_section(JudgementStarted, data, "the judgement")) is not None:
            self.judgement_id = started.judgement_id

    def _handle_jjc(self, data: Any) -> None:
        """End the open citizen judgement: the verdict was given.

        Client: ``JJCCommand.executeCommand`` (bundle line 124666), ``CastleJudgementData.parse_JJC``
        (bundle line 134466)
        """
        self.judgement_id = None

    def _handle_gsm(self, data: Any) -> None:
        """Apply a ``gsm`` push: the joined castle's mines.

        Client: ``GSMCommand.executeCommand`` (bundle line 125752)
        """
        if isinstance(data, dict):
            mines = read_or_none(MineStatusList.model_validate, data, warn=logger, what="a gsm push")
            if mines is not None:
                self._apply_mines(mines)

    def _handle_cmr(self, data: Any) -> None:
        """Apply a mine collect's reply: the mines (``gsm``), then coins and rubies (``gcu``); nothing without mines.

        Client: ``CMRCommand.executeCommand`` (split.js line 637992)
        """
        reply = read_section(CollectMineResourcesResponse, data, "a cmr reply")
        if reply is None or reply.mines is None:
            return
        self._apply_mines(reply.mines)
        if reply.currencies is not None:
            self._apply_login(LoginDataResponse.carried_by(data, ("gcu",)))

    def _apply_mines(self, mines: MineStatusList) -> None:
        """Replace every mine, keyed by object id.

        Client: ``CastleMineData.parse_GSM`` (bundle line 50363)
        """
        self.mines = {mine.object_id: mine for mine in mines.mines}
        self._packet_times["gsm"] = time.time()

    def _handle_rci(self, data: Any) -> None:
        """Apply an ``rci`` push: the joined castle's resource carts.

        Client: ``RCICommand.executeCommand`` (bundle line 123196)
        """
        if isinstance(data, dict):
            carts = read_or_none(ResourceCartInfo.model_validate, data, warn=logger, what="an rci push")
            if carts is not None:
                self._apply_resource_carts(carts)

    def _handle_rcc(self, data: Any) -> None:
        """Apply a resource cart collect's reply: its carts (``rci``).

        Client: ``CastleResourceCartsData.parse_RCC`` (split.js line 150580)
        """
        reply = read_section(CollectResourceCartResponse, data, "an rcc reply")
        if reply is not None and reply.carts is not None:
            self._apply_resource_carts(reply.carts)

    def _apply_resource_carts(self, carts: ResourceCartInfo) -> None:
        """Replace the carts with the first three, wood, stone and food.

        Client: ``CastleResourceCartsData.parse_RCI`` (bundle line 28798)
        """
        self.resource_carts = list(carts.carts[:_CART_COUNT])
        self._packet_times["rci"] = time.time()

    def _handle_gtwara(self, data: Any) -> None:
        """The joined area was removed: the session is on the world map, without its mines.

        The library also drops the construction slots and buildings, which the client keeps
        (see :class:`ConstructionState`).

        Client: ``GTWARACommand.executeCommand`` (split.js line 643221) runs ``SwitchToWorldmapCommand``, which
        destroys the mines (split.js line 519126, ``CastleMineData.destroy``, split.js line 258561).
        """
        self.mines = {}
        self._leave_castle()

    def _handle_rst(self, data: Any) -> None:
        """A relocation started: the session is on the world map; the mines stay, as the client keeps them.

        The library drops the construction slots and buildings, which the client keeps (see :class:`ConstructionState`).

        Client: ``RSTCommand.executeCommand`` (split.js line 641672) sets ``STATE_WORLDMAP`` on ALL_OK
        """
        self._leave_castle()

    def _leave_castle(self) -> None:
        self.session_location = SessionLocation.WORLDMAP
        self.area_revision += 1
        self._placed_construction_item_sequence = self._packet_sequence
        self.placed_construction_items = None
        self.construction_list = None
        self.buildings = None

    def _handle_csl(self, data: Any) -> None:
        """Apply a ``csl`` push to the joined area: its slum level.

        Client: ``AreaDataUpdater.parseCSL`` (bundle line 131498)
        """
        if isinstance(data, dict) and self.joined_area is not None:
            slum = read_or_none(SlumLevel.model_validate, data, warn=logger, what="a csl push")
            if slum is not None:
                self.joined_area = self.joined_area.model_copy(update={"slum_level": slum.level})

    def _handle_gab(self, data: Any) -> None:
        """Apply a ``gab`` push to the joined area: its builder discount.

        Client: ``AreaDataCommonInfo.parseGAB`` (bundle line 130992)
        """
        if isinstance(data, dict) and self.joined_area is not None:
            booster = read_or_none(AreaBooster.model_validate, data, warn=logger, what="a gab push")
            if booster is not None:
                self._apply_area_booster(booster)

    def _apply_area_booster(self, booster: AreaBooster) -> None:
        """Set the joined area's builder discount, from a ``gab`` push or the ``gab`` an ``ego`` carries.

        Client: ``AreaDataCommonInfo.parseGAB`` (split.js line 656983)
        """
        if self.joined_area is not None:
            self.joined_area = self.joined_area.model_copy(update={"builder_discount": booster.builder_discount})
            self._packet_times["gab"] = time.time()

    def _handle_ghw(self, data: Any) -> None:
        """Apply a ``ghw`` push: the joined area's new position.

        Client: ``GHWCommand.executeCommand`` (bundle line 129574) moves the active area only,
        ``AreaDataModel.changePosOfOwnArea`` (bundle line 131929)
        """
        if isinstance(data, dict) and self.joined_area is not None:
            moved = read_or_none(JoinedAreaMoved.model_validate, data, warn=logger, what="a ghw push")
            if moved is not None:
                self.joined_area = self.joined_area.model_copy(update={"x": moved.x, "y": moved.y})

    def _handle_gca(self, data: Any) -> None:
        """Apply a ``gca`` push to the joined castle: the construction items on its buildings, and its
        construction slots when the block has them.

        Client: ``GCACommand.executeCommand`` (split.js line 628685) hands the block to the active area,
        ``AreaDataUpdater.parseGCA`` and ``parseSCL`` (split.js lines 658993, 659010)
        """
        if not isinstance(data, dict) or self.joined_area is None:
            return
        pushed = read_or_none(CastleBuildingsPushed.model_validate, data, warn=logger, what="a gca push")
        if pushed is None or pushed.buildings is None:
            return
        self._placed_construction_item_sequence = self._packet_sequence
        self.placed_construction_items = pushed.buildings.construction_items
        if pushed.buildings.construction_list is not None:
            self.construction_list = pushed.buildings.construction_list

    def _handle_nfo(self, data: Any) -> None:
        """Keep the server info pushed when the connection opens: the world map's size in sectors.

        Client: ``NFOCastleCommand.executeCommand`` (bundle line 120801)
        """
        if isinstance(data, dict):
            info = read_or_none(ServerInfoResponse.model_validate, data, warn=logger, what="an nfo push")
            if info is not None:
                self.server_info = info

    def get_map_size(self, kingdom: Kingdom) -> MapSize:
        """``kingdom``'s map in tiles, from the server info the connection opened with.

        Raises:
            StateNotLoadedError: No connection has brought it
        """
        with self._lock:
            return loaded(self.server_info, "Server info").map_size(kingdom)

    def get_hunter(self) -> HunterInfo | None:
        """The hunter's values, from the last ``hin`` or castle join that carried them; None until one did."""
        with self._lock:
            return self.hunter

    def get_judgement_id(self) -> Judgement | int | None:
        """The open citizen judgement, from the last ``sjc``; None while none is open."""
        with self._lock:
            return self.judgement_id

    def get_joined_area(self) -> JoinedArea | None:
        """The area joined, with its slum level and builder discount; ``None`` before any join.

        ``client.castle.join`` joins one. Login joins the main castle. The library's own map read, leaving the area
        (``laa``), a relocation and losing the area move the session off the castle but keep this, as the client
        keeps its active area; join again before anything castle-scoped.
        """
        with self._lock:
            return self.joined_area

    def _session_moved(self, expected_revision: int, location: SessionLocation) -> None:
        """Apply a sent ``laa`` or ``gaa`` only if no newer area transition or reset superseded it."""
        with self._lock:
            if self.area_revision != expected_revision:
                return
            self.area_revision += 1
            self.session_location = location

    def get_session_location(self) -> SessionLocation | None:
        """The last server-visible layout state; None before a join or map transition."""
        with self._lock:
            return self.session_location

    def is_on_map(self) -> bool:
        """Whether the session is on the world map or kingdom overview."""
        with self._lock:
            return self.session_location in (SessionLocation.WORLDMAP, SessionLocation.KINGDOM_MAP)

    def is_in_own_castle(self) -> bool:
        """CastleLayoutManager.isInMyCastle: own area, inside, and not under conquest."""
        with self._lock:
            area = self.joined_area
            return bool(
                self.session_location is SessionLocation.ISO
                and area is not None
                and self.local_player is not None
                and area.owner_id == self.local_player.id
                and area.area_type is not None
                and (
                    area.area_type is not MapItemType.OUTPOST
                    or (area.occupier_id is not None and area.occupier_id <= 0)
                )
            )

    def is_in_spectated_castle(self) -> bool:
        """Inside another player's area, except one being conquered by this player."""
        with self._lock:
            area = self.joined_area
            return bool(
                self.session_location is SessionLocation.ISO
                and area is not None
                and self.local_player is not None
                and area.owner_id is not None
                and area.owner_id != self.local_player.id
                and area.area_type is not None
                and (area.area_type is not MapItemType.OUTPOST or area.occupier_id is not None)
                and area.occupier_id != self.local_player.id
            )

    def is_in_occupied_castle(self) -> bool:
        """Inside an outpost being conquered by this player."""
        with self._lock:
            area = self.joined_area
            return bool(
                self.session_location is SessionLocation.ISO
                and area is not None
                and self.local_player is not None
                and area.occupier_id is not None
                and area.occupier_id > 0
                and area.occupier_id == self.local_player.id
            )

    def get_mines(self) -> dict[int, MineStatus]:
        """The joined castle's mines by object id, as the last ``gsm`` sent them.

        ``next_collect_seconds`` counted from :meth:`get_last_packet_time` ``("gsm")``:
        the client counts it down from then. Empty before any ``gsm`` and after the joined area is lost
        (``gtwara``); refreshed by ``client.castle.join`` and ``client.castle.collections.collect_mine``.
        """
        with self._lock:
            return dict(self.mines)

    def get_resource_carts(self) -> list[ResourceCart]:
        """The joined castle's resource carts, wood, stone and food, as the last ``rci`` sent them.

        ``remaining_seconds`` counts from :meth:`get_last_packet_time` ``("rci")``. Empty
        before any ``rci``; refreshed by ``client.castle.join`` and
        ``client.castle.collections.collect_cart``.
        """
        with self._lock:
            return list(self.resource_carts)

    def get_resource_cart(self, cart_type: ResourceCartType) -> ResourceCart | None:
        """The cart of one resource in the last ``rci``; ``None`` before any.

        The client looks a cart up by its place in ``RC``; this matches each
        cart's own ``RT``, so an entry that could not be read moves no other cart.

        Client: ``CastleResourceCartsData.getResourceCartData`` (bundle line 28802)
        """
        with self._lock:
            return next((cart for cart in self.resource_carts if cart.cart_type is cart_type), None)
