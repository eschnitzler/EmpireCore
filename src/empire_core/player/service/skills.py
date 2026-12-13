"""Legendary and sceat skills and skill points."""

from __future__ import annotations

from typing import TYPE_CHECKING

from empire_core.commanders.models.skills import (
    AddSkillPointRequest,
    AddSkillPointResponse,
    BuySceatSkillRequest,
    BuySceatSkillResponse,
    GetSkillsRequest,
    GetSkillsResponse,
    ResetSkillsRequest,
    SkillList,
    SkipSceatSkillActivationRequest,
    SkipSceatSkillActivationResponse,
)
from empire_core.enums import SceatSkillTab
from empire_core.services.base import BaseService

if TYPE_CHECKING:
    from empire_core.gamedata import LegendarySkill, SceatSkill

# LegendSkillConst.BASE_COST, EXPONENT, BASE_SKILL_POINTS, POINTS_FACTOR (dll line 19477)
_RESET_BASE_RUBIES = 20
_RESET_EXPONENT = 5
_RESET_BASE_POINTS = 50
_RESET_RUBIES_PER_POINT = 30


class PlayerSkillsService(BaseService):
    """Legendary and sceat skills and skill points."""

    @property
    def current(self) -> SkillList | None:
        """Your Legendary and sceat skills as the last ``skl`` listed them; None until one arrived."""
        return self.client.state.get_skills()

    @property
    def spent_points(self) -> int | None:
        """Points spent on your held Legendary skills; None until a skill list arrived."""
        skills = self.current
        return skills.spent_points(game_data=self._require_game_data()) if skills is not None else None

    @property
    def available_points(self) -> int | None:
        """Legendary skill points left to spend; None until a skill list arrived."""
        skills = self.current
        return skills.available_points(game_data=self._require_game_data()) if skills is not None else None

    def get(self, *, timeout: float = 5.0) -> GetSkillsResponse:
        """
        The player's Legendary and sceat skills.

        Args:
            timeout: Timeout in seconds

        Returns:
            The ``skl`` response

        Raises:
            CommandError / EmpireTimeoutError / ConnectionClosedError: The request failed
        """
        return self.request(GetSkillsRequest(), GetSkillsResponse, timeout=timeout)

    def add_legendary_point(self, skill: LegendarySkill, *, timeout: float = 5.0) -> AddSkillPointResponse:
        """
        Buy a Legendary skill level with skill points: the next level of a skill you hold, or the first
        of one you don't.

        The client offers it when the skill is not at its last level, its tier and node are unlocked,
        enough points are left (``SkillList.available_points``) and no sceat skill is being activated;
        the server checks the same. Each level bought replaces the one before it in :attr:`current`.

        Client: ``CastleLegendSkillItem.onClick`` and ``canBuy`` (bundle lines 35643, 35652),
        ``CastleLegendSkillData.parse_SKP`` (bundle line 112073)

        Args:
            skill: The level to buy, e.g. ``LegendarySkill.GATE_REDUCTION_T0_G1_L2`` when holding level 1
            timeout: Timeout in seconds

        Returns:
            The levels bought

        Raises:
            CommandError: The server refused: ``ADD_LEGEND_SKILL_FAILED``,
                ``ADD_LEGEND_SKILL_REQUIRED_SKILL_MISSING``, ``ADD_LEGEND_SKILL_NOT_ENOUGH_SKILL_POINTS`` or
                ``ADD_LEGEND_SKILL_TIER_LOCKED``
            GameDataNotLoadedError: The game data cannot be loaded
            EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`
        """
        skills = self._require_game_data().legendary_skills
        response = self.request(AddSkillPointRequest(skill=skill), AddSkillPointResponse, timeout=timeout)
        self.client.state.add_legendary_skills(
            {bought: row.previous_skill_id if (row := skills.get(bought)) else None for bought in response.skill_ids}
        )
        return response

    def buy_sceat(self, skill: SceatSkill, *, timeout: float = 5.0) -> None:
        """
        Buy a sceat skill level with sceat tokens or imperial ducats, as its row prices it; no rubies are spent.

        The client offers the next level of a skill you hold, or the first of one you don't, when its tier
        and node are unlocked, you can afford it and no sceat skill is being activated in its Hall of Legends
        tab. The reply carries nothing; the client buys nothing more until the next skill list (``skl``)
        arrives, which :attr:`current` then holds.

        Args:
            skill: The level to buy, a ``SceatSkill`` member
            timeout: Timeout in seconds

        Raises:
            CommandError: The server refused
            EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`

        Client: ``CastleLegendSkillItem.onClick`` and ``canBuy`` (split.js lines 186511, 186593) with
        ``CastleLegendSkillData.isAnyOtherSkillInProgress`` (split.js line 576996),
        ``CastleSceatSkillVO.costCurrencyID`` (split.js line 121552); ``CastleLegendSkillData.parse_SKL``
        (split.js line 576615) ends the client's wait
        """
        self.request(BuySceatSkillRequest(skill=skill), BuySceatSkillResponse, timeout=timeout)

    def skip_sceat_activation(self, skill: SceatSkill, *, spend_rubies: bool = False, timeout: float = 5.0) -> None:
        """
        Finish a sceat skill's activation now, for rubies; see "Spending rubies" in the guides.

        The game skips by Hall of Legends tab, the one ``skill``'s tree is in, so a fresh skill list is read
        first and nothing is sent unless ``skill`` is being activated. The price follows the time left and
        your level and is not worked out here, so this always needs ``spend_rubies``.

        Args:
            skill: The sceat skill being activated, as :attr:`current` lists it in ``activating``
            spend_rubies: Allow the rubies it costs; without it nothing is sent
            timeout: Timeout in seconds, for each request

        Raises:
            ValueError: ``spend_rubies`` is False, the game data has no tab for the skill, or the skill is
                not being activated
            GameDataNotLoadedError: The game data cannot be loaded
            CommandError: The server refused

        Client: ``CastleLegendSkillSceatBottomMenu.update`` and ``onClick`` (split.js lines 409704, 409833)
        offer the skip only for the skill in progress among the tab's trees, ``sceatTreeTabMap`` (split.js
        line 576540); ``SceatSkillConst.getFastCompleteCostC2`` (dll) prices it
        """
        game_data = self._require_game_data()
        row = game_data.sceat_skills.get(skill)
        tree = game_data.sceat_skill_trees.get(row.skill_tree_id) if row is not None else None
        if row is None or tree is None or not isinstance(tree.tab_id, SceatSkillTab):
            raise ValueError(f"the game data has no Hall of Legends tab for {skill!r}")
        self._require_spend_rubies(spend_rubies, "finishing a sceat skill's activation costs rubies")
        activating = self.get(timeout=timeout).activating
        if all(entry.skill_id != row.skill_id for entry in activating):
            raise ValueError(f"{skill!r} is not being activated")
        self.request(
            SkipSceatSkillActivationRequest(tab=tree.tab_id),
            SkipSceatSkillActivationResponse,
            timeout=timeout,
            spend_rubies=spend_rubies,
        )

    def reset(self, *, spend_rubies: bool = False, timeout: float = 5.0) -> GetSkillsResponse:
        """
        Take back every Legendary skill point, and the sceat skills with them.

        Free once the reset cooldown of 15 days has run out. Inside it the same request skips the
        cooldown for ``20 * resets**5 + (points spent + 50) * 30`` rubies, priced from a fresh skill
        list unless ``spend_rubies`` allows any price.

        Client: ``CastleLegendSkillClassicSublayer.onClick`` (bundle line 78657) opens
        ``CastleLegendSkillCooldownDialog`` inside the cooldown, whose ``skipWithRubies`` sends the
        same request (bundle line 78885); ``LegendSkillConst.resetSkipCostC2`` and
        ``RESET_COOLDOWN_IN_SECONDS`` (dll lines 19474, 19470); ``CastleLegendSkillData.resetSkills``
        (bundle line 112104) then asks for the skill list

        Args:
            spend_rubies: Allow the rubies a reset inside the cooldown costs
            timeout: Timeout in seconds, for each request

        Returns:
            The skill list after the reset, also kept in :attr:`current`

        Raises:
            ValueError: The cooldown is running and ``spend_rubies`` is False
            CommandError / EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`
        """
        if not spend_rubies:
            skills = self.get(timeout=timeout)
            if skills.seconds_until_reset > 0:
                spent = skills.spent_points(game_data=self._require_game_data())
                rubies = (
                    int(_RESET_BASE_RUBIES * skills.reset_count**_RESET_EXPONENT)
                    + (spent + _RESET_BASE_POINTS) * _RESET_RUBIES_PER_POINT
                )
                self._require_spend_rubies(
                    spend_rubies, f"resetting the skills inside the cooldown costs {rubies} rubies"
                )
        self.execute(ResetSkillsRequest(), timeout=timeout, spend_rubies=spend_rubies)
        return self.get(timeout=timeout)
