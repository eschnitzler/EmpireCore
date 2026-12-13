"""Glory, gallantry and Storm Islands titles and ranks."""

from __future__ import annotations

from typing import TYPE_CHECKING

from empire_core.enums import TitleSystem
from empire_core.player.models.progress import (
    AssignTitleRequest,
    AssignTitleResponse,
    GetTitleRanksRequest,
    SelectTitleRequest,
    SelectTitleResponse,
    TitleRanksResponse,
)
from empire_core.player.titles import player_title_ids
from empire_core.services.base import BaseService

if TYPE_CHECKING:
    from empire_core.gamedata import Title
    from empire_core.player.models.progress import GallantryPointsResponse, GloryPointsResponse


class PlayerTitlesService(BaseService):
    """Glory, gallantry and Storm Islands titles and ranks."""

    @property
    def ids(self) -> list[Title | int]:
        """Your held titles, in glory, Berimond and Storm Islands order.

        Raises:
            StateNotLoadedError: No login has brought your points and title ranks
            GameDataNotLoadedError: The game data cannot be loaded
        """
        return player_title_ids(
            self.glory_points, self.gallantry_points, self.ranks, game_data=self._require_game_data()
        )

    @property
    def glory_points(self) -> GloryPointsResponse:
        """Your glory points, from the last ``ufa``.

        Raises:
            StateNotLoadedError: No login has brought it
        """
        return self.client.state.get_glory_points()

    @property
    def gallantry_points(self) -> GallantryPointsResponse | None:
        """Your Berimond points, from the last ``ufp`` push; None until one arrived (the login data has none)."""
        return self.client.state.get_gallantry_points()

    @property
    def ranks(self) -> TitleRanksResponse:
        """Your top-X ranks, Storm Islands title and displayed title systems, from the last ``uar``.

        Raises:
            StateNotLoadedError: No login has brought it
        """
        return self.client.state.get_title_ranks()

    def get_ranks(self, *, timeout: float = 5.0) -> TitleRanksResponse:
        """
        Request your top-X ranks, Storm Islands title and displayed title systems, as the client does when
        the Storm Islands title ranking opens; the reply is also kept in :attr:`ranks`.

        Client: ``CastleEilandRankingDialogTitle.show`` (bundle line 98292) sends ``C2SUserAchievedRanksVO``

        Raises:
            CommandError / EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`
        """
        return self.request(GetTitleRanksRequest(), TitleRanksResponse, timeout=timeout)

    def assign(self, title: Title | int, player_name: str, *, timeout: float = 5.0) -> AssignTitleResponse:
        """
        Give a Storm Islands title to a player, as the island's king does.

        The client asks for the title ranks after every title given (:attr:`ranks`), and so does
        the library, without waiting for them.

        Client: ``CastleEilandAssignTitleDialog.onConfirmAssignment`` (bundle line 98376),
        ``APTCommand.executeCommand`` (bundle line 123623)

        Args:
            title: The title to give
            player_name: The player to give it to
            timeout: Timeout in seconds

        Returns:
            The title and the player given it

        Raises:
            ValueError: ``player_name`` is empty, which takes the title back (:meth:`revoke`)
            CommandError: The server refused: ``IS_NOT_KING``, ``LEVEL_TOO_HIGH_OR_LOW``,
                ``NOT_IN_SAME_ALLIANCE``, ``PLAYER_NOT_FOUND``, ``CANNOT_ASSIGN_TO_SELF`` or ``ALREADY_HAS_TITLE``
            EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`
        """
        if not player_name:
            raise ValueError("a title is given to a named player; revoke_title() takes it back")
        request = AssignTitleRequest(title_id=title, player_name=player_name)
        return self.request(request, AssignTitleResponse, timeout=timeout)

    def revoke(self, title: Title | int, *, timeout: float = 5.0) -> None:
        """
        Take a Storm Islands title back from the player holding it.

        Client: ``CastleEilandAssignTitleDialog.onConfirmAssignment`` (bundle line 98376) sends the title with
        an empty name; ``APTCommand.executeCommand`` (bundle line 123623)

        Raises:
            CommandError: The server refused, e.g. ``IS_NOT_KING``
            EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`
        """
        self.execute(AssignTitleRequest(title_id=title), timeout=timeout)

    def select(
        self, prefix: TitleSystem, suffix: TitleSystem | None = None, *, timeout: float = 5.0
    ) -> SelectTitleResponse:
        """
        Choose the title systems shown before and after your name.

        The dialog offers a system once you hold one of its titles (``held_titles``). The reply's
        systems replace those of :attr:`ranks`.

        Client: ``CastleTitleSelectDialog.confirmSelection`` (bundle line 45050)

        Args:
            prefix: The system shown before your name
            suffix: The system shown after it; None for none
            timeout: Timeout in seconds

        Returns:
            The systems the server set

        Raises:
            CommandError: The server refused: ``TITLE_NOT_AVAILABLE``, ``TITLE_SYSTEM_NOT_AVAILABLE`` or
                ``TITLE_ON_COOLDOWN``
            EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`
        """
        return self.request(
            SelectTitleRequest(prefix=prefix, suffix=suffix or ""), SelectTitleResponse, timeout=timeout
        )
