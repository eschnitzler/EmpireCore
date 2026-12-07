"""
Typed rows of the equipment and relic tables: the fixed equipment items and their sets, the equipment rarities, the
gem levels, the world map skins, and the relic types, categories, effects, effect lists, blueprints, power ratings,
power distributions and enchanter levels.

Each model reads the columns its client value object reads, with the same defaults.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from typing import TYPE_CHECKING, NewType

from pydantic import Field, ValidationInfo, field_validator, model_validator

from empire_core.enums import EquipmentSlot, EquipmentType, Rareness, RelicEffectType, WearerType
from empire_core.protocol.js import js_falsy, js_int, js_parse_float, js_parse_int

from .collectables import Collectable, _named
from .lenient import GameDataId, GameDataKey
from .models import EquipmentEffectValue, EquipmentSetId, _landmark_int, _Row
from .tables import _client_bool, _int_list, _text, row_id
from .tables_castle import _int_attribute

if TYPE_CHECKING:
    from .ids import Effect

EquipmentId = NewType("EquipmentId", int)
"""The ``equipmentID`` of an ``equipments`` row: a fixed item, the unique id an item instance names."""

WorldMapSkinId = NewType("WorldMapSkinId", int)
"""The ``skinID`` of a ``worldmapskins`` row: a castle look on the world map that a skin item gives."""

RelicTypeId = NewType("RelicTypeId", int)
"""The id of a ``relicTypes`` row: what a relic is, the slot it goes in and who wears it."""

RelicCategoryId = NewType("RelicCategoryId", int)
"""The id of a ``relicCategories`` row."""

RelicEffectId = NewType("RelicEffectId", int)
"""The id of a ``relicEffects`` row, the id a relic bonus names: a space of its own, not an effect id."""

RelicEffectListId = NewType("RelicEffectListId", int)
"""The id of a ``relicEffectLists`` row: the relic effects a blueprint rolls from."""

RelicBlueprintId = NewType("RelicBlueprintId", int)
"""The id of a ``relicBluePrints`` row: the type and effects a dropped relic is made from."""

RelicPowerRatingId = NewType("RelicPowerRatingId", int)
"""The id of a ``relicEffectPowerRatings`` row: one star of a relic bonus's rating."""

SELL_PREFIX = "sell"
"""``ClientConstCollectable.XML_PREFIX_SELL`` (split.js line 15704): the ``sell<name>`` columns of an item."""


def _nan_int(value: object, default: str = "") -> int | None:
    """``parseInt(value || default)``: None where the client reads NaN."""
    return _landmark_int(value, default)


def _int_or_minus_one(value: object) -> int:
    """``int(CastleXMLUtils.getIntAttribute(key, row, -1))``."""
    return _int_attribute(value, -1)


def _int_or_zero(value: object) -> int:
    """``int(CastleXMLUtils.getIntAttribute(key, row))``."""
    return _int_attribute(value, 0)


def _number(value: object, default: str = "0") -> float:
    """``CastleXMLUtils.getNumberAttribute`` (split.js line 5868): ``parseFloat``, NaN kept."""
    return js_parse_float(_text(value, default))


def is_equipment_column(column: str) -> bool:
    """Whether an ``equipments`` column is one :class:`EquipmentDef` reads beyond its fields."""
    return column == "unique" or column.startswith(SELL_PREFIX)


def _item_effects(value: object) -> object:
    """
    An item row's ``effects``: ``id&value`` entries joined by ``,``, a value of two numbers joined by its first ``+``.

    Each number is ``parseInt`` of its text. An entry without ``&`` makes the client fail on the row, so the row is
    left out.

    Client: ``BasicEquipmentVO.parseXML`` (split.js lines 39548-39566)
    """
    if not isinstance(value, str):
        return () if value is None else value
    if not value:
        return ()
    entries = []
    for entry in value.split(","):
        parts = entry.split("&")
        if len(parts) < 2:
            raise ValueError(f"effect {entry!r} has no value")
        pieces = parts[1].split("+")[:2] if "+" in parts[1] else [parts[1]]
        entries.append(
            EquipmentEffectValue(
                equipment_effect_id=js_parse_int(parts[0]),  # type: ignore[arg-type]
                values=(tuple(js_parse_int(piece) for piece in pieces),),
            )
        )
    return entries


class EquipmentDef(_Row):
    """
    A fixed equipment item: a unique item, hero, skin or set piece, its slot, bonuses and sell price.

    An item a commander wears names its row in ``Equipment.unique_id``. ``rareness_id`` is -1 for a row with
    ``unique`` 1. ``equipment_type`` is ``parseInt`` of the ``AlienHeroEffectString`` column, so an alien hero's
    effect text reads as its first effect id there.

    Client: ``BasicEquipmentVO.parseXML`` (split.js line 39518), built for each row by
    ``CastleEquipmentData.createBasicEquipmentVOFromXML`` (split.js line 712148), which reads the ``sell`` list and
    adds the item to its set, and keyed by its unique id in ``CastleEquipmentData.initUniqueItemsAndSets``
    (split.js line 712012)
    """

    equipment_id: EquipmentId = Field(validation_alias="equipmentID", description="The item")
    slot_id: GameDataId[EquipmentSlot] | None = Field(
        validation_alias="slotID", default=None, description="The slot it goes in; None when unreadable"
    )
    wearer_id: GameDataId[WearerType] | None = Field(
        validation_alias="wearerID", default=None, description="Who wears it; None when unreadable"
    )
    rareness_id: GameDataId[Rareness] | None = Field(
        validation_alias="rarenessID", default=Rareness.UNIQUE, description="Its rarity; None when unreadable"
    )
    graphic: str = Field(validation_alias="picID", default="-1", description="Its picture")
    duration_seconds: int | None = Field(
        validation_alias="duration",
        default=0,
        description="How long it lasts once received; below 1 it is permanent, None when unreadable",
    )
    effects: tuple[EquipmentEffectValue, ...] = Field(default=(), description="Its bonuses")
    set_id: EquipmentSetId | None = Field(
        validation_alias="setID", default=EquipmentSetId(-1), description="Its equipment set; -1 for none"
    )
    sell_price_override: int | None = Field(
        validation_alias="sellPriceOverride", default=-1, description="Its sell price in coins; -1 for the usual"
    )
    sell_currencies: tuple[Collectable, ...] = Field(default=(), description="What selling it gives")
    equipment_type: GameDataId[EquipmentType] | None = Field(
        validation_alias="AlienHeroEffectString",
        default=EquipmentType.GENERATED,
        description="Its origin; None when unreadable",
    )
    can_slot_gem: bool = Field(validation_alias="canSlotGem", default=True, description="A gem can be set in it")
    star_level: int | None = Field(validation_alias="starLevel", default=-1, description="Its star level; -1 for none")
    star_rarity: int | None = Field(
        validation_alias="starRarity", default=-1, description="Its star rarity; -1 for none"
    )
    reuse_asset_of_equipment_id: EquipmentId | None = Field(
        validation_alias="reuseAssetOfEquipmentID",
        default=EquipmentId(-1),
        description="The item whose look and name it shares; -1 for its own",
    )
    skin_id: WorldMapSkinId | None = Field(
        validation_alias="skinID", default=WorldMapSkinId(-1), description="The world map skin it gives; -1 for none"
    )

    @model_validator(mode="before")
    @classmethod
    def _read_row(cls, row: object, info: ValidationInfo) -> object:
        if not isinstance(row, dict) or "sell_currencies" in row:
            return row
        currency_ids = (info.context or {}).get("currency_ids", {})
        rareness = -1 if _nan_int(row.get("unique"), "0") == 1 else _nan_int(row.get("rarenessID"), "0")
        sell = _named(Collectable.from_columns(row, SELL_PREFIX, currency_ids))
        return {**row, "rarenessID": rareness, "sell_currencies": tuple(sell)}

    @field_validator("equipment_id", mode="before")
    @classmethod
    def _id(cls, value: object) -> int:
        return row_id(value)

    @field_validator("slot_id", "wearer_id", mode="before")
    @classmethod
    def _int(cls, value: object) -> int | None:
        return _nan_int(value)

    @field_validator("duration_seconds", mode="before")
    @classmethod
    def _hours(cls, value: object) -> int | None:
        hours = _nan_int(value, "0")
        return None if hours is None else hours * 3600

    @field_validator("graphic", mode="before")
    @classmethod
    def _graphic(cls, value: object) -> str:
        return _text(value, "-1")

    @field_validator(
        "set_id",
        "sell_price_override",
        "star_level",
        "star_rarity",
        "reuse_asset_of_equipment_id",
        "skin_id",
        mode="before",
    )
    @classmethod
    def _int_or_minus_one(cls, value: object) -> int | None:
        return _nan_int(value, "-1")

    @field_validator("equipment_type", mode="before")
    @classmethod
    def _type(cls, value: object) -> int | None:
        return EquipmentType.GENERATED if js_falsy(value) else js_parse_int(value)

    @field_validator("can_slot_gem", mode="before")
    @classmethod
    def _can_slot_gem(cls, value: object) -> bool:
        return value if isinstance(value, bool) else bool(_nan_int(value, "1"))

    @field_validator("effects", mode="before")
    @classmethod
    def _effects(cls, value: object) -> object:
        return _item_effects(value)

    @property
    def is_permanent(self) -> bool:
        """Whether it never expires, as the client's ``isPermanent`` reads ``duration``."""
        return self.duration_seconds is not None and self.duration_seconds < 1

    @property
    def has_set(self) -> bool:
        """True unless ``set_id`` is -1, as the client's ``hasSetbonus`` reads it."""
        return self.set_id != -1


class EquipmentSetBonus(EquipmentEffectValue):
    """One bonus of an equipment set, granted once ``needed_items`` of its items and gems are worn."""

    needed_items: int = Field(default=0, description="Set items and gems worn from which it applies")


class EquipmentSetDef(_Row):
    """
    An equipment set: its bonuses, each with the number of set items and gems worn from which it applies.

    The ``equipment_sets`` rows of a set each add their ``effects`` with their ``neededItems``, in the order listed.

    Client: ``EquipmentXml.parseEquipmentSets`` (split.js line 713419) groups the rows by ``setID``;
    ``XmlEquipmentSetVO.addEffect`` (split.js line 713849) reads each one with
    ``EquipmentBonusVO.parseEquipmentFromValueString``
    """

    set_id: EquipmentSetId = Field(validation_alias="setID", description="The set")
    bonuses: tuple[EquipmentSetBonus, ...] = Field(default=(), description="Its bonuses, in the order listed")

    @classmethod
    def from_rows(cls, rows: object) -> dict[EquipmentSetId, EquipmentSetDef]:
        """Every set of the ``equipment_sets`` rows; a row without a readable ``setID`` is left out."""
        bonuses: dict[EquipmentSetId, list[EquipmentSetBonus]] = {}
        for row in rows if isinstance(rows, list) else ():
            if not isinstance(row, dict) or (set_id := _nan_int(row.get("setID"))) is None:
                continue
            needed = js_int(row.get("neededItems") or "")
            entries = EquipmentEffectValue.parse_list(_text(row.get("effects")))
            found = bonuses.setdefault(EquipmentSetId(set_id), [])
            for entry in entries if isinstance(entries, list) else ():
                found.append(EquipmentSetBonus.model_validate({**entry, "needed_items": needed}))
        return {set_id: cls(set_id=set_id, bonuses=tuple(found)) for set_id, found in bonuses.items()}

    def reached(self, worn: int) -> list[EquipmentSetBonus]:
        """The bonuses ``worn`` items and gems of the set grant."""
        return [bonus for bonus in self.bonuses if bonus.needed_items <= worn]


class EquipmentRarenessDef(_Row):
    """
    An equipment rarity: how many bonuses its items roll, their sell value and might, and the slots it drops in.

    Client: ``XmlEquipmentRarenessVO.parseXml`` (split.js line 713757), keyed by ``rarenessID`` in
    ``EquipmentXml.parseXml`` (split.js line 713396)
    """

    rareness_id: GameDataId[Rareness] = Field(validation_alias="rarenessID", description="The rarity")
    name: str = Field(default="", description="Internal name, e.g. legendaryHero")
    secondary_attributes: int = Field(
        validation_alias="secondaryAttributes", default=0, description="Bonuses its items roll besides the first"
    )
    sale_value: int = Field(validation_alias="saleValue", default=-1, description="Coins an item sells for")
    might_value: int = Field(validation_alias="mightValue", default=-1, description="Might an item gives")
    slot_ids: tuple[GameDataId[EquipmentSlot], ...] = Field(
        validation_alias="slotIDs", default=(), description="The slots its items go in"
    )

    _ids = field_validator("rareness_id", "sale_value", "might_value", mode="before")(_int_or_minus_one)
    _ints = field_validator("secondary_attributes", mode="before")(_int_or_zero)

    @field_validator("name", mode="before")
    @classmethod
    def _name(cls, value: object) -> str:
        return _text(value)

    @field_validator("slot_ids", mode="before")
    @classmethod
    def _slots(cls, value: object) -> list[int]:
        return _int_list(value)


class GemLevelDef(_Row):
    """
    A gem level: what a gem of it sells for, what setting, crafting and taking it out cost, and the craft's chance.

    Client: ``CastleGemLevelInfoVO.parseXML`` (split.js line 241480), keyed by ``gemLevelID`` in
    ``CastleGemData.parseGemLevels`` (split.js line 714152)
    """

    level: int = Field(validation_alias="gemLevelID", description="The level")
    sale_value: int | None = Field(
        validation_alias="saleValue", default=None, description="Coins a gem sells for; None when unreadable"
    )
    insert_cost_coins: int | None = Field(
        validation_alias="insertCostC1", default=None, description="Coins setting a gem costs; None when unreadable"
    )
    craft_success_chance: int | None = Field(
        validation_alias="craftSuccessChance", default=0, description="Percent chance a craft to it works"
    )
    craft_cost_coins: int | None = Field(validation_alias="craftCostC1", default=0, description="Coins a craft costs")
    craft_cost_rubies: int | None = Field(
        validation_alias="craftCostC2", default=0, description="Rubies the ruby craft costs"
    )
    removal_cost_rubies: int | None = Field(
        validation_alias="removalCostC2", default=0, description="Rubies taking a gem out costs"
    )

    @field_validator("level", mode="before")
    @classmethod
    def _level(cls, value: object) -> int:
        return row_id(value)

    @field_validator("sale_value", "insert_cost_coins", mode="before")
    @classmethod
    def _nan(cls, value: object) -> int | None:
        return _nan_int(value)

    @field_validator(
        "craft_success_chance", "craft_cost_coins", "craft_cost_rubies", "removal_cost_rubies", mode="before"
    )
    @classmethod
    def _zero(cls, value: object) -> int | None:
        return _nan_int(value, "0")


class WorldMapSkinDef(_Row):
    """
    A castle look on the world map, which a skin item gives.

    Client: ``XmlWorldmapSkinVO.parseXml`` (split.js line 714001), keyed by ``skinID`` in ``EquipmentXml.parseXml``
    (split.js line 713396)
    """

    skin_id: WorldMapSkinId = Field(validation_alias="skinID", description="The skin")
    name: str = Field(default="", description="Internal name, e.g. Sundial")
    defines_moat: bool = Field(validation_alias="definesMoat", default=False, description="It draws its own moat")
    defines_all_castle_levels: bool = Field(
        validation_alias="definesAllCastleLevels", default=False, description="It has a look for every castle level"
    )
    defines_resources: bool = Field(
        validation_alias="definesResources", default=False, description="It draws its own resource fields"
    )
    increased_size: bool = Field(validation_alias="increasedSize", default=False, description="It is drawn larger")

    _id = field_validator("skin_id", mode="before")(_int_or_minus_one)

    @field_validator("name", mode="before")
    @classmethod
    def _name(cls, value: object) -> str:
        return _text(value)

    @field_validator("defines_moat", "defines_all_castle_levels", "defines_resources", "increased_size", mode="before")
    @classmethod
    def _flag(cls, value: object) -> bool:
        return _client_bool(value, False)


class RelicTypeDef(_Row):
    """
    A relic type: who wears it and the slot it goes in, or, for a relic gem, the slots it can be set in.

    Client: ``XmlRelicTypeVO.parseXml`` (split.js line 713309), keyed by ``id`` in ``RelicEquipmentXml.parseXml``
    (split.js line 712697)
    """

    relic_type_id: RelicTypeId = Field(validation_alias="id", description="The type")
    name: str = Field(default="", description="Internal name, e.g. relicPVE; empty for most")
    wearer_id: GameDataId[WearerType] = Field(validation_alias="wearerID", default=-1, description="Who wears it")
    slot_id: GameDataId[EquipmentSlot] = Field(
        validation_alias="slotID", default=-1, description="The slot it goes in; -1 for a relic gem"
    )
    is_gem: bool = Field(validation_alias="isGem", default=False, description="It is a relic gem")
    slottable_slot_ids: tuple[GameDataId[EquipmentSlot], ...] = Field(
        validation_alias="canBeSlottedInSlotIDs", default=(), description="The slots a relic gem can be set in"
    )

    _ids = field_validator("relic_type_id", "wearer_id", "slot_id", mode="before")(_int_or_minus_one)

    @field_validator("name", mode="before")
    @classmethod
    def _name(cls, value: object) -> str:
        return _text(value)

    @field_validator("is_gem", mode="before")
    @classmethod
    def _gem(cls, value: object) -> bool:
        return _client_bool(value, False)

    @field_validator("slottable_slot_ids", mode="before")
    @classmethod
    def _slots(cls, value: object) -> list[int]:
        return _int_list(value)


class RelicCategoryDef(_Row):
    """
    A relic category and the star ratings it needs.

    The client splits ``neededRatings`` at ``#`` and each part at ``,`` and reads ``parseInt`` of each piece, so a
    part written ``3+3+3`` reads as ``(3,)``. It reads ``neededMinimum`` under the key ``_neededMinimum``, which no
    row has, so that column is not read.

    Client: ``XmlRelicCategoryVO.parseXml`` (split.js line 713023)
    """

    relic_category_id: RelicCategoryId = Field(validation_alias="id", description="The category")
    needed_ratings: tuple[tuple[int | None, ...], ...] = Field(
        validation_alias="neededRatings",
        default=((None,),),
        description="The rating combinations it needs, None for a piece that is no number",
    )

    _id = field_validator("relic_category_id", mode="before")(_int_or_minus_one)

    @field_validator("needed_ratings", mode="before")
    @classmethod
    def _ratings(cls, value: object) -> object:
        if isinstance(value, list | tuple):
            return value
        return tuple(tuple(js_parse_int(piece) for piece in part.split(",")) for part in _text(value).split("#"))


class RelicEffectDef(_Row):
    """
    A relic effect: the plain effect a relic bonus with its id grants, and the range its value rolls in.

    Its id is a space of its own: relic effect 4 is not effect 4.

    Client: ``XmlRelicEffectVO.parseXml`` (split.js line 98905), keyed by ``id`` in ``RelicEquipmentXml.parseXml``
    (split.js line 712697)
    """

    relic_effect_id: RelicEffectId = Field(validation_alias="id", description="The relic effect")
    effect_id: GameDataId["Effect"] = Field(validation_alias="effectID", default=-1, description="The effect it grants")
    minimum_value: int | None = Field(
        validation_alias="minimumValue",
        default=-1,
        description="The lowest value it rolls, cut to a whole number; None when unreadable",
    )
    maximum_value: int | None = Field(
        validation_alias="maximumValue",
        default=-1,
        description="The highest value it rolls, cut to a whole number; None when unreadable",
    )
    relic_effect_type: GameDataKey[RelicEffectType] = Field(
        validation_alias="relicEffectType", default="", description="Its kind; empty for none"
    )
    value_text_type: str = Field(
        validation_alias="valueTextType", default="", description="How its value reads, e.g. relicIncrease"
    )

    _ids = field_validator("relic_effect_id", "effect_id", mode="before")(_int_or_minus_one)

    @field_validator("minimum_value", "maximum_value", mode="before")
    @classmethod
    def _bound(cls, value: object) -> int | None:
        return _nan_int(value, "-1")

    @field_validator("relic_effect_type", "value_text_type", mode="before")
    @classmethod
    def _text_column(cls, value: object) -> str:
        return _text(value)


class RelicEffectListDef(_Row):
    """
    The relic effects a blueprint rolls its bonuses from.

    Client: ``XmlRelicEffectListVO.parseXml`` (split.js line 713085)
    """

    relic_effect_list_id: RelicEffectListId = Field(validation_alias="id", description="The list")
    relic_effect_ids: tuple[RelicEffectId, ...] = Field(
        validation_alias="relicEffectIDs", default=(), description="Its relic effects"
    )

    _id = field_validator("relic_effect_list_id", mode="before")(_int_or_minus_one)

    @field_validator("relic_effect_ids", mode="before")
    @classmethod
    def _effects(cls, value: object) -> list[int]:
        return _int_list(value)


class RelicBlueprintDef(_Row):
    """
    What a dropped relic is made from: its type, its fixed bonuses and how many bonuses it rolls from which lists.

    Client: ``XmlRelicBluePrintVO.parseXml`` (split.js line 712910)
    """

    blueprint_id: RelicBlueprintId = Field(validation_alias="id", description="The blueprint")
    relic_type_id: RelicTypeId = Field(
        validation_alias="relicTypeID", default=RelicTypeId(-1), description="The relic's type"
    )
    normal_amount: int = Field(
        validation_alias="normalAmount", default=-1, description="Bonuses it rolls from its normal list"
    )
    special_amount: int = Field(
        validation_alias="specialAmount", default=-1, description="Bonuses it rolls from its special list"
    )
    normal_relic_effect_list_id: RelicEffectListId = Field(
        validation_alias="normalRelicEffectListID",
        default=RelicEffectListId(-1),
        description="Its normal list; -1 for none",
    )
    special_relic_effect_list_id: RelicEffectListId = Field(
        validation_alias="specialRelicEffectListID",
        default=RelicEffectListId(-1),
        description="Its special list; -1 for none",
    )
    base_relic_effect_ids: tuple[RelicEffectId, ...] = Field(
        validation_alias="baseRelicEffectIDs", default=(), description="The relic effects every such relic has"
    )

    _ids = field_validator(
        "blueprint_id",
        "relic_type_id",
        "normal_amount",
        "special_amount",
        "normal_relic_effect_list_id",
        "special_relic_effect_list_id",
        mode="before",
    )(_int_or_minus_one)

    @field_validator("base_relic_effect_ids", mode="before")
    @classmethod
    def _effects(cls, value: object) -> list[int]:
        return _int_list(value)


class RelicPowerRatingDef(_Row):
    """
    One star of a relic bonus's rating: a bonus whose power reaches ``threshold`` earns it.

    Client: ``XmlRelicEffectPowerRatingVO.parseXml`` (split.js line 713128); ``RelicEquipmentXml.getStarRating``
    (split.js line 712772) counts the thresholds a power reaches
    """

    rating_id: RelicPowerRatingId = Field(validation_alias="id", description="The row")
    threshold: int = Field(default=-1, description="The power from which it counts")

    _ints = field_validator("rating_id", "threshold", mode="before")(_int_or_minus_one)


class RelicPowerDistributionDef(_Row):
    """
    How often a relic bonus rolls one power.

    Client: ``XmlRelicPowerDistributionVO.parseXml`` (split.js line 713259), keyed by ``power``
    """

    power: int = Field(description="The power")
    shares: int = Field(default=-1, description="Its weight among the powers")

    _ints = field_validator("power", "shares", mode="before")(_int_or_minus_one)


class RelicEnchanterDef(_Row):
    """
    One level of the relic enchanter: what enchanting a relic to it costs, its chance and the boost it gives.

    Client: ``XmlRelicEnchanterVO.parseXml`` (split.js line 713174), keyed by ``level``
    """

    level: int = Field(description="The enchantment level")
    normal_effect_boost: float = Field(
        validation_alias="relicNormalEffectBoost", default=0, description="The boost to the relic's normal bonuses"
    )
    chance: float = Field(default=0, description="Percent chance the enchantment works")
    cost_coins: int = Field(validation_alias="c1Cost", default=0, description="Coins it costs")
    cost_rubies: int = Field(validation_alias="c2Cost", default=0, description="Rubies it costs instead of coins")
    cost_relic_fragments: int = Field(
        validation_alias="costRelicFragment", default=0, description="Relic fragments it costs"
    )

    _ints = field_validator("level", "cost_coins", "cost_rubies", "cost_relic_fragments", mode="before")(_int_or_zero)

    @field_validator("normal_effect_boost", "chance", mode="before")
    @classmethod
    def _number_column(cls, value: object) -> float:
        return value if isinstance(value, float) else _number(value)


def star_rating(power: float, ratings: Iterable[RelicPowerRatingDef]) -> int:
    """
    The stars a relic bonus of ``power`` earns: the thresholds it reaches.

    Client: ``RelicEquipmentXml.getStarRating`` (split.js line 712772)
    """
    return sum(1 for rating in ratings if not math.isnan(power) and power >= rating.threshold)


def max_enchanter_level(levels: Mapping[int, RelicEnchanterDef]) -> int:
    """
    The relic enchanter's highest level.

    Client: ``RelicEquipmentXml.getMaxRelicEnchanterLevel`` (split.js line 712784)
    """
    return max((level.level for level in levels.values()), default=0)


EQUIPMENT_MODELS = (
    EquipmentDef,
    EquipmentSetDef,
    EquipmentSetBonus,
    EquipmentRarenessDef,
    GemLevelDef,
    WorldMapSkinDef,
    RelicTypeDef,
    RelicCategoryDef,
    RelicEffectDef,
    RelicEffectListDef,
    RelicBlueprintDef,
    RelicPowerRatingDef,
    RelicPowerDistributionDef,
    RelicEnchanterDef,
)
"""The row models of this module, for the game data cache's fingerprint."""


__all__ = [
    "EQUIPMENT_MODELS",
    "EquipmentDef",
    "EquipmentId",
    "EquipmentRarenessDef",
    "EquipmentSetBonus",
    "EquipmentSetDef",
    "EquipmentSetId",
    "GemLevelDef",
    "RelicBlueprintDef",
    "RelicBlueprintId",
    "RelicCategoryDef",
    "RelicCategoryId",
    "RelicEffectDef",
    "RelicEffectId",
    "RelicEffectListDef",
    "RelicEffectListId",
    "RelicEnchanterDef",
    "RelicPowerDistributionDef",
    "RelicPowerRatingDef",
    "RelicPowerRatingId",
    "RelicTypeDef",
    "RelicTypeId",
    "WorldMapSkinDef",
    "WorldMapSkinId",
    "is_equipment_column",
    "max_enchanter_level",
    "star_rating",
]
