"""Training programs at the officers' school."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from empire_core.enums import RerollType
from empire_core.player.models.officers_school import (
    ActivateTrainingProgramRequest,
    ActivateTrainingProgramResponse,
    GetTrainingProgramsRequest,
    ProlongTrainingProgramRequest,
    ProlongTrainingProgramResponse,
    RerollTrainingProgramsRequest,
    RerollTrainingProgramsResponse,
    TrainingProgramsResponse,
)
from empire_core.services.base import BaseService

if TYPE_CHECKING:
    from empire_core.player.models.account import OfficerTraining

# OfficersSchoolEffectVO.getCost (bundle line 144773) prices the program in this slot in rubies
_RUBY_TRAINING_SLOT = 3


class PlayerTrainingService(BaseService):
    """Training programs at the officers' school."""

    @property
    def active(self) -> OfficerTraining | None:
        """The officers' school training program running, from the last ``gatp`` and the ``gtp`` since."""
        return self.client.state.get_officer_training()

    @property
    def programs(self) -> TrainingProgramsResponse | None:
        """The officers' school's training programs, from the last ``gtp``; None until one arrived."""
        return self.client.state.get_training_programs()

    def get_programs(self, *, timeout: float = 5.0) -> TrainingProgramsResponse:
        """
        Request the officers' school's training programs: those on offer, the one running and today's counts.

        Client: ``OfficersSchoolDialogList.show`` (bundle line 85651) sends ``C2SGetTrainingProgramInfoVO``;
        ``GTPCommand.executeCommand`` (bundle line 126183)
        """
        return self.request(GetTrainingProgramsRequest(), TrainingProgramsResponse, timeout=timeout)

    def activate(self, slot_id: int, *, spend_rubies: bool = False, timeout: float = 5.0) -> None:
        """
        Start the training program on offer in ``slot_id``.

        Slot 1's program costs coins, slot 2's the day's event currency and slot 3's rubies, so slot 3
        needs ``spend_rubies``.

        Raises:
            ValueError: Slot 3 without ``spend_rubies``
            CommandError: The server refused

        Client: ``OfficersSchoolEffectItem.onConfirmBuy`` (bundle line 85774), ``OfficersSchoolEffectVO.getCost``
        (bundle line 144773), ``ATPCommand.executeCommand`` (bundle line 126155)
        """
        self._require_spend_rubies(
            spend_rubies, "the slot 3 training program costs rubies" if slot_id == _RUBY_TRAINING_SLOT else None
        )
        self.request(
            ActivateTrainingProgramRequest(slot_id=slot_id),
            ActivateTrainingProgramResponse,
            timeout=timeout,
            spend_rubies=spend_rubies,
        )

    def prolong(self, *, spend_rubies: bool = False, timeout: float = 5.0) -> None:
        """
        Prolong the training program running, for rubies.

        Raises:
            ValueError: Without ``spend_rubies``; it names the price the client shows once a ``gtp`` arrived
                (:attr:`programs`, ``GameData.reroll_cost``)
            GameDataNotLoadedError: Without ``spend_rubies`` after a ``gtp``, and the game data cannot be loaded
            CommandError: The server refused

        Client: ``OfficersSchoolDialogList.onBuyProlong`` (bundle line 85691),
        ``OfficersSchoolData.getC2ProlongCosts`` (split.js line 715219) prices prolong ``PC`` + 1,
        ``PTPCommand.executeCommand`` (bundle line 126198)
        """
        if not spend_rubies:
            programs = self.programs
            done = None if programs is None else programs.prolong_count
            cost = self._ruby_cost("prolonging a training program", RerollType.TRAINING_PROGRAM_PROLONG, done)
            self._require_spend_rubies(spend_rubies, cost)
        self.request(
            ProlongTrainingProgramRequest(), ProlongTrainingProgramResponse, timeout=timeout, spend_rubies=spend_rubies
        )

    def reroll(
        self,
        kept_slot_ids: Sequence[int] = (),
        *,
        premium: bool = False,
        spend_rubies: bool = False,
        timeout: float = 5.0,
    ) -> None:
        """
        Replace the training programs on offer, except those in ``kept_slot_ids``.

        The reroll costs the day's event currency; a ``premium`` one costs rubies and needs ``spend_rubies``.

        Raises:
            ValueError: ``premium`` without ``spend_rubies``; it names the price the client shows once a ``gtp``
                arrived (:attr:`programs`, ``GameData.reroll_cost``)
            GameDataNotLoadedError: ``premium`` without ``spend_rubies`` after a ``gtp``, and the game data cannot
                be loaded
            CommandError: The server refused

        Client: ``OfficersSchoolDialogList.onConfirmSoftReroll`` and ``onConfirmHardReroll`` (bundle lines
        85689-85690), ``OfficersSchoolData.sendReroll`` (bundle line 144706), ``RTPCommand.executeCommand``
        (bundle line 126211); ``OfficersSchoolDialogList.hardRerollCosts`` (split.js line 439253) prices ruby
        reroll ``RCHC`` + 1
        """
        if premium and not spend_rubies:
            programs = self.programs
            done = None if programs is None else programs.ruby_rerolls
            self._require_spend_rubies(
                spend_rubies, self._ruby_cost("a premium reroll", RerollType.TRAINING_PROGRAMS, done)
            )
        request = RerollTrainingProgramsRequest(premium=premium, kept_slot_ids=list(kept_slot_ids))
        self.request(request, RerollTrainingProgramsResponse, timeout=timeout, spend_rubies=spend_rubies)

    def _ruby_cost(self, what: str, reroll_type: RerollType, done: int | None) -> str:
        """What ``what`` costs: the ruby price after ``done`` of the type, once a ``gtp`` counted them."""
        price = None if done is None else self._require_game_data().reroll_cost(reroll_type, done + 1).cost_rubies
        return f"{what} costs {price} rubies" if price is not None and price > 0 else f"{what} costs rubies"
