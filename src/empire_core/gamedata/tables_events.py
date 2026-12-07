"""
Typed rows of the event minigame and scaling tables: the difficulty scalings and their commander effects, the event
skins, the fortune teller's readings, the Wheel of Unimaginable Affluence, the collector event, the Imperial
Patronage's donation types and rewards, the Traveling Knights' artifacts and leagues, the point events' quests, the
Grand Nobility Prize's quests, and the mystery box, key and construction item disassembling tombolas.

Each model reads the columns its client value object reads, with the same defaults.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, NewType

from pydantic import Field, field_validator, model_validator

from empire_core.enums import Kingdom, LootBoxRewardCategory, MysteryBoxKey, WearerType
from empire_core.protocol.base import EmpireModel
from empire_core.protocol.js import js_falsy, js_int, js_number_or_none, js_parse_int, js_string

from .collectables import Collectable
from .lenient import GameDataId, GameDataKey
from .models import _landmark_int, _parse_int_or_default, _Row
from .tables import (
    DonationRewardSetId,
    EventDifficultyId,
    LootBoxKeyTombolaId,
    LootBoxTombolaId,
    PackageId,
    RewardId,
    _int_list,
    _text,
    row_id,
)

if TYPE_CHECKING:
    from .ids import CurrencyId, Effect, Event, LeagueType


EventDifficultyEffectId = NewType("EventDifficultyEffectId", int)
"""The id of an ``eventAutoScalingLordEffects`` row, an effect a difficulty gives the event's commanders, that
:attr:`GameData.event_difficulty_effects` describes."""

EventSkinId = NewType("EventSkinId", int)
"""The id of an ``eventSkins`` row, a seasonal look of the game that :attr:`GameData.event_skins` describes."""

FortuneTellerClassId = NewType("FortuneTellerClassId", int)
"""The id of a ``fortuneTellerClasses`` row, the fortune teller's reading of one try of the day, that
:attr:`GameData.fortune_teller_classes` describes; the tries count up from 1."""

AffluenceWheelWinClassId = NewType("AffluenceWheelWinClassId", int)
"""The id of a ``saleDaysLuckyWheelClasses`` row, a Wheel of Unimaginable Affluence win class that
:attr:`GameData.affluence_wheel_win_classes` describes; the classes count up from 1."""

AffluenceWheelRewardSetId = NewType("AffluenceWheelRewardSetId", int)
"""The id of a ``saleDaysLuckyWheelRewardSets`` row, a Wheel of Unimaginable Affluence jackpot set that
:attr:`GameData.affluence_wheel_reward_sets` describes."""

CollectorEventOptionId = NewType("CollectorEventOptionId", int)
"""The id of a ``collectorEventOptions`` row, one run of the collector event, that
:attr:`GameData.collector_event_options` describes."""

CollectorEventRewardId = NewType("CollectorEventRewardId", int)
"""The id of a ``collectorEventRewards`` row, a collector event reward step that
:attr:`GameData.collector_event_rewards` describes."""

DonationTypeId = NewType("DonationTypeId", int)
"""The id of a ``donationTypes`` row, an Imperial Patronage point type that :attr:`GameData.donation_types`
describes."""

DonationRewardId = NewType("DonationRewardId", int)
"""The id of a ``donationRewards`` row, an Imperial Patronage reward step that :attr:`GameData.donation_rewards`
describes."""

ArtifactId = NewType("ArtifactId", int)
"""The id of an ``artifacts`` row, a Traveling Knights artifact that :attr:`GameData.artifacts` describes."""

ArtifactLeagueId = NewType("ArtifactLeagueId", int)
"""The id of an ``artifactsLeagues`` row, a Traveling Knights league that :attr:`GameData.artifact_leagues`
describes."""

PointEventTypeId = NewType("PointEventTypeId", int)
"""The id of a ``pointeventtypes`` row, which point event quests a point event runs, that
:attr:`GameData.point_event_types` describes."""

PointEventQuestId = NewType("PointEventQuestId", int)
"""The id of a ``pointeventquests`` row, a point event's scoring for one league, that
:attr:`GameData.point_event_quests` describes."""

GrandNobilityPrizeQuestId = NewType("GrandNobilityPrizeQuestId", int)
"""The id of a ``longtermpointeventquests`` row, the Grand Nobility Prize's scoring of one event for one league, that
:attr:`GameData.grand_nobility_prize_quests` describes."""

LootBoxTombolaEntryId = NewType("LootBoxTombolaEntryId", int)
"""The id of a ``lootBoxTombolas`` row, one draw of a mystery box, that :attr:`GameData.loot_box_tombolas`
describes."""

LootBoxKeyTombolaEntryId = NewType("LootBoxKeyTombolaEntryId", int)
"""The id of a ``lootBoxKeyTombolas`` row, one key draw of a mystery box, that :attr:`GameData.loot_box_key_tombolas`
describes."""

DisassemblingTombolaId = NewType("DisassemblingTombolaId", int)
"""A construction item disassembling tombola: which :attr:`GameData.disassembling_tombolas` rows it draws from. Not a
row of its own."""

DisassemblingTombolaEntryId = NewType("DisassemblingTombolaEntryId", int)
"""The ``constructionItemDisassemblingTombolaID`` of a ``constructionItemDisassemblingTombolas`` row, which the client
never reads.

The rows have no name, so no generated enum names them; this type marks the id space instead.
"""


def _int(value: object) -> int:
    """``parseInt(getValueOrDefault(key, row, "0"))``."""
    return _parse_int_or_default(value, 0)


def _int_attribute(value: object) -> int:
    """``int(CastleXMLUtils.getIntAttribute(key, row, -1))``: -1 when missing, 0 where ``parseInt`` gives NaN."""
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    if js_falsy(value):
        return -1
    parsed = js_parse_int(value)
    return 0 if parsed is None else parsed


def _int_or_nan(value: object) -> int | None:
    """``parseInt(value || "")``: None where the client reads NaN."""
    return _landmark_int(value, "")


def _client_flag(value: object) -> bool:
    """``ClientConstUtils.getBooleanFromString(getValueOrDefault(key, row, "0"))``: anything but ``"0"`` is true."""
    if isinstance(value, bool):
        return value
    return not js_falsy(value) and js_string(value) != "0"


def _reward_ids(value: object) -> list[int]:
    """``CollectableParser.createListsFromRewardIdsString`` (split.js line 211822): the ``,`` parts above 0."""
    return [reward_id for reward_id in _int_list(value) if reward_id > 0]


def _int_array(value: object) -> list[int | None]:
    """``CastleXMLUtils.getIntArrayFromString(value, ",")``: ``parseInt`` of each non-empty part, NaN as None."""
    if isinstance(value, (list, tuple)):
        return list(value)
    return [js_parse_int(part) for part in _text(value).split(",") if part]


class EventDifficultyScalingDef(_Row):
    """
    How hard an event difficulty makes the event's defenders.

    Client: ``EventAutoScalingVO.parseXML`` (split.js line 718932), keyed by ``difficultyID`` in
    ``CastleEventDifficultyScalingData.parseXML`` (split.js line 718188); ``EventAutoScalingDifficultyVO.multiplier``
    (split.js line 718702) reads it for the difficulty dialog
    """

    difficulty_id: EventDifficultyId = Field(validation_alias="difficultyID", description="The difficulty")
    npc_defense_score_multiplier: int = Field(
        validation_alias="npcDefenseScoreMultiplier",
        default=0,
        description="The defenders' strength in percent, which the difficulty dialog shows as the troop bonus",
    )

    _id = field_validator("difficulty_id", mode="before")(row_id)
    _ints = field_validator("npc_defense_score_multiplier", mode="before")(_int)


class EventDifficultyEffectDef(_Row):
    """
    An effect a difficulty gives the event's castellan or commander, as a range of values.

    Client: ``EventAutoScalingDifficultyEffectVO.parseXML`` (split.js line 718802), listed by difficulty in
    ``CastleEventDifficultyScalingData.parseXML`` (split.js line 718168)
    """

    effect_row_id: EventDifficultyEffectId = Field(
        validation_alias="eventAutoScalingLordEffectID", description="The effect row"
    )
    difficulty_id: EventDifficultyId = Field(
        validation_alias="difficultyID", default=EventDifficultyId(0), description="The difficulty that gives it"
    )
    effect_group: str = Field(
        validation_alias="effectGroup", default="0", description="The group it is listed in, e.g. wallGroup"
    )
    effect_id: GameDataId["Effect"] = Field(validation_alias="effectID", default=0, description="The effect")
    min_value: int = Field(validation_alias="minValue", default=0, description="Its lowest value")
    max_value: int = Field(validation_alias="maxValue", default=0, description="Its highest value")
    wearer: GameDataId[WearerType] = Field(
        validation_alias="wearerID", default=0, description="Who gets it: the castellan or the commander"
    )

    _id = field_validator("effect_row_id", mode="before")(row_id)
    _ints = field_validator("difficulty_id", "effect_id", "min_value", "max_value", "wearer", mode="before")(_int)

    @field_validator("effect_group", mode="before")
    @classmethod
    def _group(cls, value: object) -> str:
        return _text(value, "0")


class EventSkinDef(_Row):
    """
    A seasonal look of the game that an event skin event (61) puts on.

    The client reads the first row with the event's skin id; this table keeps the last of two rows with one id.

    Client: ``EventSkinEventVO.parseAdditionalXmlFromRoot`` and ``getDestXmlNodeFromSkinId`` (split.js lines 187916,
    187951)
    """

    skin_id: EventSkinId = Field(validation_alias="eventSkinID", description="The skin")
    kingdoms: tuple[GameDataId[Kingdom] | None, ...] = Field(
        validation_alias="kIDs",
        default=(Kingdom.GREEN,),
        description="The kingdoms it shows in; None for a kingdom id that is no number",
    )
    skin: str = Field(validation_alias="eventType", default="", description="Its look, e.g. Winter")
    has_castle_skin: bool = Field(
        validation_alias="hasIsoSkin", default=False, description="Whether it changes the castle view"
    )
    has_world_map_skin: bool = Field(
        validation_alias="hasWorldMapSkin", default=False, description="Whether it changes the world map"
    )

    _id = field_validator("skin_id", mode="before")(row_id)
    _flags = field_validator("has_castle_skin", "has_world_map_skin", mode="before")(_client_flag)

    @field_validator("kingdoms", mode="before")
    @classmethod
    def _kingdoms(cls, value: object) -> object:
        if isinstance(value, (list, tuple)):
            return value
        return [js_parse_int(part) for part in _text(value, "0").split(",")]

    @field_validator("skin", mode="before")
    @classmethod
    def _skin(cls, value: object) -> str:
        return _text(value)


class FortuneTellerClassDef(_Row):
    """
    The fortune teller's reading of one try of the day: its price and the rewards it can give.

    Client: ``FortuneTellerClassVO.parseXML`` (split.js line 717781), keyed by id in
    ``CastleFortuneTellerData.parseXML`` (split.js line 717728)
    """

    class_id: FortuneTellerClassId = Field(validation_alias="fortuneTellerClassID", description="The try it prices")
    reward_ids: tuple[RewardId, ...] = Field(
        validation_alias="rewardIDs", default=(), description="The rewards it can give"
    )
    cost_rubies: int = Field(validation_alias="c2Cost", default=0, description="Rubies it costs")
    top_reward_id: RewardId = Field(
        validation_alias="toprewardID", default=RewardId(0), description="The best reward, which the dialog shows"
    )

    _id = field_validator("class_id", mode="before")(row_id)
    _ints = field_validator("cost_rubies", "top_reward_id", mode="before")(_int)
    _ids = field_validator("reward_ids", mode="before")(_int_list)


class AffluenceWheelWinClassDef(_Row):
    """
    A Wheel of Unimaginable Affluence win class: the spins to the next class, the rubies a skipped spin costs, and the
    preview.

    Client: ``SaleDaysLuckyWheelData.parseXml`` and ``getActivityRewardThresholds`` (split.js lines 717597, 717655),
    the preview read by ``CollectableParser.createListFromRewardIdsString`` (split.js line 211806)
    """

    win_class_id: AffluenceWheelWinClassId = Field(
        validation_alias="saleDaysLuckyWheelClassID", description="The win class"
    )
    spins_to_next_class: int = Field(
        validation_alias="neededSpinsForNextClass", default=0, description="Spins that reach the next class"
    )
    rubies_per_skipped_spin: float = Field(
        validation_alias="C2PerSkippedSpin", default=0.0, description="Rubies each spin skipped to the next class costs"
    )
    preview_reward_ids: tuple[RewardId, ...] = Field(
        validation_alias="normalPreview", default=(), description="The rewards the wheel previews"
    )
    is_activity_reward_threshold: bool = Field(
        validation_alias="activityRewardThreshold",
        default=False,
        description="Whether the class is one of the thresholds the wheel's activity rewards count",
    )

    _id = field_validator("win_class_id", mode="before")(row_id)
    _ints = field_validator("spins_to_next_class", mode="before")(_int)
    _ids = field_validator("preview_reward_ids", mode="before")(_reward_ids)

    @field_validator("rubies_per_skipped_spin", mode="before")
    @classmethod
    def _number(cls, value: object) -> float:
        number = js_number_or_none(_text(value, "0"))
        return 0.0 if number is None else float(number)

    @field_validator("is_activity_reward_threshold", mode="before")
    @classmethod
    def _threshold(cls, value: object) -> bool:
        return value if isinstance(value, bool) else not js_falsy(value)


class AffluenceWheelRewardSetDef(_Row):
    """
    A Wheel of Unimaginable Affluence jackpot set: the rewards a jackpot spin can win.

    Client: ``SaleDaysLuckyWheelData.parseXml`` (split.js line 717597),
    ``LuckyWheelData.createRewardItemsMappedToSetID`` (split.js line 95335) and
    ``CollectableParser.createListFromRewardIdsString`` (split.js line 211806)
    """

    reward_set_id: AffluenceWheelRewardSetId = Field(
        validation_alias="saleDaysLuckyWheelRewardSetID", description="The jackpot set"
    )
    reward_ids: tuple[RewardId, ...] = Field(validation_alias="rewardIDs", default=(), description="Its rewards")

    _id = field_validator("reward_set_id", mode="before")(row_id)
    _ids = field_validator("reward_ids", mode="before")(_reward_ids)


class CollectorEventOptionDef(_Row):
    """
    One run of the collector event: its currency, its keys and how it looks.

    :meth:`GameData.collector_event_reward_steps` gives its rewards.

    Client: ``CollectEventInfoVO`` (split.js line 668813), keyed by id in ``CastleCollectorEventData`` (split.js
    line 668591)
    """

    option_id: CollectorEventOptionId = Field(validation_alias="collectorEventOptionID", description="The run")
    currency_id: GameDataId["CurrencyId"] = Field(
        validation_alias="collectorCurrencyID", default=0, description="The currency it collects"
    )
    key_currency_id: GameDataId["CurrencyId"] = Field(
        validation_alias="collectorKeyCurrencyID", default=0, description="Its key currency"
    )
    key_boost: int = Field(validation_alias="collectorKeyBoost", default=0, description="The boost each key adds")
    key_limit: int = Field(validation_alias="collectorKeyLimit", default=0, description="The most keys that count")
    key_package_id: PackageId = Field(
        validation_alias="collectorKeyPackageID", default=PackageId(0), description="The package that sells its keys"
    )
    base_boost: int = Field(validation_alias="baseCollectorBoost", default=0, description="The boost before any key")
    start_currency_amount: int = Field(
        validation_alias="eventStartCurrencyAmount", default=0, description="The currency you start the run with"
    )
    daily_currency_increase: int = Field(
        validation_alias="dailyCurrencyIncrease", default=0, description="The currency added each day"
    )
    skin_name: str = Field(
        validation_alias="collectorEventSkinName", default="Default", description="Its look, e.g. Halloween"
    )
    color: int | None = Field(
        validation_alias="collectorEventColor",
        default=0xFF88FF,
        description="Its colour as an RGB number; None when the column is no hex number",
    )

    _id = field_validator("option_id", mode="before")(row_id)
    _ints = field_validator(
        "currency_id",
        "key_currency_id",
        "key_boost",
        "key_limit",
        "key_package_id",
        "base_boost",
        "start_currency_amount",
        "daily_currency_increase",
        mode="before",
    )(_int)

    @field_validator("skin_name", mode="before")
    @classmethod
    def _skin(cls, value: object) -> str:
        return _text(value, "Default")

    @field_validator("color", mode="before")
    @classmethod
    def _color(cls, value: object) -> int | None:
        if isinstance(value, int) and not isinstance(value, bool):
            return value
        return js_parse_int("0x" + _text(value, "FF88FF"))


class CollectorEventRewardDef(_Row):
    """
    A collector event reward step: what collecting enough of the run's currency gives.

    Client: ``CollectorEventRewardVO`` (split.js line 669060), added to its run in ``CastleCollectorEventData``
    (split.js line 668603)
    """

    reward_row_id: CollectorEventRewardId = Field(validation_alias="collectorEventRewardsID", description="The step")
    option_id: CollectorEventOptionId = Field(
        validation_alias="eventOptionID", default=CollectorEventOptionId(0), description="The run it belongs to"
    )
    min_currency_amount: int = Field(
        validation_alias="minCurrencyAmount", default=0, description="The currency the step needs"
    )
    reward_id: RewardId = Field(validation_alias="rewardID", default=RewardId(0), description="What it gives")

    _id = field_validator("reward_row_id", mode="before")(row_id)
    _ints = field_validator("option_id", "min_currency_amount", "reward_id", mode="before")(_int)


class DonationTypeDef(_Row):
    """
    An Imperial Patronage point type, which donation items earn points of.

    Client: ``DonationTypeVO.parseXmlNode`` (split.js line 575487), keyed by id in ``CastleDonationEventData.parseXml``
    (split.js line 303392)
    """

    donation_type_id: DonationTypeId = Field(validation_alias="donationTypeID", description="The point type")
    name: str = Field(default="", description="Its name, e.g. builder")

    _id = field_validator("donation_type_id", mode="before")(row_id)

    @field_validator("name", mode="before")
    @classmethod
    def _name(cls, value: object) -> str:
        return _text(value)


class DonationRewardDef(_Row):
    """
    An Imperial Patronage reward step: what enough points of one type give in one reward set.

    Client: ``DonationRewardVO.parseXmlNode`` (split.js line 575526), keyed by id in
    ``CastleDonationEventData.parseXml`` (split.js line 303406)
    """

    donation_reward_id: DonationRewardId = Field(validation_alias="donationRewardID", description="The step")
    reward_set_id: DonationRewardSetId = Field(
        validation_alias="rewardSetID", default=DonationRewardSetId(-1), description="The reward set it belongs to"
    )
    donation_type_id: DonationTypeId = Field(
        validation_alias="donationTypeID", default=DonationTypeId(-1), description="The point type it counts"
    )
    min_points: int = Field(validation_alias="minPoints", default=-1, description="The points the step needs")
    reward_id: RewardId = Field(validation_alias="rewardID", default=RewardId(-1), description="What it gives")

    _id = field_validator("donation_reward_id", mode="before")(row_id)
    _ints = field_validator("reward_set_id", "donation_type_id", "min_points", "reward_id", mode="before")(
        _int_attribute
    )


class ArtifactDef(_Row):
    """
    A Traveling Knights artifact: the parts that make it up.

    Client: ``ArtifactEventVO.parseArtifact`` (split.js line 304817), which takes the last row with the league's
    artifact id
    """

    artifact_id: ArtifactId = Field(validation_alias="artifactID", description="The artifact")
    artifact_type: str = Field(validation_alias="artifactType", default="", description="Its kind, e.g. Grail")
    parts: int | None = Field(
        validation_alias="artifactParts", default=None, description="The parts it has; None when unreadable"
    )

    _id = field_validator("artifact_id", mode="before")(row_id)
    _ints = field_validator("parts", mode="before")(_int_or_nan)

    @field_validator("artifact_type", mode="before")
    @classmethod
    def _type(cls, value: object) -> str:
        return _text(value)


class ArtifactLeagueDef(_Row):
    """
    A Traveling Knights league: the levels it is for, the price of a part, the artifact and its reward.

    Client: ``ArtifactEventVO.parseAdditionalXmlFromRoot`` (split.js line 304792), which takes the last row with the
    event's ``ALID`` and reads the rewards by ``CollectableParser.createListFromRewardIdsString`` (split.js line 211806)
    """

    league_id: ArtifactLeagueId = Field(validation_alias="artifactsLeagueID", description="The league")
    min_level: int | None = Field(
        validation_alias="minLevel", default=None, description="The lowest level it is for; None when unreadable"
    )
    max_level: int | None = Field(
        validation_alias="maxLevel", default=None, description="The highest level it is for; None when unreadable"
    )
    part_price_rubies: int | None = Field(
        validation_alias="artifactPrice", default=None, description="Rubies a part costs; None when unreadable"
    )
    reward_ids: tuple[RewardId, ...] = Field(
        validation_alias="rewardIDs", default=(), description="What finishing the artifact gives"
    )
    artifact_id: ArtifactId | None = Field(
        validation_alias="artifactID", default=None, description="The artifact; None when unreadable"
    )

    _id = field_validator("league_id", mode="before")(row_id)
    _ints = field_validator("min_level", "max_level", "part_price_rubies", "artifact_id", mode="before")(_int_or_nan)
    _ids = field_validator("reward_ids", mode="before")(_reward_ids)


class ScoreCondition(EmpireModel):
    """
    What a point event scores, and the points it gives.

    Client: ``ScoreConditionVO`` (split.js line 307667), built from a ``conditions`` part split at ``+`` and the
    ``pointsPerTier`` value at the same place
    """

    points: int | None = Field(description="The points it gives; None when unreadable")
    name: str = Field(description="What it counts, e.g. collectTax")
    amount: int = Field(description="How much of it scores the points")
    target: int = Field(default=-1, description="The condition's target, e.g. the fame a camp needs; -1 for none")


def _score_conditions(conditions: object, points_per_tier: object) -> list[ScoreCondition]:
    """The conditions of a quest row; a row whose conditions and points differ in count is refused, as the client
    throws."""
    parts = [part.split("+") for part in _text(conditions).split("#")]
    points = _int_array(points_per_tier)
    if len(points) != len(parts):
        raise ValueError(f"{len(parts)} conditions but {len(points)} points per tier")
    return [
        ScoreCondition(
            points=points[index],
            name=part[0],
            amount=js_int(part[1] if len(part) > 1 else None),
            target=js_int(part[2]) if len(part) > 2 else -1,
        )
        for index, part in enumerate(parts)
    ]


def is_score_condition_column(column: str) -> bool:
    """The column a quest row's conditions read beyond their own."""
    return column == "pointsPerTier"


class _QuestRow(_Row):
    conditions: tuple[ScoreCondition, ...] = Field(default=(), description="What it scores, in order")

    @model_validator(mode="before")
    @classmethod
    def _read_conditions(cls, row: object) -> object:
        if not isinstance(row, dict) or not isinstance(row.get("conditions", ""), str):
            return row
        return {**row, "conditions": _score_conditions(row.get("conditions"), row.get("pointsPerTier"))}


class PointEventTypeDef(_Row):
    """
    Which quests a point event runs: one per league, the first that fits the league and sub type.

    Client: ``APointEventTypeScoreEventVO.parseAdditionalXmlFromRoot`` (split.js line 309911), which takes the last
    row with the event's ``PET``
    """

    point_event_type_id: PointEventTypeId = Field(validation_alias="pointEventTypeID", description="The point event")
    quest_ids: tuple[PointEventQuestId | None, ...] = Field(
        validation_alias="pointEventQuestIDs",
        default=(),
        description="Its quests, in the order they are tried; None for an id that is no number",
    )

    _id = field_validator("point_event_type_id", mode="before")(row_id)
    _ids = field_validator("quest_ids", mode="before")(_int_array)


class PointEventQuestDef(_QuestRow):
    """
    A point event's scoring for one league: what scores, the points each reward needs and how many places rank.

    Client: ``APointEventTypeScoreEventVO.parseAdditionalXmlFromRoot`` and ``parsePointEventQuest`` (split.js lines
    309911, 309992)
    """

    quest_id: PointEventQuestId = Field(validation_alias="pointEventQuestID", description="The quest")
    league_type_id: GameDataId["LeagueType"] | None = Field(
        validation_alias="leaguetypeID", default=None, description="The league it is for; None when unreadable"
    )
    sub_type: int = Field(validation_alias="subType", default=0, description="The score's sub type it is for")
    kingdom: GameDataId[Kingdom] = Field(
        validation_alias="kID", default=-1, description="The kingdom it scores in; -1 for every kingdom"
    )
    top_x: tuple[int | None, ...] = Field(
        validation_alias="topXValue",
        default=(),
        description="How many places the ranking rewards; None for a value that is no number",
    )
    points_for_rewards: tuple[int, int, int] = Field(
        default=(0, 0, 0),
        description="The points each of the three rewards needs, before the event's point scale",
    )
    has_hidden_ranking: bool = Field(
        validation_alias="hasInvisibleRanking", default=False, description="Whether the event shows no ranking"
    )

    _id = field_validator("quest_id", mode="before")(row_id)
    _league = field_validator("league_type_id", mode="before")(_int_or_nan)
    _ints = field_validator("sub_type", mode="before")(_int)
    _top_x = field_validator("top_x", mode="before")(_int_array)

    @model_validator(mode="before")
    @classmethod
    def _read_points(cls, row: object) -> object:
        if not isinstance(row, dict) or "points_for_rewards" in row:
            return row
        keys = ("neededPointsForReward1", "neededPointsForReward2", "neededPointsForReward3")
        return {**row, "points_for_rewards": tuple(js_int(row.get(key)) for key in keys)}

    @field_validator("kingdom", mode="before")
    @classmethod
    def _kingdom(cls, value: object) -> int:
        return _parse_int_or_default(value, -1)

    @field_validator("has_hidden_ranking", mode="before")
    @classmethod
    def _hidden(cls, value: object) -> bool:
        # 0 != parseInt(...): NaN counts as hidden
        return value if isinstance(value, bool) else not js_falsy(value) and js_parse_int(value) != 0

    def reward_points(self, point_scale: int) -> tuple[int, int, int]:
        """
        The points each of the three rewards needs at the event's ``point_scale``, which scales all but the first.

        Client: ``APointEventTypeScoreEventVO.parsePointEventQuest`` (split.js line 310017)
        """
        first, second, third = self.points_for_rewards
        return first, second * point_scale, third * point_scale


def is_point_event_quest_column(column: str) -> bool:
    """The columns a point event quest row reads beyond its fields."""
    return is_score_condition_column(column) or column.startswith("neededPointsForReward")


class GrandNobilityPrizeQuestDef(_QuestRow):
    """
    The Grand Nobility Prize's scoring of one event for one league.

    Client: ``LongTermPointEventEventVO.parseAdditionalXmlFromRoot`` and ``parseLongTermPointEventQuest`` (split.js
    lines 597368, 597394)
    """

    quest_id: GrandNobilityPrizeQuestId = Field(validation_alias="pointEventQuestID", description="The quest")
    league_type_id: GameDataId["LeagueType"] | None = Field(
        validation_alias="leaguetypeID", default=None, description="The league it is for; None when unreadable"
    )
    event_id: GameDataId["Event"] | None = Field(
        validation_alias="subEventID", default=None, description="The event it scores; None when unreadable"
    )

    _id = field_validator("quest_id", mode="before")(row_id)
    _ints = field_validator("league_type_id", "event_id", mode="before")(_int_or_nan)


_REWARD_CATEGORIES = {
    1: LootBoxRewardCategory.COMMON,
    2: LootBoxRewardCategory.RARE,
    3: LootBoxRewardCategory.EPIC,
    4: LootBoxRewardCategory.LEGENDARY,
}

_HIGHEST_KEYS: dict[str, MysteryBoxKey] = {
    LootBoxRewardCategory.COMMON: MysteryBoxKey.COMMON,
    LootBoxRewardCategory.RARE: MysteryBoxKey.RARE,
    LootBoxRewardCategory.EPIC: MysteryBoxKey.EPIC,
    LootBoxRewardCategory.LEGENDARY: MysteryBoxKey.LEGENDARY,
}


class LootBoxTombolaEntryDef(_Row):
    """
    One draw of a mystery box's tombola: its rewards, their rarity and its share of the draws.

    Client: ``LootBoxTombolaVO.parseXML`` (split.js line 577995), keyed by ``entryID`` in
    ``CastleLootBoxDataXML.parseXML`` (split.js line 577744)
    """

    entry_id: LootBoxTombolaEntryId = Field(validation_alias="entryID", description="The draw")
    tombola_id: LootBoxTombolaId = Field(
        validation_alias="tombolaID", default=LootBoxTombolaId(0), description="The tombola it belongs to"
    )
    reward_category: GameDataKey[LootBoxRewardCategory] = Field(
        validation_alias="rewardCategory", default="0", description="Its rarity; empty for a number past Legendary"
    )
    reward_ids: tuple[RewardId, ...] = Field(validation_alias="rewardIDs", default=(), description="What it gives")
    shares: int = Field(default=0, description="Its share of the draws")

    _id = field_validator("entry_id", mode="before")(row_id)
    _ints = field_validator("tombola_id", "shares", mode="before")(_int)
    _ids = field_validator("reward_ids", mode="before")(_int_list)

    @field_validator("reward_category", mode="before")
    @classmethod
    def _category(cls, value: object) -> object:
        if isinstance(value, LootBoxRewardCategory):
            return value
        number = _int(value)
        if number > 0:
            return _REWARD_CATEGORIES.get(number, "")
        return _text(value, "0")

    def is_drawn_with(self, key: MysteryBoxKey) -> bool:
        """
        Whether opening the box with ``key`` can draw it: each better key leaves out one more of the lesser rarities.

        Client: ``MysteryBoxInfoDialog.dataList`` (split.js line 454168), its keys counted from the common one as in
        ``updateKeyToolTip`` (split.js line 454102)
        """
        highest = _HIGHEST_KEYS.get(self.reward_category)
        return highest is None or key <= highest


class LootBoxKeyTombolaEntryDef(_Row):
    """
    One key draw of a mystery box: the better keys it adds and its share of the draws.

    Client: ``LootBoxKeyTombolaVO.parseXML`` (split.js line 577906), keyed by ``entryID`` in
    ``CastleLootBoxDataXML.parseXML`` (split.js line 577751)
    """

    entry_id: LootBoxKeyTombolaEntryId = Field(validation_alias="entryID", description="The key draw")
    tombola_id: LootBoxKeyTombolaId = Field(
        validation_alias="tombolaID", default=LootBoxKeyTombolaId(0), description="The key tombola it belongs to"
    )
    rare_keys: int = Field(validation_alias="addRareMysteryBoxKey", default=0, description="Rare keys it adds")
    epic_keys: int = Field(validation_alias="addEpicMysteryBoxKey", default=0, description="Epic keys it adds")
    legendary_keys: int = Field(
        validation_alias="addLegendaryMysteryBoxKey", default=0, description="Legendary keys it adds"
    )
    shares: int = Field(default=0, description="Its share of the key draws")

    _id = field_validator("entry_id", mode="before")(row_id)
    _ints = field_validator("tombola_id", "rare_keys", "epic_keys", "legendary_keys", "shares", mode="before")(_int)


class LootBoxDraw(EmpireModel):
    """
    A mystery box draw as the box's info dialog lists it for one key: what it gives and its chance.

    Client: ``MysteryBoxInfoDialog.dataList`` (split.js line 454168)
    """

    entry: LootBoxTombolaEntryDef = Field(description="The draw")
    rewards: tuple[Collectable, ...] = Field(description="What it gives")
    chance_percent: float = Field(description="Its chance with the key, in percent")


class DisassemblingTombolaEntryDef(_Row):
    """
    One draw of a construction item disassembling tombola: its reward and its share of the draws.

    Client: ``ConstructionItemDisassemblingTombolaVO.parseXML`` (split.js line 403269), listed by tombola in
    ``ConstructionItemData.parseFromXML`` (split.js line 120629)
    """

    entry_id: DisassemblingTombolaEntryId = Field(
        validation_alias="constructionItemDisassemblingTombolaID", description="The draw"
    )
    tombola_id: DisassemblingTombolaId = Field(
        validation_alias="tombolaID", default=DisassemblingTombolaId(0), description="The tombola it belongs to"
    )
    shares: int = Field(default=0, description="Its share of the draws")
    reward_id: RewardId = Field(validation_alias="rewardID", default=RewardId(0), description="What it gives")

    _id = field_validator("entry_id", mode="before")(row_id)
    _ints = field_validator("tombola_id", "shares", "reward_id", mode="before")(_int)


__all__ = [
    "AffluenceWheelRewardSetDef",
    "AffluenceWheelRewardSetId",
    "AffluenceWheelWinClassDef",
    "AffluenceWheelWinClassId",
    "ArtifactDef",
    "ArtifactId",
    "ArtifactLeagueDef",
    "ArtifactLeagueId",
    "CollectorEventOptionDef",
    "CollectorEventOptionId",
    "CollectorEventRewardDef",
    "CollectorEventRewardId",
    "DisassemblingTombolaEntryDef",
    "DisassemblingTombolaEntryId",
    "DisassemblingTombolaId",
    "DonationRewardDef",
    "DonationRewardId",
    "DonationTypeDef",
    "DonationTypeId",
    "EventDifficultyEffectDef",
    "EventDifficultyEffectId",
    "EventDifficultyScalingDef",
    "EventSkinDef",
    "EventSkinId",
    "FortuneTellerClassDef",
    "FortuneTellerClassId",
    "GrandNobilityPrizeQuestDef",
    "GrandNobilityPrizeQuestId",
    "LootBoxDraw",
    "LootBoxKeyTombolaEntryDef",
    "LootBoxKeyTombolaEntryId",
    "LootBoxTombolaEntryDef",
    "LootBoxTombolaEntryId",
    "PointEventQuestDef",
    "PointEventQuestId",
    "PointEventTypeDef",
    "PointEventTypeId",
    "ScoreCondition",
    "is_point_event_quest_column",
    "is_score_condition_column",
]
