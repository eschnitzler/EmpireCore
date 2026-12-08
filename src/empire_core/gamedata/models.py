"""
Typed rows from the GGE items payload.

Values arrive as strings, so every numeric field relies on pydantic coercion.
Tables whose meaning is not yet established are kept raw by
:class:`~empire_core.gamedata.data.GameData` instead of being modeled here on
a guess.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping
from contextvars import ContextVar
from typing import TYPE_CHECKING, ClassVar, NewType

from pydantic import ConfigDict, Field, ValidationInfo, field_validator, model_validator

from empire_core.enums import (
    AllianceBuffType,
    BoosterId,
    CastleEffect,
    CollectableKind,
    Kingdom,
    MapItemType,
    PlayerRelation,
    RelicEffectType,
    SceatSkillTab,
    ToolCategory,
    ToolSide,
    UnitRole,
    WearerType,
)
from empire_core.protocol.base import EmpireModel
from empire_core.protocol.js import (
    js_falsy,
    js_int,
    js_number,
    js_number_or_none,
    js_parse_float,
    js_parse_int,
    js_parse_int_or_zero,
    js_truthy,
)

from .collectables import _XML_COST_PREFIX, Collectable
from .lenient import GameDataId, GameDataKey

if TYPE_CHECKING:
    from .ids import (
        Building,
        ConstructionItem,
        CurrencyId,
        DaimyoCastle,
        DaimyoTownship,
        Effect,
        EffectType,
        EquipmentEffect,
        EquipmentGroup,
        Event,
        Gem,
        General,
        GeneralAbility,
        GeneralRarity,
        GeneralSkill,
        GlobalEffect,
        Horse,
        LeagueType,
        LegendarySkill,
        RaidBoss,
        SceatSkill,
        Tool,
        Unit,
    )

# BasicUnitVO.FIGHTTYPE_OFF / FIGHTTYPE_DEF (bundle line 19345)
FIGHT_TYPE_OFFENSIVE = 0
FIGHT_TYPE_DEFENSIVE = 1

_TOOL_UNIT_NAMES = frozenset({"Workshop", "Dworkshop", "Elitetool", "Eventtool", "SceatTools"})
"""
The ``name`` of the ``units`` rows the client builds as a ``ToolUnitVO``: ``CastleWodData.getClassName``
(bundle line 2057) names a row's class ``name + group + "VO"``, every ``units`` row's group is ``Unit``,
and these five classes extend ``ToolUnitVO`` (bundle lines 118846-118953).
"""

# effecttypes sortCategory 7 is economy; combat filter strategies exclude it.
ECONOMY_SORT_CATEGORY = 7


def parse_stacks(value: str | None) -> list[tuple[int, int]]:
    """
    Parse the ``wodID+count#wodID+count`` encoding used for camp defenses.

    Unparseable segments are skipped rather than failing the row.
    """
    stacks: list[tuple[int, int]] = []
    for part in str(value or "").split("#"):
        part = part.strip()
        if not part:
            continue
        wod_id, _, count = part.partition("+")
        try:
            stacks.append((int(wod_id), int(count or 0)))
        except ValueError:
            continue
    return stacks


def parse_ids(value: str | None) -> tuple[int, ...]:
    """Parse a comma-separated ID list."""
    ids = []
    for part in str(value or "").split(","):
        part = part.strip()
        if not part:
            continue
        try:
            ids.append(int(part))
        except ValueError:
            continue
    return tuple(ids)


def _id_list(value: object) -> object:
    """A comma-separated id column as its ids (:func:`parse_ids`); a list, as the cache has it, as it is."""
    return list(parse_ids(value)) if value is None or isinstance(value, str) else value


READING_CACHE: ContextVar[bool] = ContextVar("reading_game_data_cache", default=False)
"""True while GameData reads its own cache, whose ints are already parsed values."""


def _parse_int_or_default(value: object, default: int) -> int:
    """
    ``parseInt(CastleXMLUtils.getValueOrDefault(key, node, default))``.

    A missing or empty value reads as the default, as ``getValueOrDefault``
    (bundle line 1027) returns it for any falsy value. Otherwise the leading
    integer of the text counts, so ``"12abc"`` reads as 12. Text with no
    leading integer is NaN to the client, which no int can hold; it reads as
    the default.
    """
    if READING_CACHE.get() and isinstance(value, int) and not isinstance(value, bool):
        return value
    if type(value) is str and value.isascii() and value.isdigit():
        return int(value)
    if js_falsy(value):
        return default
    parsed = js_parse_int(value)
    return default if parsed is None else parsed


class _Row(EmpireModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(populate_by_name=True, extra="ignore")


class _UnitRow(_Row):
    """
    What ``AVisualVO.parseXmlNode`` and ``BasicUnitVO.parseXmlNode`` read for every unit and tool.

    Client: ``AVisualVO.parseXmlNode`` (bundle line 17800), ``BasicUnitVO.parseXmlNode`` (bundle line 19211)
    reads ``sortOrder`` as ``void 0 !== t.sortOrder ? parseFloat(t.sortOrder) : Number.MAX_VALUE``;
    ``BasicUnitVO.basicCostC2`` (bundle line 19248) takes the Outer Realms' ruby cost there
    """

    wod_id: int = Field(validation_alias="wodID", description="Unit or tool id; required")
    source: str = Field(
        validation_alias="name",
        default="",
        description="The row's name, e.g. Barracks or Eventtool",
    )
    group: str = Field(
        validation_alias="group",
        default="",
        description="The row's group, Unit on every live row; part of its asset_name",
    )
    level: int = Field(default=-1, description="Upgrade level; -1 when the row has none")
    speed: int = Field(default=0, description="Base travel speed, before research bonuses")
    fight_type: int = Field(
        validation_alias="fightType",
        default=FIGHT_TYPE_OFFENSIVE,
        description="0 offensive, 1 defensive",
    )
    cost_rubies: int = Field(validation_alias="costC2", default=0, description="Rubies one costs to produce")
    outer_realms_cost_rubies: int = Field(
        validation_alias="tempServerCostC2",
        default=0,
        description="Rubies one costs to produce on the Outer Realms; the client takes cost_rubies when absent",
    )
    sort_order: float = Field(
        validation_alias="sortOrder",
        default=sys.float_info.max,
        description="Where it sorts in unit lists; the largest float when absent, NaN when no number",
    )

    @field_validator("wod_id", mode="before")
    @classmethod
    def _int_attribute(cls, value: object) -> object:
        # CastleWodData.parseVOFromWODXml keys the row by parseInt(wodID); a row
        # with no such id fails here, so GameData.parse skips just that row.
        parsed = None if js_falsy(value) else js_parse_int(value)
        if parsed is None:
            raise ValueError(f"wodID {value!r} has no leading integer")
        return parsed

    @field_validator("level", "speed", "fight_type", "cost_rubies", "outer_realms_cost_rubies", mode="before")
    @classmethod
    def _parse_int(cls, value: object, info: ValidationInfo) -> object:
        return _parse_int_or_default(value, cls.model_fields[str(info.field_name)].default)

    @field_validator("sort_order", mode="before")
    @classmethod
    def _sort_order(cls, value: object) -> float:
        return js_parse_float(value)

    @property
    def sorts_as_tool(self) -> bool:
        """
        Whether the client sorts it after the soldiers, as a ``ToolUnitVO``.

        Not quite :meth:`GameData.is_tool <empire_core.gamedata.data.GameData.is_tool>`, which goes by
        ``slotTypes``: an ``Unknown`` row with slots (666 in v787.03) is a tool there, but the client
        builds it as an ``UnknownUnitVO`` and sorts it among the soldiers.

        Client: ``ClientConstSort.sortByUnitSortOrder`` (bundle line 3108) asks ``instanceOfClass(e, "ToolUnitVO")``
        """
        return self.source in _TOOL_UNIT_NAMES

    @field_validator("source", "group", mode="before")
    @classmethod
    def _string_attribute(cls, value: object) -> object:
        # getStringAttribute: a missing or empty value reads as ""
        return value or ""

    @staticmethod
    def _type_attribute(value: object) -> object:
        value = value or ""
        return "" if value == "-" else value


class UnitStats(_UnitRow):
    """
    A combat unit.

    ``GameData.parse`` takes the ``units`` rows without ``slotTypes`` as
    units. The client picks a row's class from ``name`` and ``group``
    instead (``CastleWodData.getClassName``, bundle line 2057): Barracks,
    Eventunit, Keep, Kingdomunit and QuickAttack rows are ``SoldierUnitVO``s,
    while an ``Unknown`` row is a bare ``BasicUnitVO`` that reads no soldier
    columns.

    Client: ``SoldierUnitVO.parseXmlNode`` (bundle line 12531), after ``BasicUnitVO.parseXmlNode`` (bundle line 19211)
    """

    wod_id: GameDataId["Unit"] = Field(validation_alias="wodID", description="The unit; required")

    unit_type: str = Field(
        validation_alias="type",
        default="",
        description="Unit type, e.g. MeadRanger; shared across levels",
    )
    role: GameDataKey[UnitRole] = Field(default="", description="Melee or ranged; empty for none")
    melee_attack: int = Field(validation_alias="meleeAttack", default=0, description="Base melee attack")
    range_attack: int = Field(validation_alias="rangeAttack", default=0, description="Base ranged attack")
    melee_defense: int = Field(
        validation_alias="meleeDefence",
        default=0,
        description="Base defence against melee",
    )
    range_defense: int = Field(
        validation_alias="rangeDefence",
        default=0,
        description="Base defence against ranged",
    )
    loot_value: int = Field(validation_alias="lootValue", default=0, description="Loot one unit carries")
    mead_supply: int = Field(validation_alias="meadSupply", default=0, description="Mead upkeep")
    beef_supply: int = Field(validation_alias="beefSupply", default=0, description="Beef upkeep")
    food_supply: int = Field(
        validation_alias="foodSupply",
        default=0,
        description="Food upkeep, before the global food-consumption effect",
    )
    healing_cost_coins: int = Field(
        validation_alias="healingCostC1",
        default=0,
        description="Coin cost to heal one, before cost effects",
    )
    healing_cost_rubies: int = Field(
        validation_alias="healingCostC2",
        default=0,
        description="Ruby cost to heal one",
    )
    hybrid: bool = Field(default=False, description="Fits either flank")

    @field_validator(
        "melee_attack",
        "range_attack",
        "melee_defense",
        "range_defense",
        "loot_value",
        "mead_supply",
        "beef_supply",
        "food_supply",
        "healing_cost_coins",
        "healing_cost_rubies",
        mode="before",
    )
    @classmethod
    def _parse_int_column(cls, value: object, info: ValidationInfo) -> object:
        return _parse_int_or_default(value, cls.model_fields[str(info.field_name)].default)

    @field_validator("unit_type", mode="before")
    @classmethod
    def _type(cls, value: object) -> object:
        return cls._type_attribute(value)

    @property
    def asset_name(self) -> str:
        """
        The class name the client draws it by, e.g. ``Barracks_Unit_Speerman``.

        ``<name>_<group>``, then ``_<type>`` when the type is not empty:
        ``AVisualVO.getVisualClassName`` (bundle line 17795), which
        ``WodPicHelper.addUnitPic`` (bundle line 2248) loads. The full asset
        path comes from the client's versioned item map (ItemVersions, in
        ggs.dll); ``GameData.unit_asset_path`` resolves that map lazily.
        """
        return f"{self.source}_{self.group}" + (f"_{self.unit_type}" if self.unit_type else "")

    @property
    def name_text_id(self) -> str:
        """The text id of its name, ``<type>_name`` in lower case: ``BasicUnitVO.getNameString`` (bundle line 19219)."""
        return f"{self.unit_type.lower()}_name"

    @field_validator("role", mode="before")
    @classmethod
    def _role(cls, value: object) -> object:
        return value or ""

    @field_validator("hybrid", mode="before")
    @classmethod
    def _hybrid(cls, value: object) -> object:
        # BasicUnitVO.parseXmlNode: 1 == parseInt(getValueOrDefault("hybrid", t, "0"))
        return value if isinstance(value, bool) else _parse_int_or_default(value, 0) == 1

    @property
    def is_melee(self) -> bool:
        return self.role == UnitRole.MELEE

    @property
    def is_ranged(self) -> bool:
        return self.role == UnitRole.RANGED

    @property
    def is_allround(self) -> bool:
        """A hybrid unit, which fits either flank (``BasicUnitVO.isAllround``, bundle line 19318)."""
        return self.hybrid

    @property
    def attack_value(self) -> int:
        """
        Raw offence, before any commander or equipment effects.

        The client adds a global-event bonus on top of this
        (EFFECT_TYPE_ATTACK_BONUS_UNIT), which is not modeled yet.
        """
        return max(self.melee_attack, self.range_attack)

    @property
    def is_offensive(self) -> bool:
        """
        Whether the game treats this unit as an attacker (``BasicUnitVO.isOffensive``, bundle line 19316).

        This is the ``fightType`` column, not "has an attack value": a defensive
        unit such as a halberdier carries a small attack value but is never an
        auto-fill candidate.
        """
        return self.fight_type == FIGHT_TYPE_OFFENSIVE


class ToolStats(_UnitRow):
    """
    A siege or defense tool.

    ``GameData.parse`` takes the ``units`` rows with ``slotTypes`` as tools;
    the client's ``ToolUnitVO`` rows are those named Workshop, Dworkshop,
    Elitetool, Eventtool and SceatTools. ``effects`` name plain effect ids; resolve them through
    :attr:`~empire_core.gamedata.data.GameData.effects`.

    The ``raw_*_bonus`` columns are percentages. The client scales them by
    0.01 as it parses, so the fractions are the properties of the same name
    without ``raw_``: scaling in a validator would scale again on every cache
    round trip.

    Client: ``ToolUnitVO.parseXmlNode`` (bundle line 6538), after ``BasicUnitVO.parseXmlNode`` (bundle line 19211);
    ``ToolUnitVO.parseEffects`` (bundle line 6644); ``EventtoolUnitVO.parseXmlNode`` (bundle line 118914)
    """

    wod_id: GameDataId["Tool"] = Field(validation_alias="wodID", description="The tool; required")

    tool_type: str = Field(
        validation_alias="type",
        default="",
        description="Tool type, e.g. Ladder; shared across levels, keys the per-wave limit",
    )
    category: GameDataKey[ToolSide] = Field(
        validation_alias="typ",
        default="0",
        description='Attack or defence; "0" when the row has none',
    )
    slot_types: tuple[int, ...] = Field(
        validation_alias="slotTypes",
        default=(),
        description="Attack-screen slot types it fits",
    )
    raw_allowed_to_attack: str = Field(
        validation_alias="allowedToAttack",
        default="",
        description="space+areaType pairs joined by #; see allowed_targets",
    )
    tool_category: GameDataKey[ToolCategory] = Field(
        validation_alias="toolCategory",
        default="",
        description="Tool category, e.g. basic; empty for none",
    )
    used_for_events: tuple[GameDataId["Event"], ...] = Field(
        validation_alias="clientUsageEventID",
        default=(),
        description="Events an event tool is used in; empty for none",
    )
    amount_per_wave: int = Field(
        validation_alias="amountPerWave",
        default=-1,
        description="The row's per-wave limit; -1 when absent. per_wave_limit is the limit that applies",
    )
    can_attack_npc: bool = Field(
        validation_alias="canBeUsedToAttackNPC",
        default=True,
        description="Usable against an NPC target",
    )
    effects: tuple[EffectValue, ...] = Field(default=(), description="The tool's own effects")
    raw_wall_bonus: int = Field(
        validation_alias="wallBonus",
        default=0,
        description="Wall protection cancelled, in percent",
    )
    raw_gate_bonus: int = Field(
        validation_alias="gateBonus",
        default=0,
        description="Gate protection cancelled, in percent",
    )
    raw_moat_bonus: int = Field(
        validation_alias="moatBonus",
        default=0,
        description="Moat protection cancelled, in percent",
    )
    raw_def_range_bonus: int = Field(
        validation_alias="defRangeBonus",
        default=0,
        description="Defender ranged strength cancelled, in percent",
    )
    raw_def_melee_bonus: int = Field(
        validation_alias="defMeleeBonus",
        default=0,
        description="Defender melee strength cancelled, in percent",
    )
    raw_off_range_bonus: int = Field(
        validation_alias="offRangeBonus",
        default=0,
        description="Ranged attack added, in percent",
    )
    raw_off_melee_bonus: int = Field(
        validation_alias="offMeleeBonus",
        default=0,
        description="Melee attack added, in percent",
    )

    @field_validator(
        "amount_per_wave",
        "raw_wall_bonus",
        "raw_gate_bonus",
        "raw_moat_bonus",
        "raw_def_range_bonus",
        "raw_def_melee_bonus",
        "raw_off_range_bonus",
        "raw_off_melee_bonus",
        mode="before",
    )
    @classmethod
    def _parse_int_column(cls, value: object, info: ValidationInfo) -> object:
        return _parse_int_or_default(value, cls.model_fields[str(info.field_name)].default)

    @field_validator("tool_type", mode="before")
    @classmethod
    def _type(cls, value: object) -> object:
        return cls._type_attribute(value)

    @field_validator("used_for_events", mode="before")
    @classmethod
    def _used_for_events(cls, value: object) -> object:
        return () if value == "-1" else _id_list(value)

    @property
    def asset_name(self) -> str:
        """
        The class name the client draws it by, e.g. ``Workshop_Unit_Ram``.

        ``<name>_<group>``, then ``_<type>`` when the type is not empty:
        ``AVisualVO.getVisualClassName`` (bundle line 17795), which
        ``WodPicHelper.addUnitPic`` (bundle line 2248) loads.
        ``ToolUnitVO.getVisualClassName`` (bundle line 6539) draws
        ``Unknown_Unit_Tools`` instead when that name has no versioned asset;
        that check, and the full asset path, need the client's versioned item
        map (ItemVersions, in ggs.dll). ``GameData.tool_asset_path`` resolves
        that map and applies the fallback; this property is the original name.
        """
        return f"{self.source}_{self.group}" + (f"_{self.tool_type}" if self.tool_type else "")

    @property
    def name_text_id(self) -> str:
        """The text id of its name, ``<type>_name`` in lower case: ``BasicUnitVO.getNameString`` (bundle line 19219)."""
        return f"{self.tool_type.lower()}_name"

    @field_validator("category", mode="before")
    @classmethod
    def _category(cls, value: object) -> object:
        # String(getValueOrDefault("typ", t, "0", true))
        return str(value) if value else "0"

    @field_validator("raw_allowed_to_attack", mode="before")
    @classmethod
    def _string_column(cls, value: object) -> object:
        return value or ""

    @field_validator("slot_types", mode="before")
    @classmethod
    def _slot_types(cls, value: object) -> object:
        return _id_list(value)

    @field_validator("effects", mode="before")
    @classmethod
    def _effects(cls, value: object) -> object:
        # ToolUnitVO.parseEffects (bundle line 6647)
        return EffectValue.parse_list(value)

    @field_validator("tool_category", mode="before")
    @classmethod
    def _tool_category(cls, value: object) -> object:
        # BasicUnitVO.parseXmlNode: getStringAttribute("toolCategory", t).toLowerCase()
        return str(value or "").lower()

    @field_validator("can_attack_npc", mode="before")
    @classmethod
    def _can_attack_npc(cls, value: object) -> object:
        # 1 == parseInt(getValueOrDefault("canBeUsedToAttackNPC", t, "1"))
        return value if isinstance(value, bool) else _parse_int_or_default(value, 1) == 1

    @property
    def wall_bonus(self) -> float:
        """Wall protection this tool cancels, as a fraction."""
        return self.raw_wall_bonus * 0.01

    @property
    def gate_bonus(self) -> float:
        """Gate protection this tool cancels, as a fraction."""
        return self.raw_gate_bonus * 0.01

    @property
    def moat_bonus(self) -> float:
        """Moat protection this tool cancels, as a fraction."""
        return self.raw_moat_bonus * 0.01

    @property
    def def_range_bonus(self) -> float:
        """Defender ranged strength this tool cancels, as a fraction."""
        return self.raw_def_range_bonus * 0.01

    @property
    def def_melee_bonus(self) -> float:
        """Defender melee strength this tool cancels, as a fraction."""
        return self.raw_def_melee_bonus * 0.01

    @property
    def off_range_bonus(self) -> float:
        """Ranged attack this tool adds, as a fraction."""
        return self.raw_off_range_bonus * 0.01

    @property
    def off_melee_bonus(self) -> float:
        """Melee attack this tool adds, as a fraction."""
        return self.raw_off_melee_bonus * 0.01

    @property
    def allowed_targets(self) -> tuple[tuple[int | None, int | None], ...]:
        """
        ``(space_id, area_type)`` pairs this tool may attack.

        An empty list means no restriction, and ``-1`` in either position means
        "any". A position with no leading integer is None, the client's NaN:
        that pair matches no target but still makes the list a restriction.

        Client: ``BasicUnitVO.parseSpaceIdAreaTypeValues`` (bundle line 19214)
        """
        entries = self.raw_allowed_to_attack.split("#")
        if entries[0] == "":
            entries.pop(0)
        pairs = []
        for entry in entries:
            parts = entry.split("+")
            pairs.append((js_parse_int(parts[0]), js_parse_int(parts[1]) if len(parts) > 1 else None))
        return tuple(pairs)

    @property
    def per_wave_limit(self) -> int:
        """
        How many of this tool one wave may carry; 0 or less means no limit.

        An offence support tool - one that fits slot type 10 - is always
        limited to one, whatever the column says.

        Client: ``ToolUnitVO.amountPerWave`` (bundle line 6658)
        """
        return 1 if 10 in self.slot_types else self.amount_per_wave

    def is_allowed_by_attack_target(self, space_id: int | None, area_type: int | None) -> bool:
        """
        Whether the tool may attack this target; no list means allowed anywhere.

        None for the space or area type means it is unknown and matches any
        pair; a pair holding the client's NaN matches nothing.

        Client: ``BasicUnitVO.checkIfTargetIsInArray`` (bundle line 19324)
        """
        allowed = self.allowed_targets
        if not allowed:
            return True
        return any(
            space is not None
            and area is not None
            and (space_id is None or space in (space_id, -1))
            and (area_type is None or area in (area_type, -1))
            for space, area in allowed
        )

    @property
    def is_attack_tool(self) -> bool:
        """``typ`` is ``ClientConstCastle.ATTACK_TOOL``."""
        return self.category == ToolSide.ATTACK

    @property
    def is_defense_tool(self) -> bool:
        """``typ`` is ``ClientConstCastle.DEFENSE_TOOL``."""
        return self.category == ToolSide.DEFENCE

    def fits_slot(self, slot_type: int) -> bool:
        """Whether this tool may go in the given slot type (``ToolUnitVO.isToolForSlotType``, bundle line 6541)."""
        return slot_type in self.slot_types


EffectCapId = NewType("EffectCapId", int)
"""The ``capID`` of an ``effectCaps`` row, the group of effects that stack up to one ceiling, that
:attr:`GameData.effect_caps` describes.

The rows have no name, so no generated enum names them; this type marks the id space instead.
"""


class EffectDef(_Row):
    """
    An effect, e.g. ``relicOffensiveMeleeBonus``.

    An effect names *which* bonus an item grants; the effect type says what it
    modifies, and the cap says what it stacks with.

    Client: ``EffectVO.parseXML`` (split.js line 216565)
    """

    effect_id: GameDataId["Effect"] = Field(validation_alias="effectID", description="The effect")
    name: str = Field(default="", description="Its name, e.g. relicOffensiveMeleeBonus")
    effect_type_id: GameDataId["EffectType"] = Field(
        validation_alias="effectTypeID",
        default=0,
        description="The effect type it modifies",
    )
    cap_id: EffectCapId = Field(
        validation_alias="capID", default=EffectCapId(-1), description="The cap it stacks up to; -1 for none"
    )
    area_type_ids: tuple[GameDataId[MapItemType], ...] = Field(
        validation_alias="areaTypeID",
        default=(),
        description="Area types it applies to; empty for every area",
    )
    is_pvp_fight: bool = Field(
        validation_alias="isPvPFight", default=False, description="Whether it counts only in fights against players"
    )
    is_pve_fight: bool = Field(
        validation_alias="isPvEFight", default=False, description="Whether it counts only in fights against NPCs"
    )
    space_ids: tuple[GameDataId[Kingdom], ...] = Field(
        validation_alias="spaceIDs",
        default=(),
        description="Kingdoms it applies in, as the client compares them with the area's spaceId; empty for every one",
    )
    player_relation: GameDataKey[PlayerRelation] = Field(
        validation_alias="playerRelation",
        default="",
        description="The relationship to the target it needs; empty for any",
    )
    raid_boss_ids: tuple[GameDataId["RaidBoss"], ...] = Field(
        validation_alias="raidBossID",
        default=(),
        description="Raid bosses it is tied to; empty for none in particular",
    )

    @field_validator("area_type_ids", "space_ids", "raid_boss_ids", mode="before")
    @classmethod
    def _id_lists(cls, value: object) -> object:
        return _id_list(value)

    @field_validator("name", mode="before")
    @classmethod
    def _name(cls, value: object) -> object:
        return value or ""

    @field_validator("effect_type_id", mode="before")
    @classmethod
    def _effect_type(cls, value: object) -> int:
        return js_int(value or "")

    @field_validator("cap_id", mode="before")
    @classmethod
    def _cap(cls, value: object) -> int:
        # int(parseInt(capID || "-1")): text with no leading integer is NaN, which int() reads as 0
        return js_parse_int_or_zero(value if js_truthy(value) else -1)

    @field_validator("is_pvp_fight", "is_pve_fight", mode="before")
    @classmethod
    def _flag(cls, value: object) -> bool:
        return value if isinstance(value, bool) else _parse_int_or_default(value, 0) == 1

    def applies_to_area(self, area_type: int | None) -> bool:
        """Whether the effect counts against a target of this area type; None or below 0 is every area.

        Client: ``BonusVO.matchesConditions`` (bundle line 5708) checks the area type only above -1
        """
        allowed = self.area_type_ids
        if not allowed or area_type is None or area_type < 0:
            return True
        return area_type in allowed

    def applies_to_space(self, space_id: int | None) -> bool:
        """Whether the effect counts in this castle space; None or below 0 is every space.

        Client: ``BonusVO.matchesConditions`` (bundle line 5708) checks the space only above -1
        """
        allowed = self.space_ids
        if not allowed or space_id is None or space_id < 0:
            return True
        return space_id in allowed

    def applies_to_relation(self, relation: PlayerRelation | str | None) -> bool:
        """
        Whether the effect counts given the relationship to the target.

        An unconditioned effect always counts; passing None leaves conditioned
        ones in, since the relationship is unknown rather than absent.
        """
        if not self.player_relation or relation is None:
            return True
        return self.player_relation == relation

    def is_for_raid_boss(self, raid_boss_id: int) -> bool:
        """
        Whether the effect counts against this raid boss.

        Client: ``EffectVO.isForRaidBoss`` (bundle line 41705).
        """
        allowed = self.raid_boss_ids
        return not allowed or raid_boss_id in allowed

    def applies_to_raid_boss(self, raid_boss_id: int | None) -> bool:
        """
        Whether the effect counts against this raid boss; None keeps every effect.

        Client: ``EffectVO.isForRaidBoss`` (bundle line 41705) once a boss is
        known.
        """
        if raid_boss_id is None:
            return True
        return self.is_for_raid_boss(raid_boss_id)

    def applies_to_fight(self, *, player_target: bool | None) -> bool:
        """
        Whether the effect counts in this kind of fight.

        Some effects are flagged for player fights only and some for NPC fights
        only; an unflagged effect counts in both.
        """
        if player_target is None or not (self.is_pvp_fight or self.is_pve_fight):
            return True
        return self.is_pvp_fight if player_target else self.is_pve_fight


class EffectTypeDef(_Row):
    """An effect type, e.g. ``fameDefenseBonus``."""

    effect_type_id: GameDataId["EffectType"] = Field(validation_alias="effectTypeID", description="The effect type")
    name: str = ""
    sort_category: int | None = Field(validation_alias="sortCategory", default=None)
    combat_type: int | None = Field(validation_alias="combatType", default=None)

    @property
    def is_economy(self) -> bool:
        """
        Economy effects, which every combat filter strategy drops.

        Category 7 in the client's own grouping.
        """
        return self.sort_category == ECONOMY_SORT_CATEGORY


class EffectCapDef(_Row):
    """
    The ceiling a group of effects stacks up to.

    Client: ``EffectCapVO.parseXml`` (split.js line 575856), keyed by its id in ``CastleEffectsData``
    (split.js line 575789) through ``CastleXMLUtils.createDicFromXmlNode`` (split.js line 5902)
    """

    cap_id: EffectCapId = Field(validation_alias="capID", description="The cap")
    max_total_bonus: int | None = Field(
        validation_alias="maxTotalBonus",
        default=None,
        description="The most its effects add up to; None when uncapped",
    )

    @field_validator("cap_id", mode="before")
    @classmethod
    def _id(cls, value: object) -> int:
        return _parse_int_or_default(value, -1)

    @field_validator("max_total_bonus", mode="before")
    @classmethod
    def _ceiling(cls, value: object) -> int | None:
        # int(maxTotalBonus) || Number.MAX_VALUE: no number, or 0, is no ceiling
        return js_int(value) or None

    @property
    def is_uncapped(self) -> bool:
        """Whether its effects stack without a ceiling."""
        return self.max_total_bonus is None


def _effect_number(text: str) -> int | float | None:
    """A number of an effect value, an int when it is whole; None for empty text or no number."""
    if text.isascii() and text.isdigit():
        return int(text)
    number = js_number_or_none(text) if text.strip() else None
    return int(number) if isinstance(number, float) and number.is_integer() else number


class _EffectEntry(_Row):
    """One ``id&value`` entry of an ``effects`` column; subclasses name the id."""

    id_field: ClassVar[str]

    values: tuple[tuple[int | float | None, ...], ...] = Field(
        default=(),
        description="The value's numbers: one tuple per #-separated part, split at +, None for a piece "
        "that is no number; () for no value",
    )

    @classmethod
    def parse_list(cls, value: object) -> object:
        """
        Each non-empty ``,``-separated entry of an ``effects`` column whose id is a number.

        The id is ``parseInt`` of the text before the first ``&`` and the value the text after it, up
        to a second ``&`` (``split("&")[1]``). A piece of the value that is no number, which the client
        reads as NaN, is None, so ``5+`` is ``((5, None),)``.
        """
        if not isinstance(value, str):
            return () if value is None else value
        entries = []
        for part in value.split(","):
            raw_id, *rest = part.split("&")
            raw_value = rest[0] if rest else ""
            entry_id = int(raw_id) if raw_id.isascii() and raw_id.isdigit() else js_parse_int(raw_id) if part else None
            if entry_id is None:
                continue
            values = (
                tuple(tuple(_effect_number(piece) for piece in item.split("+")) for item in raw_value.split("#"))
                if raw_value
                else ()
            )
            entries.append({cls.id_field: entry_id, "values": values})
        return entries

    @property
    def value(self) -> int | float | None:
        """The first number, the strength of a plain value; None for no value."""
        return self.values[0][0] if self.values and self.values[0] else None


class EffectValue(_EffectEntry):
    """
    One bonus of an items row: an effect and its value, an ``effectID&value`` entry of the ``effects`` column.

    The client reads the value with the class its effect's type names (``BonusVO.parseFromValueString``,
    bundle line 5706): one number (``EffectValueSimple``, bundle line 17751), ``wodID+value`` pairs joined
    by ``#`` (``EffectValueWodID`` and ``EffectValueMap``, bundle lines 17699 and 31617) or ids joined by
    ``#`` (``EffectValueIdList``, bundle line 62242). Which one applies needs the effect types table, so
    ``values`` keeps the numbers in that structure: ``10`` is ``((10,),)``, ``686+30#687+30`` is
    ``((686, 30), (687, 30))`` and ``1#2`` is ``((1,), (2,))``.

    The numbers stay plain even where they are ids: the key of a ``wodID+value`` pair is a wod id
    (``EffectValueWodID`` reads ``Number`` of it), and an id list names whatever its effect type
    unlocks, so which table they index depends on the effect type, not on the column.
    """

    id_field: ClassVar[str] = "effect_id"

    effect_id: GameDataId["Effect"] = Field(description="The effect")


class EquipmentEffectValue(_EffectEntry):
    """
    One bonus of an equipment set or default commander: an equipment effect id and its value.

    The id indexes ``GameData.equipment_effects``, not the effects table.

    Client: ``EquipmentBonusVO.parseEquipmentFromValueString`` (bundle line 20940)
    """

    id_field: ClassVar[str] = "equipment_effect_id"

    equipment_effect_id: GameDataId["EquipmentEffect"] = Field(description="The equipment effect")


class EffectSpecRow(_Row):
    """
    Base for tables whose bonuses are an ``effects`` column of ``effectID&value`` entries, comma separated.

    Construction items, alliance buffs, global effects, sceat skills, general skills and gems name plain
    effect ids this way, each parsed with ``BonusVO.parseFromValueString`` (bundle line 5706): construction
    items in ``ConstructionItemVO.parseBoni`` (bundle line 47721), alliance buffs in
    ``AllianceBuffVO.fillFromParamXml`` (bundle line 70575), global effects in ``GlobalEffectVO.parseXml``
    (bundle line 143698), sceat skills in ``CastleSceatSkillVO.parseBoni`` (bundle line 23075), general
    skills in ``GeneralSkillVO.parseXML`` (bundle line 113368) and gems in ``CastleGemVO.parseXML`` (bundle
    line 28295).
    """

    effects: tuple[EffectValue, ...] = Field(default=(), description="The bonuses it grants")

    @field_validator("effects", mode="before")
    @classmethod
    def _effects(cls, value: object) -> object:
        return EffectValue.parse_list(value)


class EquipmentEffectSpecRow(_Row):
    """
    Base for tables whose ``effects`` column names equipment effect ids: equipment sets and default commanders.

    Client: ``XmlEquipmentSetVO.addEffect`` (bundle line 144229), ``DefaultLordVO.parseFromXml`` (bundle line
    102001)
    """

    effects: tuple[EquipmentEffectValue, ...] = Field(default=(), description="The bonuses it grants")

    @field_validator("effects", mode="before")
    @classmethod
    def _effects(cls, value: object) -> object:
        return EquipmentEffectValue.parse_list(value)


class CastleEffectValue(_Row):
    """
    One fixed bonus of a construction item: a column named after the bonus, and its value.

    Client: ``CastleEffectVO.createFromXML`` (bundle line 79059)
    """

    effect: CastleEffect = Field(description="The bonus, the column's name")
    value: float = Field(description="``Number`` of the column; NaN when it is no number")

    @classmethod
    def from_row(cls, row: Mapping[str, object]) -> list[CastleEffectValue]:
        """Each bonus column with text in it, in the client's order of the bonuses."""
        columns = ((effect, row.get(effect.value)) for effect in CastleEffect)
        return [
            cls(effect=effect, value=_castle_effect_number(raw))
            for effect, raw in columns
            if isinstance(raw, str) and raw
        ]


def _castle_effect_number(text: str) -> float:
    number = js_number_or_none(text)
    return math.nan if number is None else float(number)


def is_castle_effect_column(column: str) -> bool:
    """Whether a ``constructionItems`` column is a fixed bonus (:class:`CastleEffectValue`)."""
    return column in _CASTLE_EFFECT_COLUMNS


_CASTLE_EFFECT_COLUMNS = frozenset(effect.value for effect in CastleEffect)


class ConstructionItemDef(EffectSpecRow):
    """
    A construction item - the decorations placed on castle buildings.

    Their bonuses are real combat bonuses: the flank unit limit item grants
    +2% per level, so a level 15 one is the +30% a player sees on the flanks.
    Besides ``effects``, many rows grant fixed bonuses in columns of their own
    (``castle_effects``), which the game lists first.

    Client: ``ConstructionItemVO.fillFromParamXML`` (bundle line 47718)
    """

    construction_item_id: GameDataId["ConstructionItem"] = Field(
        validation_alias="constructionItemID",
        description="The construction item",
    )
    name: str = ""
    group_id: int = Field(validation_alias="constructionItemGroupID", default=0)
    level: int = 0
    rareness_id: int = Field(validation_alias="rarenessID", default=0)
    slot_type_id: int = Field(validation_alias="slotTypeID", default=0)
    effect_group_id: int = Field(validation_alias="constructionItemEffectGroupID", default=0)
    duration_seconds: int = Field(
        validation_alias="duration", default=0, description="Temporary item lifetime; 0 for permanent"
    )
    is_premium: bool = Field(
        validation_alias="isPremium",
        default=False,
        description="A premium item; any text in the column counts",
    )
    castle_effects: tuple[CastleEffectValue, ...] = Field(
        default=(), description="The fixed bonuses, one per bonus column with text in it"
    )

    @model_validator(mode="before")
    @classmethod
    def _castle_effect_columns(cls, data: object) -> object:
        # ConstructionItemVO.parseEffects (bundle line 47720)
        if isinstance(data, Mapping) and "castle_effects" not in data:
            return {**data, "castle_effects": CastleEffectValue.from_row(data)}
        return data

    @field_validator("is_premium", mode="before")
    @classmethod
    def _premium(cls, value: object) -> object:
        # !!getValueOrDefault("isPremium", ...) (bundle line 47719)
        return js_truthy(value)


AllianceBuffId = NewType("AllianceBuffId", int)
"""The ``allianceBuffID`` of an ``alliancebuffs`` row, one level of an alliance buff, that
:attr:`GameData.alliance_buffs` describes.

The rows have no name, so no generated enum names them; this type marks the id space instead.
"""


class AllianceBuffDef(EffectSpecRow):
    """One alliance buff level and its alliance treasury cost.

    Client: ``AllianceBuffVO.fillFromParamXml`` (split.js line 465129), whose id
    ``AllianceBuffData.getBuffLevelByBuffID`` and ``getBuffSeriesIDByBuffID`` (split.js lines 271359, 271365)
    look a level up by; ``AllianceBuffData.getCosts`` (split.js line 271350)
    """

    alliance_buff_id: AllianceBuffId = Field(validation_alias="allianceBuffID", description="The buff level")
    series_id: GameDataId[AllianceBuffType] = Field(
        validation_alias="allianceBuffSeriesID",
        default=0,
        description="The upgrade or boost the level belongs to",
    )
    level: int = Field(default=0, description="Level within the buff series")
    max_level: int = Field(validation_alias="maxLevel", default=0, description="Maximum series level")
    duration_seconds: int = Field(
        validation_alias="duration", default=-1, description="Boost duration; -1 is permanent"
    )
    required_buff_id: AllianceBuffId = Field(
        validation_alias="requiredBuffID",
        default=AllianceBuffId(-1),
        description="The buff level it requires; -1 for none",
    )
    costs: tuple[Collectable, ...] = Field(default=(), description="Costs paid from the alliance treasury")

    @field_validator("duration_seconds", "required_buff_id", mode="before")
    @classmethod
    def _int(cls, value: object) -> int:
        return _parse_int_or_default(value, -1)

    @model_validator(mode="before")
    @classmethod
    def _read_costs(cls, row: object, info: ValidationInfo) -> object:
        if not isinstance(row, dict):
            return row
        columns = {key: value for key, value in row.items() if key.startswith(_XML_COST_PREFIX) and key != "costs"}
        if not columns:
            return row
        if "costs" in row:
            raise ValueError("alliance cost columns cannot be combined with normalized costs")
        for value in columns.values():
            if not isinstance(value, str | int | float) or isinstance(value, bool):
                raise ValueError("alliance costs need scalar numeric values")
            amount = js_number_or_none(value)
            if (
                isinstance(value, str)
                and not value.strip()
                or amount is None
                or not math.isfinite(amount)
                or amount < 0
            ):
                raise ValueError("alliance cost is unreadable")
        currency_ids = (info.context or {}).get("currency_ids", {})
        return {**row, "costs": Collectable.from_columns(row, _XML_COST_PREFIX, currency_ids)}

    @field_validator("costs")
    @classmethod
    def _valid_costs(cls, costs: tuple[Collectable, ...]) -> tuple[Collectable, ...]:
        if any(not math.isfinite(cost.amount) or cost.amount < 0 for cost in costs):
            raise ValueError("alliance costs need finite nonnegative amounts")
        return costs


class GlobalEffectDef(EffectSpecRow):
    """A global (event) effect, active for everyone while its event runs."""

    global_effect_id: GameDataId["GlobalEffect"] = Field(
        validation_alias="globalEffectID", description="The global effect"
    )
    name: str = ""
    boost_value: float = Field(validation_alias="boostValue", default=0)
    min_level: int = Field(validation_alias="minLevel", default=0)
    max_level: int = Field(validation_alias="maxLevel", default=0)


SceatSkillTreeId = NewType("SceatSkillTreeId", int)
"""The ``skillTreeID`` of a ``sceatSkillTrees`` row, a Hall of Legends sceat skill tree, that
:attr:`GameData.sceat_skill_trees` describes.

The rows have no name, so no generated enum names them; this type marks the id space instead.
"""


class SceatSkillDef(EffectSpecRow):
    """
    One level of a sceat skill, from the Hall of Legends trees.

    Client: ``CastleSceatSkillVO.parseXML`` (split.js line 121378) through ``CastleLegendSkillVO.parseXML``
    (split.js line 250958)
    """

    skill_id: GameDataId["SceatSkill"] = Field(validation_alias="skillID", description="The sceat skill")
    skill_group_id: int = Field(
        validation_alias="skillGroupID", default=0, description="The skill group in its tier it is a level of"
    )
    level: int = Field(default=0, description="Its level within the skill group")
    skill_tree_id: SceatSkillTreeId = Field(
        validation_alias="skillTreeID", default=SceatSkillTreeId(-1), description="Its tree; -1 for none"
    )
    tier: int = Field(default=0, description="The tier of its tree")

    @field_validator("skill_group_id", "level", "skill_tree_id", "tier", mode="before")
    @classmethod
    def _int(cls, value: object, info: ValidationInfo) -> int:
        return _parse_int_or_default(value, cls.model_fields[str(info.field_name)].default)


class SceatSkillTreeDef(_Row):
    """
    A Hall of Legends sceat skill tree and the tab it shows in.

    Client: ``CastleLegendSkillData.parseXML`` (split.js line 576514) skips a row without a ``skillTreeID`` and files
    the tree under its ``tabID`` in ``sceatTreeTabMap``
    """

    skill_tree_id: SceatSkillTreeId = Field(validation_alias="skillTreeID", description="The tree")
    tab_id: GameDataId[SceatSkillTab] = Field(
        validation_alias="tabID", default=-1, description="The tab it shows in; -1 for none"
    )

    @field_validator("skill_tree_id", mode="before")
    @classmethod
    def _id(cls, value: object) -> int:
        return _parse_int_or_default(value, -1)

    @field_validator("tab_id", mode="before")
    @classmethod
    def _tab(cls, value: object) -> int:
        return _parse_int_or_default(value, -1)


class GeneralSkillDef(EffectSpecRow):
    """One level of a general's skill."""

    skill_id: GameDataId["GeneralSkill"] = Field(validation_alias="skillID", description="The general skill")
    general_id: GameDataId["General"] = Field(
        validation_alias="generalID",
        default=0,
        description="The general it belongs to",
    )
    name: str = ""
    skill_group_id: int = Field(validation_alias="skillGroupID", default=0)
    level: int = 0
    tier: int = 0


class FortificationDef(_Row):
    """
    A wall, gate or moat building and the protection it gives.

    The bonuses are the items columns, i.e. percentages: a level 3 castle wall
    reads 70 and protects by 0.70 once scaled.
    """

    wod_id: GameDataId["Building"] = Field(validation_alias="wodID", description="The wall, gate or moat")
    label: str = Field(validation_alias="comment2", default="")
    level: int = 0
    wall_bonus: float = Field(validation_alias="wallBonus", default=0)
    gate_bonus: float = Field(validation_alias="gateBonus", default=0)
    moat_bonus: float = Field(validation_alias="moatBonus", default=0)


class RelicEffectDef(_Row):
    """
    A relic effect, which is a *different id space* from a plain effect.

    A relic item's bonus ids index this table, not ``effects``: id 4 is
    ``perceptionBonus`` as a plain effect but ``gateReduction`` as a relic
    effect. Resolving in the wrong space yields a plausible, wrong answer.
    """

    relic_effect_id: int = Field(validation_alias="id")
    effect_id: GameDataId["Effect"] = Field(
        validation_alias="effectID", default=0, description="The effect it resolves to"
    )
    minimum_value: float = Field(validation_alias="minimumValue", default=0)
    maximum_value: float = Field(validation_alias="maximumValue", default=0)
    relic_effect_type: GameDataKey[RelicEffectType] = Field(
        validation_alias="relicEffectType",
        default="",
        description="Its kind; empty for none",
    )


class EquipmentEffectDef(_Row):
    """
    A bonus an equipment item can roll.

    Client: ``XmlEquipmentEffectVO.parseXml`` (bundle line 144158)
    """

    equipment_effect_id: GameDataId["EquipmentEffect"] = Field(
        validation_alias="equipmentEffectID",
        description="The id an item's bonus row names",
    )
    effect_id: GameDataId["Effect"] = Field(
        validation_alias="effectID",
        default=-1,
        description="The effect it resolves to; -1 when unset",
    )
    bonus: int = Field(default=0, description="Bonus value")
    wearer_id: GameDataId[WearerType] = Field(validation_alias="wearerID", default=-1, description="Who can roll it")
    item_group_ids: tuple[GameDataId["EquipmentGroup"], ...] = Field(
        validation_alias="itemGroupID",
        default=(),
        description="The item groups that can roll it",
    )
    ignore_cap: bool = Field(
        validation_alias="ignoreCap",
        default=False,
        description="The bonus escapes its effect's cap",
    )

    @field_validator("bonus", mode="before")
    @classmethod
    def _int_attribute(cls, value: object) -> object:
        # int(CastleXMLUtils.getIntAttribute("bonus", e)), int(NaN) being 0
        return _parse_int_or_default(value, 0)

    @field_validator("ignore_cap", mode="before")
    @classmethod
    def _client_boolean(cls, value: object) -> object:
        # CastleXMLUtils.getBooleanAttribute (bundle line 1033): "0" != value
        return value if isinstance(value, bool) else str(value) != "0"

    @field_validator("item_group_ids", mode="before")
    @classmethod
    def _item_groups(cls, value: object) -> object:
        return _id_list(value)


class GemDef(EffectSpecRow):
    """
    A gem that can be slotted into an equipment item.

    Its ``effects`` name plain effect ids.

    Client: ``CastleGemVO.parseXML`` (bundle lines 28287-28291)
    """

    gem_id: GameDataId["Gem"] = Field(validation_alias="gemID", description="The gem, as in Equipment.gem_id")
    level: int = Field(
        validation_alias="gemLevelID",
        default=0,
        description="Gem level; 0 for a unique gem",
    )
    reuse_asset_of_gem_id: GameDataId["Gem"] = Field(
        validation_alias="reuseAssetOfGemID",
        default=-1,
        description="The gem whose look and name it shares; -1 for its own",
    )
    set_id: int = Field(
        validation_alias="setID",
        default=-1,
        description="Equipment set the gem counts toward; -1 for none",
    )
    trigger_chance: int = Field(
        validation_alias="triggerChance",
        default=100,
        description="Trigger chance; the effect totals do not apply it",
    )


class EquipmentSetDef(EquipmentEffectSpecRow):
    """
    One threshold of an equipment set: the bonuses worn items of the set grant from ``needed_items`` on.

    Its ``effects`` name equipment effect ids.

    Client: ``EquipmentXml.parseEquipmentSets`` (bundle line 144122) groups the
    rows by ``setID``; ``XmlEquipmentSetVO.addEffect`` (bundle line 144227)
    parses each effect with ``EquipmentBonusVO.parseEquipmentFromValueString``
    (bundle line 20940).
    """

    row_id: int = Field(validation_alias="ID", default=-1, description="Row id")
    set_id: int = Field(
        validation_alias="setID",
        description="Equipment set id, as in Equipment.set_id and GemDef.set_id",
    )
    needed_items: int = Field(
        validation_alias="neededItems",
        default=0,
        description="Set items and gems worn from which the bonuses apply",
    )


class LegendarySkillDef(_Row):
    """
    One level of a Legendary skill, e.g. ``gateReduction``.

    Client: ``CastleLegendSkillVO.parseXML`` (split.js line 250958), read from ``legendskills`` by
    ``CastleLegendSkillData.parseXML`` (split.js line 576514)
    """

    skill_id: GameDataId["LegendarySkill"] = Field(validation_alias="skillID", description="The Legendary skill")
    level: int = Field(default=0, description="Its level within the skill group")
    tier: int = Field(default=0, description="The tier of its tree")
    skill_tree_id: int = Field(validation_alias="skillTreeID", default=-1, description="Its tree; -1 for none")
    skill_group_id: int = Field(
        validation_alias="skillGroupID", default=0, description="The skill group in its tier it is a level of"
    )
    effect_type: str = Field(validation_alias="effectType", default="", description="The kind of bonus it gives")
    total_effect_value: float = Field(
        validation_alias="totalEffectValue", default=0, description="Its total bonus at this level"
    )
    total_cost_skill_points: int = Field(
        validation_alias="totalCostSkillPoints",
        default=0,
        description="Skill points it costs in total up to this level",
    )
    cost_skill_points: int = Field(
        validation_alias="costSkillPoints", default=0, description="Skill points this level costs over the one before"
    )
    required_skill_id: GameDataId["LegendarySkill"] | None = Field(
        validation_alias="requiredSkillID", default=None, description="The skill this level needs; None for none"
    )
    previous_skill_id: GameDataId["LegendarySkill"] | None = Field(
        validation_alias="previousSkillID",
        default=None,
        description="The level this one replaces when bought; the required skill when the row names none",
    )
    following_skill_id: GameDataId["LegendarySkill"] | None = Field(
        validation_alias="followingSkillID", default=None, description="The next level; None at the last"
    )

    @field_validator("required_skill_id", "previous_skill_id", "following_skill_id", mode="before")
    @classmethod
    def _zero_is_none(cls, value: object) -> object:
        return None if js_parse_int(value) == 0 else value

    @field_validator(
        "level", "tier", "skill_tree_id", "skill_group_id", "total_cost_skill_points", "cost_skill_points",
        mode="before",
    )  # fmt: skip
    @classmethod
    def _int(cls, value: object, info: ValidationInfo) -> int:
        return _parse_int_or_default(value, cls.model_fields[str(info.field_name)].default)

    @field_validator("effect_type", mode="before")
    @classmethod
    def _effect_type(cls, value: object) -> object:
        return value or ""

    @field_validator("total_effect_value", mode="before")
    @classmethod
    def _total_effect_value(cls, value: object) -> float:
        return js_parse_float(value if js_truthy(value) else "0")

    @model_validator(mode="after")
    def _previous_defaults_to_required(self) -> LegendarySkillDef:
        if "previous_skill_id" not in self.model_fields_set:
            self.previous_skill_id = self.required_skill_id
        return self

    @property
    def is_max_level(self) -> bool:
        """Whether no level follows this one."""
        return self.following_skill_id is None


class AttackSlotDef(_Row):
    """
    An attack preset slot and what unlocking it costs.

    Client: ``FightPresetData.parseXML`` and ``parsePrice`` (split.js lines 703700, 703720)
    """

    slot_id: int = Field(validation_alias="slotID", description="The preset's index")
    costs: tuple[Collectable, ...] = Field(default=(), description="What unlocking it costs; empty for a free one")

    @model_validator(mode="before")
    @classmethod
    def _read_costs(cls, row: object) -> object:
        if not isinstance(row, dict) or "costs" in row:
            return row
        return {**row, "costs": Collectable.goods_prices(row, _XML_COST_PREFIX)}

    @field_validator("slot_id", mode="before")
    @classmethod
    def _index(cls, value: object) -> int:
        index = js_parse_int(value)
        if index is None:
            raise ValueError(f"slot index {value!r} has no leading integer")
        return index

    @property
    def cost_rubies(self) -> int:
        """Rubies unlocking it costs."""
        return sum(int(cost.amount) for cost in self.costs if cost.kind is CollectableKind.RUBIES)


class ToolCategoryDef(_Row):
    """A tool category, e.g. ``basic``."""

    tool_category_id: int = Field(validation_alias="toolCategoryID")
    name: str = ""


class HorseStats(_Row):
    """
    A travel booster - the value behind the ``HBW`` field on movements.

    The game names a horse only by its button's place in the travel dialog, the
    tooltip text ``horse<n>`` (``ACastlePostActionDialog.calculateTooltip``, bundle
    line 27269), not by its row, so the ``Horse`` enum is named from the two designer labels.

    Client: ``HorseTravelboosterVO.parseXmlNode`` (bundle line 118814) after
    ``AVisualVO.parseXmlNode`` (bundle line 17800), read from the ``horses`` table
    """

    wod_id: GameDataId["Horse"] = Field(validation_alias="wodID", description="The horse, the value sent as HBW")
    source: str = Field(
        validation_alias="name",
        default="",
        description="The row's name, Horse for every row",
    )
    group: str = Field(default="", description="The row's group, Travelbooster for every row")
    label: str = Field(
        validation_alias="comment2",
        default="",
        description="Designer label the game does not read, e.g. Warhorse or Fast Ship",
    )
    building_label: str = Field(
        validation_alias="comment1",
        default="",
        description="Designer label the game does not read, e.g. Stable1 or Harbor3",
    )
    horse_type: str = Field(
        validation_alias="type",
        default="",
        description="The horse's type within its building",
    )
    unit_boost: int = Field(
        validation_alias="unitBoost",
        default=0,
        description="Travel speed bonus percent for troops",
    )
    market_boost: int = Field(
        validation_alias="marketBoost",
        default=0,
        description="Travel speed bonus percent for traders",
    )
    spy_boost: int = Field(
        validation_alias="spyBoost",
        default=0,
        description="Travel speed bonus percent for spies",
    )
    cost_factor_c1: float = Field(
        validation_alias="costFactorC1",
        default=0,
        description="Coin cost multiplier; 0 when not paid in coins",
    )
    cost_factor_c2: float = Field(
        validation_alias="costFactorC2",
        default=0,
        description="Ruby cost multiplier; 0 when not paid in rubies",
    )
    is_instant_spy_horse: bool = Field(
        validation_alias="isInstantSpyHorse",
        default=False,
        description="Can be paid with feathers as well as rubies",
    )

    @field_validator("wod_id", mode="before")
    @classmethod
    def _wod_id(cls, value: object) -> object:
        parsed = None if js_falsy(value) else js_parse_int(value)
        if parsed is None:
            raise ValueError(f"wodID {value!r} has no leading integer")
        return parsed

    @field_validator("source", "group", "label", "building_label", mode="before")
    @classmethod
    def _string_attribute(cls, value: object) -> object:
        return value or ""

    @field_validator("horse_type", mode="before")
    @classmethod
    def _type(cls, value: object) -> object:
        value = value or ""
        return "" if value == "-" else value

    @field_validator("unit_boost", "market_boost", "spy_boost", mode="before")
    @classmethod
    def _boost(cls, value: object) -> object:
        return _parse_int_or_default(value, 0)

    @field_validator("cost_factor_c1", "cost_factor_c2", mode="before")
    @classmethod
    def _cost_factor(cls, value: object) -> object:
        return js_number(value or "")

    @field_validator("is_instant_spy_horse", mode="before")
    @classmethod
    def _instant_spy(cls, value: object) -> object:
        return value if isinstance(value, bool) else _parse_int_or_default(value, 0) != 0


DefaultCommanderId = NewType("DefaultCommanderId", int)
"""The ``lordID`` of a ``lords`` row, a default commander, that :attr:`GameData.default_commanders` describes.

The ids are negative and the rows have no name, so no generated enum names them; this type marks the id space instead.
"""


class DefaultCommanderDef(EquipmentEffectSpecRow):
    """
    A default commander, one of the negative commander ids.

    -14 is the bought premium commander, -15 the commander of a robber baron
    attack, -21 the NPC that holds a camp, and so on. Its ``effects`` name
    equipment effect ids.

    Client: ``DefaultLordVO.parseFromXml`` (split.js line 524928) parses each
    effect with ``EquipmentBonusVO.parseEquipmentFromValueString``; ``CastleLordData`` (split.js line 201292)
    keys the rows by ``int(lordID || "")``
    """

    commander_id: DefaultCommanderId = Field(
        validation_alias="lordID", default=DefaultCommanderId(0), description="The default commander"
    )
    commander_type: str = Field(validation_alias="type", default="", description="What it commands, e.g. Shadow")
    min_level: int = Field(
        validation_alias="minLevel", default=-1, description="The lowest level it covers; -1 for none"
    )
    max_level: int = Field(
        validation_alias="maxLevel", default=-1, description="The highest level it covers; -1 for none"
    )
    shown_level: int = Field(validation_alias="shownLevel", default=-1, description="The level it shows; -1 for none")
    general_id: GameDataId["General"] = Field(
        validation_alias="generalID", default=-1, description="The NPC general it leads with; -1 for none"
    )

    @field_validator("commander_id", mode="before")
    @classmethod
    def _id(cls, value: object) -> int:
        return js_int(value or "")

    @field_validator("commander_type", mode="before")
    @classmethod
    def _type(cls, value: object) -> object:
        return value or ""

    @field_validator("min_level", "max_level", "shown_level", "general_id", mode="before")
    @classmethod
    def _int(cls, value: object) -> int:
        return _parse_int_or_default(value, -1)


GeneralAbilityEffectId = NewType("GeneralAbilityEffectId", int)
"""The id of a ``generalAbilityEffects`` row, the bonuses an ability grants, that
:attr:`GameData.general_ability_effects` describes.

The rows have no name, so no generated enum names them; this type marks the id space instead.
"""

GeneralSlotId = NewType("GeneralSlotId", int)
"""The id of a ``generalSlots`` row, a general's ability slot, that :attr:`GameData.general_slots` describes.

The rows have no name, so no generated enum names them; this type marks the id space instead.
"""


class GeneralAbilityDef(_Row):
    """
    One level of a general's ability, the value ``set_abilities`` sends per slot.

    Client: ``GeneralAbilityXmlVO.fillFromParamXml`` (split.js line 580917), keyed by
    ``abilityID`` in ``GeneralsData.init`` (split.js line 580422)
    """

    ability_id: GameDataId["GeneralAbility"] = Field(
        validation_alias="abilityID",
        default=0,
        description="The ability, the value set_abilities sends",
    )
    name: str = Field(default="", description="Ability name, unique per level")
    ability_group_id: int = Field(
        validation_alias="abilityGroupID",
        default=0,
        description="The group the levels share",
    )
    level: int = Field(default=0, description="Ability level")
    ability_trigger_id: int = Field(
        validation_alias="abilityTriggerID",
        default=0,
        description="What triggers the ability",
    )
    trigger_per_wave: int = Field(
        validation_alias="triggerPerWave",
        default=0,
        description="Triggers per wave",
    )
    ability_attack_effect_id: GeneralAbilityEffectId = Field(
        validation_alias="abilityAttackEffectID",
        default=GeneralAbilityEffectId(0),
        description="The bonuses it grants while attacking, a general_ability_effects row",
    )
    ability_defense_effect_id: GeneralAbilityEffectId = Field(
        validation_alias="abilityDefenseEffectID",
        default=GeneralAbilityEffectId(0),
        description="The bonuses it grants while defending, a general_ability_effects row",
    )

    @field_validator(
        "ability_id", "ability_group_id", "level", "ability_trigger_id", "trigger_per_wave",
        "ability_attack_effect_id", "ability_defense_effect_id", mode="before",
    )  # fmt: skip
    @classmethod
    def _parse_int(cls, value: object) -> int:
        # fillFromParamXml reads each as parseInt(value || "0")
        return _parse_int_or_default(value, 0)


class CurrencyDef(_Row):
    """
    A currency; ``json_key`` is the key the server uses for it in currency lists.

    The caps, rareness, minute skip value and hidden flag the client adds from other tables are
    :attr:`GameData.currency_caps`, ``currency_rarenesses``, ``minute_skips`` and ``hidden_currencies``.

    Client: ``XmlCurrencyVO.parseXml`` (split.js line 702090), read from the
    ``currencies`` table by ``CurrencyData.parseXml`` (split.js line 701703)
    """

    currency_id: GameDataId["CurrencyId"] = Field(
        validation_alias="currencyID",
        default=-1,
        description="The currency; -1 when unset",
    )
    name: str = Field(validation_alias="Name", default="", description="Internal name")
    json_key: str = Field(
        validation_alias="JSONKey",
        default="",
        description="The key the server uses for it, e.g. GXP1",
    )
    asset_name: str = Field(validation_alias="assetName", default="", description="Icon asset name")

    @field_validator("currency_id", mode="before")
    @classmethod
    def _parse_int(cls, value: object) -> int:
        return _parse_int_or_default(value, -1)

    @property
    def name_text_id(self) -> str:
        """
        The text id of its name, ``currency_name_<assetName or Name>``.

        Client: ``CollectableItemGenericCurrencyVO.getNameTextId`` and ``getNameOrAssetName`` (bundle lines 5267
        and 5273)
        """
        return f"currency_name_{self.asset_name or self.name}"


class VipLevelDef(_Row):
    """
    A VIP level: the VIP points it spans, the premium commanders it gives free each day and its attack speed bonus.

    The other bonuses the client reads from the row are not parsed.

    Client: ``VIPLevelInfoVO.parseConfigXML`` and ``inPointRange`` (bundle lines 400638, 400754),
    read from the ``viplevels`` table by ``CastleVIPData.parseVIPLevels`` (bundle line 245583)
    """

    vip_level_id: int = Field(validation_alias="vipLevelID", default=-1, description="VIP level, 1 and up")
    min_points: int = Field(
        validation_alias="thresholdMin",
        default=0,
        description="The fewest VIP points at this level",
    )
    max_points: int = Field(
        validation_alias="thresholdMax",
        default=0,
        description="The most VIP points at this level",
    )
    free_premium_commanders_per_day: int = Field(
        validation_alias="freePremiumGeneralsPerDay",
        default=0,
        description="Premium commanders a day that cost no rubies while VIP time runs",
    )
    attack_speed_bonus: int = Field(
        validation_alias="attackSpeedBoost",
        default=0,
        description="Travel speed bonus percent for attacks while VIP time runs",
    )

    @field_validator(
        "vip_level_id", "min_points", "max_points", "free_premium_commanders_per_day", "attack_speed_bonus",
        mode="before",
    )  # fmt: skip
    @classmethod
    def _parse_int(cls, value: object, info: ValidationInfo) -> int:
        return _parse_int_or_default(value, cls.model_fields[str(info.field_name)].default)

    def in_point_range(self, points: int) -> bool:
        """Whether ``points`` VIP points fall in this level, both ends included."""
        return self.min_points <= points <= self.max_points


class LevelBoosterDef(_Row):
    """
    One level of a King's Market booster bought in levels: the caravan overloader or the return speed booster.

    Client: ``CastlePremiumBoostData.parseXML`` (bundle line 81350), read from the ``levelBoosters`` table
    """

    booster: GameDataId[BoosterId] = Field(validation_alias="boosterType", description="The booster")
    level: int = Field(description="Booster level, 0 before the first purchase")
    boost_percent: int = Field(validation_alias="boostPercentage", description="Its bonus in percent at this level")
    cost_rubies: int = Field(validation_alias="costC2", description="Rubies this level costs")

    @field_validator("booster", "level", "boost_percent", "cost_rubies", mode="before")
    @classmethod
    def _parse_int(cls, value: object, info: ValidationInfo) -> int:
        if isinstance(value, int) and not isinstance(value, bool):
            return value
        parsed = js_parse_int(value or "")
        if parsed is None:
            raise ValueError(f"{info.field_name} {value!r} has no leading integer")
        return parsed


def _landmark_int(value: object, default: str) -> int | None:
    """``parseInt`` of a column the client reads as ``value || default``; None where it reads NaN."""
    if READING_CACHE.get() and (value is None or (isinstance(value, int) and not isinstance(value, bool))):
        return value
    return js_parse_int(default if js_falsy(value) else value)


def _landmark_level(value: object) -> int:
    level = _landmark_int(value, "")
    if level is None:
        raise ValueError(f"level {value!r} has no leading integer")
    return level


class MonumentLevelDef(_Row):
    """
    A monument level: the glory bonus it gives and the upgrade points that reach it.

    A row without a readable level is left out: the client keys it as NaN, which no lookup reaches.

    Client: ``MonumentLevelInfoVO.parseXML`` (split.js line 375127), read from the ``monuments`` table by
    ``CastleMonumentData.parseXML`` (split.js line 239069), which keys the rows by level
    """

    level: int = Field(description="The monument level")
    glory_bonus: int | None = Field(
        validation_alias="fameBoost", default=None, description="Percent glory bonus when attacking; None if unreadable"
    )
    required_points: int | None = Field(
        validation_alias="requiredPoints",
        default=None,
        description="Upgrade points that reach this level; None if unreadable, and then never reached",
    )

    @field_validator("level", mode="before")
    @classmethod
    def _level(cls, value: object) -> int:
        return _landmark_level(value)

    @field_validator("glory_bonus", "required_points", mode="before")
    @classmethod
    def _number(cls, value: object) -> int | None:
        return _landmark_int(value, "")


class LaboratoryLevelDef(_Row):
    """
    A laboratory level in one kingdom: the production bonus it gives and the upgrade points that reach it.

    A row without a readable level or kingdom is left out: the client keys it as NaN, which no lookup reaches.

    Client: ``LaboratoryLevelInfoVO.parseXML`` and ``landmarkBonus`` (split.js lines 672286, 672323), read from
    the ``laboratories`` table by ``CastleLaboratoryData.parseXML`` (split.js line 672181), which keys the rows
    by kingdom and level
    """

    level: int = Field(description="The laboratory level")
    kingdom: GameDataId[Kingdom] = Field(
        validation_alias="kID", default=Kingdom.GREEN, description="The kingdom whose laboratories have this level"
    )
    iron_bonus: int = Field(
        validation_alias="ironAllianceBoost", default=0, description="Percent production bonus on iron ore"
    )
    charcoal_bonus: int = Field(
        validation_alias="charcoalAllianceBoost", default=0, description="Percent production bonus on charcoal"
    )
    olive_oil_bonus: int = Field(
        validation_alias="oliveOilAllianceBoost", default=0, description="Percent production bonus on olive oil"
    )
    glass_bonus: int = Field(
        validation_alias="glassAllianceBoost", default=0, description="Percent production bonus on glass"
    )
    required_points: int | None = Field(
        validation_alias="requiredPoints",
        default=0,
        description="Upgrade points that reach this level; None if unreadable, and then never reached",
    )

    @field_validator("level", mode="before")
    @classmethod
    def _level(cls, value: object) -> int:
        return _landmark_level(value)

    @field_validator("kingdom", mode="before")
    @classmethod
    def _kingdom(cls, value: object) -> int:
        kingdom = _landmark_int(value, "0")
        if kingdom is None:
            raise ValueError(f"kID {value!r} has no leading integer")
        return kingdom

    @field_validator("iron_bonus", "charcoal_bonus", "olive_oil_bonus", "glass_bonus", mode="before")
    @classmethod
    def _bonus(cls, value: object) -> int:
        return _parse_int_or_default(value, 0)

    @field_validator("required_points", mode="before")
    @classmethod
    def _required_points(cls, value: object) -> int | None:
        return _landmark_int(value, "0")

    @property
    def production_bonus(self) -> int:
        """The bonus the laboratory gives: the highest of its four."""
        return max(self.iron_bonus, self.charcoal_bonus, self.olive_oil_bonus, self.glass_bonus)


class RaidBossDef(_Row):
    """
    An alliance raid boss.

    Client: ``AllianceRaidbossVO.parseXML`` (bundle line 113835), read from the
    ``raidBosses`` table by ``RaidBossData`` (bundle line 113671)
    """

    raid_boss_id: GameDataId["RaidBoss"] = Field(validation_alias="raidBossID", default=0, description="The raid boss")
    name: str = Field(default="", description="Internal name, unique")
    rarity: int = Field(default=0, description="Rarity")

    @field_validator("raid_boss_id", "rarity", mode="before")
    @classmethod
    def _parse_int(cls, value: object) -> int:
        return _parse_int_or_default(value, 0)


class GeneralDef(_Row):
    """
    A general, the hero assigned to a commander.

    Client: ``GeneralXmlVO.fillFromParamXml`` (bundle line 33102)
    """

    general_id: GameDataId["General"] = Field(validation_alias="generalID", description="The general")
    name: str = Field(
        validation_alias="generalName",
        default="",
        description="Internal name, unique per general",
    )
    raw_attack_slots: str = Field(validation_alias="attackSlots", default="")
    raw_defense_slots: str = Field(validation_alias="defenseSlots", default="")
    rarity_id: GameDataId["GeneralRarity"] = Field(
        validation_alias="generalRarityID", default=2, description="Its rarity, which prices unlocking and stars"
    )
    max_level: int = Field(validation_alias="maxLevel", default=0)
    max_star_level: int = Field(validation_alias="maxStarLevel", default=0)
    unlock_currency_id: GameDataId["CurrencyId"] = Field(
        validation_alias="unlockCurrencyID", default=0, description="The shard that unlocks it; 0 for none"
    )
    upgrade_currency_ids: tuple[GameDataId["CurrencyId"], ...] = Field(
        validation_alias="upgradeCurrencyIDs", default=(), description="The shards that raise its star level"
    )
    is_preview: bool = Field(
        validation_alias="isPreview", default=False, description="Shown ahead of its release; it cannot be unlocked"
    )

    @field_validator("rarity_id", "unlock_currency_id", mode="before")
    @classmethod
    def _parse_int(cls, value: object, info: ValidationInfo) -> int:
        return _parse_int_or_default(value, 2 if info.field_name == "rarity_id" else 0)

    @field_validator("upgrade_currency_ids", mode="before")
    @classmethod
    def _id_lists(cls, value: object) -> object:
        return _id_list(value)

    @field_validator("is_preview", mode="before")
    @classmethod
    def _preview(cls, value: object) -> bool:
        # isImplemented is 0 == parseInt(isPreview || "0"), so a value with no leading integer is a preview too
        return value if isinstance(value, bool) else not js_falsy(value) and js_parse_int(value) != 0

    @property
    def is_implemented(self) -> bool:
        """
        Whether the general is out, and so can be unlocked: ``GeneralXmlVO.isImplemented``.

        Client: ``GeneralXmlVO.fillFromParamXml`` (bundle line 33102)
        """
        return not self.is_preview

    @property
    def attack_slots(self) -> tuple[GeneralSlotId, ...]:
        """Its attack ability slots, general_slots rows."""
        return tuple(GeneralSlotId(slot) for slot in parse_ids(self.raw_attack_slots))

    @property
    def defense_slots(self) -> tuple[GeneralSlotId, ...]:
        """Its defense ability slots, general_slots rows."""
        return tuple(GeneralSlotId(slot) for slot in parse_ids(self.raw_defense_slots))


class DungeonDefence(_Row):
    """
    What defends a robber baron camp, or a treasure map dungeon, at a given victory count.

    The client reads only ``kID``, ``countVictories`` and ``skipCosts`` of a row
    (``CastleDungeonData.generateData``, bundle line 111754); it never reads the
    defenders or the commander. ``SpyArmy.from_robber_baron_camp`` lays the defenders out as
    a spy report would.
    """

    count_victories: int = Field(validation_alias="countVictories", default=0)
    kingdom_id: GameDataId[Kingdom] = Field(
        validation_alias="kID",
        default=0,
        description="The kingdom; a treasure map's camp has its map's kID",
    )
    commander: DefaultCommanderDef | None = Field(
        validation_alias="lordID",
        default=None,
        description="The default commander holding the camp, from the lords table",
    )
    skip_costs: int = Field(validation_alias="skipCosts", default=0)
    raw_units_left: str = Field(validation_alias="unitsL", default="")
    raw_units_middle: str = Field(validation_alias="unitsM", default="")
    raw_units_right: str = Field(validation_alias="unitsR", default="")
    raw_units_keep: str = Field(validation_alias="unitsK", default="")
    raw_tools_left: str = Field(validation_alias="toolL", default="")
    raw_tools_middle: str = Field(validation_alias="toolM", default="")
    raw_tools_right: str = Field(validation_alias="toolR", default="")

    @field_validator("commander", mode="before")
    @classmethod
    def _commander(cls, value: object, info: ValidationInfo) -> object:
        if value is None or isinstance(value, DefaultCommanderDef | Mapping):
            return value
        commanders = (info.context or {}).get("default_commanders", {})
        return commanders.get(js_parse_int(value))


class _DaimyoAreaRow(_Row):
    """
    One rank and level of a daimyo castle or township.

    A map row names the row rather than the level, so the level, and the fortification that comes with it, are
    looked up here.

    Client: ``DaimyoXmlVO.parseXML`` (bundle line 61663)
    """

    rank: int = Field(default=0, description="Its rank, as the game names the area (``Rank {0}``)")
    level: int = Field(default=0, description="Its level")
    wall_bonus: float = Field(validation_alias="wallBonus", default=0, description="Wall protection, in percent")
    gate_bonus: float = Field(validation_alias="gateBonus", default=0, description="Gate protection, in percent")
    moat_bonus: float = Field(validation_alias="moatBonus", default=0, description="Moat protection, in percent")
    guards: int = Field(default=0, description="Its guards")
    unit_wall_count: int = Field(validation_alias="unitWallCount", default=0, description="Units on its wall")


class DaimyoCastleDef(_DaimyoAreaRow):
    """
    A ``daimyoCastles`` row, by the id a daimyo castle's map row names.

    Client: ``DaimyoCastleXmlData.getDaimyoCastleByID`` (bundle line 141388)
    """

    camp_id: GameDataId["DaimyoCastle"] = Field(validation_alias="id", default=0, description="The row")


class DaimyoTownshipDef(_DaimyoAreaRow):
    """
    A ``daimyoTownships`` row, by the id a township's map row names.

    Client: ``DaimyoTownshipXmlData.getDaimyoTownshipByID`` (bundle line 141410)
    """

    camp_id: GameDataId["DaimyoTownship"] = Field(validation_alias="id", default=0, description="The row")


class LeagueBracketDef(_Row):
    """
    A league: the level band an event sorts a player into, a row of ``leaguetypes``.

    Its ``league_type_id`` is the ``LID`` of the highscore commands. Ids repeat
    across events, and within an event across sub types. An invasion camp's
    base level is the band's lower victory count, so this is also what says how
    hard the samurai camps are for a player of a given level.

    Client: ``AScoreEventVO.generateLeagueLevelsList`` (bundle line 14971),
    ``LeagueTypeVO.parseXML`` (bundle line 91460)
    """

    league_type_id: GameDataId["LeagueType"] | None = Field(
        validation_alias="leaguetypeID",
        default=None,
        description="League type id; None when the row has none",
    )
    event_id: GameDataId["Event"] | None = Field(
        validation_alias="eventID",
        default=None,
        description="The event it belongs to; -1 for none, None when the row has none",
    )
    sub_type: int = Field(
        validation_alias="subType",
        default=0,
        description="The event's sub type, e.g. a Berimond faction",
    )
    min_level: int = Field(
        validation_alias="minLevel",
        default=0,
        description="Lowest player level in the league",
    )
    max_level: int = Field(
        validation_alias="maxLevel",
        default=0,
        description="Highest player level in the league",
    )
    victory_min: int = Field(
        validation_alias="countVictoryMin",
        default=0,
        description="Lower victory count",
    )
    victory_max: int = Field(
        validation_alias="countVictoryMax",
        default=0,
        description="Upper victory count",
    )

    @field_validator("league_type_id", "event_id", mode="before")
    @classmethod
    def _parse_int_or_none(cls, value: object) -> int | None:
        # parseInt(row.eventID || ""): a row without one matches no event
        if READING_CACHE.get() and (value is None or (isinstance(value, int) and not isinstance(value, bool))):
            return value
        return js_parse_int(value)

    @field_validator("sub_type", "min_level", "max_level", "victory_min", "victory_max", mode="before")
    @classmethod
    def _parse_int(cls, value: object, info: ValidationInfo) -> int:
        # parseInt of each value; subType is read with getValueOrDefault("subType", row, "0")
        return _parse_int_or_default(value, cls.model_fields[str(info.field_name)].default)


__all__ = [
    "ECONOMY_SORT_CATEGORY",
    "DaimyoCastleDef",
    "DaimyoTownshipDef",
    "FIGHT_TYPE_DEFENSIVE",
    "LeagueBracketDef",
    "FIGHT_TYPE_OFFENSIVE",
    "AttackSlotDef",
    "DefaultCommanderDef",
    "DungeonDefence",
    "EffectCapDef",
    "EffectDef",
    "EffectTypeDef",
    "EquipmentEffectDef",
    "GeneralDef",
    "HorseStats",
    "LegendarySkillDef",
    "AllianceBuffDef",
    "ConstructionItemDef",
    "CurrencyDef",
    "EffectSpecRow",
    "EffectValue",
    "EquipmentEffectSpecRow",
    "EquipmentEffectValue",
    "GeneralAbilityDef",
    "RaidBossDef",
    "FortificationDef",
    "EquipmentSetDef",
    "GemDef",
    "GeneralSkillDef",
    "GlobalEffectDef",
    "RelicEffectDef",
    "SceatSkillDef",
    "SceatSkillTreeDef",
    "ToolCategoryDef",
    "ToolStats",
    "UnitStats",
    "parse_ids",
    "parse_stacks",
]
