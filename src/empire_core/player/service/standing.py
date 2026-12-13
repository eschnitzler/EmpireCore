"""Level, VIP status, might, Storm Islands and achievements."""

from __future__ import annotations

from typing import TYPE_CHECKING

from empire_core.player.models.account import (
    BUY_LEVEL_RANGE,
    BuyLevelRequest,
    BuyLevelResponse,
    VipStatusRequest,
    VipStatusResponse,
)
from empire_core.player.models.aqua import (
    CargoPointsResponse,
    GetCargoPointsRequest,
    StormIslandsInfo,
    StormIslandsInfoRequest,
)
from empire_core.player.models.progress import (
    AchievementsResponse,
    GetAchievementsRequest,
)
from empire_core.services.base import BaseService

if TYPE_CHECKING:
    from empire_core.gamedata import MightRankDef
    from empire_core.player.models.progress import (
        MightPointsResponse,
    )


class PlayerStandingService(BaseService):
    """Level, VIP status, might, Storm Islands and achievements."""

    def buy_level(self, *, spend_rubies: bool = False, timeout: float = 5.0) -> None:
        """
        Buy your next level with rubies; see "Spending rubies" in the guides.

        The client offers it from level 10 to 69 to a split-run test group it reads from the server, so the
        server may refuse an account outside that group. It always needs ``spend_rubies``;
        :attr:`buy_level_cost` gives the price.

        Args:
            spend_rubies: Allow the rubies it costs; without it nothing is sent
            timeout: Timeout in seconds

        Raises:
            ValueError: ``spend_rubies`` is False, or your level is outside ``BUY_LEVEL_RANGE``
            StateNotLoadedError: No login has brought your level
            CommandError: The server refused

        Client: ``ButtonBuyLevelComponent.onClickButton`` and ``onConfirm`` (bundle lines 548838, 548859),
        priced by ``buyLevelData.getLevelUpCost``; ``updateButtonVisibility`` (bundle line 548864) shows the
        button for ``SplitRunConst.BUY_LEVEL_TEST_PARAM`` and a level in range; ``BLVCommand.executeCommand``
        (bundle line 650885)
        """
        player = self.client.state.get_local_player()
        if player.level not in BUY_LEVEL_RANGE:
            raise ValueError(f"the game offers no level to buy at level {player.level}")
        self._require_spend_rubies(spend_rubies, "buying a level costs rubies")
        request = BuyLevelRequest(new_level=player.level + player.legendary_level + 1)
        self.request(request, BuyLevelResponse, timeout=timeout, spend_rubies=spend_rubies)

    @property
    def buy_level_cost(self) -> int | None:
        """
        The rubies :meth:`buy_level` costs at your level: 0 when the game data prices no such level, as the client
        shows it, None when the price is unreadable.

        Client: ``ButtonBuyLevelComponent.onClickButton`` (split.js line 548838) prices
        ``CastleBuyLevelData.getLevelUpCost(level, level + 1)`` (split.js line 573872)

        Raises:
            StateNotLoadedError: No login has brought your level
            GameDataNotLoadedError: The game data cannot be loaded
        """
        player = self.client.state.get_local_player()
        level = player.level + player.legendary_level
        return self._require_game_data().level_up_cost(level, level + 1)

    def get_vip_status(self, *, timeout: float = 5.0) -> VipStatusResponse:
        """
        Request your VIP status: points, level, VIP time left and premium commanders used today; it is
        applied to your player in state too.

        Raises:
            CommandError / EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`

        Client: ``C2SVIPInfoEvent`` (bundle line 400604), ``VIPCommand.exec`` (bundle line 653087)
        """
        return self.request(VipStatusRequest(), VipStatusResponse, timeout=timeout)

    @property
    def cargo_points(self) -> int | float | None:
        """Your cargo points, from the last ``gap``; None until one arrived (:meth:`get_cargo_points` asks)."""
        return self.client.state.get_cargo_points()

    def get_cargo_points(self, *, timeout: float = 5.0) -> CargoPointsResponse:
        """
        Your and your alliance's cargo points; both are applied to state.

        Client: ``CastleEilandPanel`` (bundle line 56736) asks while it knows none
        """
        return self.request(GetCargoPointsRequest(), CargoPointsResponse, timeout=timeout)

    @property
    def storm_islands(self) -> StormIslandsInfo | None:
        """Your and your alliance's Storm Islands standing, from the last ``sii``; None until one arrived."""
        return self.client.state.get_storm_islands()

    def get_storm_islands_info(self, *, timeout: float = 5.0) -> StormIslandsInfo:
        """
        Your and your alliance's Storm Islands standing; it and your cargo points are applied to state.

        Raises:
            CommandError: The server refused

        Client: ``CastleStormIslandsMainDialog.showLoaded`` (bundle line 17524) asks while you are in an
        alliance; ``SIICommand`` (bundle line 127742)
        """
        return self.request(StormIslandsInfoRequest(), StormIslandsInfo, timeout=timeout)

    @property
    def might(self) -> MightPointsResponse:
        """Your might points, from the last ``gmu``.

        Raises:
            StateNotLoadedError: No login has brought it
        """
        return self.client.state.get_might()

    @property
    def next_might_rank(self) -> MightRankDef | None:
        """The might rank after your highest might points, from the last ``gmu``; None past the last rank or
        while your highest might is unreadable.

        Client: ``CastleUserStatePanel.onChangeMight`` (split.js line 162857) shows
        ``MightData.getNextMightRank(userHighestMightAchieved)``

        Raises:
            StateNotLoadedError: No login has brought your might
            GameDataNotLoadedError: The game data cannot be loaded
        """
        highest = self.might.highest_might_points
        return None if highest is None else self._require_game_data().next_might_rank(highest)

    @property
    def might_to_next_rank(self) -> int | None:
        """Might points from your current might to :attr:`next_might_rank`'s threshold; 0 when there is no next rank,
        as the client shows it, None while your current might is unreadable.

        Client: ``MightData.userMightToNextLevel`` (split.js line 582073)

        Raises:
            StateNotLoadedError: No login has brought your might
            GameDataNotLoadedError: The game data cannot be loaded
        """
        rank, current = self.next_might_rank, self.might.might_points
        if rank is None:
            return 0
        return None if rank.threshold is None or current is None else rank.threshold - current

    @property
    def achievements(self) -> AchievementsResponse:
        """Your achievement points, finished achievements and progress.

        Raises:
            StateNotLoadedError: No login has brought it
        """
        return self.client.state.get_achievements()

    def get_achievements(self, *, timeout: float = 5.0) -> AchievementsResponse:
        """
        Request your achievements, as the client does when the achievements dialog opens.

        The reply is what the server sent; :attr:`achievements` holds it merged over what was known.

        Client: ``CastleAchievementDialog.showLoaded`` (bundle line 106960) sends ``C2SAchievementListVO``

        Raises:
            CommandError / EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`
        """
        return self.request(GetAchievementsRequest(), AchievementsResponse, timeout=timeout)
