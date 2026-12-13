"""
Static game data from the GGE items payload.

The client builds its combat maths from ``items_v{version}.json`` on the GGE
CDN. That file is ~20 MB: :meth:`GameData.require` loads it on the first use of an
API that needs it, and :meth:`GameData.load` (or :meth:`EmpireClient.load_game_data`)
loads it up front.
What is parsed is trimmed to the combat-relevant tables, the tables the
id enums name and the rewards, and cached on disk per version, so the download happens once
per game patch.

:meth:`GameData.load` is the only loader: troop counts and the id generator
read the same process-wide copy, so one process downloads the items once.
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import sys
import threading
import time
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, NamedTuple, TypeVar

from pydantic import ConfigDict, Field, JsonValue, PrivateAttr

from empire_core.enums import (
    AllianceRank,
    AllianceRight,
    BerimondFaction,
    BerimondLane,
    BerimondSpecialCampType,
    BoosterId,
    EquipmentSlot,
    HelpType,
    Kingdom,
    MessageType,
    MysteryBoxKey,
    Rareness,
    RerollType,
    UnitRole,
    WearerType,
)
from empire_core.exceptions import AmbiguousLookupError, GameDataNotLoadedError, NetworkError
from empire_core.protocol.base import EmpireModel
from empire_core.protocol.js import js_int, js_truthy

from . import cache, cdn
from .assets import AssetIndex
from .collectables import _KINDS_BY_XML_KEY, _XML_ADD_PREFIX, Collectable, is_package_column, is_reward_column
from .lenient import GameDataId
from .models import (
    READING_CACHE,
    AllianceBuffDef,
    AllianceBuffId,
    AttackSlotDef,
    CastleEffectValue,
    ConstructionItemDef,
    CurrencyDef,
    DaimyoCastleDef,
    DaimyoTownshipDef,
    DefaultCommanderDef,
    DefaultCommanderId,
    DungeonDefence,
    EffectCapDef,
    EffectCapId,
    EffectDef,
    EffectTypeDef,
    EffectValue,
    EquipmentEffectDef,
    EquipmentEffectValue,
    FortificationDef,
    GemDef,
    GeneralAbilityDef,
    GeneralAbilityEffectId,
    GeneralDef,
    GeneralSkillDef,
    GeneralSlotId,
    GlobalEffectDef,
    HorseStats,
    LaboratoryLevelDef,
    LeagueBracketDef,
    LegendarySkillDef,
    LevelBoosterDef,
    MonumentLevelDef,
    RaidBossDef,
    SceatSkillDef,
    SceatSkillTreeDef,
    SceatSkillTreeId,
    ToolCategoryDef,
    ToolStats,
    UnitStats,
    VipLevelDef,
    is_castle_effect_column,
)
from .table import Table
from .tables import (
    AchievementCondition,
    AchievementDef,
    AllianceCrestColorDef,
    AllianceCrestLayoutDef,
    AllianceInvasionCampDef,
    AllianceInvasionCampId,
    AllianceTowerEffectDef,
    BerimondInvasionCampDef,
    BerimondInvasionCampId,
    BerimondSpecialCampDef,
    BuildingDef,
    CitadelLevelDef,
    CitadelLevelId,
    CoatOfArmsSymbolDef,
    CoatOfArmsSymbolId,
    ConstructionItemRecipeDef,
    ConstructionItemRecipeId,
    CraftingQueueDef,
    CraftingQueueId,
    CraftingRecipeDef,
    CraftingRecipeId,
    DailyQuestDef,
    DaimyoContractDef,
    DaimyoContractId,
    DifficultyTypeDef,
    DonationItemDef,
    DonationItemId,
    DonationRewardSetId,
    DonationSettingDef,
    DonationSettingId,
    EquipmentGroupDef,
    EventDef,
    EventDifficultyDef,
    EventDifficultyId,
    FeastDef,
    FusionForgeDef,
    FusionSystemDef,
    GachaDef,
    GachaId,
    GemColorDef,
    GeneralRarityDef,
    GeneralsHubCharacterDef,
    HorizonScoringDef,
    HorizonScoringId,
    HorizonSettingDef,
    HorizonSettingId,
    InvasionCampDef,
    JudgementDef,
    LandmarkId,
    LeaderboardRewardDef,
    LeaderboardRewardId,
    LeaderboardRewardSetId,
    LeagueTypeEventDef,
    LeagueTypeEventId,
    LootBoxDef,
    LootBoxTypeDef,
    MineTypeId,
    OasisSettlementDef,
    OasisSettlementId,
    OasisTradeDef,
    OasisTradeId,
    OuterRealmsSettingDef,
    OuterRealmsSettingId,
    PackageDef,
    PackageId,
    PalaceFortressDef,
    PalaceFortressId,
    PartPayPriceDef,
    PartPayPriceId,
    PlayerNameChangeDef,
    PrebuiltCastleDef,
    PrivateVillageDef,
    QuestCondition,
    QuestDef,
    ResearchDef,
    RewardDef,
    RewardId,
    ScalingCampDef,
    ScalingCampId,
    SpecialServerPrebuiltCastleDef,
    StartResourcesDef,
    StartResourcesId,
    TitleDef,
    TrainingProgramDef,
    TrainingProgramId,
    TreasureMapDef,
    TreasureMapNodeDef,
    TreasureMapNodeId,
    WheelOfFortuneRewardSetDef,
    WheelOfFortuneRewardSetId,
    WheelOfFortuneWinClassDef,
    WheelOfFortuneWinClassId,
    is_cost_column,
    is_research_cost_column,
    row_id,
)
from .tables_alliance import (
    AllianceForgeLevelDef,
    AllianceGloryLevelDef,
    AllianceHelpRequestDef,
    AllianceRankDef,
    AllianceRightDef,
    AllianceTowerDef,
    AllianceTowerEffectActivationDef,
    AllianceTowerEffectActivationId,
    AllianceTowerId,
    AllianceTreasuryDonatableDef,
    AllianceTreasuryDonatableId,
    GrandTournamentQuestDef,
    GrandTournamentQuestId,
    HorizonDungeonDef,
    HorizonDungeonId,
    HorizonPhaseTriggerDef,
    HorizonPhaseTriggerId,
    HorizonRankRewardDef,
    HorizonRankRewardId,
    HorizonRewardSetId,
    is_glory_reward_column,
)
from .tables_castle import (
    CASTLE_MODELS,
    BuildingPositionDef,
    CatalystDef,
    ExpansionDef,
    ExpansionId,
    ForgeMinuteSkipDef,
    ForgeMinuteSkipId,
    FusionCostSequenceDef,
    FusionCostSequenceId,
    FusionShopDef,
    FusionShopId,
    KingdomDef,
    KingdomVillagesDef,
    LandmarkDef,
    MineTypeDef,
    OfficersSchoolCurrencyDef,
    OfficersSchoolCurrencyId,
    OfficersSchoolUnitPairDef,
    OfficersSchoolUnitPairId,
    PrebuiltCastleBuilding,
    ResourceDef,
    ResourceId,
    SlumLevelDef,
    WishingWellLevelDef,
)
from .tables_currency import (
    MINUTE_SKIPS,
    AlienRerollChanceDef,
    AlienRerollChanceId,
    CurrencyCapDef,
    CurrencyRarenessDef,
    CurrencyTypeDef,
    CurrencyTypeId,
    HiddenCurrencyDef,
    MessageRestrictionDef,
    MessageRestrictionId,
    MinuteSkipDef,
    RerollCostDef,
    RerollCostId,
)
from .tables_equipment import (
    EQUIPMENT_MODELS,
    EquipmentDef,
    EquipmentId,
    EquipmentRarenessDef,
    EquipmentSetDef,
    EquipmentSetId,
    GemLevelDef,
    RelicBlueprintDef,
    RelicBlueprintId,
    RelicCategoryDef,
    RelicCategoryId,
    RelicEffectDef,
    RelicEffectId,
    RelicEffectListDef,
    RelicEffectListId,
    RelicEnchanterDef,
    RelicPowerDistributionDef,
    RelicPowerRatingDef,
    RelicPowerRatingId,
    RelicTypeDef,
    RelicTypeId,
    WorldMapSkinDef,
    WorldMapSkinId,
    is_equipment_column,
    max_enchanter_level,
    star_rating,
)
from .tables_events import (
    AffluenceWheelRewardSetDef,
    AffluenceWheelRewardSetId,
    AffluenceWheelWinClassDef,
    AffluenceWheelWinClassId,
    ArtifactDef,
    ArtifactId,
    ArtifactLeagueDef,
    ArtifactLeagueId,
    CollectorEventOptionDef,
    CollectorEventOptionId,
    CollectorEventRewardDef,
    DisassemblingTombolaEntryDef,
    DisassemblingTombolaEntryId,
    DisassemblingTombolaId,
    DonationRewardDef,
    DonationRewardId,
    DonationTypeDef,
    DonationTypeId,
    EventDifficultyEffectDef,
    EventDifficultyEffectId,
    EventDifficultyScalingDef,
    EventSkinDef,
    EventSkinId,
    FortuneTellerClassDef,
    FortuneTellerClassId,
    GrandNobilityPrizeQuestDef,
    LootBoxDraw,
    LootBoxKeyTombolaEntryDef,
    LootBoxKeyTombolaEntryId,
    LootBoxTombolaEntryDef,
    LootBoxTombolaEntryId,
    PointEventQuestDef,
    PointEventTypeDef,
    PointEventTypeId,
    ScoreCondition,
)
from .tables_progress import (
    GeneralAbilityEffectDef,
    GeneralSkillTierDef,
    GeneralSkillTierId,
    GeneralSlotDef,
    GeneralXpItemDef,
    HighscoreBonusDef,
    HighscoreUnitReward,
    LevelUpDef,
    LevelUpPriceDef,
    LevelUpPriceId,
    MightRankDef,
    MightRankId,
    SceatSkillTierDef,
    SceatSkillTierId,
    is_single_effect_column,
)
from .tables_seasons import (
    DaimyoEndRewardDef,
    DaimyoEndRewardId,
    DivisionRoundDef,
    DivisionRoundId,
    IsleId,
    KingdomsLeagueEndRewardDef,
    KingdomsLeagueEndRewardId,
    KingdomsLeagueEventRewardDef,
    KingdomsLeagueEventRewardId,
    KingdomsLeagueMedalDef,
    KingdomsLeagueMedalId,
    KingdomsLeaguePromotionRewardDef,
    KingdomsLeaguePromotionRewardId,
    KingdomsLeagueRankDef,
    KingdomsLeagueRankId,
    KingdomsLeagueSettingDef,
    KingdomsLeagueSettingId,
    OuterRealmsDailyTaskRewardDef,
    OuterRealmsDailyTaskRewardId,
    OuterRealmsRankId,
    OuterRealmsRankPointsDef,
    OuterRealmsRankRewardDef,
    OuterRealmsRankRewardId,
    RaidBossLevelDef,
    RaidBossLevelId,
    RaidBossStageDef,
    RaidBossStageId,
    StormIslandsAllianceRewardDef,
    StormIslandsAllianceRewardId,
    StormIslandsPlayerRewardDef,
    StormIslandsPlayerRewardId,
    StormIsleDef,
)
from .tables_server import (
    BossDungeonDef,
    EquipmentDropDef,
    EquipmentDropId,
    EquipmentEffectStrengthDef,
    EquipmentEffectStrengthId,
    EquipmentSlotDef,
    EquipmentWearerDef,
    MainQuestDef,
    RelicLootOptionDef,
    RelicLootOptionId,
    ScalingToolPairId,
    ScalingToolPairingDef,
    ScalingUnitPairId,
    ScalingUnitPairingDef,
)

if TYPE_CHECKING:
    from .ids import (
        Achievement,
        AllianceCrestColor,
        AllianceCrestLayout,
        AllianceTowerEffect,
        BerimondSpecialCamp,
        Building,
        ConstructionItem,
        CurrencyId,
        DailyQuestId,
        DaimyoCastle,
        DaimyoTownship,
        DifficultyType,
        Effect,
        EffectType,
        EquipmentEffect,
        EquipmentGroup,
        Event,
        Feast,
        FusionForgeId,
        Gem,
        GemColor,
        General,
        GeneralAbility,
        GeneralRarity,
        GeneralsHubCharacter,
        GeneralSkill,
        GlobalEffect,
        Horse,
        Judgement,
        LeagueType,
        LegendarySkill,
        LootBox,
        LootBoxType,
        MainQuest,
        PrebuiltCastle,
        PrivateVillageType,
        QuestId,
        RaidBoss,
        Research,
        SceatSkill,
        Title,
        Tool,
        ToolCategoryId,
        TreasureMapId,
        Unit,
    )
    from .stacks import WodAmount

logger = logging.getLogger(__name__)

CACHE_FILENAME_TEMPLATE = "items_v{version}.trimmed.json"


_CACHED_MODELS = (
    EquipmentDropDef,
    EquipmentEffectStrengthDef,
    EquipmentSlotDef,
    EquipmentWearerDef,
    RelicLootOptionDef,
    BossDungeonDef,
    MainQuestDef,
    ScalingToolPairingDef,
    ScalingUnitPairingDef,
    UnitStats,
    Collectable,
    ToolStats,
    EffectDef,
    EffectTypeDef,
    EffectCapDef,
    EquipmentEffectDef,
    GemDef,
    FortificationDef,
    ConstructionItemDef,
    AllianceBuffDef,
    GlobalEffectDef,
    SceatSkillDef,
    SceatSkillTreeDef,
    GeneralSkillDef,
    DungeonDefence,
    ToolCategoryDef,
    DaimyoCastleDef,
    DaimyoTownshipDef,
    LeagueBracketDef,
    LegendarySkillDef,
    AttackSlotDef,
    HorseStats,
    DefaultCommanderDef,
    GeneralDef,
    GeneralAbilityDef,
    CurrencyDef,
    RaidBossDef,
    VipLevelDef,
    LevelBoosterDef,
    MonumentLevelDef,
    LaboratoryLevelDef,
    BuildingDef,
    ResearchDef,
    EventDef,
    LootBoxDef,
    LootBoxTypeDef,
    GeneralRarityDef,
    GeneralsHubCharacterDef,
    GemColorDef,
    EquipmentGroupDef,
    DifficultyTypeDef,
    QuestDef,
    DailyQuestDef,
    QuestCondition,
    TitleDef,
    ConstructionItemRecipeDef,
    ScalingCampDef,
    CoatOfArmsSymbolDef,
    PackageDef,
    PlayerNameChangeDef,
    PrebuiltCastleDef,
    SpecialServerPrebuiltCastleDef,
    StartResourcesDef,
    PrivateVillageDef,
    CraftingRecipeDef,
    CraftingQueueDef,
    FusionSystemDef,
    FusionForgeDef,
    JudgementDef,
    TreasureMapDef,
    TreasureMapNodeDef,
    PartPayPriceDef,
    DonationItemDef,
    DonationSettingDef,
    TrainingProgramDef,
    EventDifficultyDef,
    GachaDef,
    WheelOfFortuneRewardSetDef,
    WheelOfFortuneWinClassDef,
    OuterRealmsSettingDef,
    HorizonSettingDef,
    AllianceTowerEffectDef,
    FeastDef,
    OasisSettlementDef,
    OasisTradeDef,
    PalaceFortressDef,
    HorizonScoringDef,
    CitadelLevelDef,
    InvasionCampDef,
    BerimondInvasionCampDef,
    AllianceInvasionCampDef,
    BerimondSpecialCampDef,
    LeagueTypeEventDef,
    LeaderboardRewardDef,
    DaimyoContractDef,
    AchievementCondition,
    AchievementDef,
    AllianceCrestColorDef,
    AllianceCrestLayoutDef,
    RewardDef,
    EffectValue,
    EquipmentEffectValue,
    CastleEffectValue,
    *CASTLE_MODELS,
    AllianceRankDef,
    AllianceRightDef,
    AllianceGloryLevelDef,
    AllianceHelpRequestDef,
    GrandTournamentQuestDef,
    AllianceForgeLevelDef,
    AllianceTreasuryDonatableDef,
    AllianceTowerDef,
    AllianceTowerEffectActivationDef,
    HorizonDungeonDef,
    HorizonPhaseTriggerDef,
    HorizonRankRewardDef,
    GeneralSlotDef,
    GeneralSkillTierDef,
    GeneralXpItemDef,
    GeneralAbilityEffectDef,
    SceatSkillTierDef,
    LevelUpDef,
    LevelUpPriceDef,
    MightRankDef,
    HighscoreBonusDef,
    HighscoreUnitReward,
    CurrencyTypeDef,
    CurrencyCapDef,
    CurrencyRarenessDef,
    MinuteSkipDef,
    HiddenCurrencyDef,
    RerollCostDef,
    AlienRerollChanceDef,
    MessageRestrictionDef,
    OuterRealmsRankPointsDef,
    OuterRealmsRankRewardDef,
    OuterRealmsDailyTaskRewardDef,
    StormIsleDef,
    StormIslandsAllianceRewardDef,
    StormIslandsPlayerRewardDef,
    KingdomsLeagueSettingDef,
    KingdomsLeagueRankDef,
    KingdomsLeagueMedalDef,
    KingdomsLeagueEndRewardDef,
    KingdomsLeagueEventRewardDef,
    KingdomsLeaguePromotionRewardDef,
    DaimyoEndRewardDef,
    DivisionRoundDef,
    RaidBossLevelDef,
    RaidBossStageDef,
    *EQUIPMENT_MODELS,
    EventDifficultyScalingDef,
    EventDifficultyEffectDef,
    EventSkinDef,
    FortuneTellerClassDef,
    AffluenceWheelWinClassDef,
    AffluenceWheelRewardSetDef,
    CollectorEventOptionDef,
    CollectorEventRewardDef,
    DonationTypeDef,
    DonationRewardDef,
    ArtifactDef,
    ArtifactLeagueDef,
    PointEventTypeDef,
    PointEventQuestDef,
    GrandNobilityPrizeQuestDef,
    LootBoxTombolaEntryDef,
    LootBoxKeyTombolaEntryDef,
    DisassemblingTombolaEntryDef,
    ScoreCondition,
)
"""Every row model the cache stores; the fingerprint covers each one's fields."""


def _schema_fingerprint() -> str:
    """
    A short hash of every field the cache stores.

    The cache holds parsed models keyed by field name, so a model that gains a
    column reads back the old file with that column at its default - silently,
    and wrongly, and a changed default leaves the old default in the file.
    Fingerprinting the field names, aliases and defaults, GameData's own
    tables and how their rows are stored (each table as JSON text, decoded
    the first time it is read, under a digest), means any such change invalidates
    the cache instead. The aliases count because the lazily read tables keep only
    the columns they name, and the reward columns for the same reason: a ``rewards``
    row keeps only the columns :func:`is_reward_column` names.
    """
    tables = [
        f"GameData:{','.join(sorted(GameData.model_fields))}",
        f"tables:{sorted(_TABLES.items())}",
        f"reward_columns:{sorted(_KINDS_BY_XML_KEY)},{_XML_ADD_PREFIX}*",
        "table_rows:json-text,sha256",
    ]
    for model in _CACHED_MODELS:
        fields = ",".join(
            f"{name}={field.serialization_alias}={field.default!r}"
            for name, field in sorted(model.model_fields.items())
        )
        tables.append(f"{model.__name__}:{fields}")
    return hashlib.sha256(";".join(tables).encode()).hexdigest()[:12]


def _tables_digest(texts: Mapping[str, str]) -> str:
    """A hash of the cached tables' JSON text, so a table changed after it was written is caught on load."""
    digest = hashlib.sha256()
    for name in sorted(texts):
        digest.update(f"{name}\0{texts[name]}\0".encode())
    return digest.hexdigest()


def _is_tool(entry: dict[str, Any]) -> bool:
    """A ``units`` row with ``slotTypes`` is a tool, the others are units."""
    return bool(entry.get("slotTypes"))


def _is_unit(entry: dict[str, Any]) -> bool:
    return not _is_tool(entry)


class _TableRows:
    """
    Each lazily read table's rows by id. A table from the cache stays the JSON text it was
    written as until it is first read, so reading the cache costs no row building at all.
    """

    __slots__ = ("_lock", "_rows", "_text")

    def __init__(self, tables: Mapping[str, Mapping[int, dict[str, Any]] | str]) -> None:
        self._rows = {name: rows for name, rows in tables.items() if not isinstance(rows, str)}
        self._text = {name: text for name, text in tables.items() if isinstance(text, str)}
        self._lock = threading.Lock()

    def __getitem__(self, name: str) -> Mapping[int, dict[str, Any]]:
        with self._lock:
            text = self._text.pop(name, None)
            if text is not None:
                self._rows[name] = {int(key): row for key, row in json.loads(text).items()}
            return self._rows.get(name, {})

    def as_text(self) -> dict[str, str]:
        """Each table as JSON text, the way the cache stores it."""
        with self._lock:
            return {
                **{name: json.dumps(rows, separators=(",", ":")) for name, rows in self._rows.items()},
                **self._text,
            }

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, _TableRows):
            return NotImplemented
        names = {*self._rows, *self._text, *other._rows, *other._text}
        return all(self[name] == other[name] for name in names)

    __hash__ = None  # type: ignore[assignment]


class _TableSource(NamedTuple):
    """Where a lazily read table's rows come from."""

    items_table: str | tuple[str, ...]
    """The items table, or the names JavaScript's ``a || b`` picks from: the first whose value is truthy."""
    model: type[EmpireModel]
    id_field: str
    where: Callable[[dict[str, Any]], bool] | None = None
    """Keeps only the items rows it is true for, when the table is part of an items table."""
    reads: Callable[[str], bool] | None = None
    """The columns the model reads beyond its fields, for a row whose columns are not fixed."""
    key: Callable[[object], int] = row_id
    """How the client reads a row's id into the key it files the row under."""

    def __repr__(self) -> str:
        where = f" where {self.where.__name__}" if self.where else ""
        reads = f" reading {self.reads.__name__}" if self.reads else ""
        key = f" by {self.key.__name__}" if self.key is not row_id else ""
        table = self.items_table if isinstance(self.items_table, str) else " || ".join(self.items_table)
        return f"{table}:{self.model.__name__}.{self.id_field}{where}{reads}{key}"

    def entries(self, items_data: Mapping[str, Any]) -> object:
        """The items table's rows."""
        if isinstance(self.items_table, str):
            return items_data.get(self.items_table)
        *first, last = self.items_table
        return next((items_data[name] for name in first if js_truthy(items_data.get(name))), items_data.get(last))

    def rows(self, name: str, entries: object) -> dict[int, dict[str, Any]]:
        """
        The table's rows by id, each trimmed to the columns the model reads (and those ``reads`` names).

        A row whose id is missing or not a number is left out; of two rows with one id, the last is kept,
        as the client's tables keep it. Either is warned once per table.
        """
        fields = self.model.model_fields
        columns = {field.serialization_alias or name for name, field in fields.items()}
        id_column = fields[self.id_field].serialization_alias or self.id_field
        rows: dict[int, dict[str, Any]] = {}
        without_id: list[object] = []
        replaced: list[int] = []
        for entry in entries if isinstance(entries, list) else ():
            if not isinstance(entry, dict):
                # a non-row reads as an empty row: counted once, by the table an empty row belongs to
                if self.where is None or self.where({}):
                    without_id.append(entry)
                continue
            if self.where is not None and not self.where(entry):
                continue
            try:
                key = self.key(entry.get(id_column))
            except ValueError:
                without_id.append(entry.get(id_column))
                continue
            if key in rows:
                replaced.append(key)
            rows[key] = {
                column: value
                for column, value in entry.items()
                if column in columns or (self.reads is not None and self.reads(column))
            }
        if without_id:
            logger.warning(
                "%s: left out %d rows without a numeric %s (%s)",
                name,
                len(without_id),
                id_column,
                ", ".join(repr(value) for value in without_id[:5]),
            )
        if replaced:
            logger.warning(
                "%s: %d ids have more than one row, the last is kept: %s",
                name,
                len(replaced),
                ", ".join(map(str, sorted(set(replaced))[:10])),
            )
        return rows


_TABLES: dict[str, _TableSource] = {
    "equipment_drops": _TableSource("equipment_drops", EquipmentDropDef, "drop_id"),
    "equipment_effect_strengths": _TableSource("equipment_effectstrengths", EquipmentEffectStrengthDef, "strength_id"),
    "equipment_wearers": _TableSource("equipment_wearers", EquipmentWearerDef, "wearer"),
    "equipment_slots": _TableSource("equipment_slots", EquipmentSlotDef, "slot"),
    "relic_loot_options": _TableSource("relicLootOptions", RelicLootOptionDef, "option_id"),
    "boss_dungeons": _TableSource("bossdungeons", BossDungeonDef, "kingdom"),
    "main_quests": _TableSource("mainquests", MainQuestDef, "main_quest_id"),
    "scaling_unit_pairings": _TableSource("eventAutoScalingUnitPairings", ScalingUnitPairingDef, "unit_pair_id"),
    "scaling_tool_pairings": _TableSource("eventAutoScalingToolPairings", ScalingToolPairingDef, "tool_pair_id"),
    "units": _TableSource("units", UnitStats, "wod_id", _is_unit),
    "tools": _TableSource("units", ToolStats, "wod_id", _is_tool),
    "effects": _TableSource("effects", EffectDef, "effect_id"),
    "effect_types": _TableSource("effecttypes", EffectTypeDef, "effect_type_id"),
    "construction_items": _TableSource(
        "constructionItems", ConstructionItemDef, "construction_item_id", reads=is_castle_effect_column
    ),
    "global_effects": _TableSource("globalEffects", GlobalEffectDef, "global_effect_id"),
    "general_skills": _TableSource("generalSkills", GeneralSkillDef, "skill_id"),
    "legendary_skills": _TableSource("legendskills", LegendarySkillDef, "skill_id"),
    "generals": _TableSource("generals", GeneralDef, "general_id"),
    "general_abilities": _TableSource("generalAbilities", GeneralAbilityDef, "ability_id"),
    "general_rarities": _TableSource("generalRarities", GeneralRarityDef, "rarity_id"),
    "generals_hub_characters": _TableSource("characters", GeneralsHubCharacterDef, "character_id"),
    "currencies": _TableSource("currencies", CurrencyDef, "currency_id"),
    "raid_bosses": _TableSource("raidBosses", RaidBossDef, "raid_boss_id"),
    "buildings": _TableSource("buildings", BuildingDef, "building_id"),
    "researches": _TableSource("researches", ResearchDef, "research_id", reads=is_research_cost_column),
    "events": _TableSource("events", EventDef, "event_id"),
    "loot_boxes": _TableSource("lootBoxes", LootBoxDef, "loot_box_id"),
    "loot_box_types": _TableSource("lootBoxTypes", LootBoxTypeDef, "loot_box_type_id"),
    "equipment_groups": _TableSource("equipment_groups", EquipmentGroupDef, "group_id"),
    "difficulty_types": _TableSource("eventAutoScalingDifficultyTypes", DifficultyTypeDef, "difficulty_type_id"),
    "quests": _TableSource("quests", QuestDef, "quest_id"),
    "daily_quests": _TableSource("dailyactivities", DailyQuestDef, "quest_id"),
    "titles": _TableSource("titles", TitleDef, "title_id"),
    "gems": _TableSource("gems", GemDef, "gem_id"),
    "gem_colors": _TableSource("gemColors", GemColorDef, "color_id"),
    "sceat_skills": _TableSource("sceatSkills", SceatSkillDef, "skill_id"),
    "sceat_skill_trees": _TableSource("sceatSkillTrees", SceatSkillTreeDef, "skill_tree_id"),
    "feasts": _TableSource("feasts", FeastDef, "feast_id"),
    "horses": _TableSource("horses", HorseStats, "wod_id"),
    "achievements": _TableSource("achievements", AchievementDef, "achievement_id"),
    "alliance_crest_colors": _TableSource("allianceCoatColors", AllianceCrestColorDef, "color_id"),
    "alliance_crest_layouts": _TableSource("allianceCoatLayouts", AllianceCrestLayoutDef, "layout_id"),
    "construction_item_recipes": _TableSource("constructionItemRecipes", ConstructionItemRecipeDef, "recipe_id"),
    "scaling_camps": _TableSource("eventAutoScalingCamps", ScalingCampDef, "scaling_camp_id"),
    "coat_of_arms_symbols": _TableSource("crestsymbols", CoatOfArmsSymbolDef, "symbol_id"),
    "packages": _TableSource("packages", PackageDef, "package_id", reads=is_package_column),
    "player_name_changes": _TableSource("playerNameChanges", PlayerNameChangeDef, "name_change_id"),
    "prebuilt_castles": _TableSource("prebuiltcastles", PrebuiltCastleDef, "prebuilt_castle_id", reads=is_cost_column),
    "outer_realms_prebuilt_castles": _TableSource(
        "tempServerPreBuiltCastles", SpecialServerPrebuiltCastleDef, "prebuilt_castle_id", reads=is_cost_column
    ),
    "horizon_prebuilt_castles": _TableSource(
        "allianceBattleGroundPreBuiltCastles",
        SpecialServerPrebuiltCastleDef,
        "prebuilt_castle_id",
        reads=is_cost_column,
    ),
    "storm_islands_prebuilt_castles": _TableSource(
        "islandPreBuiltCastles", SpecialServerPrebuiltCastleDef, "prebuilt_castle_id", reads=is_cost_column
    ),
    "start_resources": _TableSource("startResources", StartResourcesDef, "start_resources_id", reads=is_reward_column),
    "private_villages": _TableSource("privateVillages", PrivateVillageDef, "village_type_id"),
    "crafting_recipes": _TableSource("craftingRecipes", CraftingRecipeDef, "recipe_id", reads=is_cost_column),
    "crafting_queues": _TableSource("craftingQueues", CraftingQueueDef, "queue_id"),
    "fusion_systems": _TableSource("fusionSystems", FusionSystemDef, "forge_id"),
    "fusion_forges": _TableSource("fusionForges", FusionForgeDef, "forge_id"),
    "judgements": _TableSource("judgements", JudgementDef, "judgement_id"),
    "rewards": _TableSource("rewards", RewardDef, "reward_id", reads=is_reward_column),
    "daimyo_castle_contracts": _TableSource("daimyoCastleAllianceContracts", DaimyoContractDef, "contract_id"),
    "daimyo_township_contracts": _TableSource("daimyoTownshipAllianceContracts", DaimyoContractDef, "contract_id"),
    "treasure_maps": _TableSource("tmaps", TreasureMapDef, "map_id"),
    "treasure_map_nodes": _TableSource("tmapnodes", TreasureMapNodeDef, "node_id"),
    "part_pay_prices": _TableSource("partpayprices", PartPayPriceDef, "part_price_id", reads=is_reward_column),
    "donation_items": _TableSource("donationItems", DonationItemDef, "donation_item_id"),
    "donation_settings": _TableSource("donationSettings", DonationSettingDef, "setting_id"),
    "training_programs": _TableSource("officersSchoolEffects", TrainingProgramDef, "program_id"),
    "event_difficulties": _TableSource("eventAutoScalingDifficulties", EventDifficultyDef, "difficulty_id"),
    "gachas": _TableSource("gachaEvents", GachaDef, "gacha_id"),
    "wheel_of_fortune_reward_sets": _TableSource("luckywheelrewardsets", WheelOfFortuneRewardSetDef, "reward_set_id"),
    "wheel_of_fortune_win_classes": _TableSource("luckywheelclasses", WheelOfFortuneWinClassDef, "win_class_id"),
    "outer_realms_settings": _TableSource("tempServerSettings", OuterRealmsSettingDef, "setting_id"),
    "horizon_settings": _TableSource("allianceBattleGroundSettings", HorizonSettingDef, "setting_id"),
    "alliance_tower_effects": _TableSource("allianceTowerEffects", AllianceTowerEffectDef, "tower_effect_id"),
    "oasis_settlements": _TableSource("tradingCamps", OasisSettlementDef, "settlement_id"),
    "oasis_trades": _TableSource(("Trades", "trades"), OasisTradeDef, "trade_id", reads=is_cost_column),
    "palace_fortresses": _TableSource("resourceCamps", PalaceFortressDef, "fortress_id"),
    "horizon_scorings": _TableSource("allianceBattleGroundScorings", HorizonScoringDef, "scoring_id"),
    "citadel_levels": _TableSource("allianceCitadels", CitadelLevelDef, "citadel_level_id", reads=is_cost_column),
    "nomad_camps": _TableSource("nomadCamps", InvasionCampDef, "count_victory"),
    "samurai_camps": _TableSource("samuraiCamps", InvasionCampDef, "count_victory"),
    "berimond_invasion_camps": _TableSource("factioninvasioncamps", BerimondInvasionCampDef, "camp_id"),
    "alliance_invasion_camps": _TableSource("allianceInvasionCamps", AllianceInvasionCampDef, "camp_id"),
    "equipment_effects": _TableSource("equipment_effects", EquipmentEffectDef, "equipment_effect_id"),
    "daimyo_castles": _TableSource("daimyoCastles", DaimyoCastleDef, "camp_id"),
    "daimyo_townships": _TableSource("daimyoTownships", DaimyoTownshipDef, "camp_id"),
    "berimond_special_camps": _TableSource("specialcamps", BerimondSpecialCampDef, "special_camp_id"),
    "league_type_events": _TableSource("leaguetypeevents", LeagueTypeEventDef, "league_type_event_id"),
    "leaderboard_rewards": _TableSource("leaderboardRewards", LeaderboardRewardDef, "leaderboard_reward_id"),
    "kingdoms": _TableSource("kingdoms", KingdomDef, "kingdom_id"),
    "kingdom_villages": _TableSource("villages", KingdomVillagesDef, "kingdom_id"),
    "expansions": _TableSource("expansions", ExpansionDef, "expansion_id", reads=is_cost_column),
    "resources": _TableSource("resources", ResourceDef, "resource_id"),
    "mine_types": _TableSource("mineTypes", MineTypeDef, "mine_type_id"),
    "landmarks": _TableSource("landmarks", LandmarkDef, "landmark_id"),
    "wishing_well_levels": _TableSource("wishingwells", WishingWellLevelDef, "level"),
    "catalysts": _TableSource("catalysts", CatalystDef, "currency_id"),
    "forge_minute_skips": _TableSource("forgeMinuteSkips", ForgeMinuteSkipDef, "minute_skip_id"),
    "fusion_cost_sequences": _TableSource("fusionCostSequences", FusionCostSequenceDef, "sequence_id"),
    "fusion_shops": _TableSource("fusionShops", FusionShopDef, "shop_id"),
    "officers_school_currencies": _TableSource(
        "officersSchoolCurrencies", OfficersSchoolCurrencyDef, "officers_school_currency_id"
    ),
    "officers_school_unit_pairs": _TableSource("officersSchoolUnitPairs", OfficersSchoolUnitPairDef, "pair_id"),
    "alliance_ranks": _TableSource("allianceranks", AllianceRankDef, "rank"),
    "alliance_rights": _TableSource("alliancerankrights", AllianceRightDef, "right"),
    "alliance_glory_levels": _TableSource(
        "alliancefameranks", AllianceGloryLevelDef, "level", reads=is_glory_reward_column
    ),
    "alliance_help_requests": _TableSource("alliancehelprequests", AllianceHelpRequestDef, "help_type"),
    "grand_tournament_quests": _TableSource("allianceQuests", GrandTournamentQuestDef, "quest_id"),
    "alliance_forge_levels": _TableSource("allianceForges", AllianceForgeLevelDef, "level"),
    "alliance_treasury_donatables": _TableSource(
        "allianceFundsDonatables", AllianceTreasuryDonatableDef, "donatable_id"
    ),
    "alliance_towers": _TableSource("allianceTowers", AllianceTowerDef, "tower_id"),
    "alliance_tower_effect_activations": _TableSource(
        "allianceTowerEffectsActivations", AllianceTowerEffectActivationDef, "activation_id"
    ),
    "horizon_dungeons": _TableSource("allianceBattleGroundDungeons", HorizonDungeonDef, "dungeon_id"),
    "horizon_phase_triggers": _TableSource(
        "allianceBattleGroundPhaseTriggers", HorizonPhaseTriggerDef, "phase_trigger_id"
    ),
    "horizon_rank_rewards": _TableSource("allianceBattleGroundRankRewards", HorizonRankRewardDef, "rank_reward_id"),
    "general_slots": _TableSource("generalSlots", GeneralSlotDef, "slot_id"),
    "general_skill_tiers": _TableSource("generalSkillTiers", GeneralSkillTierDef, "tier_id"),
    "general_xp_items": _TableSource("generalXpItems", GeneralXpItemDef, "currency_id"),
    "general_ability_effects": _TableSource(
        "generalAbilityEffects", GeneralAbilityEffectDef, "ability_effect_id", reads=is_single_effect_column
    ),
    "sceat_skill_tiers": _TableSource("sceatSkillTiers", SceatSkillTierDef, "tier_id"),
    "level_up_prices": _TableSource("levelUpPrices", LevelUpPriceDef, "level_up_price_id"),
    "might_ranks": _TableSource("mightranks", MightRankDef, "might_rank_id"),
    "currency_types": _TableSource("currencyTypes", CurrencyTypeDef, "type_id"),
    "currency_caps": _TableSource("currencyCaps", CurrencyCapDef, "currency_id"),
    "currency_rarenesses": _TableSource("currencyRarenesses", CurrencyRarenessDef, "currency_id"),
    "minute_skips": _TableSource("currencyMinutesSkipValues", MinuteSkipDef, "currency_id"),
    "hidden_currencies": _TableSource("currencyHiddenLists", HiddenCurrencyDef, "currency_id"),
    "reroll_costs": _TableSource("rerollCosts", RerollCostDef, "reroll_cost_id", reads=is_cost_column),
    "alien_reroll_chances": _TableSource("alienRerollChances", AlienRerollChanceDef, "chance_id"),
    "message_restrictions": _TableSource("messageRestrictions", MessageRestrictionDef, "restriction_id"),
    "outer_realms_rank_points": _TableSource("tempServerRankPoints", OuterRealmsRankPointsDef, "rank_id"),
    "outer_realms_rank_rewards": _TableSource("tempServerRankRewards", OuterRealmsRankRewardDef, "rank_reward_id"),
    "outer_realms_daily_task_rewards": _TableSource(
        "tempServerDailyTaskRewards", OuterRealmsDailyTaskRewardDef, "daily_task_reward_id"
    ),
    "storm_isles": _TableSource("isles", StormIsleDef, "isle_id"),
    "storm_islands_alliance_rewards": _TableSource(
        "islandrewardranks", StormIslandsAllianceRewardDef, "alliance_reward_id"
    ),
    "storm_islands_player_rewards": _TableSource(
        "islandPlayerRewards", StormIslandsPlayerRewardDef, "player_reward_id"
    ),
    "kingdoms_league_settings": _TableSource("seasonSettings", KingdomsLeagueSettingDef, "setting_id"),
    "kingdoms_league_ranks": _TableSource("seasonRanks", KingdomsLeagueRankDef, "rank_id"),
    "kingdoms_league_medals": _TableSource("seasonMedals", KingdomsLeagueMedalDef, "medal_id"),
    "kingdoms_league_end_rewards": _TableSource("seasonEndRewards", KingdomsLeagueEndRewardDef, "end_reward_id"),
    "kingdoms_league_event_rewards": _TableSource(
        "seasonEventRewards", KingdomsLeagueEventRewardDef, "event_reward_id"
    ),
    "kingdoms_league_promotion_rewards": _TableSource(
        "seasonPromotionRewards", KingdomsLeaguePromotionRewardDef, "promotion_reward_id"
    ),
    "daimyo_end_rewards": _TableSource("daimyoEndRewards", DaimyoEndRewardDef, "end_reward_id"),
    "division_rounds": _TableSource("divisionRounds", DivisionRoundDef, "division_round_id"),
    "raid_boss_levels": _TableSource("raidBossLevels", RaidBossLevelDef, "raid_boss_level_id"),
    "raid_boss_stages": _TableSource("raidBossStages", RaidBossStageDef, "raid_boss_stage_id"),
    "effect_caps": _TableSource("effectCaps", EffectCapDef, "cap_id"),
    "alliance_buffs": _TableSource("alliancebuffs", AllianceBuffDef, "alliance_buff_id", reads=is_cost_column),
    "attack_slots": _TableSource("attackSetupSlots", AttackSlotDef, "slot_id", reads=is_cost_column),
    "default_commanders": _TableSource("lords", DefaultCommanderDef, "commander_id", key=js_int),
    "monument_levels": _TableSource("monuments", MonumentLevelDef, "level"),
    "equipments": _TableSource("equipments", EquipmentDef, "equipment_id", reads=is_equipment_column),
    "equipment_rarenesses": _TableSource("equipment_rarenesses", EquipmentRarenessDef, "rareness_id"),
    "gem_levels": _TableSource("gemlevels", GemLevelDef, "level"),
    "world_map_skins": _TableSource("worldmapskins", WorldMapSkinDef, "skin_id"),
    "relic_types": _TableSource("relicTypes", RelicTypeDef, "relic_type_id"),
    "relic_categories": _TableSource("relicCategories", RelicCategoryDef, "relic_category_id"),
    "relic_effects": _TableSource("relicEffects", RelicEffectDef, "relic_effect_id"),
    "relic_effect_lists": _TableSource("relicEffectLists", RelicEffectListDef, "relic_effect_list_id"),
    "relic_blueprints": _TableSource("relicBluePrints", RelicBlueprintDef, "blueprint_id"),
    "relic_power_ratings": _TableSource("relicEffectPowerRatings", RelicPowerRatingDef, "rating_id"),
    "relic_power_distributions": _TableSource("relicPowerDistributions", RelicPowerDistributionDef, "power"),
    "relic_enchanter_levels": _TableSource("relicEnchanters", RelicEnchanterDef, "level"),
    "event_difficulty_scalings": _TableSource("eventAutoScalings", EventDifficultyScalingDef, "difficulty_id"),
    "event_difficulty_effects": _TableSource("eventAutoScalingLordEffects", EventDifficultyEffectDef, "effect_row_id"),
    "event_skins": _TableSource("eventSkins", EventSkinDef, "skin_id"),
    "fortune_teller_classes": _TableSource("fortuneTellerClasses", FortuneTellerClassDef, "class_id"),
    "affluence_wheel_win_classes": _TableSource("saleDaysLuckyWheelClasses", AffluenceWheelWinClassDef, "win_class_id"),
    "affluence_wheel_reward_sets": _TableSource(
        "saleDaysLuckyWheelRewardSets", AffluenceWheelRewardSetDef, "reward_set_id"
    ),
    "collector_event_options": _TableSource("collectorEventOptions", CollectorEventOptionDef, "option_id"),
    "donation_types": _TableSource("donationTypes", DonationTypeDef, "donation_type_id"),
    "donation_rewards": _TableSource("donationRewards", DonationRewardDef, "donation_reward_id"),
    "artifacts": _TableSource("artifacts", ArtifactDef, "artifact_id"),
    "artifact_leagues": _TableSource("artifactsLeagues", ArtifactLeagueDef, "league_id"),
    "point_event_types": _TableSource("pointeventtypes", PointEventTypeDef, "point_event_type_id"),
    "loot_box_tombolas": _TableSource("lootBoxTombolas", LootBoxTombolaEntryDef, "entry_id"),
    "loot_box_key_tombolas": _TableSource("lootBoxKeyTombolas", LootBoxKeyTombolaEntryDef, "entry_id"),
    "disassembling_tombolas": _TableSource(
        "constructionItemDisassemblingTombolas", DisassemblingTombolaEntryDef, "entry_id"
    ),
}
"""The GameData tables read lazily, by attribute name: each a :class:`Table` built from these rows."""


RAW_TABLES = (
    "bossdungeons",
    "eventAutoScalingUnitPairings",
    "eventAutoScalingToolPairings",
    "mainquests",
)
"""
Tables kept verbatim. The client parses no ``bossdungeons``, pairing or ``mainquests`` rows, so their
meaning is the server's.
"""

R = TypeVar("R", bound=EmpireModel)


_warned_versions: set[str] = set()
_warned_unsorted: set[object] = set()

_load_lock = threading.Lock()
_loaded: GameData | None = None
_failed_at: float | None = None
"""``time.monotonic()`` of the last failed CDN fetch, None after a success."""


def _check_ids_version(version: str) -> None:
    """Log once per version when the loaded items differ from the ones the id enums came from."""
    from .ids import ITEMS_VERSION

    if version == ITEMS_VERSION or version in _warned_versions:
        return
    _warned_versions.add(version)
    logger.warning(
        f"Loaded items v{version}, but empire_core.gamedata.ids was generated from v{ITEMS_VERSION}; "
        "ids added since may be missing: use the GameData lookups for those, or update empire_core."
    )


def _rows(entries: object, model: type[R], context: dict[str, Any] | None = None) -> list[R]:
    """Validate a table, skipping rows that do not fit rather than failing."""
    parsed: list[R] = []
    skipped = 0
    if not isinstance(entries, list):
        return parsed
    for entry in entries:
        if not isinstance(entry, dict):
            skipped += 1
            continue
        try:
            parsed.append(model.model_validate(entry, context=context))
        except ValueError:
            skipped += 1
    if skipped:
        logger.warning(f"Skipped {skipped} unparseable {model.__name__} rows")
    return parsed


def _single(what: str, matches: list[R], id_of: Callable[[R], int]) -> R | None:
    """The one match, None for none, and an error naming every id for several."""
    if len(matches) > 1:
        raise AmbiguousLookupError(what, sorted(id_of(r) for r in matches))
    return matches[0] if matches else None


L = TypeVar("L", MonumentLevelDef, LaboratoryLevelDef)


def _level_reached(points: int, levels: Mapping[int, L]) -> L | None:
    """The client's walk up a landmark's levels; an unreadable required points stops it, as NaN does."""
    level = 1
    while (row := levels.get(level)) is not None and row.required_points is not None and points >= row.required_points:
        level += 1
    return levels.get(level - 1)


class GameData(EmpireModel):
    """
    The combat-relevant tables for one items version.

    Load it explicitly:

        data = GameData.load()
        data.units[Unit.MEAD_RANGER_L6].range_attack
        data.buildings[Building.KEEP_L1].might_value
        data.general("Toril").general_id

    The tables the id enums name are keyed by their enum: a row whose id the enum
    lacks (items newer than the enums) is keyed by its plain int, and as the
    enums are IntEnums, a plain id from a packet indexes every table.

    The tables keyed by an id enum or an id type (``RewardId``, ``PackageId``, ``TreasureMapNodeId``, ...) are
    read-only :class:`~empire_core.gamedata.table.Table` mappings that validate a row the first time it is read,
    so loading costs no validation for them.
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(extra="ignore")

    version: str
    schema_fingerprint: str = ""
    """Hash of the table fields, so a cache from older tables is not reused."""

    equipment_sets: dict[EquipmentSetId, EquipmentSetDef] = Field(default_factory=dict)
    """The equipment sets and their bonuses, by set id."""
    fortifications: dict[GameDataId["Building"], FortificationDef] = Field(default_factory=dict)
    tool_categories: dict[GameDataId["ToolCategoryId"], ToolCategoryDef] = Field(default_factory=dict)
    vip_levels: list[VipLevelDef] = Field(default_factory=list)
    """
    Every VIP level row (``viplevels``), sorted by level and in the order listed within one level;
    :meth:`vip_level` finds the one VIP points reach.

    Client: ``CastleVIPData.parseVIPLevels`` (split.js line 245583) sorts them with ``sortVIPLevelByAscendingID``
    """
    level_boosters: list[LevelBoosterDef] = Field(default_factory=list)
    """The King's Market boosters bought in levels, a row per booster and level, in the order listed."""
    laboratory_levels: list[LaboratoryLevelDef] = Field(default_factory=list)
    """The laboratory levels of every kingdom, in the order listed."""
    dungeons: list[DungeonDefence] = Field(default_factory=list)
    league_brackets: list[LeagueBracketDef] = Field(default_factory=list)
    slums: list[SlumLevelDef] = Field(default_factory=list)
    """Every kingdom's slum levels, in the order listed; :meth:`slum` finds one."""
    building_positions: list[BuildingPositionDef] = Field(default_factory=list)
    """The buildings the prebuilt castles come with; :meth:`prebuilt_castle_buildings` lists a castle's."""
    level_ups: list[LevelUpDef] = Field(default_factory=list)
    """The level-up rewards (``levelups``), in the order listed; :meth:`level_up` finds a level's."""
    highscore_bonuses: list[HighscoreBonusDef] = Field(default_factory=list)
    """The weekly honour rewards (``highscoreboni``), in the order listed; :meth:`highscore_bonus` finds a rank's."""
    collector_event_rewards: list[CollectorEventRewardDef] = Field(default_factory=list)
    """The collector event's reward steps (``collectorEventRewards``), in the order listed;
    :meth:`collector_event_reward_steps` lists a run's."""
    point_event_quests: list[PointEventQuestDef] = Field(default_factory=list)
    """The point events' scoring (``pointeventquests``), in the order listed; :meth:`point_event_quest` finds an
    event's."""
    grand_nobility_prize_quests: list[GrandNobilityPrizeQuestDef] = Field(default_factory=list)
    """The Grand Nobility Prize's scoring (``longtermpointeventquests``), in the order listed;
    :meth:`grand_nobility_prize_conditions` groups a league's."""
    raw_tables: dict[str, list[JsonValue]] = Field(
        default_factory=dict,
        description="Original JSON for the four server-defined tables in RAW_TABLES. "
        "The client has no parser for these rows. Typed views are indexed on first access.",
    )
    _table_rows: _TableRows = PrivateAttr(default_factory=lambda: _TableRows({}))

    def _table(self, name: str, context: dict[str, Any] | None = None) -> Table[Any, Any]:
        source = _TABLES[name]
        # Keep server-defined rows just once in the cache, including columns new to this release.
        rows = (
            source.rows(name, source.entries(self.raw_tables))
            if source.items_table in RAW_TABLES
            else self._table_rows[name]
        )
        return Table(source.model, source.id_field, rows, name=name, context=context)

    @cached_property
    def boss_dungeons(self) -> Table[GameDataId[Kingdom], BossDungeonDef]:
        """Boss dungeon loot and timers by kingdom."""
        return self._table("boss_dungeons")

    @cached_property
    def main_quests(self) -> Table[GameDataId["MainQuest"], MainQuestDef]:
        """The quest book's chapters by MainQuest."""
        return self._table("main_quests")

    @cached_property
    def scaling_unit_pairings(self) -> Table[ScalingUnitPairId, ScalingUnitPairingDef]:
        """Unit mappings by pairing id, with event and difficulty range."""
        return self._table("scaling_unit_pairings")

    @cached_property
    def scaling_tool_pairings(self) -> Table[ScalingToolPairId, ScalingToolPairingDef]:
        """Tool mappings by pairing id, with event and difficulty range."""
        return self._table("scaling_tool_pairings")

    @cached_property
    def units(self) -> Table[GameDataId["Unit"], UnitStats]:
        """Combat units by ``Unit``: the ``units`` rows without ``slotTypes``."""
        return self._table("units")

    @cached_property
    def tools(self) -> Table[GameDataId["Tool"], ToolStats]:
        """Siege and defence tools by ``Tool``: the ``units`` rows with ``slotTypes``."""
        return self._table("tools")

    @cached_property
    def effects(self) -> Table[GameDataId["Effect"], EffectDef]:
        """Effects by ``Effect``."""
        return self._table("effects")

    @cached_property
    def effect_types(self) -> Table[GameDataId["EffectType"], EffectTypeDef]:
        """Effect types by ``EffectType``."""
        return self._table("effect_types")

    @cached_property
    def construction_items(self) -> Table[GameDataId["ConstructionItem"], ConstructionItemDef]:
        """Construction items by ``ConstructionItem``."""
        return self._table("construction_items")

    @cached_property
    def global_effects(self) -> Table[GameDataId["GlobalEffect"], GlobalEffectDef]:
        """Global effects by ``GlobalEffect``."""
        return self._table("global_effects")

    @cached_property
    def general_skills(self) -> Table[GameDataId["GeneralSkill"], GeneralSkillDef]:
        """General skill levels by ``GeneralSkill``."""
        return self._table("general_skills")

    @cached_property
    def legendary_skills(self) -> Table[GameDataId["LegendarySkill"], LegendarySkillDef]:
        """Legendary skill levels by ``LegendarySkill``."""
        return self._table("legendary_skills")

    @cached_property
    def generals(self) -> Table[GameDataId["General"], GeneralDef]:
        """Generals by ``General``."""
        return self._table("generals")

    @cached_property
    def general_abilities(self) -> Table[GameDataId["GeneralAbility"], GeneralAbilityDef]:
        """General ability levels by ``GeneralAbility``."""
        return self._table("general_abilities")

    @cached_property
    def gem_colors(self) -> Table[GameDataId["GemColor"], GemColorDef]:
        """Gem colours by ``GemColor``."""
        return self._table("gem_colors")

    @cached_property
    def general_rarities(self) -> Table[GameDataId["GeneralRarity"], GeneralRarityDef]:
        """General rarities by ``GeneralRarity``, with what unlocking and stars cost."""
        return self._table("general_rarities")

    @cached_property
    def generals_hub_characters(self) -> Table[GameDataId["GeneralsHubCharacter"], GeneralsHubCharacterDef]:
        """The generals hub's characters by ``GeneralsHubCharacter``."""
        return self._table("generals_hub_characters")

    @cached_property
    def currencies(self) -> Table[GameDataId["CurrencyId"], CurrencyDef]:
        """Currencies by ``CurrencyId``; coins and rubies are not in it."""
        return self._table("currencies")

    @cached_property
    def raid_bosses(self) -> Table[GameDataId["RaidBoss"], RaidBossDef]:
        """Alliance raid bosses by ``RaidBoss``."""
        return self._table("raid_bosses")

    @cached_property
    def buildings(self) -> Table[GameDataId["Building"], BuildingDef]:
        """Buildings, towers, gates, moats and decorations by ``Building``."""
        return self._table("buildings")

    @cached_property
    def researches(self) -> Table[GameDataId["Research"], ResearchDef]:
        """Research levels by ``Research``, each with what it costs."""
        currency_ids = {row.name: row.currency_id for row in self.currencies.values()}
        return self._table("researches", context={"currency_ids": currency_ids})

    @cached_property
    def events(self) -> Table[GameDataId["Event"], EventDef]:
        """Events by ``Event``."""
        return self._table("events")

    @cached_property
    def loot_boxes(self) -> Table[GameDataId["LootBox"], LootBoxDef]:
        """Loot boxes by ``LootBox``."""
        return self._table("loot_boxes")

    @cached_property
    def loot_box_types(self) -> Table[GameDataId["LootBoxType"], LootBoxTypeDef]:
        """Loot box types by ``LootBoxType``."""
        return self._table("loot_box_types")

    @cached_property
    def equipment_groups(self) -> Table[GameDataId["EquipmentGroup"], EquipmentGroupDef]:
        """Equipment item groups by ``EquipmentGroup``."""
        return self._table("equipment_groups")

    @cached_property
    def difficulty_types(self) -> Table[GameDataId["DifficultyType"], DifficultyTypeDef]:
        """Event difficulty types by ``DifficultyType``."""
        return self._table("difficulty_types")

    @cached_property
    def quests(self) -> Table[GameDataId["QuestId"], QuestDef]:
        """Quests by ``QuestId``."""
        return self._table("quests")

    @cached_property
    def daily_quests(self) -> Table[GameDataId["DailyQuestId"], DailyQuestDef]:
        """Daily quests by ``DailyQuestId``."""
        return self._table("daily_quests")

    @cached_property
    def titles(self) -> Table[GameDataId["Title"], TitleDef]:
        """Titles by ``Title``."""
        return self._table("titles")

    @cached_property
    def gems(self) -> Table[GameDataId["Gem"], GemDef]:
        """Gems by ``Gem``."""
        return self._table("gems")

    @cached_property
    def sceat_skills(self) -> Table[GameDataId["SceatSkill"], SceatSkillDef]:
        """Sceat skill levels by ``SceatSkill``."""
        return self._table("sceat_skills")

    @cached_property
    def sceat_skill_trees(self) -> Table[SceatSkillTreeId, SceatSkillTreeDef]:
        """Sceat skill trees by id, with the Hall of Legends tab each shows in."""
        return self._table("sceat_skill_trees")

    @cached_property
    def feasts(self) -> Table[GameDataId["Feast"], FeastDef]:
        """Feasts by ``Feast``: their price, recruitment speed bonus, duration and levels."""
        return self._table("feasts")

    @cached_property
    def horses(self) -> Table[GameDataId["Horse"], HorseStats]:
        """Travel boosters by ``Horse``, the value movements send as ``HBW``."""
        return self._table("horses")

    @cached_property
    def achievements(self) -> Table[GameDataId["Achievement"], AchievementDef]:
        """Achievement series steps by ``Achievement``."""
        return self._table("achievements")

    @cached_property
    def alliance_crest_colors(self) -> Table[GameDataId["AllianceCrestColor"], AllianceCrestColorDef]:
        """Alliance crest colours by ``AllianceCrestColor``."""
        return self._table("alliance_crest_colors")

    @cached_property
    def alliance_crest_layouts(self) -> Table[GameDataId["AllianceCrestLayout"], AllianceCrestLayoutDef]:
        """Alliance crest layouts by ``AllianceCrestLayout``."""
        return self._table("alliance_crest_layouts")

    @cached_property
    def construction_item_recipes(self) -> Table[ConstructionItemRecipeId, ConstructionItemRecipeDef]:
        """The ``constructionItemRecipes`` rows, by the recipe id a blueprint research unlocks."""
        return self._table("construction_item_recipes")

    @cached_property
    def scaling_camps(self) -> Table[ScalingCampId, ScalingCampDef]:
        """The ``eventAutoScalingCamps`` rows, by the scaling camp id a map row names."""
        return self._table("scaling_camps")

    @cached_property
    def coat_of_arms_symbols(self) -> Table[CoatOfArmsSymbolId, CoatOfArmsSymbolDef]:
        """The ``crestsymbols`` rows, by the symbol id a coat of arms names."""
        return self._table("coat_of_arms_symbols")

    @cached_property
    def packages(self) -> Table[PackageId, PackageDef]:
        """The ``packages`` rows, by the package id a shop or a gift package names."""
        return self._table(
            "packages", context={"currency_ids": self._currency_ids(), "package_rows": self._table_rows["packages"]}
        )

    @cached_property
    def player_name_changes(self) -> Table[int, PlayerNameChangeDef]:
        """The ``playerNameChanges`` rows, by the number of the player name change they price."""
        return self._table("player_name_changes")

    @cached_property
    def prebuilt_castles(self) -> Table[GameDataId["PrebuiltCastle"], PrebuiltCastleDef]:
        """
        The castles and camps a kingdom, a season event's map or a special server starts with, by ``PrebuiltCastle``.

        Client: ``PrebuiltCastleData.parsePreBuiltCastles`` (bundle line 142274)
        """
        return self._table("prebuilt_castles")

    @cached_property
    def outer_realms_prebuilt_castles(self) -> Table[GameDataId["PrebuiltCastle"], SpecialServerPrebuiltCastleDef]:
        """The Outer Realms' castle selection (``tempServerPreBuiltCastles``), by ``PrebuiltCastle``."""
        return self._special_server_castles("outer_realms_prebuilt_castles")

    @cached_property
    def horizon_prebuilt_castles(self) -> Table[GameDataId["PrebuiltCastle"], SpecialServerPrebuiltCastleDef]:
        """Beyond the Horizon's castle selection (``allianceBattleGroundPreBuiltCastles``), by ``PrebuiltCastle``."""
        return self._special_server_castles("horizon_prebuilt_castles")

    @cached_property
    def storm_islands_prebuilt_castles(self) -> Table[GameDataId["PrebuiltCastle"], SpecialServerPrebuiltCastleDef]:
        """The Storm Islands' castle selection (``islandPreBuiltCastles``), by ``PrebuiltCastle``."""
        return self._special_server_castles("storm_islands_prebuilt_castles")

    def _special_server_castles(self, name: str) -> Table[Any, Any]:
        return self._table(name, context={"currency_ids": self._currency_ids()})

    @cached_property
    def start_resources(self) -> Table[StartResourcesId, StartResourcesDef]:
        """The goods a special server's prebuilt castle starts with, by the id its row names."""
        return self._table("start_resources", context={"currency_ids": self._currency_ids()})

    @cached_property
    def private_villages(self) -> Table[GameDataId["PrivateVillageType"], PrivateVillageDef]:
        """Private resource villages by ``PrivateVillageType``, one row per type, kingdom and level."""
        return self._table("private_villages")

    @cached_property
    def crafting_recipes(self) -> Table[CraftingRecipeId, CraftingRecipeDef]:
        """The ``craftingRecipes`` rows, by the recipe id a crafting slot names."""
        return self._table("crafting_recipes", context={"currency_ids": self._currency_ids()})

    @cached_property
    def crafting_queues(self) -> Table[CraftingQueueId, CraftingQueueDef]:
        """The ``craftingQueues`` rows, by the queue id a crafting building's queue is sent with."""
        return self._table("crafting_queues")

    @cached_property
    def fusion_systems(self) -> Table[GameDataId["FusionForgeId"], FusionSystemDef]:
        """The fusion forges' energy and fusion rules (``fusionSystems``), by ``FusionForgeId``."""
        return self._table("fusion_systems")

    @cached_property
    def fusion_forges(self) -> Table[GameDataId["FusionForgeId"], FusionForgeDef]:
        """The fusion forges' dust and minute skips (``fusionForges``), by ``FusionForgeId``."""
        return self._table("fusion_forges")

    @cached_property
    def judgements(self) -> Table[GameDataId["Judgement"], JudgementDef]:
        """Citizen judgements by ``Judgement``."""
        return self._table("judgements")

    def _currency_ids(self) -> dict[str, int]:
        return {row.name: row.currency_id for row in self.currencies.values()}

    @cached_property
    def daimyo_castle_contracts(self) -> Table[DaimyoContractId, DaimyoContractDef]:
        """
        The daimyo castles' alliance contracts by id, in the items' order.

        Client: ``SamuraiDaimyoDataXml.daimyoCastleAllianceContracts`` (bundle line 13914)
        """
        return self._table("daimyo_castle_contracts")

    @cached_property
    def daimyo_township_contracts(self) -> Table[DaimyoContractId, DaimyoContractDef]:
        """
        The daimyo townships' alliance contracts by id, in the items' order.

        Client: ``SamuraiDaimyoDataXml.daimyoTownshipAllianceContracts`` (bundle line 13914)
        """
        return self._table("daimyo_township_contracts")

    @cached_property
    def treasure_maps(self) -> Table[GameDataId["TreasureMapId"], TreasureMapDef]:
        """Treasure maps by ``TreasureMapId``: the season events' maps and the treasure hunt's."""
        return self._table("treasure_maps")

    @cached_property
    def treasure_map_nodes(self) -> Table[TreasureMapNodeId, TreasureMapNodeDef]:
        """The ``tmapnodes`` rows, by the node id a treasure map names."""
        return self._table("treasure_map_nodes")

    @cached_property
    def part_pay_prices(self) -> Table[PartPayPriceId, PartPayPriceDef]:
        """
        The ``partpayprices`` rows, by the id an obstacle, a treasure map node or a slum level is priced by.

        Client: ``PartpaypriceVO.fillFromParamXml`` (bundle line 142257)
        """
        return self._table("part_pay_prices", context={"currency_ids": self._currency_ids()})

    @cached_property
    def donation_items(self) -> Table[DonationItemId, DonationItemDef]:
        """The ``donationItems`` rows, by the item id a donation names."""
        return self._table("donation_items")

    @cached_property
    def donation_settings(self) -> Table[DonationSettingId, DonationSettingDef]:
        """The ``donationSettings`` rows, by the setting id a running donation event names."""
        return self._table("donation_settings")

    @cached_property
    def training_programs(self) -> Table[TrainingProgramId, TrainingProgramDef]:
        """The officers' school's training programs (``officersSchoolEffects``), by the program id ``gtp`` names."""
        return self._table("training_programs")

    @cached_property
    def event_difficulties(self) -> Table[EventDifficultyId, EventDifficultyDef]:
        """The ``eventAutoScalingDifficulties`` rows, by the difficulty id an event is played at."""
        return self._table("event_difficulties")

    @cached_property
    def gachas(self) -> Table[GachaId, GachaDef]:
        """The ``gachaEvents`` rows, the gacha events' levels, by the gacha id a pull names."""
        return self._table("gachas")

    @cached_property
    def wheel_of_fortune_reward_sets(self) -> Table[WheelOfFortuneRewardSetId, WheelOfFortuneRewardSetDef]:
        """The Wheel of Fortune's jackpot sets (``luckywheelrewardsets``), by the set id a wheel reply names."""
        return self._table("wheel_of_fortune_reward_sets")

    @cached_property
    def wheel_of_fortune_win_classes(self) -> Table[WheelOfFortuneWinClassId, WheelOfFortuneWinClassDef]:
        """The Wheel of Fortune's win classes (``luckywheelclasses``), by the win class a wheel reply names."""
        return self._table("wheel_of_fortune_win_classes")

    @cached_property
    def outer_realms_settings(self) -> Table[OuterRealmsSettingId, OuterRealmsSettingDef]:
        """The Outer Realms' run settings (``tempServerSettings``), by setting id."""
        return self._table("outer_realms_settings")

    @cached_property
    def horizon_settings(self) -> Table[HorizonSettingId, HorizonSettingDef]:
        """Beyond the Horizon's run settings (``allianceBattleGroundSettings``), by setting id."""
        return self._table("horizon_settings")

    @cached_property
    def alliance_tower_effects(self) -> Table[GameDataId["AllianceTowerEffect"], AllianceTowerEffectDef]:
        """Beyond the Horizon's alliance tower effects by ``AllianceTowerEffect``."""
        return self._table("alliance_tower_effects")

    @cached_property
    def oasis_settlements(self) -> Table[OasisSettlementId, OasisSettlementDef]:
        """Beyond the Horizon's Oasis Settlements (``tradingCamps``), one row per level, by settlement id."""
        return self._table("oasis_settlements")

    @cached_property
    def oasis_trades(self) -> Table[OasisTradeId, OasisTradeDef]:
        """The trades Oasis Settlements offer (``Trades``, else ``trades``), by trade id."""
        return self._table("oasis_trades", context={"currency_ids": self._currency_ids()})

    @cached_property
    def palace_fortresses(self) -> Table[PalaceFortressId, PalaceFortressDef]:
        """Beyond the Horizon's Palace Fortresses (``resourceCamps``), one row per level, by fortress id."""
        return self._table("palace_fortresses")

    @cached_property
    def horizon_scorings(self) -> Table[HorizonScoringId, HorizonScoringDef]:
        """The seasons a Beyond the Horizon run can play (``allianceBattleGroundScorings``), by scoring id."""
        return self._table("horizon_scorings")

    @cached_property
    def citadel_levels(self) -> Table[CitadelLevelId, CitadelLevelDef]:
        """The alliance Citadel's levels in Beyond the Horizon's Jade Desert (``allianceCitadels``), by row id."""
        return self._table("citadel_levels", context={"currency_ids": self._currency_ids()})

    @cached_property
    def nomad_camps(self) -> Table[int, InvasionCampDef]:
        """The nomad camp levels (``nomadCamps``), by the camp level a camp's map object looks its row up with."""
        return self._table("nomad_camps")

    @cached_property
    def samurai_camps(self) -> Table[int, InvasionCampDef]:
        """The samurai camp levels (``samuraiCamps``), by the camp level a camp's map object looks its row up with."""
        return self._table("samurai_camps")

    @cached_property
    def berimond_invasion_camps(self) -> Table[BerimondInvasionCampId, BerimondInvasionCampDef]:
        """
        The Berimond invasion camps (``factioninvasioncamps``) by row id, a row per faction and level;
        :meth:`berimond_invasion_camp` finds a camp's row.
        """
        return self._table("berimond_invasion_camps")

    @cached_property
    def alliance_invasion_camps(self) -> Table[AllianceInvasionCampId, AllianceInvasionCampDef]:
        """
        The ``allianceInvasionCamps`` rows by camp id: the camp an ``aic`` push names while its event scales no
        difficulty; with a difficulty chosen, the push names a :attr:`scaling_camps` row.
        """
        return self._table("alliance_invasion_camps")

    @cached_property
    def rewards(self) -> Table[RewardId, RewardDef]:
        """
        The rewards by id, each with the collectables it gives.

        Client: ``CastleRewardData.parseXml`` (bundle line 142323)
        """
        currency_ids = {row.name: row.currency_id for row in self.currencies.values()}
        return self._table("rewards", context={"currency_ids": currency_ids})

    @cached_property
    def equipment_effects(self) -> Table[GameDataId["EquipmentEffect"], EquipmentEffectDef]:
        """
        The bonuses equipment can roll by ``EquipmentEffect``, the id an item's bonus names.

        Client: ``EquipmentXml.parseXml`` (bundle line 144227)
        """
        return self._table("equipment_effects")

    @cached_property
    def daimyo_castles(self) -> Table[GameDataId["DaimyoCastle"], DaimyoCastleDef]:
        """
        The Legion of the Daimyos' daimyo castles by ``DaimyoCastle``, a row per rank and level.

        Client: ``DaimyoCastleXmlData`` (bundle line 141378)
        """
        return self._table("daimyo_castles")

    @cached_property
    def daimyo_townships(self) -> Table[GameDataId["DaimyoTownship"], DaimyoTownshipDef]:
        """
        The Legion of the Daimyos' townships by ``DaimyoTownship``, a row per rank and level.

        Client: ``DaimyoTownshipXmlData`` (bundle line 141400)
        """
        return self._table("daimyo_townships")

    @cached_property
    def berimond_special_camps(self) -> Table[GameDataId["BerimondSpecialCamp"], BerimondSpecialCampDef]:
        """
        The Battle for Berimond's watchtowers, capitals and resource village (``specialcamps``) by
        ``BerimondSpecialCamp``.

        Client: ``FactionEventVO.parseAdditionalXmlFromRoot`` (bundle line 7398)
        """
        return self._table("berimond_special_camps")

    @cached_property
    def league_type_events(self) -> Table[LeagueTypeEventId, LeagueTypeEventDef]:
        """
        Each league's points thresholds and rewards per event and reward set (``leaguetypeevents``), by row id;
        :meth:`league_type_event` finds an event's.
        """
        return self._table("league_type_events")

    @cached_property
    def leaderboard_rewards(self) -> Table[LeaderboardRewardId, LeaderboardRewardDef]:
        """
        Each leaderboard rank band's rewards (``leaderboardRewards``), by row id; :meth:`leaderboard_reward_bands`
        finds an event's.
        """
        return self._table("leaderboard_rewards")

    @cached_property
    def kingdoms(self) -> Table[GameDataId[Kingdom], KingdomDef]:
        """Kingdoms by ``Kingdom``: their unlock levels, travel and village caps."""
        return self._table("kingdoms")

    @cached_property
    def kingdom_villages(self) -> Table[GameDataId[Kingdom], KingdomVillagesDef]:
        """What each kingdom's villages are built of and add (``villages``), by ``Kingdom``."""
        return self._table("kingdom_villages")

    @cached_property
    def expansions(self) -> Table[ExpansionId, ExpansionDef]:
        """The castle expansions' prices by row id; :meth:`expansion` finds one for a kingdom and level."""
        return self._table("expansions", context={"currency_ids": self._currency_ids()})

    @cached_property
    def resources(self) -> Table[ResourceId, ResourceDef]:
        """The resources the items name by id."""
        return self._table("resources")

    @cached_property
    def mine_types(self) -> Table[MineTypeId, MineTypeDef]:
        """What each mine type yields (``mineTypes``), by mine type id."""
        return self._table("mine_types")

    @cached_property
    def landmarks(self) -> Table[LandmarkId, LandmarkDef]:
        """The capitals' and metropolises' levels (``landmarks``), by landmark id."""
        return self._table("landmarks")

    @cached_property
    def wishing_well_levels(self) -> Table[int, WishingWellLevelDef]:
        """The ruby wishing well's levels (``wishingwells``), by level."""
        return self._table("wishing_well_levels")

    @cached_property
    def catalysts(self) -> Table[GameDataId["CurrencyId"], CatalystDef]:
        """The fusion catalysts by their ``CurrencyId``."""
        return self._table("catalysts")

    @cached_property
    def forge_minute_skips(self) -> Table[ForgeMinuteSkipId, ForgeMinuteSkipDef]:
        """The minute skips the fusion forges take (``forgeMinuteSkips``), by row id."""
        return self._table("forge_minute_skips")

    @cached_property
    def fusion_cost_sequences(self) -> Table[FusionCostSequenceId, FusionCostSequenceDef]:
        """The fusion forges' goods cost cycles by row id; :meth:`fusion_cost_step` finds a fusion's."""
        return self._table("fusion_cost_sequences")

    @cached_property
    def fusion_shops(self) -> Table[FusionShopId, FusionShopDef]:
        """The packages the fusion forge's shops sell, by shop id."""
        return self._table("fusion_shops")

    @cached_property
    def officers_school_currencies(self) -> Table[OfficersSchoolCurrencyId, OfficersSchoolCurrencyDef]:
        """The currencies the officers' school takes, by row id."""
        return self._table("officers_school_currencies", context={"currency_ids": self._currency_ids()})

    @cached_property
    def officers_school_unit_pairs(self) -> Table[OfficersSchoolUnitPairId, OfficersSchoolUnitPairDef]:
        """The unit pairs the officers' school buildings unlock, by row id."""
        return self._table("officers_school_unit_pairs")

    @cached_property
    def alliance_ranks(self) -> Table[GameDataId[AllianceRank], AllianceRankDef]:
        """The alliance ranks (``allianceranks``) by ``AllianceRank``, with the right a rank change needs."""
        return self._table("alliance_ranks")

    @cached_property
    def alliance_rights(self) -> Table[GameDataId[AllianceRight], AllianceRightDef]:
        """The alliance rights (``alliancerankrights``) by ``AllianceRight``, with the lowest rank that has each."""
        return self._table("alliance_rights")

    @cached_property
    def alliance_glory_levels(self) -> Table[int, AllianceGloryLevelDef]:
        """The alliance glory levels (``alliancefameranks``) by level."""
        return self._table("alliance_glory_levels")

    @cached_property
    def alliance_help_requests(self) -> Table[GameDataId[HelpType], AllianceHelpRequestDef]:
        """The kinds of alliance help request (``alliancehelprequests``) by ``HelpType``."""
        return self._table("alliance_help_requests")

    @cached_property
    def grand_tournament_quests(self) -> Table[GrandTournamentQuestId, GrandTournamentQuestDef]:
        """The Grand Tournament's quests (``allianceQuests``), by the quest id a quest slot names."""
        return self._table("grand_tournament_quests")

    @cached_property
    def alliance_forge_levels(self) -> Table[int, AllianceForgeLevelDef]:
        """The alliance forge's levels (``allianceForges``) by level, with what a craft costs."""
        return self._table("alliance_forge_levels")

    @cached_property
    def alliance_treasury_donatables(self) -> Table[AllianceTreasuryDonatableId, AllianceTreasuryDonatableDef]:
        """The goods the alliance treasury takes (``allianceFundsDonatables``), by row id."""
        return self._table("alliance_treasury_donatables")

    @cached_property
    def alliance_towers(self) -> Table[AllianceTowerId, AllianceTowerDef]:
        """Beyond the Horizon's alliance tower levels (``allianceTowers``), by row id."""
        return self._table("alliance_towers")

    @cached_property
    def alliance_tower_effect_activations(
        self,
    ) -> Table[AllianceTowerEffectActivationId, AllianceTowerEffectActivationDef]:
        """The price steps of activating an alliance tower's buffs (``allianceTowerEffectsActivations``), by row id."""
        return self._table("alliance_tower_effect_activations")

    @cached_property
    def horizon_dungeons(self) -> Table[HorizonDungeonId, HorizonDungeonDef]:
        """Beyond the Horizon's robber baron levels (``allianceBattleGroundDungeons``), a row per scoring and level."""
        return self._table("horizon_dungeons")

    @cached_property
    def horizon_phase_triggers(self) -> Table[HorizonPhaseTriggerId, HorizonPhaseTriggerDef]:
        """What starts each Beyond the Horizon phase (``allianceBattleGroundPhaseTriggers``), by trigger id."""
        return self._table("horizon_phase_triggers")

    @cached_property
    def horizon_rank_rewards(self) -> Table[HorizonRankRewardId, HorizonRankRewardDef]:
        """Beyond the Horizon's end rewards (``allianceBattleGroundRankRewards``), by row id."""
        return self._table("horizon_rank_rewards")

    def alliance_rank_has_right(self, rank: GameDataId[AllianceRank], right: GameDataId[AllianceRight]) -> bool:
        """
        Whether members of ``rank`` have ``right``: false for a right the game data lacks.

        Client: ``CastleAllianceData.hasRight`` (split.js line 61651)
        """
        row = self.alliance_rights.get(right)
        return row is not None and row.needed_rank >= rank

    def alliance_rank_may_rerank(self, rank: GameDataId[AllianceRank], target_rank: GameDataId[AllianceRank]) -> bool:
        """
        Whether members of ``rank`` may give a member ``target_rank`` or take it away.

        Client: ``CastleAllianceData.mayRerank`` (split.js line 61643)
        """
        row = self.alliance_ranks.get(target_rank)
        return self.alliance_rank_has_right(rank, row.rerank_right if row is not None else -1)

    def alliance_ranks_given_by(self, rank: GameDataId[AllianceRank]) -> tuple[AllianceRank, ...]:
        """
        The ranks members of ``rank`` may give another member, highest first; the leadership is not one of them.

        Client: ``ClientConstAlliance.getInferiorRanks`` (split.js line 43732)
        """
        given_by_right = (
            (AllianceRight.NEW_LEADER, (AllianceRank.COLEADER,)),
            (
                AllianceRight.HANDLE_GENERAL,
                (
                    AllianceRank.MARSHAL,
                    AllianceRank.TREASURER,
                    AllianceRank.DIPLOMAT,
                    AllianceRank.RECRUITER,
                    AllianceRank.GENERAL,
                ),
            ),
            (AllianceRight.HANDLE_SERGEANT, (AllianceRank.SERGEANT,)),
            (AllianceRight.KICK_MEMBER, (AllianceRank.MEMBER,)),
        )
        return tuple(
            given for right, ranks in given_by_right if self.alliance_rank_has_right(rank, right) for given in ranks
        )

    def alliance_glory_level(self, glory_points: float) -> int:
        """
        The glory level ``glory_points`` reach: the highest level whose threshold they meet, 0 for none.

        Client: ``CastleAllianceFameData.getLevelFromFamePoints`` (split.js line 667037)
        """
        reached = [row.level for row in self._glory_levels_by_level if row.threshold <= glory_points]
        return reached[-1] if reached else 0

    def alliance_glory_points_for_level(self, level: int) -> float:
        """
        The glory points ``level`` starts at; 0 for a level the game data lacks.

        Client: ``CastleAllianceFameData.getFamePointsForLevel`` (split.js line 667033)
        """
        row = self.alliance_glory_levels.get(level)
        return row.threshold if row is not None else 0

    @cached_property
    def _glory_levels_by_level(self) -> tuple[AllianceGloryLevelDef, ...]:
        return tuple(sorted(self.alliance_glory_levels.values(), key=lambda row: row.level))

    def alliance_tower_effect_activation_cost(self, seconds_until_revival: float) -> int:
        """
        Rubies activating an alliance tower's buffs costs with ``seconds_until_revival`` left: the price of the
        shortest step still above that time, 0 when none is.

        Client: ``CastleAllianceBattleGroundData.getAllianceTowerEffectActivationCost`` (split.js line 716166)
        """
        step: AllianceTowerEffectActivationDef | None = None
        for row in self.alliance_tower_effect_activations.values():
            if seconds_until_revival < row.remaining_seconds and (
                step is None or row.remaining_seconds < step.remaining_seconds
            ):
                step = row
        return step.cost_rubies if step is not None else 0

    def alliance_tower_by_victories(self, victory_count: int) -> AllianceTowerDef | None:
        """
        The alliance tower level ``victory_count`` victories reach: the last row with the most victories at most
        that many; None for none.

        Client: ``CastleAllianceBattleGroundData.getTowerInfoByCountVictory`` (split.js line 716047)
        """
        found, most = None, 0
        for row in self.alliance_towers.values():
            if most <= row.victory_count <= victory_count:
                found, most = row, row.victory_count
        return found

    def alliance_tower_by_level(self, level: int) -> AllianceTowerDef | None:
        """
        The first alliance tower row of ``level``; None for none.

        Client: ``CastleAllianceBattleGroundData.getTowerInfoByCountLevel`` (split.js line 716061)
        """
        return next((row for row in self.alliance_towers.values() if row.level == level), None)

    def horizon_dungeon_max_level(self, scoring_id: HorizonScoringId) -> int:
        """
        The highest robber baron level in a Beyond the Horizon scoring, at least 1.

        Client: ``CastleAllianceBattleGroundData.getDungeonMaxLevel`` (split.js line 715815), for the running event's
        scoring
        """
        return max([1, *(row.level for row in self.horizon_dungeons.values() if row.scoring_id == scoring_id)])

    def horizon_dungeon_by_victories(
        self, scoring_id: HorizonScoringId, victory_count: int
    ) -> HorizonDungeonDef | None:
        """
        A Beyond the Horizon robber baron's row by your victories over it: the first row of the scoring with that
        many, else the scoring's highest level; None when the scoring has no rows.

        Client: ``CastleAllianceBattleGroundData.getDungeonVOByVictoryCount`` (split.js line 715832), for the running
        event's scoring
        """
        highest: HorizonDungeonDef | None = None
        for row in self.horizon_dungeons.values():
            if row.scoring_id != scoring_id:
                continue
            if highest is None or highest.level < row.level:
                highest = row
            if row.victory_count == victory_count:
                return row
        return highest

    def horizon_dungeon_by_level(self, scoring_id: HorizonScoringId, level: int) -> HorizonDungeonDef | None:
        """
        A Beyond the Horizon robber baron's row by level, a level above the scoring's highest read as the highest;
        None for none.

        Client: ``CastleAllianceBattleGroundData.getDungeonVOByDungeonLevel`` (split.js line 715852), for the running
        event's scoring
        """
        level = min(level, self.horizon_dungeon_max_level(scoring_id))
        return next(
            (row for row in self.horizon_dungeons.values() if row.scoring_id == scoring_id and row.level == level),
            None,
        )

    def horizon_dungeon_skip_cost(
        self, scoring_id: HorizonScoringId, victory_count: int, cooldown_seconds: float
    ) -> int | None:
        """
        Rubies to skip the ``cooldown_seconds`` left of a Beyond the Horizon robber baron's cooldown, at least 1;
        None when the scoring has no robber barons, where the client fails.

        Client: ``CastleAllianceBattleGroundData.getDungeonSkipCost`` (split.js line 715874)
        """
        row = self.horizon_dungeon_by_victories(scoring_id, victory_count)
        if row is None:
            return None
        return js_int(max(1, row.skip_cost * cooldown_seconds / 180 / 60))

    def horizon_rank_rewards_of_set(self, reward_set_id: HorizonRewardSetId) -> tuple[HorizonRankRewardDef, ...]:
        """
        The end rewards of a Beyond the Horizon reward set, in table order.

        Client: ``CastleAllianceBattleGroundData.getRewardsByRewardSetID`` (split.js line 715676)
        """
        return tuple(row for row in self.horizon_rank_rewards.values() if row.reward_set_id == reward_set_id)

    @cached_property
    def general_slots(self) -> Table[GeneralSlotId, GeneralSlotDef]:
        """The generals' ability slots (``generalSlots``), by the slot id a general and set_general_abilities name."""
        return self._table("general_slots")

    @cached_property
    def general_skill_tiers(self) -> Table[GeneralSkillTierId, GeneralSkillTierDef]:
        """The generals' skill tree tiers (``generalSkillTiers``), by row id; :meth:`general_skill_tier` finds one."""
        return self._table("general_skill_tiers")

    @cached_property
    def general_xp_items(self) -> Table[GameDataId["CurrencyId"], GeneralXpItemDef]:
        """The general xp items (``generalXpItems``), by their ``CurrencyId``."""
        return self._table("general_xp_items")

    @cached_property
    def general_ability_effects(self) -> Table[GeneralAbilityEffectId, GeneralAbilityEffectDef]:
        """The bonuses general abilities grant (``generalAbilityEffects``), by the id an ability names."""
        return self._table("general_ability_effects")

    @cached_property
    def sceat_skill_tiers(self) -> Table[SceatSkillTierId, SceatSkillTierDef]:
        """The sceat skill trees' tiers (``sceatSkillTiers``), by row id; :meth:`sceat_skill_tier` finds one."""
        return self._table("sceat_skill_tiers")

    @cached_property
    def level_up_prices(self) -> Table[LevelUpPriceId, LevelUpPriceDef]:
        """What buying a level costs (``levelUpPrices``), by row id; :meth:`level_up_cost` finds a level's."""
        return self._table("level_up_prices")

    @cached_property
    def might_ranks(self) -> Table[MightRankId, MightRankDef]:
        """The might ranks (``mightranks``), by rank id; :meth:`next_might_rank` finds the next one."""
        return self._table("might_ranks")

    @cached_property
    def currency_types(self) -> Table[CurrencyTypeId, CurrencyTypeDef]:
        """The ranges of currency ids that belong together (``currencyTypes``), by type id."""
        return self._table("currency_types")

    @cached_property
    def currency_caps(self) -> Table[GameDataId["CurrencyId"], CurrencyCapDef]:
        """The currencies' soft and hard caps (``currencyCaps``), by ``CurrencyId``."""
        return self._table("currency_caps")

    @cached_property
    def currency_rarenesses(self) -> Table[GameDataId["CurrencyId"], CurrencyRarenessDef]:
        """The currencies' rarenesses (``currencyRarenesses``), by ``CurrencyId``."""
        return self._table("currency_rarenesses")

    @cached_property
    def minute_skips(self) -> Table[GameDataId["CurrencyId"], MinuteSkipDef]:
        """The minutes each minute skip takes off (``currencyMinutesSkipValues``), by ``CurrencyId``."""
        return self._table("minute_skips")

    @cached_property
    def hidden_currencies(self) -> Table[GameDataId["CurrencyId"], HiddenCurrencyDef]:
        """The currencies the game leaves out of the inventory (``currencyHiddenLists``), by ``CurrencyId``."""
        return self._table("hidden_currencies")

    @cached_property
    def reroll_costs(self) -> Table[RerollCostId, RerollCostDef]:
        """The reroll prices (``rerollCosts``) by row id; :meth:`reroll_cost` finds a reroll's."""
        return self._table("reroll_costs", context={"currency_ids": self._currency_ids()})

    @cached_property
    def alien_reroll_chances(self) -> Table[AlienRerollChanceId, AlienRerollChanceDef]:
        """The alien camp reroll chances (``alienRerollChances``) by row id; :meth:`alien_reroll_odds` sorts them."""
        return self._table("alien_reroll_chances")

    @cached_property
    def message_restrictions(self) -> Table[MessageRestrictionId, MessageRestrictionDef]:
        """The message types' limits (``messageRestrictions``) by row id; :meth:`message_restriction` finds one."""
        return self._table("message_restrictions")

    @cached_property
    def outer_realms_rank_points(self) -> Table[OuterRealmsRankId, OuterRealmsRankPointsDef]:
        """The Outer Realms' daily rank points (``tempServerRankPoints``), a row per band of ranks, by band id."""
        return self._table("outer_realms_rank_points")

    @cached_property
    def outer_realms_rank_rewards(self) -> Table[OuterRealmsRankRewardId, OuterRealmsRankRewardDef]:
        """The Outer Realms' rank and points rewards (``tempServerRankRewards``), a row per reward set and reward."""
        return self._table("outer_realms_rank_rewards")

    @cached_property
    def outer_realms_daily_task_rewards(self) -> Table[OuterRealmsDailyTaskRewardId, OuterRealmsDailyTaskRewardDef]:
        """The Outer Realms' daily task reward steps (``tempServerDailyTaskRewards``), by step id."""
        return self._table("outer_realms_daily_task_rewards")

    @cached_property
    def storm_isles(self) -> Table[IsleId, StormIsleDef]:
        """The Storm Islands' isles (``isles``), by the isle id a map object names."""
        return self._table("storm_isles")

    @cached_property
    def storm_islands_alliance_rewards(self) -> Table[StormIslandsAllianceRewardId, StormIslandsAllianceRewardDef]:
        """The Storm Islands' alliance rewards (``islandrewardranks``), by row id."""
        return self._table("storm_islands_alliance_rewards")

    @cached_property
    def storm_islands_player_rewards(self) -> Table[StormIslandsPlayerRewardId, StormIslandsPlayerRewardDef]:
        """The Storm Islands' player rewards (``islandPlayerRewards``), by row id."""
        return self._table("storm_islands_player_rewards")

    @cached_property
    def kingdoms_league_settings(self) -> Table[KingdomsLeagueSettingId, KingdomsLeagueSettingDef]:
        """The Kingdom's League's season pass prices (``seasonSettings``), by setting id."""
        return self._table("kingdoms_league_settings")

    @cached_property
    def kingdoms_league_ranks(self) -> Table[KingdomsLeagueRankId, KingdomsLeagueRankDef]:
        """The Kingdom's League's ranks (``seasonRanks``), by rank id."""
        return self._table("kingdoms_league_ranks")

    @cached_property
    def kingdoms_league_medals(self) -> Table[KingdomsLeagueMedalId, KingdomsLeagueMedalDef]:
        """The Kingdom's League's medals (``seasonMedals``), by medal id."""
        return self._table("kingdoms_league_medals")

    @cached_property
    def kingdoms_league_end_rewards(self) -> Table[KingdomsLeagueEndRewardId, KingdomsLeagueEndRewardDef]:
        """The Kingdom's League's end reward bands (``seasonEndRewards``), by row id."""
        return self._table("kingdoms_league_end_rewards")

    @cached_property
    def kingdoms_league_event_rewards(self) -> Table[KingdomsLeagueEventRewardId, KingdomsLeagueEventRewardDef]:
        """The Kingdom's League's season event rewards (``seasonEventRewards``), by row id."""
        return self._table("kingdoms_league_event_rewards")

    @cached_property
    def kingdoms_league_promotion_rewards(
        self,
    ) -> Table[KingdomsLeaguePromotionRewardId, KingdomsLeaguePromotionRewardDef]:
        """The Kingdom's League's rank-up rewards (``seasonPromotionRewards``), by row id."""
        return self._table("kingdoms_league_promotion_rewards")

    @cached_property
    def daimyo_end_rewards(self) -> Table[DaimyoEndRewardId, DaimyoEndRewardDef]:
        """The daimyo's end reward bands (``daimyoEndRewards``), by row id."""
        return self._table("daimyo_end_rewards")

    @cached_property
    def division_rounds(self) -> Table[DivisionRoundId, DivisionRoundDef]:
        """The Grand Tournament's and the Rift Raid's division rounds (``divisionRounds``), by the id an event names."""
        return self._table("division_rounds")

    @cached_property
    def raid_boss_levels(self) -> Table[RaidBossLevelId, RaidBossLevelDef]:
        """The Rift Raid bosses' levels (``raidBossLevels``), by the level id a raid status names."""
        return self._table("raid_boss_levels")

    @cached_property
    def raid_boss_stages(self) -> Table[RaidBossStageId, RaidBossStageDef]:
        """The Rift Raid boss levels' stages (``raidBossStages``), by the stage id a raid status names."""
        return self._table("raid_boss_stages")

    @cached_property
    def effect_caps(self) -> Table[EffectCapId, EffectCapDef]:
        """The ceilings effects stack up to (``effectCaps``), by the cap id an effect names."""
        return self._table("effect_caps")

    @cached_property
    def alliance_buffs(self) -> Table[AllianceBuffId, AllianceBuffDef]:
        """The alliance buff levels and their treasury costs (``alliancebuffs``), by buff level id."""
        return self._table("alliance_buffs", context={"currency_ids": self._currency_ids()})

    @cached_property
    def attack_slots(self) -> Table[int, AttackSlotDef]:
        """
        The attack preset slots' unlock prices (``attackSetupSlots``), by the slot's preset index.

        Client: ``FightPresetData.parseXML`` (split.js line 703700) keeps each price at index ``slotID``
        """
        return self._table("attack_slots")

    @cached_property
    def default_commanders(self) -> Table[DefaultCommanderId, DefaultCommanderDef]:
        """The default commanders (``lords``), by their negative commander id."""
        return self._table("default_commanders")

    @cached_property
    def monument_levels(self) -> Table[int, MonumentLevelDef]:
        """The monument levels (``monuments``), by level; :meth:`monument_level` finds the one points reach."""
        return self._table("monument_levels")

    @cached_property
    def equipment_drops(self) -> Table[EquipmentDropId, EquipmentDropDef]:
        """Equipment and gem drop rows by drop id, including empty outcomes."""
        return self._table("equipment_drops")

    @cached_property
    def equipment_effect_strengths(self) -> Table[EquipmentEffectStrengthId, EquipmentEffectStrengthDef]:
        """Equipment bonus strengths by strength id."""
        return self._table("equipment_effect_strengths")

    @cached_property
    def equipment_wearers(self) -> Table[GameDataId[WearerType], EquipmentWearerDef]:
        """Equipment wearers and drop rates by WearerType."""
        return self._table("equipment_wearers")

    @cached_property
    def equipment_slots(self) -> Table[GameDataId[EquipmentSlot], EquipmentSlotDef]:
        """Slot bonuses and drop rates by EquipmentSlot."""
        return self._table("equipment_slots")

    @cached_property
    def relic_loot_options(self) -> Table[RelicLootOptionId, RelicLootOptionDef]:
        """Relic rewards and shares by option id."""
        return self._table("relic_loot_options")

    @cached_property
    def equipments(self) -> Table[EquipmentId, EquipmentDef]:
        """The fixed equipment items (``equipments``) by the unique id an item names, ``Equipment.unique_id``."""
        return self._table("equipments", context={"currency_ids": self._currency_ids()})

    @cached_property
    def equipment_rarenesses(self) -> Table[GameDataId[Rareness], EquipmentRarenessDef]:
        """The equipment rarities (``equipment_rarenesses``) by ``Rareness``."""
        return self._table("equipment_rarenesses")

    @cached_property
    def gem_levels(self) -> Table[int, GemLevelDef]:
        """The gem levels (``gemlevels``) by level, from 0."""
        return self._table("gem_levels")

    @cached_property
    def world_map_skins(self) -> Table[WorldMapSkinId, WorldMapSkinDef]:
        """The world map castle skins (``worldmapskins``) by the id a skin item names."""
        return self._table("world_map_skins")

    @cached_property
    def relic_types(self) -> Table[RelicTypeId, RelicTypeDef]:
        """The relic types (``relicTypes``) by the id a relic names."""
        return self._table("relic_types")

    @cached_property
    def relic_categories(self) -> Table[RelicCategoryId, RelicCategoryDef]:
        """The relic categories (``relicCategories``) by the id a relic names."""
        return self._table("relic_categories")

    @cached_property
    def relic_effects(self) -> Table[RelicEffectId, RelicEffectDef]:
        """The relic effects (``relicEffects``) by the id a relic bonus names: not the effects' id space."""
        return self._table("relic_effects")

    @cached_property
    def relic_effect_lists(self) -> Table[RelicEffectListId, RelicEffectListDef]:
        """The relic effect lists (``relicEffectLists``) a blueprint rolls from."""
        return self._table("relic_effect_lists")

    @cached_property
    def relic_blueprints(self) -> Table[RelicBlueprintId, RelicBlueprintDef]:
        """The relic blueprints (``relicBluePrints``) by the id a dropped relic names."""
        return self._table("relic_blueprints")

    @cached_property
    def relic_power_ratings(self) -> Table[RelicPowerRatingId, RelicPowerRatingDef]:
        """The stars of a relic bonus's rating (``relicEffectPowerRatings``); :meth:`relic_star_rating` counts them."""
        return self._table("relic_power_ratings")

    @cached_property
    def relic_power_distributions(self) -> Table[int, RelicPowerDistributionDef]:
        """How often a relic bonus rolls each power (``relicPowerDistributions``), by power."""
        return self._table("relic_power_distributions")

    @cached_property
    def relic_enchanter_levels(self) -> Table[int, RelicEnchanterDef]:
        """The relic enchanter's levels (``relicEnchanters``), by level."""
        return self._table("relic_enchanter_levels")

    def relic_star_rating(self, power: float) -> int:
        """The stars a relic bonus of ``power`` earns (:func:`~empire_core.gamedata.tables_equipment.star_rating`)."""
        return star_rating(power, self.relic_power_ratings.values())

    @property
    def max_relic_enchanter_level(self) -> int:
        """The relic enchanter's highest level; 0 without levels."""
        return max_enchanter_level(self.relic_enchanter_levels)

    @cached_property
    def event_difficulty_scalings(self) -> Table[EventDifficultyId, EventDifficultyScalingDef]:
        """How hard each event difficulty makes the defenders (``eventAutoScalings``), by difficulty id."""
        return self._table("event_difficulty_scalings")

    @cached_property
    def event_difficulty_effects(self) -> Table[EventDifficultyEffectId, EventDifficultyEffectDef]:
        """The difficulties' commander effects (``eventAutoScalingLordEffects``); :meth:`difficulty_effects` lists
        one's."""
        return self._table("event_difficulty_effects")

    @cached_property
    def event_skins(self) -> Table[EventSkinId, EventSkinDef]:
        """The seasonal looks of the game (``eventSkins``), by the skin id an event skin event names."""
        return self._table("event_skins")

    @cached_property
    def fortune_teller_classes(self) -> Table[FortuneTellerClassId, FortuneTellerClassDef]:
        """The fortune teller's readings (``fortuneTellerClasses``), by the try of the day they price."""
        return self._table("fortune_teller_classes")

    @cached_property
    def affluence_wheel_win_classes(self) -> Table[AffluenceWheelWinClassId, AffluenceWheelWinClassDef]:
        """The Wheel of Unimaginable Affluence's win classes (``saleDaysLuckyWheelClasses``), by win class."""
        return self._table("affluence_wheel_win_classes")

    @cached_property
    def affluence_wheel_reward_sets(self) -> Table[AffluenceWheelRewardSetId, AffluenceWheelRewardSetDef]:
        """The Wheel of Unimaginable Affluence's jackpot sets (``saleDaysLuckyWheelRewardSets``), by set."""
        return self._table("affluence_wheel_reward_sets")

    @cached_property
    def collector_event_options(self) -> Table[CollectorEventOptionId, CollectorEventOptionDef]:
        """The collector event's runs (``collectorEventOptions``), by run id."""
        return self._table("collector_event_options")

    @cached_property
    def donation_types(self) -> Table[DonationTypeId, DonationTypeDef]:
        """The Imperial Patronage's point types (``donationTypes``), by type id."""
        return self._table("donation_types")

    @cached_property
    def donation_rewards(self) -> Table[DonationRewardId, DonationRewardDef]:
        """The Imperial Patronage's reward steps (``donationRewards``); :meth:`donation_reward_steps` lists a set's."""
        return self._table("donation_rewards")

    @cached_property
    def artifacts(self) -> Table[ArtifactId, ArtifactDef]:
        """The Traveling Knights' artifacts (``artifacts``), by artifact id."""
        return self._table("artifacts")

    @cached_property
    def artifact_leagues(self) -> Table[ArtifactLeagueId, ArtifactLeagueDef]:
        """The Traveling Knights' leagues (``artifactsLeagues``), by the league id an event's ``ALID`` names."""
        return self._table("artifact_leagues")

    @cached_property
    def point_event_types(self) -> Table[PointEventTypeId, PointEventTypeDef]:
        """The point events' quest lists (``pointeventtypes``), by the type an event's ``PET`` names."""
        return self._table("point_event_types")

    @cached_property
    def loot_box_tombolas(self) -> Table[LootBoxTombolaEntryId, LootBoxTombolaEntryDef]:
        """The mystery boxes' draws (``lootBoxTombolas``) by entry; :meth:`loot_box_draws` lists a box's."""
        return self._table("loot_box_tombolas")

    @cached_property
    def loot_box_key_tombolas(self) -> Table[LootBoxKeyTombolaEntryId, LootBoxKeyTombolaEntryDef]:
        """The mystery boxes' key draws (``lootBoxKeyTombolas``) by entry; :meth:`loot_box_key_chances` sums a box's."""
        return self._table("loot_box_key_tombolas")

    @cached_property
    def disassembling_tombolas(self) -> Table[DisassemblingTombolaEntryId, DisassemblingTombolaEntryDef]:
        """The construction item disassembling draws (``constructionItemDisassemblingTombolas``) by row id;
        :meth:`disassembling_tombola` lists a tombola's."""
        return self._table("disassembling_tombolas")

    # ------------------------------------------------------------------
    # Lookups
    # ------------------------------------------------------------------

    def slum(self, kingdom: Kingdom | int, level: int) -> SlumLevelDef | None:
        """
        A kingdom's slum level; the next one's price is ``slum(kingdom, KingdomUnlock.slum_level + 1)``.

        Client: ``CastleKingdomVO.getSlumVOByLevel`` (split.js line 671531)
        """
        return next((row for row in self.slums if row.kingdom_id == kingdom and row.level == level), None)

    def expansion(self, space_id: Kingdom | TreasureMapId | int, level: int) -> ExpansionDef | None:
        """
        The price of a castle's ``level``-th expansion in a kingdom or on a season event's map; None past the last.

        Client: ``ExpansionCostsData._getCurrentExpansionCostsVO`` (split.js line 579765), asked for the castle's
        expansions plus one
        """
        return next((row for row in self.expansions.values() if space_id in row.space_ids and row.level == level), None)

    def fusion_cost_step(self, forge_id: FusionForgeId | int, target_level: int) -> FusionCostSequenceDef | None:
        """
        The goods besides dust a fusion to ``target_level`` costs in a forge: its cost cycle's step for that level.

        Client: ``FusionForgeDataXml.getCostSequenceByTargetLevel`` (split.js line 704315) with
        ``ClientConstFusion.getSequenceCostIterationIndex`` (split.js line 43896)
        """
        steps = [row for row in self.fusion_cost_sequences.values() if row.forge_id == forge_id]
        if not steps:
            return None
        step = int(math.fmod(target_level, len(steps))) or len(steps)
        return next((row for row in steps if row.step == step), None)

    def prebuilt_castle_buildings(self, castle: PrebuiltCastleDef) -> tuple[PrebuiltCastleBuilding, ...]:
        """
        The buildings a prebuilt castle comes with, longest build at level 1 first: its positions' buildings
        without the grounds, plus the base gate and the base wall when these hold no gate and no wall. A castle no
        position names comes with none.

        The game sorts the list once, before login, at level 1, and shows that order at every level.

        Client: ``PrebuiltCastleData.parseBuildingPositions``, ``createBuildingsVector`` and
        ``sortOrderCastleBuildings`` (split.js lines 705221-705293), ``BASE_GATE_WOD_ID`` and ``BASE_WALL_WOD_ID``
        (split.js lines 705332-705333); ``CastleGame.initModel`` builds ``PrebuiltCastleData`` (split.js line
        71499) on a fresh ``CastleUserData``, whose ``BasicUserData`` level is 1 (ggs.dll.js); a main-castle copy's
        ``PrebuiltCastleItemVO.buildings`` is ``castleTransportationBuildings`` (split.js line 705489)

        Raises:
            KeyError: A position names a building the game data does not have, which the client fails on too.
            ValueError: The castle copies the player's main castle, as the Outer Realms castle transport does; the
                server sends its buildings, which ``client.castle.buildings.get_transportation()`` gets.
        """
        from .ids import Building

        if castle.is_main_castle_copy:
            raise ValueError(
                f"prebuilt castle {castle.prebuilt_castle_id} copies the main castle's buildings, "
                "which the server sends"
            )
        counts = Counter(
            row.building_id
            for row in self.building_positions
            if row.prebuilt_castle_id == castle.prebuilt_castle_id and not row.is_ground
        )
        if not counts:
            return ()
        buildings = [
            PrebuiltCastleBuilding(building=self.buildings[building_id], amount=amount)
            for building_id, amount in counts.items()
        ]
        if not any(entry.building.is_gate for entry in buildings):
            buildings.append(PrebuiltCastleBuilding(building=self.buildings[Building.BASIC_L1_450], amount=1))
        if not any(entry.building.wall_bonus > 0 for entry in buildings):
            buildings.append(PrebuiltCastleBuilding(building=self.buildings[Building.CASTLEWALL_L1], amount=1))
        return tuple(sorted(buildings, key=lambda entry: -entry.building.seconds_to_build(1)))

    def officers_school_unlock_building(self, unit: Unit | int) -> Building | int | None:
        """
        The officers' school building that unlocks a unit; None for a unit no pair names.

        Client: ``OfficersSchoolData.getUnlockBuildingWodIDByUnitWodID`` (split.js line 715079)
        """
        pair = next((row for row in self.officers_school_unit_pairs.values() if unit in row.unit_ids), None)
        return None if pair is None else pair.unlock_building_id

    def general_slot_abilities(self, slot_id: GeneralSlotId) -> tuple[tuple[GeneralAbilityDef, ...], ...]:
        """
        The abilities a general's slot offers: one tuple of ability levels per group, in the slot's order; a group
        without abilities is left out, as the client leaves it out. Empty for a slot the table lacks.

        Client: ``GeneralGeneralSlotXmlVO.fillFromParamXml`` and ``abilityGroups`` (split.js lines 581073-581095)
        """
        slot = self.general_slots.get(slot_id)
        if slot is None:
            return ()
        groups: dict[int, list[GeneralAbilityDef]] = {}
        for ability in self.general_abilities.values():
            groups.setdefault(ability.ability_group_id, []).append(ability)
        return tuple(tuple(groups[group]) for group in slot.ability_group_ids if group in groups)

    def general_skill_tier(self, general_id: General | int, tier: int) -> GeneralSkillTierDef | None:
        """
        A general's skill tree tier; None for none.

        Client: ``GeneralsData.init`` (split.js line 580466) finds the tier by its general and number

        Raises:
            AmbiguousLookupError: Several rows have the general and tier
        """
        matches = [
            row for row in self.general_skill_tiers.values() if row.general_id == general_id and row.tier == tier
        ]
        return _single(f"general {general_id} skill tier {tier}", matches, lambda row: row.tier_id)

    def sceat_skill_tier(self, skill_tree_id: SceatSkillTreeId, tier: int) -> SceatSkillTierDef | None:
        """
        A sceat skill tree's tier; None for none.

        Client: ``CastleLegendSkillData.parseXML`` (split.js line 576563) finds the tier by its tree and number

        Raises:
            AmbiguousLookupError: Several rows have the tree and tier
        """
        matches = [
            row for row in self.sceat_skill_tiers.values() if row.skill_tree_id == skill_tree_id and row.tier == tier
        ]
        return _single(f"sceat skill tree {skill_tree_id} tier {tier}", matches, lambda row: row.tier_id)

    def level_up(self, level: int, *, legendary: bool = False, skip_group: bool = False) -> LevelUpDef | None:
        """
        The rewards for reaching ``level``, a legendary level when ``legendary``, for players in the split-run skip
        group when ``skip_group``: the first row that holds it; None for none.

        Client: ``LevelUpData.getLevelUp`` (split.js line 581906)
        """
        return next(
            (
                row
                for row in self.level_ups
                if row.holds(level, legendary=legendary) and row.in_skip_group == skip_group
            ),
            None,
        )

    def level_up_cost(self, from_level: int, to_level: int) -> int | None:
        """
        The rubies buying ``to_level`` from ``from_level`` costs: the first row of the two levels, 0 for none, as the
        client prices it; None when that row's cost is unreadable.

        Client: ``CastleBuyLevelData.getLevelUpCost`` (split.js line 573872)
        """
        return next(
            (
                row.cost_rubies
                for row in self.level_up_prices.values()
                if row.from_level == from_level and row.to_level == to_level
            ),
            0,
        )

    def might_rank(self, might_points: int) -> MightRankDef | None:
        """
        The highest might rank whose threshold ``might_points`` is past; None for none.

        Client: ``MightData.getMightRank`` (split.js line 582008)
        """
        best: MightRankDef | None = None
        for row in self.might_ranks.values():
            if row.threshold is not None and row.threshold < might_points:
                if best is None or best.threshold is None or row.threshold > best.threshold:
                    best = row
        return best

    def next_might_rank(self, might_points: int) -> MightRankDef | None:
        """
        The lowest might rank whose threshold is above ``might_points``; None past the last.

        Client: ``MightData.getNextMightRank`` (split.js line 582025)
        """
        best: MightRankDef | None = None
        for row in self.might_ranks.values():
            if row.threshold is not None and row.threshold > might_points:
                if best is None or best.threshold is None or row.threshold < best.threshold:
                    best = row
        return best

    def highscore_bonus(self, league_type_id: LeagueType | int, rank: int) -> HighscoreBonusDef | None:
        """
        The weekly honour reward for ``rank`` in a league: the first row of the league whose band holds it; None for
        none.

        Client: ``CastleHighscoreData.getHighscoreBonusVOForRank`` (split.js line 576153)
        """
        return next(
            (row for row in self.highscore_bonuses if row.league_type_id == league_type_id and row.holds(rank)),
            None,
        )

    def league_type_event(
        self, event_id: int, league_type_id: int, *, sub_type: int = 0, reward_set_id: int = 0
    ) -> LeagueTypeEventDef | None:
        """
        A league's rewards in an event: the first row of the event, sub type and league whose set is
        ``reward_set_id``, any set when that is 0 or less; None for none, where the client raises.

        Client: ``ALeagueTypeScoreEventVO.parseAdditionalXmlFromRoot`` (bundle lines 10268-10276)
        """
        return next(
            (
                row
                for row in self.league_type_events.values()
                if row.event_id == event_id
                and row.sub_type == sub_type
                and row.league_type_id == league_type_id
                and (reward_set_id <= 0 or row.reward_set_id == reward_set_id)
            ),
            None,
        )

    def leaderboard_reward_bands(
        self, event_id: int, reward_set_id: LeaderboardRewardSetId, league_type_id: int = -1
    ) -> tuple[LeaderboardRewardDef, ...]:
        """
        An event's leaderboard rank bands in a reward set, in table order; ``league_type_id=-1`` takes every
        league's.

        Client: ``CastleLeaderBoardRewardsData.getRewardListForDialogList`` (bundle line 112015)
        """
        return tuple(
            row
            for row in self.leaderboard_rewards.values()
            if row.event_id == event_id
            and row.reward_set_id == reward_set_id
            and (league_type_id == -1 or row.league_type_id == league_type_id)
        )

    def is_minute_skip(self, currency_id: CurrencyId | int) -> bool:
        """
        Whether ``currency_id`` is a minute skip: in the minute skips' currency type.

        Raises:
            KeyError: The items have no minute skip currency type, where the client throws

        Client: ``CurrencyData.getMinuteSkips`` and ``getCurrencyRangeByID`` (split.js lines 701896 and 701976)
        """
        return self.currency_types[MINUTE_SKIPS].contains(currency_id)

    def reroll_cost(self, reroll_type: RerollType, count: int) -> RerollCostDef:
        """
        The price of reroll ``count`` of a type, 1 for the first: the row for that count, else the type's row of the
        highest count.

        Raises:
            ValueError: The type has no price rows, where the client throws

        Client: ``CastleRerollCostData.getRerollCostsByTypeAndCount`` (split.js line 125763)
        """
        highest = None
        for row in self._reroll_costs_of(reroll_type):
            if row.reroll_count == count:
                return row
            if highest is None or highest.reroll_count < row.reroll_count:
                highest = row
        if highest is None:
            raise ValueError(f"no reroll prices for {reroll_type!r}")
        return highest

    def alien_reroll_cost(self, rerolls: int, *, rubies: bool) -> RerollCostDef:
        """
        The price of the next alien camp reroll after ``rerolls`` of its kind: the ``AlienRerollCountsResponse``
        ``ruby_rerolls`` for one paid with rubies, else its ``soft_rerolls``. The alien prices go by position in
        the table, not by ``reroll_count``: a soft reroll past the last costs the last's price.

        Raises:
            ValueError: No price at that position, where the client throws

        Client: ``CastleAlienRerollData.getCostHard``, ``getCostSoftByKey``, ``softCountIndex`` and
        ``hardCountIndex`` (split.js lines 666833-666878)
        """
        rows = self._reroll_costs_of(RerollType.ALIEN_CAMP)
        index = min(rerolls, len(rows)) if rubies else min(rerolls, len(rows) - 1)
        if not 0 <= index < len(rows):
            raise ValueError(f"no alien camp reroll price after {rerolls} rerolls")
        return rows[index]

    def free_soft_rerolls(self, reroll_type: RerollType) -> int:
        """
        How many of a type's rerolls cost neither coins nor any event currency.

        Client: ``CastleRerollCostData.getSoftCurrencyFreeRerollCountByType`` (split.js line 125776)
        """
        return sum(row.is_free_without_rubies for row in self._reroll_costs_of(reroll_type))

    def _reroll_costs_of(self, reroll_type: RerollType) -> list[RerollCostDef]:
        return [row for row in self.reroll_costs.values() if row.reroll_type == reroll_type]

    def alien_reroll_odds(self, *, rubies: bool) -> list[AlienRerollChanceDef]:
        """
        The units an alien camp can gain on a reroll paid with rubies or without, fewest first.

        Client: ``CastleAlienRerollData`` (split.js line 666801) and its ``rerollChanceSort``
        """
        rows = self.alien_reroll_chances.values()
        kind = [row for row in rows if (row.for_ruby_rerolls if rubies else row.for_soft_rerolls)]
        return sorted(kind, key=lambda row: row.added_units)

    def message_restriction(self, message_type: MessageType | int) -> MessageRestrictionDef | None:
        """
        A message type's daily limit and level, the first row that names it; None when it has none.

        Client: ``CastleMessageData.getMessageRestrictionVOByMessageType`` (split.js line 672421)
        """
        return next((row for row in self.message_restrictions.values() if row.message_type == message_type), None)

    def reward_list(self, reward_ids: Iterable[int], *, combine: bool = False) -> tuple[Collectable, ...]:
        """
        What the rewards give, one after the other: a campaign's ``reward_ids``, a title's ``reward_id``.

        An id with no reward (-1, or one the items lack) gives nothing.

        Args:
            reward_ids: The rewards, in order
            combine: Add up the duplicates the client adds up, as some of its dialogs ask for

        Client: ``CastleRewardData.getListByIdArray`` (bundle line 142344)
        """
        found = [
            collectable
            for reward_id in reward_ids
            if (reward := self.rewards.get(RewardId(reward_id))) is not None
            for collectable in reward.collectables
        ]
        return Collectable.merged(found) if combine else tuple(found)

    def unit_asset_path(self, wod_id: int, *, index: AssetIndex | None = None) -> str:
        """
        The unit's versioned bundle path.

        Unknown IDs or missing assets raise KeyError. An omitted index loads lazily.
        Client: ``WodPicHelper.addUnitPic`` (bundle lines 2249–2251),
        ``BasicUnitVO.getShopIconURL`` (bundle line 19316).
        """
        row = self.get_unit(wod_id)
        if row is None:
            raise KeyError(f"Unknown unit ID {wod_id}")
        return (index if index is not None else AssetIndex.load()).path(row.asset_name)

    def tool_asset_path(self, wod_id: int, *, index: AssetIndex | None = None) -> str:
        """
        The tool's versioned bundle path, with the client's ToolUnitVO fallback.

        A missing ToolUnitVO asset resolves to ``Unknown_Unit_Tools``; other row
        classes do not use that fallback. Unknown IDs or a missing final asset raise
        KeyError. An omitted index loads lazily.
        Client: ``ToolUnitVO.getVisualClassName`` (bundle lines 6537–6538),
        ``BasicUnitVO.getShopIconURL`` (bundle line 19316).
        """
        row = self.get_tool(wod_id)
        if row is None:
            raise KeyError(f"Unknown tool ID {wod_id}")
        resolved = index if index is not None else AssetIndex.load()
        name = row.asset_name
        if row.sorts_as_tool and name not in resolved.paths:
            name = "Unknown_Unit_Tools"
        return resolved.path(name)

    def get_unit(self, wod_id: int) -> UnitStats | None:
        return self.units.get(wod_id)

    def get_tool(self, wod_id: int) -> ToolStats | None:
        return self.tools.get(wod_id)

    def is_unit(self, wod_id: int) -> bool:
        """Whether the ID is a combat unit rather than a tool or boost item."""
        return wod_id in self.units

    def is_tool(self, wod_id: int) -> bool:
        return wod_id in self.tools

    def unit_sort_key(self, stack: WodAmount) -> tuple[bool, float]:
        """
        A sort key putting units and tools in the client's order: ``sorted(army.courtyard(), key=data.unit_sort_key)``.

        Soldiers come first by ``sort_order`` from the highest, then tools from the lowest
        (:attr:`~empire_core.gamedata.models.UnitStats.sorts_as_tool` decides which is which). Stacks
        that tie keep their order, as Python's and the client's sorts are both stable.

        An id with no unit or tool row sorts as a soldier without a ``sort_order``, logged once per
        id; the client fails there instead (``UnitInventoryList.addUnit`` throws, bundle line 21826).

        Client: ``ClientConstSort.sortByUnitSortOrder`` (bundle line 3108), with ``_unitSortOrderNormal``
        and ``_unitSortOrderInvert`` (bundle lines 3162-3163)
        """
        row = None if stack.item is None else self.units.get(stack.item) or self.tools.get(stack.item)
        if row is None:
            if stack.item not in _warned_unsorted:
                _warned_unsorted.add(stack.item)
                logger.warning(
                    "No unit or tool %s in the game data; it sorts as a soldier without a sortOrder", stack.item
                )
            return False, -sys.float_info.max
        return (True, row.sort_order) if row.sorts_as_tool else (False, -row.sort_order)

    def units_by_role(self, role: UnitRole) -> list[UnitStats]:
        """Every unit of one role (``SoldierUnitVO.role``, bundle line 12590)."""
        return [unit for unit in self.units.values() if unit.role == role]

    def berimond_lane_towers(self, lane: BerimondLane) -> list[BerimondSpecialCampDef]:
        """
        A Battle for Berimond lane's watchtowers, by id.

        Client: ``FactionEventVO.getTowersByLane`` (bundle line 7473)
        """
        return sorted(
            (
                camp
                for camp in self.berimond_special_camps.values()
                if camp.camp_type == BerimondSpecialCampType.WATCHTOWER and camp.lane_id == lane
            ),
            key=lambda camp: camp.special_camp_id,
        )

    def get_horse(self, wod_id: int) -> HorseStats | None:
        """A travel booster by its ``HBW`` value."""
        return self.horses.get(wod_id)

    def get_default_commander(self, commander_id: DefaultCommanderId) -> DefaultCommanderDef | None:
        """A default commander, i.e. one of the negative ``LID`` sentinels."""
        return self.default_commanders.get(commander_id)

    def vip_level(self, points: int) -> VipLevelDef | None:
        """
        The VIP level ``points`` VIP points reach: the one whose range holds them, else the
        top one when points are above 0, else None.

        Client: ``CastleVIPData.getVIPLevelInfoVOByPoints`` (split.js line 245617)
        """
        found = next((level for level in self.vip_levels if level.in_point_range(points)), None)
        if found is None and points > 0 and self.vip_levels:
            return self.vip_levels[-1]
        return found

    def monument_level(self, points: int) -> MonumentLevelDef | None:
        """
        The level a monument with ``points`` upgrade points stands at: counting up from level 1, the last whose
        required points it holds, up to the first level missing from the table. None when it holds none of them.

        Client: ``CastleMonumentData.getLevelInfoByPointsAchieved`` (split.js line 239099), which ignores the kingdom
        """
        return _level_reached(points, self.monument_levels)

    def laboratory_level(self, points: int, kingdom: Kingdom) -> LaboratoryLevelDef | None:
        """
        The level a laboratory in ``kingdom`` with ``points`` upgrade points stands at, counted as
        :meth:`monument_level` counts among that kingdom's levels.

        Client: ``CastleLaboratoryData.getLevelInfoByPointsAchieved`` (split.js line 672219)
        """
        levels = {row.level: row for row in self.laboratory_levels if row.kingdom == kingdom}
        return _level_reached(points, levels)

    def booster_levels(self, booster: BoosterId) -> dict[int, LevelBoosterDef]:
        """
        A King's Market booster's rows by level; of two rows for one level, the last.

        Client: ``CastlePremiumBoostData.parseXML`` (bundle line 81350)
        """
        return {row.level: row for row in self.level_boosters if row.booster == booster}

    def returning_speed_percent(self, level: int) -> int:
        """
        The return speed booster's bonus in percent at ``level``: 0 past the last level.

        Raises:
            KeyError: the table has no row for a level up to its row count, where the client fails too.

        Client: ``CastlePremiumBoostData.getBoostForReturningSpeedLevel`` (bundle line 81686)
        """
        levels = self.booster_levels(BoosterId.RETURNING_SPEED)
        if not levels or level > len(levels):
            return 0
        return levels[level].boost_percent

    def caravan_overloader_percent(self, level: int) -> int:
        """
        The caravan overloader's bonus in percent at ``level``.

        Raises:
            KeyError: the table has no row for ``level``, where the client fails too.

        Client: ``CastlePremiumBoostData.getResourcesTransportablePerCarriage`` (bundle line 81705)
        """
        return self.booster_levels(BoosterId.CARAVAN_OVERLOADER)[level].boost_percent

    def scaling_camp_level(self, scaling_camp_id: ScalingCampId) -> int | None:
        """
        The level an event's difficulty scaling gives a camp.

        A map row that names a scaling camp overrides every other level source,
        which is how a chosen difficulty raises a camp for one player only.
        """
        camp = self.scaling_camps.get(scaling_camp_id) if scaling_camp_id > 0 else None
        return camp.level if camp is not None else None

    def berimond_invasion_camp(self, level: int, faction_id: BerimondFaction | int) -> BerimondInvasionCampDef | None:
        """
        A Berimond invasion camp's row: the one for its level and its owner's faction.

        The table has a row per faction at each level, its ``count_victory`` being the
        camp's level; any faction but ``BerimondFaction.URSIDAE`` (blue) reads as red. A camp's wall, gate
        and cooldown come from this row.

        Client: ``CastleFactionInvasionCampData.parseXML`` and ``getFactionInvasion``
        (split.js lines 575986-576015), used by ``FactionInvasionCampMapObjectVO`` (split.js lines 395129-395193)
        """
        blue = faction_id == BerimondFaction.URSIDAE
        return next(
            (
                camp
                for camp in reversed(list(self.berimond_invasion_camps.values()))
                if camp.count_victory == level and (camp.faction_id == BerimondFaction.URSIDAE) == blue
            ),
            None,
        )

    def event_base_camp_level(self, event_id: int, player_level: int, *, sub_type: int = 0) -> int | None:
        """
        Where an invasion event's camps start for a player of this level.

        Each event sorts players into level bands and gives every band its own
        victory range; a camp's base level is the bottom of that range, which is
        why the same camp is harder for a higher-level player.
        """
        for bracket in self.league_brackets:
            if (
                bracket.event_id == event_id
                and bracket.sub_type == sub_type
                and bracket.min_level <= player_level <= bracket.max_level
            ):
                return bracket.victory_min
        return None

    def league_type(self, league_type_id: int, event_id: int = -1, *, sub_type: int = 0) -> LeagueBracketDef | None:
        """
        A league by the ``LID`` a highscore reply names, within its event.

        The same id is a different level band in every event, and within an
        event in every sub type, so both are part of the key; ``event_id=-1``
        finds the rows of no event.

        Client: ``AScoreEventVO.generateLeagueLevelsList`` (bundle line 14971)
        """
        return _single(
            f"league type {league_type_id} of event {event_id} sub type {sub_type}",
            [
                r
                for r in self.league_brackets
                if r.league_type_id == league_type_id and r.event_id == event_id and r.sub_type == sub_type
            ],
            lambda r: league_type_id,
        )

    def resolve_equipment_effect(self, equipment_effect_id: int) -> EffectDef | None:
        """
        The plain effect an equipment bonus id points at: its equipment effect's, or the effect of that id when no
        equipment effect has it.

        Client: ``EquipmentXml.getEquippableEffectByEquipmentEffect`` (split.js line 713448)
        """
        row = self.equipment_effects.get(equipment_effect_id)
        return self.effects.get(row.effect_id if row is not None else equipment_effect_id)

    def resolve_relic_effect(self, relic_effect_id: int) -> EffectDef | None:
        """
        The plain effect a relic bonus id points at.

        Relic bonuses index the relic effect table, which then names a normal
        effect; the two id spaces overlap and disagree.

        Client: ``RelicBonusVO.parseRelicFromValueArray`` (split.js line 233690)
        """
        relic = self.relic_effects.get(RelicEffectId(relic_effect_id))
        if relic is None:
            return None
        return self.effects.get(relic.effect_id)

    def effect_type_name(self, effect_id: int) -> str:
        """Resolve an effect ID to its effect type's name."""
        effect = self.effects.get(effect_id)
        if effect is None:
            return ""
        effect_type = self.effect_types.get(effect.effect_type_id)
        return effect_type.name if effect_type else ""

    def dungeon_defense(self, victories: int, kingdom_id: Kingdom | int = Kingdom.GREEN) -> DungeonDefence | None:
        """
        The robber baron camp's defense for a victory count in a kingdom.

        A count past the kingdom's highest row reads that row; one below its
        lowest, or a kingdom with no rows, finds None, where the client gets
        ``undefined``. A treasure map dungeon is looked up by its node's own
        ``countVictories`` and its map's ``kID``, as
        ``TreasureDungeonMapObjectVO.skipCooldownCostC2`` does (bundle line 22007).

        Client: ``CastleDungeonData.getDungeon`` (bundle lines 111765-111766)

        Args:
            victories: The robber baron camp's victory count, from ``MapAreaItem.victory_count``
            kingdom_id: The robber baron camp's kingdom, or a treasure map's ``kID``
        """
        rows = [row for row in self.dungeons if row.kingdom_id == kingdom_id]
        if not rows:
            return None
        victories = min(victories, max(row.count_victories for row in rows))
        return next((row for row in rows if row.count_victories == victories), None)

    def raw(self, table: str) -> list[JsonValue]:
        """A server-defined table in RAW_TABLES, exactly as the payload had it."""
        return self.raw_tables.get(table, [])

    # ------------------------------------------------------------------
    # Named lookups
    # ------------------------------------------------------------------
    # Game-data ids change between client releases, so these find a row by
    # the key that identifies it instead. Names match exactly. A miss returns
    # None; a key that matches more than one row raises AmbiguousLookupError
    # with every matching id. Horses have none: the game tells them apart by
    # their place in the travel dialog, so use get_horse or the Horse enum.

    def general(self, name: str) -> GeneralDef | None:
        """A general by its ``generalName``, e.g. ``"Toril"``."""
        return _single(
            f"general {name!r}", [r for r in self.generals.values() if r.name == name], lambda r: r.general_id
        )

    def general_ability(self, name: str, level: int) -> GeneralAbilityDef | None:
        """A general's ability at one level, e.g. ``("PowerSurge", 1)``."""
        return _single(
            f"general ability {name!r} level {level}",
            [r for r in self.general_abilities.values() if r.name == name and r.level == level],
            lambda r: r.ability_id,
        )

    def general_skill(self, general_id: int, name: str, level: int) -> GeneralSkillDef | None:
        """
        One level of a general's skill; the general's id comes from :meth:`general`.

        Skill names repeat across generals, so the general is part of the key.
        """
        return _single(
            f"general {general_id} skill {name!r} level {level}",
            [
                r
                for r in self.general_skills.values()
                if r.general_id == general_id and r.name == name and r.level == level
            ],
            lambda r: r.skill_id,
        )

    def legendary_skill(self, tree_id: int, group_id: int, level: int) -> LegendarySkillDef | None:
        """
        A Legendary skill by its tree, group and level.

        Its ``effectType`` is no key: the same effect sits in more than one tree.
        """
        return _single(
            f"Legendary skill tree {tree_id} group {group_id} level {level}",
            [
                r
                for r in self.legendary_skills.values()
                if r.skill_tree_id == tree_id and r.skill_group_id == group_id and r.level == level
            ],
            lambda r: r.skill_id,
        )

    def currency(self, json_key: str) -> CurrencyDef | None:
        """
        A currency by its ``JSONKey``, e.g. ``"KT"`` for khan tablets.

        C1 and C2 (coins and rubies) are not in this table.

        Client: ``CurrencyData.getXmlCurrencyByKey`` (bundle line 141194)
        """
        return _single(
            f"currency {json_key!r}",
            [r for r in self.currencies.values() if r.json_key == json_key],
            lambda r: r.currency_id,
        )

    def effect_type(self, name: str) -> EffectTypeDef | None:
        """An effect type by name, e.g. ``"fameDefenseBonus"``."""
        return _single(
            f"effect type {name!r}",
            [r for r in self.effect_types.values() if r.name == name],
            lambda r: r.effect_type_id,
        )

    def raid_boss(self, name: str) -> RaidBossDef | None:
        """An alliance raid boss by name, e.g. ``"Necromancer"``."""
        return _single(
            f"raid boss {name!r}", [r for r in self.raid_bosses.values() if r.name == name], lambda r: r.raid_boss_id
        )

    def global_effect(self, name: str) -> GlobalEffectDef | None:
        """
        A global effect by name.

        Names are not quite unique: ``"SpeedBoost"`` is two effects of
        different strength, and asking for it raises with both ids.
        """
        return _single(
            f"global effect {name!r}",
            [r for r in self.global_effects.values() if r.name == name],
            lambda r: r.global_effect_id,
        )

    def unit(self, unit_type: str, level: int | None = None) -> UnitStats | None:
        """
        A unit by its ``type`` and, optionally, level.

        Units have no unique name. A type repeats across levels, and event
        variants of one unit share its type, often with no level to tell them
        apart (``Ogermace`` is both 68 and 7), so a lookup that still matches
        several units raises rather than picking one. A row without a level
        has level -1, as the client reads it, so ``level=-1`` finds those and
        ``level=0`` only a row whose level is 0.
        """
        return _single(
            f"unit {unit_type!r}" + (f" level {level}" if level is not None else ""),
            [r for r in self.units.values() if r.unit_type == unit_type and (level is None or r.level == level)],
            lambda r: r.wod_id,
        )

    def tool(self, tool_type: str, level: int | None = None) -> ToolStats | None:
        """
        A tool by its ``type`` and, optionally, level; see :meth:`unit` for why it can be ambiguous.

        Event copies of a tool share its type (``EliteComboRam`` is both 113 and 564).
        """
        return _single(
            f"tool {tool_type!r}" + (f" level {level}" if level is not None else ""),
            [r for r in self.tools.values() if r.tool_type == tool_type and (level is None or r.level == level)],
            lambda r: r.wod_id,
        )

    def difficulty_effects(self, difficulty_id: EventDifficultyId) -> tuple[EventDifficultyEffectDef, ...]:
        """
        The effects a difficulty gives the event's castellan and commander, in table order.

        Client: ``CastleEventDifficultyScalingData.getDifficultyEffectsByDifficultyID`` (split.js line 718221)
        """
        return tuple(row for row in self.event_difficulty_effects.values() if row.difficulty_id == difficulty_id)

    def collector_event_reward_steps(self, option_id: CollectorEventOptionId) -> tuple[CollectorEventRewardDef, ...]:
        """
        A collector event run's reward steps, fewest currency first.

        Raises:
            KeyError: The data lacks the run, where the client throws

        Client: ``CastleCollectorEventData`` (split.js line 668603), ``CollectEventInfoVO.addCollectEventRewardVO``
        (split.js line 668914); ``CastleCollectorEventRewardDialog.eventSuffix`` (split.js line 481319) reads an
        unknown run's undefined
        """
        if option_id not in self.collector_event_options:
            raise KeyError(option_id)
        steps = [row for row in self.collector_event_rewards if row.option_id == option_id]
        return tuple(sorted(steps, key=lambda row: row.min_currency_amount))

    def donation_reward_steps(
        self, reward_set_id: DonationRewardSetId, donation_type_id: DonationTypeId
    ) -> tuple[DonationRewardDef, ...]:
        """
        An Imperial Patronage reward set's steps for one point type, in table order.

        Client: ``CastleDonationEventData.getRewardVOs_By_RewardSetID_And_PointTypeID`` (split.js line 303445)
        """
        return tuple(
            row
            for row in self.donation_rewards.values()
            if row.reward_set_id == reward_set_id and row.donation_type_id == donation_type_id
        )

    def point_event_quest(
        self, point_event_type: PointEventTypeId, league_id: LeagueType | int, sub_type: int = 0
    ) -> PointEventQuestDef:
        """
        A point event's scoring for a league and sub type: of its type's quests in order, the first row that fits
        both.

        Raises:
            KeyError: The type has no quests, or none fits, where the client throws

        Client: ``APointEventTypeScoreEventVO.parseAdditionalXmlFromRoot`` (split.js line 309911)
        """
        quest_ids = (
            self.point_event_types[point_event_type].quest_ids if point_event_type in self.point_event_types else ()
        )
        for quest_id in quest_ids:
            for quest in self.point_event_quests:
                if (
                    quest_id is not None
                    and quest.quest_id == quest_id
                    and quest.league_type_id == league_id
                    and quest.sub_type == sub_type
                ):
                    return quest
        raise KeyError(f"no point event quest of type {point_event_type} for league {league_id}, sub type {sub_type}")

    def grand_nobility_prize_conditions(
        self, league_id: LeagueType | int
    ) -> dict[GameDataId["Event"], tuple[ScoreCondition, ...]]:
        """
        What scores in each event of the Grand Nobility Prize for a league: of two rows for one event, the last.

        Client: ``LongTermPointEventEventVO.parseAdditionalXmlFromRoot`` and ``parseLongTermPointEventQuest``
        (split.js lines 597368, 597394)
        """
        return {
            row.event_id: row.conditions
            for row in self.grand_nobility_prize_quests
            if row.league_type_id == league_id and row.event_id is not None
        }

    def loot_box_draws(self, loot_box_id: GameDataId["LootBox"], key: MysteryBoxKey) -> tuple[LootBoxDraw, ...]:
        """
        A mystery box's draws when opened with ``key`` and the chance of each, as its info dialog lists them: a
        better key leaves out the lesser rarities.

        Raises:
            KeyError: The box is not in the data
            ValueError: The draws it keeps have no shares, where the client shows no number

        Client: ``MysteryBoxInfoDialog.dataList`` and ``selectKey`` (split.js lines 454168, 454264)
        """
        tombola_id = self.loot_boxes[loot_box_id].tombola_id
        drawn = [
            row for row in self.loot_box_tombolas.values() if row.tombola_id == tombola_id and row.is_drawn_with(key)
        ]
        total = sum(row.shares for row in drawn)
        if drawn and not total:
            raise ValueError(f"loot box {loot_box_id}'s draws with {key!r} have no shares")
        return tuple(
            LootBoxDraw(entry=row, rewards=self.reward_list(row.reward_ids), chance_percent=row.shares / total * 100)
            for row in drawn
        )

    def loot_box_key_chances(self, loot_box_id: GameDataId["LootBox"]) -> dict[MysteryBoxKey, float]:
        """
        The chance, in percent, that opening a mystery box adds a rare, an epic or a legendary key.

        Raises:
            KeyError: The box is not in the data
            ValueError: Its key draws have no shares, where the client shows no number

        Client: ``MysteryBoxInfoDialog.updateKeyToolTip`` (split.js line 454102)
        """
        tombola_id = self.loot_boxes[loot_box_id].key_tombola_id
        rows = [row for row in self.loot_box_key_tombolas.values() if row.tombola_id == tombola_id]
        total = sum(row.shares for row in rows)
        if not total:
            raise ValueError(f"loot box {loot_box_id}'s key draws have no shares")

        def chance(keys: Callable[[LootBoxKeyTombolaEntryDef], int]) -> float:
            return sum(row.shares for row in rows if keys(row) > 0) / total * 100

        return {
            MysteryBoxKey.RARE: chance(lambda row: row.rare_keys),
            MysteryBoxKey.EPIC: chance(lambda row: row.epic_keys),
            MysteryBoxKey.LEGENDARY: chance(lambda row: row.legendary_keys),
        }

    def disassembling_tombola(self, tombola_id: DisassemblingTombolaId) -> tuple[DisassemblingTombolaEntryDef, ...]:
        """
        A construction item disassembling tombola's draws, in table order.

        Client: ``ConstructionItemData.getDisassemblingTobola`` (split.js line 121003)
        """
        return tuple(row for row in self.disassembling_tombolas.values() if row.tombola_id == tombola_id)

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------

    @classmethod
    def parse(cls, version: str, items_data: dict[str, Any]) -> "GameData":
        """Trim a full items payload down to the combat-relevant tables."""
        table_rows = {
            name: source.rows(name, source.entries(items_data))
            for name, source in _TABLES.items()
            if source.items_table not in RAW_TABLES
        }
        default_commanders: Table[DefaultCommanderId, DefaultCommanderDef] = Table(
            DefaultCommanderDef, "commander_id", table_rows["default_commanders"], name="default_commanders"
        )

        data = cls(
            version=version,
            schema_fingerprint=_schema_fingerprint(),
            equipment_sets=EquipmentSetDef.from_rows(items_data.get("equipment_sets")),
            fortifications={
                row.wod_id: row
                for row in _rows(
                    [
                        entry
                        for entry in (items_data.get("buildings") or [])
                        if isinstance(entry, dict)
                        and any(entry.get(key) for key in ("wallBonus", "gateBonus", "moatBonus"))
                    ],
                    FortificationDef,
                )
            },
            tool_categories={r.tool_category_id: r for r in _rows(items_data.get("toolCategories"), ToolCategoryDef)},
            vip_levels=sorted(_rows(items_data.get("viplevels"), VipLevelDef), key=lambda level: level.vip_level_id),
            level_boosters=_rows(items_data.get("levelBoosters"), LevelBoosterDef),
            laboratory_levels=_rows(items_data.get("laboratories"), LaboratoryLevelDef),
            dungeons=_rows(
                items_data.get("dungeons"), DungeonDefence, context={"default_commanders": default_commanders}
            ),
            league_brackets=_rows(items_data.get("leaguetypes"), LeagueBracketDef),
            slums=_rows(items_data.get("slums"), SlumLevelDef),
            building_positions=_rows(items_data.get("buildingPositions"), BuildingPositionDef),
            level_ups=_rows(items_data.get("levelups"), LevelUpDef),
            highscore_bonuses=_rows(items_data.get("highscoreboni"), HighscoreBonusDef),
            collector_event_rewards=_rows(items_data.get("collectorEventRewards"), CollectorEventRewardDef),
            point_event_quests=_rows(items_data.get("pointeventquests"), PointEventQuestDef),
            grand_nobility_prize_quests=_rows(items_data.get("longtermpointeventquests"), GrandNobilityPrizeQuestDef),
            raw_tables={table: items_data[table] for table in RAW_TABLES if isinstance(items_data.get(table), list)},
        )
        data._table_rows = _TableRows(table_rows)
        vars(data)["default_commanders"] = default_commanders
        return data

    @classmethod
    def load(cls, *, refresh: bool = False, cache_dir: str | Path | None = None) -> "GameData":
        """
        The game data for the current items version, downloaded at most once per version.

        The version file is checked on every call, so a game patch invalidates
        the cache on its own. The data is kept for the process and every caller
        gets the same instance while the version holds: it is shared, so treat
        it as read-only and never change its tables or rows. Without a kept copy
        for the version, the disk cache is tried, and only a miss downloads the
        full payload. Concurrent loads, in threads or processes sharing
        ``cache_dir``, make one download between them.

        When the CDN cannot be reached, the data already kept is returned (with
        a warning), even if a newer version could not be fetched. Only a load
        with nothing kept, or with ``refresh=True``, raises. After a failed fetch
        the CDN is not asked again for five minutes.

        Args:
            refresh: Ignore the kept and cached copies and any failure backoff, and re-download
            cache_dir: Where to keep trimmed data (default: XDG cache dir). It is read and
                written only when the kept copy is not current, so a call that finds it
                current returns it whatever ``cache_dir`` it was loaded with.

        Raises:
            NetworkError: Nothing is kept (or ``refresh`` is set) and the CDN could not be
                reached, now or less than five minutes ago
        """
        try:
            return cls._load(refresh, Path(cache_dir) if cache_dir is not None else cache.default_cache_dir())
        except NetworkError as e:
            kept = None if refresh else _loaded
            if kept is None:
                raise
            logger.warning(f"Keeping the loaded game data v{kept.version}: {e}")
            return kept

    @classmethod
    def _load(cls, refresh: bool, directory: Path) -> "GameData":
        global _loaded, _failed_at
        if not refresh and _failed_at is not None and time.monotonic() - _failed_at < cdn.RETRY_AFTER_FAILURE:
            raise NetworkError(
                "The items CDN is unavailable: the last fetch failed less than "
                f"{cdn.RETRY_AFTER_FAILURE:.0f}s ago and is not retried yet"
            )
        try:
            version = cdn.get_items_version()
        except Exception as e:
            with _load_lock:
                _failed_at = time.monotonic()
            raise NetworkError(f"Failed to fetch the items version: {e}") from e

        with _load_lock:
            data = _loaded
            if refresh or data is None or data.version != version:
                cache_file = directory / CACHE_FILENAME_TEMPLATE.format(version=version)
                with cache.locked(cache_file.with_suffix(".lock")):
                    data = None if refresh else cls._read_cache(cache_file, version)
                    if data is None:
                        try:
                            items_data = cdn.fetch_items_data(version)
                        except Exception as e:
                            _failed_at = time.monotonic()
                            raise NetworkError(f"Failed to fetch items data v{version}: {e}") from e
                        data = cls.parse(version, items_data)
                        data._write_cache(cache_file)
                        logger.info(
                            f"Loaded {len(data._table_rows['units'])} units, {len(data._table_rows['tools'])} "
                            f"tools and {len(data.dungeons)} camp defenses (v{version})"
                        )
                _loaded = data
            _failed_at = None
            _check_ids_version(version)
            return data

    @classmethod
    def loaded(cls) -> "GameData | None":
        """
        The data the last :meth:`load` in this process gave, or None; never touches the network.

        It is the instance :meth:`load` hands every caller, so treat it as read-only.
        """
        return _loaded

    @classmethod
    def require(cls) -> "GameData":
        """
        The data loaded in this process, loading it on first use: what the APIs that need game data read.

        :meth:`loaded` when there is data, without touching the network; otherwise
        :meth:`load`, which reads the disk cache when present and downloads only on a
        miss. Threads that call it at once share one download. After a failed load
        it raises without another request for five minutes, as :meth:`load` does.

        Raises:
            GameDataNotLoadedError: Nothing is loaded and the game data cannot be loaded
        """
        data = cls.loaded()
        if data is not None:
            return data
        try:
            return cls.load()
        except NetworkError as e:
            raise GameDataNotLoadedError(f"could not load the game data: {e}") from e

    @classmethod
    def _read_cache(cls, cache_file: Path, version: str) -> "GameData | None":
        if not cache_file.is_file():
            return None
        try:
            payload = json.loads(cache_file.read_text(encoding="utf-8"))
            table_rows = payload.pop("table_rows", {})
            table_digest = payload.pop("table_digest", None)
            token = READING_CACHE.set(True)
            try:
                data = cls.model_validate(payload)
            finally:
                READING_CACHE.reset(token)
        except (OSError, ValueError, AttributeError) as e:
            logger.warning(f"Ignoring unreadable game data cache {cache_file}: {e}")
            return None
        if data.version != version:
            return None
        if data.schema_fingerprint != _schema_fingerprint():
            logger.info(f"Game data cache {cache_file} predates the current tables; re-parsing")
            return None
        if not isinstance(table_rows, dict) or not all(isinstance(text, str) for text in table_rows.values()):
            logger.warning(f"Ignoring unreadable game data cache {cache_file}: its tables are not JSON text")
            return None
        if table_digest != _tables_digest(table_rows):
            logger.warning(f"Ignoring unreadable game data cache {cache_file}: its tables changed after it was written")
            return None
        data._table_rows = _TableRows(table_rows)
        logger.debug(f"Loaded game data v{version} from {cache_file}")
        return data

    def _write_cache(self, cache_file: Path) -> None:
        try:
            tables = self._table_rows.as_text()
            payload = {**self.model_dump(mode="json"), "table_rows": tables, "table_digest": _tables_digest(tables)}
            cache.write_atomic(cache_file, json.dumps(payload, separators=(",", ":")))
        except OSError as e:
            # A read-only cache dir must not fail the load.
            logger.warning(f"Could not cache game data to {cache_file}: {e}")


__all__ = ["GameData"]
