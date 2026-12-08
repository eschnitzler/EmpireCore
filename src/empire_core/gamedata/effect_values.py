"""
An effect's value as the client reads it: the value class its effect type names, filled from a value array or text.

A bonus on the wire carries its value as an array (``EffectValueArray``); which numbers mean what depends on the
effect's type, which needs the game data. :func:`read_effect_value` reads an array or text with the class the client
registers for an effect type, and the packet models' ``effect_value()`` resolve the effect type first.

Client: ``EffectTypeEnum`` (split.js line 7326), whose registrations name each type's value class (``EffectValueSimple``
by default); ``BonusVO.parseFromValueArray`` and ``parseFromValueString`` (split.js lines 32384-32404)
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any, Generic, TypeAlias

from pydantic import Field
from typing_extensions import Self, TypeVar

from empire_core.protocol.base import EmpireModel
from empire_core.protocol.js import js_number_or_none, js_parse_float, js_parse_int, js_string, js_whole_number

from .effect_value_types import EffectValueArray, EffectValueItem, EffectValueScalar
from .ids import EffectType
from .lenient import EnumOrInt
from .stacks import UnitOrTool
from .tables import ConstructionItemRecipeId, CraftingQueueId, CraftingRecipeGroupId, CraftingRecipeId
from .tables_castle import ExpansionId

_Key = TypeVar("_Key")

if TYPE_CHECKING:
    from .ids import Building, CurrencyId, GeneralAbility

_BuildingId: TypeAlias = EnumOrInt["Building"]
_GeneralAbilityId: TypeAlias = EnumOrInt["GeneralAbility"]


def _undefined(array: tuple[EffectValueItem, ...] | str, index: int) -> EffectValueItem:
    """``array[index]``; past its end ``undefined``, which every reader here reads as NaN, so NaN."""
    return array[index] if index < len(array) else math.nan


def _number(value: object) -> float:
    """``Number(value)``, NaN kept; a JSON null is 0."""
    if value is None:
        return 0.0
    number = js_number_or_none(value)
    return math.nan if number is None else float(number)


def _parse_int(value: object) -> float:
    """``parseInt(value)``, NaN kept."""
    number = js_parse_int(value)
    return math.nan if number is None else float(number)


class EffectAmount(EmpireModel):
    """
    One number: ``EffectValueSimple`` and the value classes that read like it (``EffectValueAyalaFalcon``,
    ``EffectValueHiddenTreasures``, ``EffectValueLongbows``, ``EffectValueDragonscaleArmor``).

    Client: ``EffectValueSimple.parseFromValueString`` and ``parseFromValueArray`` (split.js lines 96078-96082)
    """

    value: float = Field(description="The number; NaN when it is none")

    @classmethod
    def from_array(cls, array: tuple[EffectValueItem, ...]) -> EffectAmount:
        return cls(value=js_parse_float(_undefined(array, 0)))

    @classmethod
    def from_text(cls, text: str) -> EffectAmount:
        return cls(value=js_parse_float(text))


class EffectAmounts(EmpireModel):
    """
    The numbers of a commander ability that reads two: the array as sent, or the one number of a text.

    Client: ``EffectValueMindClarity.parseFromValueString`` and ``parseFromValueArray`` (split.js lines 323014-323021)
    """

    values: tuple[EffectValueItem, ...] = Field(description="The value's elements, as sent")

    @classmethod
    def from_array(cls, array: tuple[EffectValueItem, ...]) -> EffectAmounts:
        return cls(values=array)

    @classmethod
    def from_text(cls, text: str) -> EffectAmounts:
        return cls(values=(js_parse_float(text),))


def _wod_pairs_from_text(text: str) -> list[tuple[float, EffectValueScalar]]:
    """``EffectValueWodID.parseFromValueString`` (split.js line 95902): ``wodID,value`` or ``wodID+value`` parts."""
    pairs = []
    for part in text.split("#"):
        pieces = part.split(",")
        if len(pieces) < 2:
            pieces = part.split("+")
        raw = pieces[1] if len(pieces) > 1 else None
        value: EffectValueScalar = raw if js_parse_int(raw) is None else js_parse_float(raw)
        pairs.append((_number(pieces[0]), value))
    return pairs


def _ids(pairs: list[tuple[float, EffectValueScalar]]) -> dict[int, EffectValueScalar]:
    """The pairs keyed by whole-number ids; a key that is no whole number names no row and is left out."""
    found: dict[int, EffectValueScalar] = {}
    for key, value in pairs:
        if (wod_id := js_whole_number(key)) is not None:
            found[wod_id] = value
    return found


class EffectWodValues(EmpireModel):
    """
    A value per unit or tool: ``EffectValueWodID`` and the classes built on it (``EffectValueUnitSpeedBoost``,
    ``EffectValueSpawnReserveUnit``, ``EffectValueMutateReserveUnit``).

    An array is ``[wodID, value, ...]``, or ``[[wodID, value], ...]`` when its first element is an array, each
    read with ``Number``.

    Client: ``EffectValueWodID.parseFromValueString`` and ``parseFromValueArray`` (split.js lines 95902-95946)
    """

    values: dict[UnitOrTool, EffectValueScalar] = Field(description="The value for each unit or tool, in order")

    @classmethod
    def from_array(cls, array: tuple[EffectValueItem, ...]) -> EffectWodValues:
        if array and not isinstance(array[0], tuple):
            pairs = [(_number(array[t]), _number(array[t + 1])) for t in range(0, len(array) - 1, 2)]
        else:
            pairs = [(_number(_at(item, 0)), _number(_at(item, 1))) for item in array]
        return cls(values=_ids(pairs))  # type: ignore[arg-type]

    @classmethod
    def from_text(cls, text: str) -> EffectWodValues:
        return cls(values=_ids(_wod_pairs_from_text(text)))  # type: ignore[arg-type]


def _at(item: EffectValueItem, index: int) -> EffectValueItem:
    """``item[index]`` in JavaScript: an array's element, a text's character, ``undefined`` (NaN) for anything else."""
    if isinstance(item, tuple | str):
        found = _undefined(item, index)
        return found if not isinstance(found, tuple) else js_string(found)
    return math.nan


class EffectCurrencyValues(EmpireModel):
    """
    A value per currency: ``EffectValueCurrencyBoost``, which reads one ``[currencyID, value]`` pair from an array
    and a text as ``EffectValueWodID`` does.

    Client: ``EffectValueCurrencyBoost.parseFromValueArray`` (split.js line 323284)
    """

    values: dict[EnumOrInt["CurrencyId"], EffectValueScalar] = Field(description="The value for each currency")

    @classmethod
    def from_array(cls, array: tuple[EffectValueItem, ...]) -> EffectCurrencyValues:
        first = _undefined(array, 0)
        pair = first if isinstance(first, tuple) else array
        key, value = _parse_int(_undefined(pair, 0)), _parse_int(_undefined(pair, 1))
        return cls(values=_ids([(key, value)]))  # type: ignore[arg-type]

    @classmethod
    def from_text(cls, text: str) -> EffectCurrencyValues:
        return cls(values=_ids(_wod_pairs_from_text(text)))  # type: ignore[arg-type]


class EffectMap(EmpireModel, Generic[_Key]):
    """
    Keys and values in pairs: ``EffectValueMap`` and ``EquippableEffectValueSupportUnits``.

    The effect type decides what the keys are (see :data:`VALUE_CLASSES`); a key that is no whole number names no row
    and is left out. A key without its value reads 0.

    Client: ``EffectValueMap.parseFromValueString`` and ``parseFromValueArray`` (split.js lines 166061-166086)
    """

    values: dict[_Key, EffectValueItem] = Field(description="The value for each key, in order")

    @classmethod
    def from_array(cls, array: tuple[EffectValueItem, ...]) -> Self:
        found: dict[int, EffectValueItem] = {}
        for t in range(0, len(array), 2):
            if (key := js_whole_number(array[t])) is not None:
                found[key] = array[t + 1] if t + 1 < len(array) else 0.0
        return cls(values=found)  # type: ignore[arg-type]

    @classmethod
    def from_text(cls, text: str) -> Self:
        numbers: list[EffectValueItem] = []
        if "#" in text:
            for part in text.split("#"):
                pieces = part.split("+")
                numbers += [_parse_int(pieces[0]), _parse_int(pieces[1]) if len(pieces) > 1 else 0.0]
        else:
            separator = "," if "," in text else "+" if "+" in text else None
            numbers = [_parse_int(piece) for piece in (text.split(separator) if separator else [text])]
        return cls.from_array(tuple(numbers))


class EffectIdList(EmpireModel, Generic[_Key]):
    """
    The ids an effect unlocks: ``EffectValueIdList``.

    The effect type decides what the ids are (see :data:`VALUE_CLASSES`); an id that is no whole number names no row
    and is left out.

    Client: ``EffectValueIdList.parseFromValueString`` and ``parseFromValueArray`` (split.js lines 322860-322876)
    """

    ids: tuple[_Key, ...] = Field(description="The ids, in order")

    @classmethod
    def from_array(cls, array: tuple[EffectValueItem, ...]) -> Self:
        ids = (js_whole_number(item) for item in array)
        return cls(ids=tuple(found for found in ids if found is not None))  # type: ignore[arg-type, misc]

    @classmethod
    def from_text(cls, text: str) -> Self:
        return cls.from_array(tuple(_parse_int(part) for part in text.split("#")))


class EffectTools(EmpireModel):
    """
    The tools an alliance city effect names, as sent: ``EffectValueTools``.

    Client: ``EffectValueTools.parseFromValueString`` and ``parseFromValueArray`` (split.js lines 323180-323184)
    """

    tools: tuple[EffectValueItem, ...] = Field(description="The tools, as sent")

    @classmethod
    def from_array(cls, array: tuple[EffectValueItem, ...]) -> EffectTools:
        return cls(tools=array)

    @classmethod
    def from_text(cls, text: str) -> EffectTools:
        return cls(tools=tuple(text.split("#")))


if TYPE_CHECKING:
    EffectReading: TypeAlias = (
        EffectAmount
        | EffectAmounts
        | EffectWodValues
        | EffectCurrencyValues
        | EffectMap[Any]
        | EffectIdList[Any]
        | EffectTools
    )
else:
    EffectReading = (
        EffectAmount | EffectAmounts | EffectWodValues | EffectCurrencyValues | EffectMap | EffectIdList | EffectTools
    )
"""An effect's value read with its effect type's value class."""

ALLIANCE_CITY_TOOL_IDS = 61
"""``EffectTypeEnum.EFFECT_TYPE_ALLIANCE_CITY_TOOL_IDS``, which the generated ``EffectType`` lacks."""

VALUE_CLASSES: dict[int, type[EffectReading]] = {
    EffectType.DEFENSE_SUPPORT_UNITS: EffectMap[UnitOrTool],
    EffectType.ATTACK_SUPPORT_UNITS: EffectMap[UnitOrTool],
    EffectType.ENABLE_BUILDINGS: EffectIdList[_BuildingId],
    ALLIANCE_CITY_TOOL_IDS: EffectTools,
    EffectType.RECRUITMENT_COST_DECREASE: EffectWodValues,
    EffectType.RECUITMENT_SPEED_BOOST: EffectWodValues,
    EffectType.TOOL_PRODUCTION_SPEED_BOOST: EffectWodValues,
    EffectType.ENABLE_UNITS: EffectIdList[UnitOrTool],
    EffectType.DISABLE_UNITS: EffectIdList[int],
    EffectType.UNIT_SPEED_BOOST: EffectWodValues,
    EffectType.ENABLE_CONSTRUCTION_ITEM_RECIPES: EffectIdList[ConstructionItemRecipeId],
    EffectType.ATTACK_BONUS_UNIT: EffectMap[UnitOrTool],
    EffectType.SPEED_BOOST_UNIT: EffectMap[UnitOrTool],
    EffectType.LOOT_VALUE_BOOST_UNIT: EffectMap[UnitOrTool],
    EffectType.FAME_BOOST_UNIT: EffectMap[int],
    EffectType.CURRENCY_LOOT_BOOST: EffectCurrencyValues,
    EffectType.ENABLE_EXPANSION: EffectIdList[ExpansionId],
    EffectType.ENABLE_CRAFTING_RECIPES: EffectIdList[CraftingRecipeId],
    EffectType.UNLOCK_ABILITY: EffectIdList[_GeneralAbilityId],
    EffectType.CRAFTING_QUEUE_PRODUCTION_BOOST: EffectMap[CraftingQueueId],
    EffectType.ENABLE_CRAFTING_RECIPE_GROUPS: EffectIdList[CraftingRecipeGroupId],
    EffectType.RESERVE_UNIT_KILL: EffectWodValues,
    EffectType.SPAWN_RESERVE_UNIT: EffectWodValues,
    EffectType.MUTATE_RESERVE_UNIT: EffectWodValues,
    EffectType.CURRENCY_LOOT_MALUS: EffectCurrencyValues,
    EffectType.MIND_CLARITY_EVEN_WAVE: EffectAmounts,
    EffectType.PLUNDER: EffectWodValues,
}
"""
The value class of every effect type the client registers one for, with the ids its keys name; every other type
reads one number (:class:`EffectAmount`).

The keys are what the client looks them up as: unit wodIDs (``CastleFightItemContainer``, split.js lines
92896-93290; ``EquippableEffectValueSupportUnits.getTroopPackageTypeByWodId``, split.js line 322547;
``ConstructionItemVO.getEffectTextReplacements``, split.js line 246779), building wodIDs
(``AShopVO.isAvailableByEffect``, split.js line 166681), construction item recipes
(``ConstructionItemsHelper.isRecipeUnlocked``, split.js line 47550), expansions (``CastleExpansionVO.isSceatLocked``,
split.js line 254723), crafting recipes and recipe groups (``CastleCraftingData.checkForLearnedRecipes``, split.js
line 574255; ``CastleRefineryToolsmithRecipeScrollItemVO.groupLocked``, split.js line 435815), general abilities
(``GeneralSkillVO.isImplemented``, split.js line 581605) and crafting queues
(``CastleRefineryToolsmithDialog``, split.js line 435527). The client reads the ids of ``DISABLE_UNITS`` and
``FAME_BOOST_UNIT`` nowhere, so they stay whole numbers.

Client: the ``EffectTypeEnum`` registrations (split.js lines 7442-8290)
"""


def value_class(effect_type_id: int) -> type[EffectReading]:
    """The value class the client reads an effect type's values with."""
    return VALUE_CLASSES.get(effect_type_id, EffectAmount)


def read_effect_value(
    effect_type_id: int, *, array: tuple[EffectValueItem, ...] | None = None, text: str | None = None
) -> EffectReading:
    """
    An effect's value read with its type's value class, from a value array (``parseFromValueArray``) or a text
    (``parseFromValueString``).

    Raises:
        ValueError: Neither or both of ``array`` and ``text`` given
    """
    if (array is None) == (text is None):
        raise ValueError("give the value as an array or as text")
    reader = value_class(effect_type_id)
    return reader.from_array(array) if array is not None else reader.from_text(text or "")


__all__ = [
    "VALUE_CLASSES",
    "EffectAmount",
    "EffectAmounts",
    "EffectCurrencyValues",
    "EffectIdList",
    "EffectMap",
    "EffectReading",
    "EffectTools",
    "EffectValueArray",
    "EffectValueItem",
    "EffectValueScalar",
    "EffectWodValues",
    "read_effect_value",
    "value_class",
]
