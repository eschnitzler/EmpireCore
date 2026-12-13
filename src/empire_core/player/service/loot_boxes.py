"""Loot boxes, key progress and rewards."""

from __future__ import annotations

from typing import TYPE_CHECKING

from empire_core.enums import MysteryBoxKey
from empire_core.player.models.economy import (
    GetLootBoxesRequest,
    LootBoxesResponse,
    LootBoxKeys,
    OpenLootBoxRequest,
    OpenLootBoxResponse,
)
from empire_core.services.base import BaseService

if TYPE_CHECKING:
    from empire_core.gamedata import LootBox


class PlayerLootBoxesService(BaseService):
    """Loot boxes, key progress and rewards."""

    @property
    def current(self) -> LootBoxesResponse | None:
        """Your loot boxes and key progress; None until a ``gls`` arrived."""
        return self.client.state.get_loot_boxes()

    def get(self, *, timeout: float = 5.0) -> LootBoxesResponse:
        """
        Request your loot boxes and key progress, as the client does when the mystery boxes open;
        the reply is also kept in :attr:`current`.

        Client: ``RewardHubMainDialogMysteryBoxes.show`` (bundle line 92142) sends ``C2SGetLootBoxesStatus``

        Raises:
            CommandError / EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`
        """
        return self.request(GetLootBoxesRequest(), LootBoxesResponse, timeout=timeout)

    def open(
        self,
        loot_box: LootBox,
        key: MysteryBoxKey = MysteryBoxKey.COMMON,
        *,
        open_all: bool = False,
        timeout: float = 5.0,
    ) -> OpenLootBoxResponse:
        """
        Open a loot box, or every box of the kind, with a mystery box key.

        The common key never runs out; a rarer one must be held (``client.player.currencies``) and opens one box
        only. The box type's key progress in :attr:`current` is set to the reply's; the box count is
        not lowered, as in the client, and :meth:`get` reads the new one. Reward ids in the
        reply are resolved through the game data.

        Client: ``RewardHubDialogMysteryBoxItem.fillItem`` (bundle line 92191) enables the single open
        with a held or common key and the open-all with the common key only; ``OLECommand`` (bundle line 124819)

        Args:
            loot_box: The box to open, as :attr:`current` lists it
            key: The key to open it with
            open_all: Open every box of the kind; the common key only
            timeout: Timeout in seconds

        Returns:
            What the boxes gave, and the keys won

        Raises:
            ValueError: ``open_all`` with a key other than the common one, or a rarer key not held
            CommandError / EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`
        """
        if key is not MysteryBoxKey.COMMON:
            if open_all:
                raise ValueError("only the common key opens every box of a kind")
            held = (
                amount
                for currency, amount in self.client.state.get_special_currencies().items()
                if getattr(currency, "currency_id", None) == key
            )
            if next(held, 0) <= 0:
                raise ValueError(f"no {key.name} mystery box key is held")
        response = self.request(
            OpenLootBoxRequest(loot_box_id=loot_box, key=key, open_all=open_all), OpenLootBoxResponse, timeout=timeout
        )
        game_data = self._require_game_data()
        if response.reward_ids and not response.rewards:
            response = response.model_copy(update={"rewards": game_data.reward_list(response.reward_ids)})
        box = game_data.loot_boxes.get(response.loot_box_id)
        if box is not None:
            self.client.state.set_loot_box_keys(
                LootBoxKeys(loot_box_type_id=box.loot_box_type_id, keys=response.key_progress)
            )
        return response
