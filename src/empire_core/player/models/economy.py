"""
Your currencies and loot boxes, as the login data and their pushes send them, and opening loot boxes.

Commands:
- gcu: coins and rubies
- sce: special currencies
- gls: your loot boxes and key progress, a push before and a section of ``gbd``, and on request
- ole: open a loot box
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar

from pydantic import ConfigDict, Field, TypeAdapter, field_serializer, field_validator, model_validator

from empire_core.enums import MysteryBoxKey
from empire_core.gamedata import Collectable, EnumOrInt, EnumOrStr, GameData, RewardId
from empire_core.gamedata.lenient import known
from empire_core.protocol.base import (
    BasePayload,
    BaseRequest,
    BaseResponse,
    CurrencyTotals,
    readable_list,
)
from empire_core.protocol.js import ClientNumber, js_int, js_truthy
from empire_core.protocol.shapes import is_array, is_record

if TYPE_CHECKING:
    from empire_core.gamedata import Currency, LootBox, LootBoxDraw, LootBoxType


_KEY_AMOUNT: TypeAdapter[int | float] = TypeAdapter(int | float)


class LootBoxAmount(BasePayload):
    """
    One kind of loot box you hold: ``{"ID": loot box, "AMT": amount}``.

    Client: ``CastleLootboxData.parse_GLS`` (bundle line 112332) reads each as an ``ACollectableItemLootBoxVO``
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    loot_box_id: EnumOrInt["LootBox"] = Field(validation_alias="ID", default=0, description="The loot box")
    amount: ClientNumber = Field(validation_alias="AMT", default=0, description="How many you hold")

    def draws(self, key: MysteryBoxKey, *, game_data: GameData | None = None) -> tuple[LootBoxDraw, ...]:
        """
        What opening the box with ``key`` can give and the chance of each, as its info dialog lists them.

        Raises:
            KeyError: The box is not in the game data
            ValueError: The draws it keeps have no shares

        Client: ``MysteryBoxInfoDialog.dataList`` and ``selectKey`` (split.js lines 454168, 454264)
        """
        return (game_data if game_data is not None else GameData.require()).loot_box_draws(self.loot_box_id, key)

    def key_chances(self, *, game_data: GameData | None = None) -> dict[MysteryBoxKey, float]:
        """
        The chance, in percent, that opening the box adds a rare, an epic or a legendary key.

        Raises:
            KeyError: The box is not in the game data
            ValueError: Its key draws have no shares

        Client: ``MysteryBoxInfoDialog.updateKeyToolTip`` (split.js line 454102)
        """
        return (game_data if game_data is not None else GameData.require()).loot_box_key_chances(self.loot_box_id)


class LootBoxKeys(BasePayload):
    """
    The keys collected towards one loot box type: ``{"ID": loot box type, "AMT": keys}``.

    Client: ``CastleLootboxData.parse_GLS`` and ``setKeyProgress`` (bundle lines 112332, 112343)
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    loot_box_type_id: EnumOrInt["LootBoxType"] = Field(
        validation_alias="ID", default=0, description="The loot box type"
    )
    keys: ClientNumber = Field(validation_alias="AMT", default=0, description="The keys collected")


class GetLootBoxesRequest(BaseRequest):
    """
    Request your loot boxes and key progress.

    Command: gls
    Payload: {}

    Client: ``C2SGetLootBoxesStatus`` (bundle line 92219, no fields), sent when
    ``RewardHubMainDialogMysteryBoxes.show`` opens the mystery boxes (bundle line 92142)
    """

    command = "gls"


class LootBoxesResponse(BaseResponse):
    """
    Your loot boxes, and the keys collected towards each loot box type.

    A ``gls`` lists the loot boxes whole, but key progress only for some types; the client keeps the
    others as they were, and ``client.state.get_loot_boxes()`` does the same.

    Command: gls, sent before ``gbd`` and as the reply to :class:`GetLootBoxesRequest`.

    Client: ``GLSCommand`` (bundle line 124800), ``CastleLootboxData.parse_GLS`` (bundle line 112332)
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    command = "gls"

    loot_boxes: tuple[LootBoxAmount, ...] = Field(
        validation_alias="ALL", default=(), description="The loot boxes you hold"
    )
    key_progress: tuple[LootBoxKeys, ...] = Field(
        validation_alias="KEY",
        default=(),
        description="Keys collected per loot box type this packet lists",
    )

    @field_validator("loot_boxes", mode="before")
    @classmethod
    def _amounts(cls, value: Any) -> Any:
        return tuple(readable_list(LootBoxAmount, value, accept=is_record))

    @field_validator("key_progress", mode="before")
    @classmethod
    def _keys(cls, value: Any) -> Any:
        return tuple(readable_list(LootBoxKeys, value, accept=is_record))

    def amount(self, loot_box_id: LootBox | int) -> int | float:
        """How many of a loot box you hold."""
        return sum(entry.amount for entry in self.loot_boxes if entry.loot_box_id == loot_box_id)

    def keys(self, loot_box_type_id: LootBoxType | int) -> int | float:
        """The keys collected towards a loot box type, 0 when none is known."""
        return next((entry.keys for entry in self.key_progress if entry.loot_box_type_id == loot_box_type_id), 0)


class OpenLootBoxRequest(BaseRequest):
    """
    Open a loot box with a mystery box key.

    Command: ole
    Payload: {"LID": loot_box_id, "CID": key, "ALL": 1 or 0}

    The reward hub opens one box with any key held, the common key always, and every box of the kind
    with the common key only.

    Client: ``C2SOpenLootBoxVO`` (bundle line 112368), ``RewardHubDialogMysteryBoxItem.fillItem`` and
    ``onClick`` (bundle lines 92191, 92198)
    """

    command = "ole"

    loot_box_id: EnumOrInt["LootBox"] = Field(validation_alias="LID", description="The loot box to open")
    key: EnumOrInt[MysteryBoxKey] = Field(
        validation_alias="CID", default=MysteryBoxKey.COMMON, description="The key to open it with"
    )
    open_all: bool = Field(
        validation_alias="ALL", default=False, description="Open every box of the kind; sent as 1 or 0"
    )

    @field_serializer("open_all")
    def _flag(self, value: bool) -> int:
        return 1 if value else 0


def _reward_rows(value: Any) -> bool:
    return is_array(value) and bool(value) and all(is_array(row) for row in value)


class OpenLootBoxResponse(BaseResponse):
    """
    What opening a loot box gave.

    Command: ole
    Payload: {"LID": .., "LTR": rewards, "LTRR": rewards?, "KBS": key progress, "TBF": key bar fills,
              "KTR": [{"ID": key, "AMT": amount}, ..], "UKI": key used}

    ``LTR`` lists the reward id each box drew and ``LTRR`` each box's collectable rows, as a live
    reply shows. The client reads the rows from ``LTRR`` when it is set, else from ``LTR``, and hands
    ``LTR`` to ``MysteryBoxOpeningDialogProperties`` (bundle line 635217) as reward ids, which
    ``getHighestCategoryForRewards`` compares with the tombola's (bundle line 577800). Rows go into
    ``rewards`` and ids into ``reward_ids``.

    The client sets the box type's key progress to ``KBS``; it does not lower the box count, and the
    server sends no ``gls`` after an open: a :class:`GetLootBoxesRequest` reads the new count.

    Client: ``OLECommand.executeCommand`` (bundle line 634563)
    """

    command = "ole"

    loot_box_id: EnumOrInt["LootBox"] = Field(validation_alias="LID", default=0, description="The loot box opened")
    rewards: tuple[Collectable, ...] = Field(default=(), description="What the boxes gave, the keys won aside")
    reward_ids: tuple[RewardId, ...] = Field(default=(), description="The reward each box drew, from LTR")
    key_progress: ClientNumber = Field(
        validation_alias="KBS", default=0, description="The keys now collected towards the box's type"
    )
    key_bar_fills: ClientNumber = Field(
        validation_alias="TBF", default=0, description="How often the key bar filled up"
    )
    keys_won: tuple[Collectable, ...] = Field(validation_alias="KTR", default=(), description="The keys won")
    key_used: EnumOrInt[MysteryBoxKey] | None = Field(
        validation_alias="UKI", default=None, description="The key the boxes were opened with"
    )

    @model_validator(mode="before")
    @classmethod
    def _read_rewards(cls, data: Any) -> Any:
        if not is_record(data):
            return data
        rows = data.get("LTRR") if js_truthy(data.get("LTRR")) else data.get("LTR")
        listed = data.get("LTR")
        ids = (
            [RewardId(entry) for entry in listed if isinstance(entry, int) and not isinstance(entry, bool)]
            if is_array(listed) and not _reward_rows(listed)
            else []
        )
        return {**data, "rewards": Collectable.from_rows(rows) if _reward_rows(rows) else (), "reward_ids": ids}

    @field_validator("keys_won", mode="before")
    @classmethod
    def _keys(cls, value: Any) -> Any:
        if not is_array(value):
            return ()
        return tuple(
            Collectable.of_currency(currency_id, _KEY_AMOUNT.validate_python(entry.get("AMT", 0)))
            for entry in value
            if is_record(entry) and isinstance(currency_id := entry.get("ID"), int)
        )


__all__ = [
    "LootBoxAmount",
    "LootBoxKeys",
    "LootBoxesResponse",
    "OpenLootBoxRequest",
    "OpenLootBoxResponse",
]


class CurrencyResponse(BaseResponse, CurrencyTotals):
    """
    Your coins and rubies: the ``gcu`` login section, pushed as they change.

    Command: gcu, as a login section of ``gbd``, a push, and inside many replies (see ``CurrencyBlock``).

    Client: ``GCUCommand.exec`` (bundle line 129491), ``CurrencyData.parseGCU`` (bundle line 141240)
    """

    command = "gcu"


class SpecialCurrenciesResponse(BaseResponse):
    """
    Your special currencies: the ``sce`` login section, pushed as they change.

    The payload is a list of ``[currency_key, amount]`` pairs. A key the generated ``Currency``
    enum lacks stays a str (the client ignores keys its item data lacks).

    Command: sce, as a login section of ``gbd`` and a push.

    Client: ``SCECommand.exec`` (bundle line 129774), ``CurrencyData.parseSCE`` (bundle line
    141231), which sets ``int(amount)`` on the currency with that key
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    command = "sce"

    amounts: dict[EnumOrStr["Currency"], int] = Field(default_factory=dict, description="Amount per currency")

    @model_validator(mode="before")
    @classmethod
    def _pairs(cls, data: Any) -> Any:
        if not is_array(data):
            return data
        from empire_core.gamedata import Currency

        amounts: dict[Any, int] = {}
        for entry in data:
            if is_array(entry) and entry:
                amounts[known(Currency, str(entry[0]))] = js_int(entry[1] if len(entry) > 1 else None)
        return {"amounts": amounts}
