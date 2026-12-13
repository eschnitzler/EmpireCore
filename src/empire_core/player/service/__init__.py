"""
Player profiles, search, player services and notifications.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from empire_core.commanders.models.skills import GetSkillsResponse, ObjectUpdateEvent, SkillList
from empire_core.enums import Hero
from empire_core.exceptions import EmpireError
from empire_core.player.models.account import FoodProductionStatus, SendGiftPackagesRequest
from empire_core.player.models.hero import HeroDecisionRequest, HeroDecisionResponse
from empire_core.player.models.progress import AchievementFinishedResponse, GetTitleRanksRequest
from empire_core.player.service.account import PlayerAccountService
from empire_core.player.service.base import PlayerBaseMixin
from empire_core.player.service.boosters import PlayerBoostersService
from empire_core.player.service.loot_boxes import PlayerLootBoxesService
from empire_core.player.service.players import PlayerDetailsBulkResult, PlayersMixin
from empire_core.player.service.protection import PlayerProtectionService
from empire_core.player.service.skills import PlayerSkillsService
from empire_core.player.service.standing import PlayerStandingService
from empire_core.player.service.titles import PlayerTitlesService
from empire_core.player.service.training import PlayerTrainingService
from empire_core.protocol.base import BaseResponse
from empire_core.services.base import BaseService
from empire_core.utils.callbacks import Event

if TYPE_CHECKING:
    from empire_core.client.client import EmpireClient
    from empire_core.gamedata import PackageId
    from empire_core.player.models.account import DailyResetResponse, PlayerGiftsResponse
    from empire_core.player.models.progress import RelocationInfoResponse

logger = logging.getLogger(__name__)


class PlayerService(PlayersMixin, PlayerBaseMixin, BaseService):
    """
    Look up other players and read your profile through ``client.player``.

    Account settings, boosters, loot boxes, protection, skills, standing, titles and training
    each have a service here. Register callbacks on ``client.player`` itself.
    """

    def __init__(self, client: EmpireClient) -> None:
        super().__init__(client)
        self.account = PlayerAccountService(client)
        self.boosters = PlayerBoostersService(client)
        self.loot_boxes = PlayerLootBoxesService(client)
        self.protection = PlayerProtectionService(client)
        self.skills = PlayerSkillsService(client)
        self.standing = PlayerStandingService(client)
        self.titles = PlayerTitlesService(client)
        self.training = PlayerTrainingService(client)
        self.on_response("skl", self._handle_skill_list)
        self.on_response("ego", self._handle_skill_list)
        self.on_response("vfi", self._handle_achievement_finished)
        self.on_response("apt", self._request_title_ranks)
        self.on_response("DTS", self._handle_food_production)

    on_skill_list = Event[SkillList]()
    """
    Register a callback for every skill list the server sends.

    That is each ``skl`` packet, including the reply to ``client.player.skills.get()``,
    and the ``skl`` block of an ``ego`` push.

    Client: ``SKLCommand.executeCommand`` (bundle line 129742) and
    ``EGOCommand.executeCommand`` (bundle line 122801) both call ``parse_SKL``.

    Removing a callback not registered is a no-op.
    """

    on_achievement_finished = Event[AchievementFinishedResponse]()
    """
    Register a callback for every achievement you finish, called with the ``vfi`` push.

    Client: ``VFICommand.exec`` (bundle line 121164) shows the level-up dialog or the achievement popup.
    """

    def _handle_achievement_finished(self, response: BaseResponse) -> None:
        if isinstance(response, AchievementFinishedResponse):
            self._fire(self.on_achievement_finished, response)

    def _request_title_ranks(self, response: BaseResponse) -> None:
        # APTCommand.executeCommand (bundle line 123625) asks for a uar after every apt, pushed or answered
        try:
            self.client.connection.send_and_drop_reply(
                self.client.frame(GetTitleRanksRequest()), "uar", window=self.client.config.request_timeout
            )
        except EmpireError:
            logger.warning("Could not ask for the title ranks after a title was assigned", exc_info=True)

    def _handle_skill_list(self, response: BaseResponse) -> None:
        if isinstance(response, GetSkillsResponse):
            skills: SkillList | None = response
        elif isinstance(response, ObjectUpdateEvent):
            skills = response.skills
        else:
            return
        if skills is None:
            return
        self._fire(self.on_skill_list, skills)

    on_food_production = Event[FoodProductionStatus]()
    """
    Register a callback for each food production status the server sends: the login data's ``DTS``
    and each ``DTS`` push, after :attr:`food_production` has it.

    Client: ``CastleUserData.parse_DTS`` (bundle line 9925) fires ``DOWNTIME_STATUS_UPDATED`` on each one

    Removing a callback not registered is a no-op.
    """

    def _handle_food_production(self, response: BaseResponse) -> None:
        if isinstance(response, FoodProductionStatus):
            self._fire(self.on_food_production, response)

    @property
    def food_production(self) -> FoodProductionStatus | None:
        """Whether your food production is frozen, from the login data's ``DTS`` and each push since; None until
        one arrived."""
        return self.client.state.get_food_production()

    @property
    def relocation(self) -> RelocationInfoResponse | None:
        """Your castle relocations, from the last ``gri``; None until one arrived."""
        return self.client.state.get_relocation()

    @property
    def hero(self) -> Hero | int | None:
        """Your hero, from the last ``hdc``; None until one arrived or while you have yet to pick one."""
        return self.client.state.get_hero()

    def choose_hero(self, hero: Hero, *, timeout: float = 5.0) -> HeroDecisionResponse:
        """
        Pick your hero, the tutorial's quest character.

        Raises:
            CommandError: The server refused

        Client: ``CastleChooseHeroDialog.sendHeroIdToServer`` (bundle line 42429), ``HDCommand.executeCommand``
        (bundle line 124371)
        """
        return self.request(HeroDecisionRequest(hero=hero), HeroDecisionResponse, timeout=timeout)

    @property
    def daily_reset(self) -> DailyResetResponse | None:
        """When the daily reset comes, from the login data's ``drt``; None until it arrived."""
        return self.client.state.get_daily_reset()

    @property
    def gifts(self) -> PlayerGiftsResponse | None:
        """Your gift packages and how many you may still send, from the last ``pgl``; None until one arrived."""
        return self.client.state.get_player_gifts()

    def send_gift_packages(
        self, receiver_id: int, package_id: PackageId, amount: int = 1, *, timeout: float = 5.0
    ) -> None:
        """
        Send another player gift packages you hold, as many as ``amount``.

        Args:
            receiver_id: The player who gets them
            package_id: The package, a ``PlayerGift.package_id`` of :attr:`gifts`
            amount: How many to send, 1 at least
            timeout: Timeout in seconds

        Raises:
            ValueError: ``amount`` is below 1
            CommandError: The server refused, ``TOO_MANY_PACKAGES_SENT_TODAY`` past the day's limit
            EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`

        Client: ``CastlePlayerGiftSliderGiveDialog.onBtnOkClick`` (bundle line 68336) sends one to the slider's
        held amount; ``GPGCommand.executeCommand`` (bundle line 127957)
        """
        if amount < 1:
            raise ValueError("send at least one gift package")
        self.execute(
            SendGiftPackagesRequest(receiver_id=receiver_id, package_id=package_id, amount=amount), timeout=timeout
        )


__all__ = [
    "PlayerAccountService",
    "PlayerBoostersService",
    "PlayerLootBoxesService",
    "PlayerProtectionService",
    "PlayerSkillsService",
    "PlayerStandingService",
    "PlayerTitlesService",
    "PlayerTrainingService",
    "PlayerDetailsBulkResult",
    "PlayerService",
]
