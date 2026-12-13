"""
The running events as the state keeps them, the events that have a scoreboard, and a page of one
as ``client.events.get_scores`` returns it.
"""

from __future__ import annotations

import logging
import math
import time
from collections.abc import Mapping
from typing import TYPE_CHECKING, Annotated, Any, ClassVar, Literal, NoReturn, TypeAlias, TypeVar, Union

from pydantic import AfterValidator, ConfigDict, Field, JsonValue, SerializeAsAny, ValidationError, field_validator
from typing_extensions import TypeAliasType

from empire_core.castle.models.castles import NameCastleInvitationResponse
from empire_core.castle.models.kingdoms import KingdomInfoResponse
from empire_core.enums import BerimondFaction, NPCOwner, RankingType
from empire_core.enums.events import WorldCupVote
from empire_core.events.berimond_models import BerimondKingdomStatus, FactionStanding
from empire_core.events.minigame_models import (
    DonationItemPoints,
    GachaUpdate,
    WheelOfFortuneChangeModeResponse,
    WheelOfFortuneSpinResponse,
    WheelOfFortuneStatus,
)
from empire_core.events.progression_models import (
    DaimyoAreasResponse,
    DaimyoContractsResponse,
    DaimyoWarEffortsResponse,
)
from empire_core.events.status_models import GrandTournamentQuestStatus, RiftRaidStatus, SentEventId
from empire_core.exceptions import ReplyMismatchError
from empire_core.gamedata import (
    AllianceInvasionCampId,
    ArtifactLeagueId,
    DivisionRoundId,
    DonationSettingId,
    EnumOrInt,
    EventDifficultyId,
    FortuneTellerClassId,
    KingdomsLeagueMedalId,
    KingdomsLeagueRankId,
    KingdomsLeagueRewardSetId,
    LeaderboardRewardSetId,
    OuterRealmsSettingId,
    PackageId,
    PointEventTypeId,
    RewardId,
    RewardSetId,
    ScalingCampId,
    WheelOfFortuneRewardSetId,
    WheelOfFortuneWinClassId,
)
from empire_core.gamedata.ids.events import Event
from empire_core.map.models.areas import KingdomProtection, MapObject
from empire_core.protocol.base import BaseRequest, BaseResponse, EmpireModel, GGECommand, object_or_none
from empire_core.protocol.js import (
    ClientInt,
    js_int,
    js_loose_equals,
    js_number,
    js_number_or_none,
    js_parse_int,
    js_string,
    js_truthy,
    js_whole_number,
)
from empire_core.quests.models import CampaignQuestStatusResponse, Quest
from empire_core.ranking.models import (
    GetHighscoreResponse,
    GetRankingListResponse,
    HighscoreAllianceRow,
    HighscoreRow,
    HighscoreTournamentRow,
    LeaderboardScore,
    LeagueTypeId,
)

if TYPE_CHECKING:
    from empire_core.gamedata import (
        AffluenceWheelWinClassDef,
        ArtifactDef,
        ArtifactLeagueDef,
        Collectable,
        DivisionRoundDef,
        DonationRewardDef,
        DonationTypeId,
        Event,
        FortuneTellerClassDef,
        GameData,
        GlobalEffect,
        KingdomsLeagueEndRewardDef,
        KingdomsLeagueMedalDef,
        LeaderboardRewardDef,
        LeagueType,
        LeagueTypeEventDef,
        OuterRealmsRankRewardDef,
        PackageDef,
        PointEventQuestDef,
        QuestId,
        RaidBoss,
        ScoreCondition,
        TreasureMapId,
        WheelOfFortuneWinClassDef,
    )


_WOOD_MEDAL = KingdomsLeagueMedalId(7)
"""``ClientConstSeasonLeague.MEDAL_ID_WOOD`` (split.js line 92293)."""

_League = Annotated[Literal[0] | EnumOrInt["LeagueType"], Field(union_mode="left_to_right")]
"""A league an entry names, 0 when it names none (``int(undefined)``)."""


def _game_data(game_data: GameData | None) -> GameData:
    from empire_core.gamedata.data import GameData

    return game_data if game_data is not None else GameData.require()


class Scoreboard(EmpireModel):
    """The boards an event's dialogs open, and the dialog the lists come from."""

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    player_lists: tuple[RankingType, ...] = Field(
        description="The player boards; Berimond invasion has one per faction, the House of Ursidae first"
    )
    alliance_list: RankingType | None = Field(default=None, description="The alliance board, or None without one")
    is_leaderboard: bool = Field(
        default=False, description="Whether the boards are read with llsp, llsw and slse rather than hgh"
    )
    source: str = Field(description="Where the client opens the boards")

    @property
    def lists(self) -> tuple[RankingType, ...]:
        """Every board, the player boards first."""
        return (*self.player_lists, *((self.alliance_list,) if self.alliance_list is not None else ()))


EVENT_SCOREBOARDS: dict[Event, Scoreboard] = {
    Event.BATTLE_FOR_BERIMOND: Scoreboard(
        player_lists=(RankingType.BATTLE_FOR_BERIMOND,),
        source="FactionRankingComponent.generateProperties (bundle line 95410)",
    ),
    Event.NOBILITY_CONTEST: Scoreboard(
        player_lists=(RankingType.NOBILITY_CONTEST,), source="CastlePointEventDialog (bundle line 117423)"
    ),
    Event.MARAUDERS_CONTEST: Scoreboard(
        player_lists=(RankingType.MARAUDERS_CONTEST,), source="CastleBeggingKnightsDialog (bundle line 114835)"
    ),
    Event.WAR_OF_THE_REALMS: Scoreboard(
        player_lists=(RankingType.WAR_OF_THE_REALMS_PLAYER,),
        alliance_list=RankingType.WAR_OF_THE_REALMS_ALLIANCE,
        source="CastleAllianceAlienInvasionEventDialogProperties (bundle lines 114205-114207)",
    ),
    Event.NOMAD_INVASION_72: Scoreboard(
        player_lists=(),
        alliance_list=RankingType.ALLIANCE_NOMADINVASION_ALLIANCE,
        source="CastleAllianceNomadInvasionPointsEventSublayer (bundle line 98542); no player board",
    ),
    Event.SAMURAI_INVASION: Scoreboard(
        player_lists=(),
        alliance_list=RankingType.SAMURAI_ALLIANCE,
        source="CastleAllianceSamuraiInvasionDialogAllianceSublayer (bundle line 98953); no player board",
    ),
    Event.GRAND_NOBILITY_PRIZE: Scoreboard(
        player_lists=(RankingType.GRAND_NOBILITY_PRIZE,),
        is_leaderboard=True,
        source="LongtermPointEventGlobalLeaderBoardDialog (bundle line 100413)",
    ),
    Event.BERIMOND_INVASION: Scoreboard(
        player_lists=(RankingType.BERIMOND_INVASION_PLAYER_URSIDAE, RankingType.BERIMOND_INVASION_PLAYER_GERBRANDT),
        alliance_list=RankingType.BERIMOND_INVASION_ALLIANCE,
        source="CastleFactionInvasionEventHighscoreDialog (bundle lines 53151-53155)",
    ),
    Event.BLOODCROW_INVASION: Scoreboard(
        player_lists=(RankingType.BLOODCROW_INVASION_PLAYER,),
        alliance_list=RankingType.BLOODCROW_INVASION_ALLIANCE,
        source="CastleRedAllianceAlienInvasionEventDialogProperties (bundle lines 117712-117714)",
    ),
    Event.IMPERIAL_PATRONAGE: Scoreboard(
        player_lists=(RankingType.IMPERIAL_PATRONAGE,),
        is_leaderboard=True,
        source="DonationEventDialogRanking (bundle line 115746)",
    ),
}
"""The events whose dialogs open a scoreboard.

Client: ``EventConst.EVENTTYPE_*`` (dll line 19291) for the ids; each board's dialog in its ``source``
"""


class EventScore(EmpireModel):
    """
    One row of an event's scoreboard: a player, or an alliance on an alliance board.

    Client: ``CastleGenericHighscoreDialog.onGetHighscoreData`` (bundle line 30827) and
    ``CastleSingleplayerRankingItem.update`` (bundle line 91695) read a player row as
    ``[rank, points, owner]`` with ``WorldMapOwnerInfoVO.fillFromParamObject`` (bundle line 10794);
    ``CastleGenericAllianceHighscoreDialog.onGetHighscoreData`` (bundle line 38127) and
    ``CastleAllianceRankingItem.update`` (bundle line 91645) read an alliance row as
    ``[rank, points, [alliance_id, name, member_count, fame]]`` with
    ``AllianceHighscoreInfoVO.fillFromParamObject`` (bundle line 27680); a leaderboard row is a
    :class:`~empire_core.ranking.models.LeaderboardScore`
    """

    rank: int = Field(description="Rank on the board")
    points: int | float = Field(description="The event's points")
    name: str = Field(default="", description="The player's name, or the alliance's on an alliance board")
    player_id: int | None = Field(default=None, description="The player's id; None on alliance and leaderboard rows")
    alliance_id: int | None = Field(
        default=None, description="The alliance's id, 0 for a player without one; None on leaderboard rows"
    )
    alliance_name: str = Field(default="", description="The alliance's name, empty for a player without one")
    level: int | None = Field(default=None, description="The player's level; None on alliance and leaderboard rows")
    member_count: int | None = Field(default=None, description="The alliance's member count, on alliance rows")
    instance_id: int | None = Field(default=None, description="The game server the player is on, on leaderboard rows")

    @classmethod
    def from_highscore_row(cls, row: HighscoreRow) -> EventScore:
        """A ``hgh`` row: a player's, or an alliance's on an alliance board."""
        if isinstance(row, HighscoreAllianceRow):
            return cls(
                rank=row.rank,
                points=row.score,
                name=row.alliance.name,
                alliance_id=row.alliance.alliance_id,
                alliance_name=row.alliance.name,
                member_count=row.alliance.member_count,
            )
        if isinstance(row, HighscoreTournamentRow):
            return cls(rank=row.rank, points=row.score, name=row.player_name, player_id=row.player_id)
        owner = row.owner or MapObject()
        return cls(
            rank=row.rank,
            points=row.score,
            name=owner.owner_name or "",
            player_id=owner.owner_id or 0,
            alliance_id=owner.alliance_id or 0,
            alliance_name=owner.alliance_name,
            level=owner.level,
        )

    @classmethod
    def from_leaderboard(cls, score: LeaderboardScore) -> EventScore:
        """An event leaderboard row."""
        return cls(
            rank=score.rank,
            points=score.score,
            name=score.player_name,
            alliance_name=score.alliance_name,
            instance_id=score.instance_id,
        )


class EventScores(EmpireModel):
    """A page of an event's scoreboard."""

    event: Event = Field(description="The event")
    list_type: RankingType = Field(description="The board read")
    league_id: LeagueTypeId | None = Field(
        description="The league the page is from, as the server answered; None for none"
    )
    total: int | None = Field(
        default=None, description="Ranked entries on the whole board (its last rank); None when not given"
    )
    scores: list[EventScore] = Field(default_factory=list, description="The page's rows, in rank order")

    @classmethod
    def from_highscore(cls, event: Event, list_type: RankingType, reply: GetHighscoreResponse) -> EventScores:
        """
        A ``hgh`` reply.

        A reply for another of the event's boards is read as that board, as the
        dialogs adopt the list a reply names.

        Raises:
            ReplyMismatchError: The reply is for a list that is not one of the event's,
                e.g. a late reply to another ``hgh`` request

        Client: ``CastleGenericRankingComponent.onGetHighscoreData`` (bundle line 29601)
        ignores a reply for another list
        """
        board = EVENT_SCOREBOARDS.get(event)
        if reply.list_type is not None and reply.list_type != list_type:
            if board is None or reply.list_type not in board.lists:
                raise ReplyMismatchError(int(list_type), reply.list_type)
            list_type = RankingType(reply.list_type)
        rows = [EventScore.from_highscore_row(row) for row in reply.rows]
        league = None if reply.league_type_id == -1 else reply.league_type_id
        last_rank = js_int(reply.last_rank) if reply.last_rank is not None else None
        return cls(event=event, list_type=list_type, league_id=league, total=last_rank, scores=rows)

    @classmethod
    def from_leaderboard(cls, event: Event, list_type: RankingType, reply: GetRankingListResponse) -> EventScores:
        """A ``llsp`` or ``llsw`` reply."""
        return cls(
            event=event,
            list_type=list_type,
            league_id=reply.league_type_id,
            total=reply.total,
            scores=[EventScore.from_leaderboard(score) for score in reply.scores],
        )


# The running events, as client.state.get_events() holds them

_DAY = 86400.0


_K = TypeVar("_K")
_V = TypeVar("_V")


class ReadOnlyDict(dict[_K, _V]):
    """A dict that refuses changes, so an event model handed out never changes."""

    @staticmethod
    def _refuse(*args: object, **kwargs: object) -> NoReturn:
        raise TypeError("an event's mappings are read-only; the state replaces the event instead")

    __setitem__ = __delitem__ = clear = pop = popitem = setdefault = update = __ior__ = _refuse

    def __reduce__(self) -> tuple[Any, ...]:
        return (type(self), (dict(self),))

    def __copy__(self) -> ReadOnlyDict[_K, _V]:
        return self

    def __deepcopy__(self, memo: dict[int, Any]) -> ReadOnlyDict[_K, _V]:
        return self


def _frozen(value: Any) -> Any:
    """A read-only copy: dicts as ReadOnlyDict, lists as tuples, all the way down."""
    if isinstance(value, dict):
        return ReadOnlyDict({key: _frozen(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_frozen(item) for item in value)
    return value


# Event snapshots turn every JSON array into a tuple, including arrays retained on the next push.
if TYPE_CHECKING:
    _FrozenValue: TypeAlias = Union[str, bool, int, float, None, tuple["_FrozenValue", ...], dict[str, "_FrozenValue"]]
else:
    _FrozenValue = TypeAliasType(
        "_FrozenValue", "str | bool | int | float | None | tuple[_FrozenValue, ...] | dict[str, _FrozenValue]"
    )

_Raw = Annotated[dict[str, _FrozenValue], AfterValidator(_frozen)]
_Parts = Annotated[dict[str, "EventPart"], AfterValidator(ReadOnlyDict)]


def _now(now: float | None) -> float:
    return time.monotonic() if now is None else now


def _dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _read_score(values: dict[str, Any], entry: dict[str, Any]) -> None:
    for key, field in (("LID", "league_id"), ("OR", "own_rank"), ("ST", "sub_type"), ("OP", "own_points")):
        if js_truthy(entry.get(key)):
            values[field] = js_int(entry[key])
    if js_truthy(entry.get("SC")):
        values["point_scale"] = js_int(entry["SC"])
    if js_truthy(entry.get("LRSI")):
        values["leaderboard_reward_set_id"] = js_int(entry["LRSI"])


def _first(values: Any, index: int) -> Any:
    return values[index] if isinstance(values, list) and len(values) > index else None


def _with_points(model: Any, ranks: Any, points: Any, maxima: Any, index: int = 0) -> Any:
    update: dict[str, Any] = {}
    if (rank := _first(ranks, index)) is not None:
        update["own_rank"] = js_int(rank)
    if (point := _first(points, index)) is not None:
        update["own_points"] = js_int(point)
    if (most := _first(maxima, index)) is not None:
        update["max_points"] = js_int(most)
    return model.model_copy(update=update) if update else model


class _ScoreFields(EmpireModel):
    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True, populate_by_name=True)

    league_id: _League = Field(default=1, validation_alias="LID", description="Your league")
    own_rank: int = Field(default=-1, validation_alias="OR", description="Your rank, -1 while unranked")
    own_points: int = Field(default=0, validation_alias="OP", description="Your points")
    max_points: int = Field(default=0, description="The most points the event counts, from the pep pushes")
    sub_type: int = Field(default=0, validation_alias="ST", description="The score's sub type")
    point_scale: int = Field(
        default=1,
        validation_alias="SC",
        description="The factor the reward thresholds after the first scale by",
    )
    leaderboard_reward_set_id: LeaderboardRewardSetId = Field(
        default=LeaderboardRewardSetId(0),
        validation_alias="LRSI",
        description="The leaderboard's reward set, a set of GameData.leaderboard_rewards rows",
    )


class EventPart(_ScoreFields):
    """
    One score of an event with several: an invasion's player or alliance score, or a raid's own score.

    Client: ``ALeagueTypeScoreEventVO.parseBasicsFromParamObject`` (bundle line 10260) over
    ``AScoreEventVO.parseBasicsFromParamObject`` (bundle line 14967), defaults at bundle line 14965;
    ``AScoreEventVO.setRankAndPoints`` (bundle line 15044) for a ``pep``
    """

    reward_set_id: RewardSetId = Field(
        default=RewardSetId(0),
        validation_alias="RSID",
        description="The reward set, a set of GameData.league_type_events rows",
    )

    def league_rewards(self, event_id: int, *, game_data: GameData | None = None) -> LeagueTypeEventDef | None:
        """
        This score's league's points thresholds and rewards in ``event_id``, the event it is a part of; None when
        the game data has none.

        Client: ``ALeagueTypeScoreEventVO.parseAdditionalXmlFromRoot`` (bundle line 10268)
        """
        return _game_data(game_data).league_type_event(
            event_id, self.league_id, sub_type=self.sub_type, reward_set_id=self.reward_set_id
        )

    @classmethod
    def parse(cls, entry: Any, previous: EventPart | None = None, sub_type: int = 0) -> EventPart:
        """A part read from its entry, over ``previous`` when the client keeps the part."""
        entry = _dict(entry)
        values: dict[str, Any] = dict(previous) if previous is not None else {"sub_type": sub_type}
        _read_score(values, entry)
        values["reward_set_id"] = js_int(entry.get("RSID"))
        return cls(**values)


class SpecialEvent(EmpireModel):
    """
    A running event, as its ``sei`` (or ``tei``) entries left it.

    Events the library has no class for keep only these fields and the entries in ``raw``.

    Client: ``ASpecialEventVO`` (bundle lines 2953-3049): ``parseBasicsFromParamObject`` (bundle
    line 2958) sets the end from ``RS`` when it is truthy, ``isActive`` (bundle line 3039);
    ``SpecialEventSeasonLeagueComponent.parseServerData`` (bundle line 64551) reads ``KL``
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True, populate_by_name=True)

    # Whether the class's parseParamObject reaches ASpecialEventVO's, which reads KL
    _reads_kl: ClassVar[bool] = True
    # The parts the class rebuilds from every entry, so a part an entry lacks is gone
    _rebuilt_parts: ClassVar[tuple[str, ...]] = ()
    is_trigger: ClassVar[bool] = False
    """Whether the event is a trigger event (``tei``): the Kingdom's League or a global effect event."""

    event_id: EnumOrInt[Event] = Field(validation_alias="EID", description="The event; its id for one the enum lacks")
    end_time: float = Field(
        default=0.0, description="When the event ends, in time.monotonic() seconds; inf while it has no end"
    )
    updated_at: float = Field(default=0.0, description="When an entry for the event was last applied, wall clock")
    kingdoms_league_mode: bool = Field(
        default=False,
        validation_alias="KL",
        description="Whether the event runs in the Kingdom's League's season mode",
    )
    raw: _Raw = Field(
        default_factory=ReadOnlyDict,
        description="Merged event JSON, with arrays frozen as tuples. Event-specific keys are opaque to "
        "ASpecialEventVO.parseParamObject (bundle line 2953).",
    )

    def remaining_seconds(self, now: float | None = None) -> float:
        """Seconds until the event ends, 0 once it has."""
        return max(0.0, self.end_time - _now(now))

    def is_active(self, now: float | None = None) -> bool:
        """Whether the event has not ended yet."""
        return self.end_time > _now(now)

    @classmethod
    def from_entry(
        cls,
        event_id: int,
        entry: dict[str, Any],
        previous: SpecialEvent | None,
        now: float,
        events: Mapping[int, SpecialEvent],
    ) -> SpecialEvent:
        """
        The event an entry makes of ``previous``, or of nothing for a new event.

        Fields the entry reads only when it has them keep their value from ``previous``;
        ``events`` are the other running events.
        """
        values: dict[str, Any] = dict(previous) if previous is not None else {}
        values.update(event_id=event_id)
        cls._read(values, entry, now, events)
        raw = {**previous.raw, **entry} if previous is not None else dict(entry)
        for part in cls._rebuilt_parts:
            if part not in entry:
                raw.pop(part, None)
        values.update(raw=raw, updated_at=time.time())
        return cls(**values)

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        if js_truthy(remaining := entry.get("RS")) and (seconds := js_number_or_none(remaining)) is not None:
            values["end_time"] = now + seconds
        if cls._reads_kl:
            values["kingdoms_league_mode"] = js_truthy(entry.get("KL"))

    @classmethod
    def accepts(cls, entry: dict[str, Any]) -> bool:
        """Whether the client reads the entry at all, rather than failing on it and leaving the event as it was."""
        return True

    def with_points(self, ranks: Any, points: Any, maxima: Any) -> SpecialEvent:
        """The event after a ``pep`` with these ``OR``, ``OP`` and ``PT``; unchanged for an event without a score."""
        return self


class ScoredEvent(SpecialEvent, _ScoreFields):
    """
    An event with a score of your own.

    Client: ``AScoreEventVO.parseBasicsFromParamObject`` (bundle line 14975), defaults at bundle line
    14973; ``setRankAndPoints`` (bundle line 15052) for a ``pep``
    """

    difficulty_id: EventDifficultyId = Field(
        default=EventDifficultyId(-1),
        validation_alias="EDID",
        description="The difficulty chosen, a GameData.event_difficulties row; -1 before one is, 0 without "
        "difficulty scaling",
    )
    difficulty_scaling: bool = Field(
        default=False,
        validation_alias="EASE",
        description="Whether the event scales its difficulty",
    )
    parts: _Parts = Field(default_factory=ReadOnlyDict, description="The event's scores by their entry key; read-only")

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        if entry.get("EDID") is not None:
            values["difficulty_id"] = js_int(entry["EDID"])
        scaling = entry.get("EASE") is not None and js_int(entry["EASE"]) == 1
        values["difficulty_scaling"] = scaling
        if not scaling:
            values["difficulty_id"] = 0
        _read_score(values, entry)

    def with_points(self, ranks: Any, points: Any, maxima: Any) -> SpecialEvent:
        return _with_points(self, ranks, points, maxima)  # type: ignore[no-any-return]

    def leaderboard_rewards(
        self, league_type_id: LeagueTypeId = -1, *, game_data: GameData | None = None
    ) -> tuple[LeaderboardRewardDef, ...]:
        """
        The leaderboard's rank bands and their rewards, of one league or, by default, every league.

        Client: ``AScoreEventVO.getGlobalLeaderBoardRewards`` (bundle line 15078)
        """
        return _game_data(game_data).leaderboard_reward_bands(
            self.event_id, self.leaderboard_reward_set_id, league_type_id
        )


class NobilityContestEvent(ScoredEvent):
    """
    The nobility contest, and the base of :class:`WheelOfFortuneEvent`: the Wheels of Fortune keep the same score
    (``LuckyWheelEventVO`` holds a ``LuckyWheelPointEventTypeScoreEventVO``, an
    ``APointEventTypeScoreEventVO``; split.js lines 307811, 600222).

    Client: ``APointEventTypeScoreEventVO.parseBasicsFromParamObject`` (split.js line 309897)
    """

    point_event_type: PointEventTypeId = Field(
        default=PointEventTypeId(-1), validation_alias="PET", description="Which contest it is"
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        if js_truthy(entry.get("PET")):
            values["point_event_type"] = js_int(entry["PET"])

    def point_event_quest(self, *, game_data: GameData | None = None) -> PointEventQuestDef:
        """
        What scores in the contest for your league, the points each reward needs and how many places rank;
        :meth:`PointEventQuestDef.reward_points` scales the points by the event's ``point_scale``. A Wheel of Fortune
        scores and ranks by its quest too, but its rewards need the win classes
        :meth:`WheelOfFortuneEvent.reward_win_classes` gives, not the quest's points.

        Raises:
            KeyError: The game data has no quest for the contest, your league and sub type, where the client throws

        Client: ``APointEventTypeScoreEventVO.parseAdditionalXmlFromRoot`` (split.js line 309911)
        """
        return _game_data(game_data).point_event_quest(self.point_event_type, self.league_id, self.sub_type)


class LeagueScoredEvent(ScoredEvent):
    """
    A score event whose rewards come from a reward set.

    Client: ``ALeagueTypeScoreEventVO.parseBasicsFromParamObject`` (bundle line 10260)
    """

    reward_set_id: RewardSetId = Field(
        default=RewardSetId(0),
        validation_alias="RSID",
        description="The reward set, a set of GameData.league_type_events rows",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["reward_set_id"] = js_int(entry.get("RSID"))

    def league_rewards(self, *, game_data: GameData | None = None) -> LeagueTypeEventDef | None:
        """
        Your league's points thresholds and rewards; None when the game data has none.

        Client: ``ALeagueTypeScoreEventVO.parseAdditionalXmlFromRoot`` (bundle line 10268)
        """
        return _game_data(game_data).league_type_event(
            self.event_id, self.league_id, sub_type=self.sub_type, reward_set_id=self.reward_set_id
        )


class MaraudersContestEvent(LeagueScoredEvent):
    """
    The marauders' contest.

    Client: ``BeggingKnightsEventVO.parseBasicsFromParamObject`` (bundle line 114780)
    """

    total_hours: int = Field(default=0, validation_alias="TH", description="The contest's length in hours")

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["total_hours"] = js_int(entry.get("TH"))


class GrandNobilityPrizeEvent(LeagueScoredEvent):
    """
    The grand nobility prize.

    Client: ``LongTermPointEventEventVO.parseParamObject`` (split.js line 597361)
    """

    upcoming_event_ids: tuple[EnumOrInt["Event"], ...] = Field(
        default=(),
        validation_alias="UE",
        description="The events whose points count towards it",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        if js_truthy(upcoming := entry.get("UE")) and isinstance(upcoming, list):
            values["upcoming_event_ids"] = [js_int(eid) for eid in upcoming]

    def score_conditions(
        self, *, game_data: GameData | None = None
    ) -> dict[EnumOrInt["Event"], tuple[ScoreCondition, ...]]:
        """
        What scores towards the prize in each event, for your league.

        Raises:
            KeyError: An upcoming event has no conditions for your league, where the client throws

        Client: ``LongTermPointEventEventVO.parseAdditionalXmlFromRoot`` (split.js line 597368)
        """
        conditions = _game_data(game_data).grand_nobility_prize_conditions(self.league_id)
        missing = [event_id for event_id in self.upcoming_event_ids if event_id not in conditions]
        if missing:
            raise KeyError(f"no Grand Nobility Prize conditions for league {self.league_id} in events {missing}")
        return conditions


class GachaEvent(LeagueScoredEvent):
    """
    A gacha event.

    Client: ``AGachaEventVO.parseGachaEvent`` (bundle line 15371)
    """

    free_chest_reset_time: float = Field(
        default=0.0,
        validation_alias="FCRT",
        description="When the free chest comes back, in time.monotonic() seconds",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        if js_truthy(reset := entry.get("FCRT")) and (seconds := js_number_or_none(reset)) is not None:
            values["free_chest_reset_time"] = now + seconds

    def with_gacha_update(self, update: GachaUpdate, now: float) -> GachaEvent:
        """The event after a pull or a free chest: the values the reply sets, the others kept."""
        values: dict[str, Any] = {}
        if update.free_chest_seconds is not None:
            values["free_chest_reset_time"] = now + update.free_chest_seconds
        if update.own_points is not None:
            values["own_points"] = update.own_points
        if update.own_rank is not None:
            values["own_rank"] = update.own_rank
        return self.model_copy(update=values)


class InvasionEvent(ScoredEvent):
    """
    An invasion: its player and alliance scores are its ``parts``.

    Client: ``SamuraiInvasionEventVO.parseData`` (bundle line 55680) and ``FactionInvasionEventVO.parseData``
    (bundle line 116082) rebuild every part from every entry; ``setRankAndPoints`` (bundle lines 55701,
    116094) give a ``pep``'s first rank and points to the first part, and so on
    """

    # Each part's key and sub type, in the order a pep counts them
    _parts: ClassVar[tuple[tuple[str, int], ...]] = (("SP", 0), ("A", 1))
    _pep_reads_maxima: ClassVar[bool] = False

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["parts"] = cls._read_parts(dict(values.get("parts") or {}), entry)

    @classmethod
    def _read_parts(cls, parts: dict[str, EventPart], entry: dict[str, Any]) -> dict[str, EventPart]:
        return {key: EventPart.parse(entry.get(key), sub_type=sub_type) for key, sub_type in cls._parts}

    def with_points(self, ranks: Any, points: Any, maxima: Any) -> SpecialEvent:
        parts = dict(self.parts)
        for index, (key, _) in enumerate(self._parts):
            if key in parts:
                parts[key] = _with_points(parts[key], ranks, points, maxima if self._pep_reads_maxima else None, index)
        return self.model_copy(update={"parts": ReadOnlyDict(parts)})


class SamuraiInvasionEvent(InvasionEvent):
    """
    The samurai invasion, and its daimyo as the last ``gda``, ``gdc`` and ``gdw`` sent them.

    Client: ``SamuraiInvasionEventVO.parseData`` (bundle line 55680); the client keeps the daimyo in
    ``SamuraiDaimyoDataServer`` (bundle lines 142515-142540)
    """

    _rebuilt_parts = ("SP", "A")

    daimyo_areas: DaimyoAreasResponse | None = Field(
        default=None, description="The daimyo castles and townships; None until read"
    )
    daimyo_contracts: DaimyoContractsResponse | None = Field(
        default=None, description="Your alliance's daimyo contracts; None until read"
    )
    daimyo_war_efforts: DaimyoWarEffortsResponse | None = Field(
        default=None, description="Your war efforts against the daimyo; None until read"
    )


class BerimondInvasionEvent(InvasionEvent):
    """
    The Berimond invasion: ``FB`` and ``FR`` are the blue and red players' scores, ``A`` the alliance's.

    Client: ``FactionInvasionEventVO.parseData`` (bundle line 116082), ``setRankAndPoints`` (bundle line 116094)
    """

    _parts = (("FB", 2), ("FR", 3), ("A", 1))
    _rebuilt_parts = ("FB", "FR", "A")
    _pep_reads_maxima = True

    def camp_score(self, owner_id: int | None) -> EventPart | None:
        """
        Your score for the faction of an invasion camp with this owner, whose league sets where its camps start.

        ``FB`` for the Ursidae king's camps, ``FR`` for any other owner, as the client splits them.

        Client: ``FactionInvasionEventVO.baseCampLevel`` (bundle line 116095)
        """
        return self.parts.get("FB" if owner_id == NPCOwner.URSIDAE_KING else "FR")


class AlienInvasionEvent(InvasionEvent):
    """
    The war of the realms (71) and the Bloodcrow invasion (103); a part is rebuilt only from an entry that has it.

    Client: ``AAlienInvasionEventVO.parseData`` and ``parseParamObject`` (bundle lines 58910, 58918),
    ``setRankAndPoints`` (bundle line 58926)
    """

    target_zone_id: int = Field(default=0, validation_alias="TZID", description="The zone the invasion targets")
    source_zone_id: int = Field(default=0, validation_alias="SZID", description="The zone the invasion comes from")
    use_reroll: bool = Field(default=False, validation_alias="CRE", description="Whether camps can be rerolled")
    reroll_currency_keys: tuple[str, ...] = Field(
        default=(), validation_alias="RCKS", description="The currencies a reroll costs"
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["use_reroll"] = js_loose_equals(entry.get("CRE"), 1)
        if js_truthy(keys := entry.get("RCKS")) and isinstance(keys, list):
            values["reroll_currency_keys"] = [js_string(key) for key in keys]
        values["target_zone_id"] = js_int(entry.get("TZID"))
        values["source_zone_id"] = js_int(entry.get("SZID"))

    @classmethod
    def _read_parts(cls, parts: dict[str, EventPart], entry: dict[str, Any]) -> dict[str, EventPart]:
        for key, sub_type in cls._parts:
            if js_truthy(entry.get(key)):
                parts[key] = EventPart.parse(entry[key], sub_type=sub_type)
        return parts


class NomadInvasionEvent(InvasionEvent):
    """
    The nomad invasion: ``SP`` and ``A`` (rebuilt from an entry that has them) and, while the khan
    camp runs (``ACE``), the camp's score ``AC``.

    The client shows the khan camp's level (from the game data's row of ``khan_camp_id``) as that part's
    points; the state has no game data, so ``parts["AC"]`` keeps the points the entry sent.

    Client: ``AllianceNomadInvasionEventVO.parseData`` (bundle lines 114287-114288), whose constructor
    (bundle line 114286) starts both scores; ``setRankAndPoints`` (bundle line 114310)
    """

    alliance_rage: int = Field(default=0, description="The khan camp's alliance rage")
    player_rage: int = Field(default=0, description="Your current rage points on the khan camp")
    player_total_rage: int = Field(default=0, description="Your total rage points on the khan camp")
    khan_camp_id: AllianceInvasionCampId | ScalingCampId | None = Field(
        default=None,
        description="The khan camp: a GameData.scaling_camps row when difficulty_id is above 0, else a "
        "GameData.alliance_invasion_camps row; None before one is sent",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        camp = entry.get("AC")
        if js_loose_equals(entry.get("ACE"), 1) and js_truthy(camp):
            camp = _dict(camp)
            values["alliance_rage"] = js_int(camp.get("AR"))
            values["player_rage"] = js_int(camp.get("PCRP"))
            values["player_total_rage"] = js_int(camp.get("PTRP"))
            values["khan_camp_id"] = js_int(camp.get("ACID"))

    @classmethod
    def _read_parts(cls, parts: dict[str, EventPart], entry: dict[str, Any]) -> dict[str, EventPart]:
        for key, sub_type in cls._parts:
            if js_truthy(entry.get(key)):
                parts[key] = EventPart.parse(entry[key], sub_type=sub_type)
            else:
                parts.setdefault(key, EventPart())
        if js_loose_equals(entry.get("ACE"), 1):
            camp = entry.get("AC")
            source = camp if js_truthy(camp) else {"LID": 1, "RSID": entry.get("RSID")}
            parts["AC"] = EventPart.parse(source, sub_type=16)
        return parts


class BerimondEvent(SpecialEvent):
    """
    Battle for Berimond. Your rank and points come only from ``pep`` pushes and start over with each entry;
    your protection also from Berimond ``uap`` blocks and the ``ffp`` reply.

    Client: ``FactionEventVO.parseData`` (bundle line 7354) builds the league scores anew,
    ``parseParamObject`` and ``loadFactionDataFromParamObject`` (bundle lines 7364-7365), the
    defaults at bundle line 7353; ``setRankAndPoints`` (bundle line 7461); ``parse_FKI`` (bundle line 7365)
    """

    league_id: EnumOrInt["LeagueType"] = Field(default=1, validation_alias="LID", description="Your league")
    unlocked: bool = Field(default=False, validation_alias="UL", description="Whether Berimond is open to you")
    reward_set_id: RewardSetId = Field(
        default=RewardSetId(0),
        validation_alias="RSID",
        description="The reward set, a set of GameData.league_type_events rows",
    )
    own_rank: int = Field(default=-1, description="Your rank, -1 while unranked; from the pep pushes")
    own_points: int = Field(default=0, description="Your points, from the pep pushes")
    faction_id: EnumOrInt[BerimondFaction] = Field(default=BerimondFaction.URSIDAE, description="Your faction")
    main_camp_id: int = Field(default=0, description="Your faction's main camp")
    berimond_protection_status: int = Field(default=0, description="Your Berimond protection's status")
    berimond_protection_end: float | None = Field(
        default=0.0, description="When your Berimond protection ends, in time.monotonic() seconds"
    )
    beginner_protection_end: float = Field(
        default=0.0, description="When your beginner protection ends, in time.monotonic() seconds"
    )
    kingdom_status: BerimondKingdomStatus | None = Field(
        default=None, description="The last kingdom status (fki), kept across event entries"
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["own_rank"], values["own_points"] = -1, 0
        values["reward_set_id"] = js_int(entry.get("RSID"))
        values["unlocked"] = js_truthy(entry.get("UL"))
        if js_truthy(faction := entry.get("FN")):
            values.update(cls._faction_update(FactionStanding.model_validate(_dict(faction)), now))
        if js_truthy(entry.get("LID")):
            values["league_id"] = js_int(entry["LID"])

    def league_rewards(self, *, game_data: GameData | None = None) -> LeagueTypeEventDef | None:
        """
        Your league's points thresholds and rewards: the event's last row of your league in your reward set, of
        any sub type, as the client keys the leagues; None when the game data has none.

        Client: ``FactionEventVO.parseData`` and ``getOwnLeagueEventVO`` (bundle lines 7352-7358, 7454)
        """
        rows = [
            row
            for row in _game_data(game_data).league_type_events.values()
            if row.event_id == self.event_id
            and row.league_type_id == self.league_id
            and row.reward_set_id == self.reward_set_id
        ]
        return rows[-1] if rows else None

    def with_faction(self, faction: FactionStanding, now: float) -> BerimondEvent:
        """This event with an ``FN`` block read over it, as a Berimond protection purchase sends one."""
        return self.model_copy(update=self._faction_update(faction, now))

    @staticmethod
    def _faction_update(faction: FactionStanding, now: float) -> dict[str, Any]:
        """Client: ``FactionEventVO.loadFactionDataFromParamObject`` (bundle line 7363)"""
        update: dict[str, Any] = {
            "faction_id": faction.faction_id,
            "main_camp_id": faction.main_camp_id,
            "berimond_protection_end": now + faction.protection_seconds,
            "berimond_protection_status": faction.protection_status,
        }
        if faction.beginner_protection_seconds:
            update["beginner_protection_end"] = now + faction.beginner_protection_seconds
        return update

    def with_protection(self, protection: KingdomProtection, now: float) -> BerimondEvent:
        """
        This event with a Berimond ``uap`` block read over it.

        Client: ``FactionEventVO.parse_uap`` (bundle line 7364)
        """
        return self.model_copy(
            update={
                "berimond_protection_status": protection.protection_status,
                "berimond_protection_end": now + protection.protection_seconds,
                "beginner_protection_end": now + protection.noob_protection_seconds,
            }
        )

    def with_points(self, ranks: Any, points: Any, maxima: Any) -> SpecialEvent:
        return _with_points(self, ranks, points, None)  # type: ignore[no-any-return]


class RiftRaidEvent(SpecialEvent):
    """
    The Rift Raid: ``score`` is your own score, the alliance's is in ``alliance_points``.

    Client: ``AllianceRaidbossEventEventVO.parseData`` and ``parseParamObject`` (bundle lines 9109-9110),
    defaults at bundle line 9108; ``setRankAndPoints`` (bundle line 9117); ``PEPCommand.exec`` (bundle
    lines 128215-128216) for ``BLPP``
    """

    _reads_kl = False

    boss_status: RiftRaidStatus | None = Field(default=None, description="Latest alliance raid boss status")

    score: EventPart = Field(default_factory=EventPart, description="Your score; its points are the entry's SP.OP")
    league_id: _League = Field(default=0, description="Your alliance's league, from the entry's A")
    alliance_points: int = Field(default=0, description="Your alliance's points, from the entry's A and the pep pushes")
    alliance_rank: int = Field(default=0, description="Your alliance's rank, from the pep pushes")
    subdivision_id: int = Field(default=0, description="Your alliance's subdivision, from the entry's A")
    division_round_id: DivisionRoundId = Field(
        default=DivisionRoundId(0),
        validation_alias="DRI",
        description="The division round, a GameData.division_rounds row",
    )
    raid_boss_ids: tuple[EnumOrInt["RaidBoss"], ...] = Field(
        default=(), validation_alias="RBIDS", description="The bosses that can be fought"
    )
    boss_level_points: int = Field(
        default=0,
        validation_alias="BLPP",
        description="The points on the current boss level",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        ids = entry.get("RBIDS")
        values["raid_boss_ids"] = [js_int(boss) for boss in ids] if isinstance(ids, list) else []
        if entry.get("BLPP") is not None:
            values["boss_level_points"] = js_int(entry["BLPP"])
        if js_truthy(entry.get("BSE")):
            try:
                status = RiftRaidStatus.model_validate(entry["BSE"])
                values["boss_status"] = status.with_previous(values.get("boss_status"))
            except ValidationError:
                logging.getLogger(__name__).warning("Unreadable embedded raid status; kept previous boss status")
        own = {**entry, "OP": _dict(entry.get("SP")).get("OP")}
        values["score"] = EventPart.parse(own, values.get("score"))
        if js_truthy(alliance := entry.get("A")):
            alliance = _dict(alliance)
            values["alliance_points"] = js_int(alliance.get("OP"))
            values["league_id"] = js_int(alliance.get("LID"))
            values["subdivision_id"] = js_int(alliance.get("SDI"))
        values["division_round_id"] = js_int(entry.get("DRI"))

    def division_round(self, *, game_data: GameData | None = None) -> DivisionRoundDef | None:
        """
        The division round's row; None for a round the items lack.

        Client: ``AllianceRaidbossEventEventVO.parseData`` looks ``DRI`` up with ``getDivisionRoundByID`` (split.js
        line 49173)
        """
        return _game_data(game_data).division_rounds.get(self.division_round_id)

    def with_points(self, ranks: Any, points: Any, maxima: Any) -> SpecialEvent:
        update: dict[str, Any] = {"score": _with_points(self.score, ranks, points, None)}
        if isinstance(points, list) and len(points) > 1:
            update["alliance_points"] = js_int(points[1])
            update["alliance_rank"] = js_int(_first(ranks, 1))
        return self.model_copy(update=update)


class OuterRealmsEvent(SpecialEvent):
    """
    the Outer Realms.

    Client: ``TempServerEventVO.parseParamObject`` (bundle line 118200), defaults at bundle line 118199
    """

    _reads_kl = False

    daily_reset_time: float = Field(
        default=0.0,
        validation_alias="RD",
        description="When the daily scores reset, in time.monotonic() seconds",
    )
    setting_id: OuterRealmsSettingId | None = Field(
        default=None, validation_alias="TSID", description="The run's settings, a GameData.outer_realms_settings row"
    )
    castle_bought: bool = Field(default=False, validation_alias="IPS", description="Whether you have a castle there")
    is_cross_play: bool = Field(
        default=False,
        validation_alias="ICSE",
        description="Whether the server is a cross-play one",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        if js_truthy(reset := entry.get("RD")) and (seconds := js_number_or_none(reset)) is not None:
            values["daily_reset_time"] = now + seconds
        if js_truthy(entry.get("TSID")):
            values["setting_id"] = js_int(entry["TSID"])
        values["castle_bought"] = js_loose_equals(entry["IPS"], 1) if entry.get("IPS") is not None else True
        if js_truthy(entry.get("ICSE")):
            values["is_cross_play"] = js_loose_equals(entry["ICSE"], 1)

    def rank_rewards(self, *, game_data: GameData | None = None) -> tuple[OuterRealmsRankRewardDef, ...]:
        """
        The run's rank and points rewards: the points rewards first, then each kind from the highest rank or points
        down; none before the event named its settings.

        Client: ``TempServerEventVO.getRewardList`` (split.js line 605259) takes ``getRewardsByRewardSetID`` of the
        settings' ``rewardSetID`` (split.js line 697811) and sorts them with ``sortRewards`` (split.js line 605270)
        """
        data = _game_data(game_data)
        setting = None if self.setting_id is None else data.outer_realms_settings.get(self.setting_id)
        if setting is None:
            return ()
        rows = [
            row
            for row in data.outer_realms_rank_rewards.values()
            if row.reward_set_id == setting.reward_set_id and row.gives_reward
        ]
        return tuple(
            sorted(
                rows,
                key=lambda row: (not row.uses_points, -(row.participation_points if row.uses_points else row.rank)),
            )
        )

    @staticmethod
    def daily_task_rewards(points: int, *, game_data: GameData | None = None) -> tuple[Collectable, ...]:
        """
        What a day's daily task points (the ``ID_DAILY_TASK_POINTS_KEY`` currency) give: every step they reach, the
        duplicates added up.

        Client: ``CastleTemporaryServerEventDialogTasks.rewardList`` (split.js line 607100) passes them to
        ``CastleTempServerData.getDailyTaskRewardsByPoints`` (split.js line 697737)
        """
        data = _game_data(game_data)
        steps = [row for row in data.outer_realms_daily_task_rewards.values() if points >= row.min_daily_task_points]
        return data.reward_list([row.reward_id for row in steps if row.reward_id > 0], combine=True)


class ImperialPatronageEvent(SpecialEvent):
    """
    Imperial patronage.

    Client: ``DonationEventEventVO.parseParamObject`` (split.js line 592065), which looks the settings up by
    ``CastleDonationEventData.getSettingVOByID`` (split.js line 303471)
    """

    _reads_kl = False

    setting_id: DonationSettingId | None = Field(
        default=None, validation_alias="DSI", description="The run's settings, a GameData.donation_settings row"
    )
    leaderboard_reward_set_id: LeaderboardRewardSetId | None = Field(
        default=None,
        validation_alias="LRSI",
        description="The leaderboard's reward set, a set of GameData.leaderboard_rewards rows",
    )
    donated_points: tuple[DonationItemPoints, ...] | None = Field(
        default=None,
        description="The points each donation item has earned you; None until they were read or donated to",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["setting_id"] = None if entry.get("DSI") is None else js_int(entry["DSI"])
        values["leaderboard_reward_set_id"] = None if entry.get("LRSI") is None else js_int(entry["LRSI"])

    def leaderboard_rewards(
        self, league_type_id: LeagueTypeId = -1, *, game_data: GameData | None = None
    ) -> tuple[LeaderboardRewardDef, ...]:
        """
        The leaderboard's rank bands and their rewards, of one league or, by default, every league; none before
        the event named its set.

        Client: ``DonationEventEventVO.parseParamObject`` (split.js line 592065) keeps ``LRSI`` for
        ``CastleLeaderBoardRewardsData.getRewardListForDialogList`` (split.js line 576387)
        """
        if self.leaderboard_reward_set_id is None:
            return ()
        return _game_data(game_data).leaderboard_reward_bands(
            self.event_id, self.leaderboard_reward_set_id, league_type_id
        )

    def reward_steps(
        self, donation_type_id: DonationTypeId, *, game_data: GameData | None = None
    ) -> tuple[DonationRewardDef, ...]:
        """
        The rewards a point type's points reach, as the donation dialog lists them; none before the event named its
        settings.

        Raises:
            KeyError: The game data lacks the settings the event names, where the client throws

        Client: ``DonationEventDialogDonate.allRewards`` (split.js line 593080)
        """
        if self.setting_id is None:
            return ()
        data = _game_data(game_data)
        return data.donation_reward_steps(data.donation_settings[self.setting_id].reward_set_id, donation_type_id)


class KingdomsLeagueEvent(SpecialEvent):
    """
    The Kingdom's League, a trigger event. It runs while it has more than a day left; on its last
    day it ends with the season event (the running event with ``kingdoms_league_mode``), and
    without one it runs on at one day and has ended at none.

    Client: ``SeasonLeagueEventVO.parseParamObject`` and ``endTimestamp`` (bundle lines 118059-118063),
    ``SeasonLeagueData.getActiveSeasonEventVO`` (bundle line 142582)
    """

    is_trigger: ClassVar[bool] = True

    remaining_days: int = Field(default=0, validation_alias="KLRD", description="Days left")
    original_days: int = Field(default=0, validation_alias="KLRT", description="The league's length in days")
    reward_set_id: KingdomsLeagueRewardSetId = Field(
        default=KingdomsLeagueRewardSetId(0),
        validation_alias="RSID",
        description="The set of end, event and promotion rewards the league gives",
    )
    has_alliance_ranking: bool = Field(
        default=False,
        validation_alias="KLARE",
        description="Whether alliances are ranked too",
    )
    league_type_id: _League = Field(default=0, validation_alias="KLLID", description="The league type")

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["remaining_days"] = js_int(entry.get("KLRD"))
        values["original_days"] = js_int(entry.get("KLRT"))
        values["reward_set_id"] = js_int(entry.get("RSID"))
        values["has_alliance_ranking"] = js_loose_equals(entry.get("KLARE"), 1)
        values["league_type_id"] = js_int(entry.get("KLLID") or 0)
        values["end_time"] = cls._end(values["remaining_days"], events, now, values.get("event_id"))

    @staticmethod
    def _end(days: int, events: Mapping[int, SpecialEvent], now: float, own_id: int | None) -> float:
        if days > 1:
            return math.inf
        season = next((e for e in events.values() if e.kingdoms_league_mode and e.event_id != own_id), None)
        if season is not None:
            return season.end_time
        return math.inf if days == 1 else now + days * _DAY

    def end_reward_bands(self, *, game_data: GameData | None = None) -> tuple[KingdomsLeagueEndRewardDef, ...]:
        """
        The league's end reward bands for its league type, in the items' order.

        Client: ``SeasonLeagueXml.getSeasonEndRewards`` (split.js line 707288)
        """
        return tuple(
            row
            for row in _game_data(game_data).kingdoms_league_end_rewards.values()
            if row.reward_set_id == self.reward_set_id and row.matches_league_type(self.league_type_id)
        )

    def end_reward_for_rank(self, rank: int, *, game_data: GameData | None = None) -> KingdomsLeagueEndRewardDef | None:
        """
        The end reward band a highscore rank falls in: a band of the league's from its first rank up to the next
        row's, when that row is the league's too, else with no end; the league's last band once the table runs out,
        and None for none.

        Client: ``SeasonLeagueXml.getSeasonEndRewardForRank`` (split.js line 707304), called with the league's
        ``rewardSetId`` and ``leaguetypeID`` (split.js line 487504)
        """
        rows = list(_game_data(game_data).kingdoms_league_end_rewards.values())
        found = None
        for row, following in zip(rows, [*rows[1:], None], strict=False):
            ours = row.reward_set_id == self.reward_set_id and row.matches_league_type(self.league_type_id)
            if ours:
                found = row
            if following is None:
                return found
            last = (
                following.min_highscore_rank - 1
                if following.reward_set_id == self.reward_set_id and following.matches_league_type(self.league_type_id)
                else math.inf
            )
            if ours and row.min_highscore_rank <= rank <= last:
                return row
        return None

    @staticmethod
    def medal_for_rank(rank: int, *, game_data: GameData | None = None) -> KingdomsLeagueMedalDef | None:
        """
        The medal a season event's highscore rank earns: the first, in the table's order, whose
        ``min_highscore_rank`` it does not exceed, else the wood medal; None when the table has neither.

        Client: ``SeasonLeagueXml.getSeasonMedalForRank`` (split.js line 707410), falling back to
        ``ClientConstSeasonLeague.MEDAL_ID_WOOD`` (split.js line 92293)
        """
        medals = _game_data(game_data).kingdoms_league_medals
        earned = (medal for medal in medals.values() if rank <= medal.min_highscore_rank)
        return next(earned, medals.get(_WOOD_MEDAL))

    def promotion_rewards(
        self, rank_id: KingdomsLeagueRankId, *, season_pass: bool = False, game_data: GameData | None = None
    ) -> tuple[Collectable, ...]:
        """
        What reaching a rank gives, with or without the season pass: the first matching row's rewards.

        Client: ``SeasonLeagueXml.getPromotionRewards`` (split.js line 707490), called with the league's
        ``rewardSetId`` and ``leaguetypeID`` (split.js line 486712)
        """
        data = _game_data(game_data)
        row = next(
            (
                row
                for row in data.kingdoms_league_promotion_rewards.values()
                if row.reward_set_id == self.reward_set_id
                and row.matches_league_type(self.league_type_id)
                and row.rank_id == rank_id
                and row.needs_season_pass == season_pass
            ),
            None,
        )
        return () if row is None else row.rewards(game_data=data)

    def event_rewards(
        self,
        event: Event,
        rank_id: KingdomsLeagueRankId,
        *,
        season_pass: bool = False,
        game_data: GameData | None = None,
    ) -> tuple[Collectable, ...]:
        """
        What a rank gives in a season event, with or without the season pass: every matching row's rewards.

        Client: ``SeasonLeagueXml.getSeasonEventRewards`` (split.js line 707433), called with the league's
        ``rewardSetId`` (split.js line 486749)
        """
        data = _game_data(game_data)
        return tuple(
            collectable
            for row in data.kingdoms_league_event_rewards.values()
            if row.reward_set_id == self.reward_set_id
            and event in row.event_ids
            and row.rank_id == rank_id
            and row.needs_season_pass == season_pass
            for collectable in row.rewards(game_data=data)
        )

    def end_with(self, events: Mapping[int, SpecialEvent], now: float) -> float:
        """When the league ends while ``events`` run."""
        return self._end(self.remaining_days, events, now, self.event_id)

    def remaining_seconds(self, now: float | None = None) -> float:
        """Seconds until the league ends; its days left while it has no end."""
        if math.isinf(self.end_time):
            return max(0.0, self.remaining_days * _DAY)
        return super().remaining_seconds(now)


class GlobalEffectTimer(EmpireModel):
    """One global effect of a global effect event."""

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True, populate_by_name=True)

    effect_id: EnumOrInt["GlobalEffect"] = Field(description="The global effect")
    end_time: float = Field(description="When it ends, in time.monotonic() seconds")
    strength: int = Field(description="Its strength, -1 for the effect's own")
    seen: bool = Field(description="Whether you have seen it")


class GlobalEffectEvent(SpecialEvent):
    """
    The global effects running, a trigger event that ends with the last of them.

    Client: ``GlobalEffectEventVO.parseParamObject`` (bundle lines 116399-116413)
    """

    is_trigger: ClassVar[bool] = True

    effects: tuple[GlobalEffectTimer, ...] = Field(default=(), validation_alias="GE", description="The effects")
    seen_effect_ids: tuple[EnumOrInt["GlobalEffect"], ...] = Field(
        default=(), validation_alias="SGE", description="The effects you have seen"
    )

    @classmethod
    def accepts(cls, entry: dict[str, Any]) -> bool:
        # parseParamObject reads SGE.indexOf and each effect's [0] as it goes, so an effect
        # without an SGE list, or a null effect, throws and parseServerEventData drops the entry
        effects = entry.get("GE")
        if not isinstance(effects, list) or not effects:
            return True
        return isinstance(entry.get("SGE"), (list, str)) and all(effect is not None for effect in effects)

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        seen = entry.get("SGE")
        seen_ids = [js_int(effect) for effect in seen] if isinstance(seen, list) else []
        effects, end = [], 0.0
        listed = entry.get("GE")
        for effect in listed if isinstance(listed, list) else ():
            if not isinstance(effect, list) or len(effect) < 2:
                continue
            # seconds * 1000 in JavaScript: null counts as 0, NaN never wins
            seconds = 0 if effect[1] is None else js_number_or_none(effect[1])
            if seconds is None:
                continue
            effect_id = js_int(effect[0])
            strength = js_int(effect[2] if len(effect) > 2 else None)
            effects.append(
                GlobalEffectTimer(
                    effect_id=effect_id, end_time=now + seconds, strength=strength, seen=effect_id in seen_ids
                )
            )
            end = max(end, now + seconds)
        values.update(effects=effects, seen_effect_ids=seen_ids, end_time=end)


class GlobalEffectBoost(EmpireModel):
    """A global effect a boost event can strengthen."""

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True, populate_by_name=True)

    effect_id: EnumOrInt["GlobalEffect"] = Field(validation_alias="GEID", description="The global effect")
    boost_value: float = Field(validation_alias="BV", description="How much the boost adds")
    cost: int = Field(validation_alias="C2", description="The boost's price in rubies")


class GlobalEffectBuffEvent(SpecialEvent):
    """
    The global effect boost, a trigger event that ends when the global effect event running as it
    arrived ends (at once without one).

    Client: ``GlobalEffectBuffEventVO.parseParamObject`` (bundle lines 116381-116383),
    ``getBoostValues`` (bundle line 116384)
    """

    is_trigger: ClassVar[bool] = True

    boosts: tuple[GlobalEffectBoost, ...] = Field(
        default=(), validation_alias="GEB", description="The effects it boosts"
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        boosts = entry.get("GEB")
        values["boosts"] = [
            GlobalEffectBoost(
                effect_id=js_int(b.get("GEID")), boost_value=js_number(b.get("BV")), cost=js_int(b.get("C2"))
            )
            for b in (boosts if isinstance(boosts, list) else ())
            if isinstance(b, dict)
        ]
        effects = events.get(Event.GLOBAL_EFFECT)
        values["end_time"] = max(effects.end_time, now) if effects is not None else 0.0

    def boost_value(self, effect_id: GlobalEffect | int) -> float:
        """
        What the boost adds to a global effect's strength: the first matching boost's, 0 for one it lists none for.

        Client: ``GlobalEffectBuffEventVO.getBoostValueForGlobalEffect`` (bundle line 116390)
        """
        return next((boost.boost_value for boost in self.boosts if boost.effect_id == effect_id), 0.0)


class AllianceTournamentEvent(ScoredEvent):
    """
    The alliance tournament: your own score, and your alliance's in ``parts["A"]``, which the ``pep`` pushes update.

    Client: ``AlliTournamentEventVO.parseData`` (bundle line 114401) reads ``A`` into its
    ``ALeagueTypeScoreEventVO`` (kept from entry to entry), ``setRankAndPoints`` (bundle line 114412)
    """

    @classmethod
    def accepts(cls, entry: dict[str, Any]) -> bool:
        # AlliTournamentEventVO.parseData (bundle line 114401) hands n.A to its score, which throws without it
        return entry.get("A") is not None

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        parts = dict(values.get("parts") or {})
        parts["A"] = EventPart.parse(entry["A"], parts.get("A"))
        values["parts"] = parts

    def with_points(self, ranks: Any, points: Any, maxima: Any) -> SpecialEvent:
        alliance = _with_points(self.parts.get("A", EventPart()), ranks, points, None)
        return self.model_copy(update={"parts": ReadOnlyDict({**self.parts, "A": alliance})})


class GrandTournamentEvent(ScoredEvent):
    """
    The Grand Tournament: ``parts["SP"]`` is your score and ``parts["A"]`` your alliance's,
    both rebuilt from every entry in the league of ``A.LID`` with the entry's ``RSID``.

    The client keeps an alliance score per league of the event's league types, and none for a
    league outside them; the state has no game data, so it keeps the one for your league
    whenever ``A.LID`` is 1 or more.

    Client: ``AllianceMobilizationEventEventVO.parseData`` (bundle lines 5074-5081),
    ``setRankAndPoints`` (bundle line 5101)
    """

    _rebuilt_parts = ("SP", "A")

    quest_status: GrandTournamentQuestStatus | None = Field(
        default=None, description="Latest requested alliance quest status"
    )

    subdivision_id: int = Field(default=0, description="Your alliance's subdivision, from the entry's A")
    division_round_id: DivisionRoundId = Field(
        default=DivisionRoundId(0),
        validation_alias="DRI",
        description="The division round, a GameData.division_rounds row",
    )

    @classmethod
    def accepts(cls, entry: dict[str, Any]) -> bool:
        # parseData reads A.LID and writes SP.LID, so a missing A or SP throws
        return entry.get("A") is not None and entry.get("SP") is not None

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        alliance, own = _dict(entry["A"]), _dict(entry["SP"])
        league, reward_set = js_int(alliance.get("LID")), js_int(entry.get("RSID"))
        values["league_id"] = league
        values["subdivision_id"] = js_int(alliance.get("SDI"))
        values["division_round_id"] = js_int(entry.get("DRI"))
        parts = {"SP": EventPart.parse({**own, "LID": league, "RSID": reward_set})}
        if league >= 1:
            parts["A"] = EventPart.parse({**alliance, "LID": league, "RSID": reward_set}, sub_type=1)
        values["parts"] = parts

    def division_round(self, *, game_data: GameData | None = None) -> DivisionRoundDef | None:
        """
        The division round's row; None for a round the items lack.

        Client: ``AllianceMobilizationEventEventVO.parseData`` looks ``DRI`` up with ``getDivisionRoundByID``
        (split.js line 29273)
        """
        return _game_data(game_data).division_rounds.get(self.division_round_id)

    def with_points(self, ranks: Any, points: Any, maxima: Any) -> SpecialEvent:
        parts = dict(self.parts)
        for index, key in enumerate(("SP", "A")):
            if key in parts:
                parts[key] = _with_points(parts[key], ranks, points, None, index)
        return self.model_copy(update={"parts": ReadOnlyDict(parts)})


class WheelOfFortuneEvent(NobilityContestEvent):
    """
    The Wheel of Fortune (15) and the Wheel of Unimaginable Affluence (89): a point event score and the wheel's state.

    The client keeps the wheel's win class and its progress as sent; the library reads them as numbers.

    Client: ``LuckyWheelEventVO.parseData``, ``parseParamObject`` and ``setRankAndPoints`` (split.js lines 307826,
    307892, 307901), ``LuckyWheelData.parseBasics`` (split.js line 95250); ``SaleDaysLuckyWheelEventVO`` (split.js
    line 603668) reads the same
    """

    _reads_kl = False

    has_visited_pro_mode: bool = Field(
        default=False,
        validation_alias="HVPM",
        description="Whether you opened the pro mode",
    )
    has_free_spin: bool = Field(default=False, validation_alias="HFS", description="Whether a free spin is waiting")
    pro_mode: bool = Field(default=False, validation_alias="PMA", description="Whether the pro mode is on")
    win_class: WheelOfFortuneWinClassId = Field(
        default=WheelOfFortuneWinClassId(0), validation_alias="CWC", description="The wheel's current win class"
    )
    win_class_progress: float = Field(
        default=0.0,
        validation_alias="WCP",
        description="The progress towards the next win class",
    )
    jackpot_set_id: WheelOfFortuneRewardSetId = Field(
        default=WheelOfFortuneRewardSetId(0), validation_alias="JSID", description="The next jackpot set"
    )
    jackpot_spin_set_id: WheelOfFortuneRewardSetId = Field(
        default=WheelOfFortuneRewardSetId(0),
        validation_alias="JHID",
        description="The jackpot set of the next jackpot spin",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values.update(
            has_visited_pro_mode=js_truthy(entry.get("HVPM")),
            has_free_spin=js_truthy(entry.get("HFS")),
            pro_mode=js_truthy(entry.get("PMA")),
            win_class=js_int(entry.get("CWC")),
            win_class_progress=js_number(entry.get("WCP")),
            jackpot_set_id=js_int(entry.get("JSID")),
            jackpot_spin_set_id=js_int(entry.get("JHID")),
        )

    def with_points(self, ranks: Any, points: Any, maxima: Any) -> SpecialEvent:
        return _with_points(self, ranks, points, None)  # type: ignore[no-any-return]

    def reward_win_classes(
        self, *, game_data: GameData | None = None
    ) -> tuple[WheelOfFortuneWinClassDef, ...] | tuple[AffluenceWheelWinClassDef, ...]:
        """
        The win classes the wheel's activity rewards need, in order: what each reward needs in place of the point
        event quest's points.

        Client: ``LuckyWheelEventVO.parseData`` (split.js line 307826) sets the score's ``pointThresholds`` from
        ``LuckyWheelData.getActivityRewardThresholds`` (split.js line 95325), the Wheel of Unimaginable Affluence's
        from ``SaleDaysLuckyWheelData.getActivityRewardThresholds`` (split.js line 717657)
        """
        data = _game_data(game_data)
        if self.event_id == Event.WHEEL_OF_UNIMAGINABLE_AFFLUENCE:
            return tuple(row for row in data.affluence_wheel_win_classes.values() if row.is_activity_reward_threshold)
        return tuple(row for row in data.wheel_of_fortune_win_classes.values() if row.is_activity_reward_threshold)

    def with_reply(self, reply: WheelOfFortuneStatus | WheelOfFortuneChangeModeResponse) -> WheelOfFortuneEvent:
        """
        The wheel after a spin, a jackpot, a win class raise or a mode change.

        Client: ``LuckyWheelData.parseBasics``, ``parseLWS`` and ``parseLWM`` (split.js lines 95250, 95229, 95209);
        a mode change flips the mode rather than reading it
        """
        values: dict[str, Any] = {
            "jackpot_set_id": reply.jackpot_set_id,
            "jackpot_spin_set_id": reply.jackpot_spin_set_id,
        }
        if isinstance(reply, WheelOfFortuneChangeModeResponse):
            values["pro_mode"] = not self.pro_mode
            return self.model_copy(update=values)
        values.update(
            has_visited_pro_mode=reply.has_visited_pro_mode,
            has_free_spin=reply.has_free_spin,
            pro_mode=reply.pro_mode,
            win_class=reply.win_class,
            win_class_progress=reply.win_class_progress,
        )
        if isinstance(reply, WheelOfFortuneSpinResponse):
            if reply.own_rank is not None:
                values["own_rank"] = reply.own_rank
            if reply.own_points is not None:
                values["own_points"] = reply.own_points
        return self.model_copy(update=values)


class TravelingKnightsEvent(SpecialEvent):
    """
    A Traveling Knights event: the parts of the artifact you have found.

    Client: ``ArtifactEventVO.parseBasicsFromParamObject`` and ``parseParamObject`` (split.js lines 304779, 304839)
    """

    _reads_kl = False

    artifact_league_id: ArtifactLeagueId = Field(
        default=ArtifactLeagueId(0), validation_alias="ALID", description="Your artifact league"
    )
    parts_found: int = Field(default=0, validation_alias="PF", description="The artifact parts you have found")
    skin_id: int = Field(default=0, validation_alias="SID", description="The event's skin")

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["artifact_league_id"] = js_int(entry.get("ALID"))
        values["parts_found"] = js_int(entry.get("PF"))
        values["skin_id"] = js_int(entry.get("SID"))

    def artifact_league(self, *, game_data: GameData | None = None) -> ArtifactLeagueDef | None:
        """
        Your league's levels, part price, artifact and reward; None when the game data lacks it.

        Client: ``ArtifactEventVO.parseAdditionalXmlFromRoot`` (split.js line 304792)
        """
        return _game_data(game_data).artifact_leagues.get(self.artifact_league_id)

    def artifact(self, *, game_data: GameData | None = None) -> ArtifactDef | None:
        """
        The artifact your league builds; None when the game data lacks the league or the artifact.

        Client: ``ArtifactEventVO.parseArtifact`` (split.js line 304817)
        """
        data = _game_data(game_data)
        league = data.artifact_leagues.get(self.artifact_league_id)
        if league is None or league.artifact_id is None:
            return None
        return data.artifacts.get(league.artifact_id)


class PackageShopEvent(SpecialEvent):
    """
    An event whose shop sells packages for a fixed price: the packages its game data names, and those the server
    adds.

    Client: ``BuyPackagesEventVO.parseEventXmlNode``, ``parseParamObject``, ``mergeNewEventPackages`` and
    ``sortEventPackages`` (split.js lines 33778-33808); its ``parseParamObject`` does not reach
    ``ASpecialEventVO``'s, which reads KL
    """

    _reads_kl = False

    added_package_ids: tuple[PackageId, ...] = Field(
        default=(), validation_alias="PIDS", description="The packages the server adds to its shop"
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        if js_truthy(added := entry.get("PIDS")) and cls._reads_added_packages(values["event_id"]):
            values["added_package_ids"] = tuple(
                package_id for part in js_string(added).split(",") if (package_id := js_parse_int(part)) is not None
            )

    @classmethod
    def _reads_added_packages(cls, event_id: int) -> bool:
        return True

    def packages(self, *, game_data: GameData | None = None) -> tuple[PackageDef, ...]:
        """
        The packages its shop sells, by their sort order: its game data's, then those the server added. A package
        the game data lacks is left out, as the client leaves it out.

        Raises:
            GameDataNotLoadedError: ``game_data`` is None and the game data cannot be loaded
        """
        data = _game_data(game_data)
        event = data.events.get(self.event_id)
        ids = (*(event.package_ids if event is not None else ()), *self.added_package_ids)
        found = [package for package_id in ids if (package := data.packages.get(package_id)) is not None]
        return tuple(sorted(found, key=lambda package: package.sort_order))


class MercenaryShopEvent(PackageShopEvent):
    """
    A mercenary camp, or the Berimond armorers: a shop that sells units. Only Berimond Armorer (76) reads the
    packages the server adds.

    Client: ``UnitDealerEventVO.parseParamObject`` (split.js line 150401), whose ``FactionArmorerEventVO`` and
    ``FactionHunterEventVO`` (split.js lines 594672, 594761) read the same
    """

    @classmethod
    def _reads_added_packages(cls, event_id: int) -> bool:
        return event_id == Event.BERIMOND_ARMORER_76


class SeasonEvent(SpecialEvent):
    """
    A season event: the Thorn King (2), the Blade Coast (4) or the Underworld (64).

    Client: ``ASeasonEventVO.parseParamObject`` (bundle line 31376); ``ThornkingEventVO``,
    ``SeaqueenEventVO`` and ``UnderworldEventVO.parseParamObject`` (bundle lines 118454, 117975, 118678)
    read ``UL.MID`` first, the Thorn King's through ``int()`` and the others' as sent; the library
    reads every one through ``int()``
    """

    _reads_kl = False

    unlocked: bool = Field(default=False, description="Whether the event is open to you")
    reward_id: RewardId | None = Field(
        default=None, validation_alias="RID", description="The reward the event's end gives"
    )
    finished: bool = Field(default=False, validation_alias="F", description="Whether you have finished the event")
    map_id: EnumOrInt["TreasureMapId"] | None = Field(default=None, description="The event's treasure map")

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        if js_truthy(unlock := entry.get("UL")):
            unlock = _dict(unlock)
            if js_truthy(unlock.get("MID")):
                values["map_id"] = js_int(unlock["MID"])
            values["unlocked"] = js_truthy(unlock.get("UL"))
        if js_truthy(entry.get("RID")):
            values["reward_id"] = js_int(entry["RID"])
        values["finished"] = js_int(entry.get("F")) == 1


class BannerOfGloryEvent(SpecialEvent):
    """The Banner of Glory. Client: ``FameboosterEventVO.parseParamObject`` (bundle line 116103)"""

    _reads_kl = False

    bonus_percent: int = Field(default=0, validation_alias="GBP", description="The extra glory, in percent")

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["bonus_percent"] = js_int(entry.get("GBP"))


class AllianceBonusEvent(SpecialEvent):
    """
    An alliance payment bonus: the prime alliance bonus (45) or the alliance payment bonus (55).

    Client: ``PrimeAlliBonusEventVO`` and ``AlliPaymentBonusEventVO.parseParamObject`` (bundle lines 117469, 114367)
    """

    _reads_kl = False

    bonus_percent: int = Field(default=0, validation_alias="APP", description="The bonus, in percent")

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["bonus_percent"] = js_int(entry.get("APP"))


class DiscountSaleEvent(SpecialEvent):
    """
    A prime sale with one discount: the relic enchanter sale (88) or the season pass sale (599).

    Client: ``RelicEnchanterPrimeSaleEventVO`` and ``SeasonPassPrimeSaleEventVO.parseParamObject``
    (bundle lines 117746, 118084)
    """

    _reads_kl = False

    discount: int = Field(default=0, validation_alias="DIS", description="The discount, in percent")

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["discount"] = js_int(entry.get("DIS"))


class SkipForFreeEvent(SpecialEvent):
    """Free skips. Client: ``SkipForFreeEventVO.parseParamObject`` (bundle line 118150)"""

    _reads_kl = False

    free_skip_seconds: int = Field(
        default=0,
        validation_alias="SEC",
        description="A wait this long or shorter is skipped for free",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["free_skip_seconds"] = js_int(entry.get("SEC"))


class GiftEvent(SpecialEvent):
    """The Goodgame gift. Client: ``GGSGiftEventVO.parseParamObject`` (bundle line 116370)"""

    _reads_kl = False

    collected: bool = Field(
        default=False,
        validation_alias="AC",
        description="Whether you have collected the gift",
    )
    skin_id: int | None = Field(
        default=None,
        validation_alias="SID",
        description="The gift's skin, None before one is sent",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["collected"] = js_number(entry.get("AC")) > 0
        if js_truthy(entry.get("SID")):
            values["skin_id"] = js_parse_int(entry["SID"])


class FortuneTellerEvent(SpecialEvent):
    """The fortune teller. Client: ``FortuneTellerEventVO.parseParamObject`` (split.js line 595474)"""

    tries: int = Field(default=0, validation_alias="FTDC", description="Today's readings")
    daily_reset_time: float | None = Field(
        default=None,
        validation_alias="STR",
        description="When the readings reset, in time.monotonic() seconds; None without STR",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["tries"] = js_int(entry.get("FTDC"))
        seconds = js_number_or_none(entry.get("STR"))
        values["daily_reset_time"] = None if seconds is None else now + seconds

    def reading(self, *, game_data: GameData | None = None) -> FortuneTellerClassDef | None:
        """
        The reading the dialog offers: its price and rewards. Past the day's last it shows the first; None when the
        game data has no reading for ``tries``.

        Client: ``FortuneTellerEventDialog.currentFortuneTellerClassVO`` and ``canBuyPrize`` (split.js lines 307337,
        307308), ``CastleFortuneTellerData.maxTriesPerDay`` (split.js line 717740)
        """
        classes = _game_data(game_data).fortune_teller_classes
        return classes.get(FortuneTellerClassId(self.tries if self.tries <= len(classes) else 1))


class WorldCupEvent(SpecialEvent):
    """
    The world cup: a bet on one match, open once the rubies you spent in the event reach its price.

    Client: ``WorldCupEventVO.parseParamObject`` and ``bonusRubies`` (bundle lines 24585, 24597),
    ``CastleWorldCupDialog.updateState`` (bundle line 104658)
    """

    _reads_kl = False

    team_a: int = Field(default=-1, validation_alias="TA", description="The first team")
    team_b: int = Field(default=-1, validation_alias="TB", description="The second team")
    bet_price_rubies: int = Field(
        default=-1, validation_alias="PC2", description="The rubies to spend in the event before you may bet"
    )
    bonus_percent: int = Field(
        default=-1, validation_alias="BC2", description="The share of the price a right bet pays back, in percent"
    )
    vote: EnumOrInt[WorldCupVote] = Field(
        default=-1, validation_alias="V", description="The outcome you bet on; -1 before you bet"
    )
    rubies_spent: int = Field(default=-1, validation_alias="CC2", description="The rubies you spent in the event")

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values.update(
            team_a=js_int(entry.get("TA")),
            team_b=js_int(entry.get("TB")),
            bet_price_rubies=js_int(entry.get("PC2")),
            bonus_percent=js_int(entry.get("BC2")),
            vote=js_int(entry.get("V")),
            rubies_spent=js_int(entry.get("CC2")),
        )

    @property
    def bonus_rubies(self) -> float:
        """The rubies a right bet pays."""
        return self.bet_price_rubies * self.bonus_percent / 100


class TournamentRank(EmpireModel):
    """
    One place of the tournament of fame's ranking: ``[rank, fame points, owner record]``.

    Client: ``TournamentEventVO.parseParamObject`` (bundle line 118596), ``CastleOtherPlayerData.parseOwnerInfo``
    (bundle line 138996), which reads nothing from a record without an ``OID``
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    rank: int = Field(description="The place")
    fame_points: int = Field(description="The fame the player has earned, read through int()")
    owner: MapObject | None = Field(default=None, description="The player; None for a record without an OID")

    @classmethod
    def from_row(cls, row: list[Any]) -> TournamentRank:
        """A ranking row; a missing fame or owner reads as 0 or None."""
        record = row[2] if len(row) > 2 else None
        owner = MapObject.model_validate(record) if isinstance(record, dict) and js_truthy(record.get("OID")) else None
        return cls(rank=js_int(row[0]), fame_points=js_int(row[1] if len(row) > 1 else None), owner=owner)


class TournamentEvent(SpecialEvent):
    """
    The tournament of fame: the ranking, your place and the fame you have earned.

    Client: ``TournamentEventVO.parseParamObject`` (bundle lines 118593-118598)
    """

    _reads_kl = False

    own_rank: int = Field(default=0, validation_alias="OR", description="Your rank")
    own_fame_points: int = Field(default=0, validation_alias="OEP", description="The fame you have earned")
    booby_prize_min_fame: int = Field(
        default=0, validation_alias="MFB", description="The fame the consolation prize needs"
    )
    ranking: tuple[TournamentRank, ...] = Field(
        default=(),
        validation_alias="R",
        description="The ranking by place; an entry's rows replace the places they name, the others stay",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        values["own_rank"] = js_int(entry.get("OR"))
        values["own_fame_points"] = js_int(entry.get("OEP"))
        values["booby_prize_min_fame"] = js_int(entry.get("MFB"))
        rows = entry.get("R")
        if isinstance(rows, list):
            places = {place.rank: place for place in values.get("ranking", ())}
            for row in rows:
                if isinstance(row, list) and row:
                    place = TournamentRank.from_row(row)
                    places[place.rank] = place
            values["ranking"] = tuple(sorted(places.values(), key=lambda place: place.rank))


class CampaignEvent(SpecialEvent):
    """
    A time-limited campaign: its quests, in the order they open, and its end reward.

    A ``cqs`` push reads its campaign over it again (see :meth:`with_campaign`). The client turns
    ``RIDS`` into the rewards' collectables at once (``rewardData.getListByIdArray``); the game data
    is loaded only on request here, so the ids are kept, and :meth:`rewards` gives the same list.

    Client: ``TimeLimitedCampaignEventEventVO.parseParamObject`` and ``sortByOrder`` (bundle lines
    118536-118549), which sorts by ``ST`` and then ``CQID``, a quest without ``ST`` last
    """

    _reads_kl = False

    reward_ids: tuple[RewardId, ...] = Field(
        default=(),
        validation_alias="RIDS",
        description="The campaign's rewards; GameData.reward_list gives what they hold",
    )
    reward_collected: bool = Field(
        default=False,
        validation_alias="COL",
        description="Whether you collected the end reward",
    )
    end_reward_value: int = Field(default=0, validation_alias="ERV", description="The end reward's value")
    quests: tuple[Quest, ...] = Field(
        default=(),
        validation_alias="CQS",
        description="The campaign's quests, in campaign order",
    )

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        cls._read_campaign(values, entry, now)

    @staticmethod
    def _read_campaign(values: dict[str, Any], entry: dict[str, Any], now: float) -> None:
        status = CampaignQuestStatusResponse.model_validate(entry, context={"now": now})
        values.update(
            reward_ids=status.reward_ids,
            reward_collected=status.reward_collected,
            end_reward_value=status.end_reward_value,
            quests=status.quests,
        )

    def rewards(self, *, game_data: GameData | None = None) -> tuple[Collectable, ...]:
        """
        What the campaign's rewards give, in order, as the client lists them.

        Client: ``getListByIdArray(e.RIDS)`` (``TimeLimitedCampaignEventEventVO.parseParamObject``, bundle line 118536)
        """
        return _game_data(game_data).reward_list(self.reward_ids)

    def with_campaign(self, status: CampaignQuestStatusResponse) -> CampaignEvent:
        """The event after a ``cqs`` push. Client: ``parseCQS`` (bundle line 118593)"""
        values: dict[str, Any] = dict(self)
        values.update(
            reward_ids=status.reward_ids,
            reward_collected=status.reward_collected,
            end_reward_value=status.end_reward_value,
            quests=status.quests,
            updated_at=time.time(),
        )
        return type(self)(**values)


class CampaignQuestEvent(SpecialEvent):
    """
    The time-limited campaign's quest event; its end is the end of the campaign quests it names.

    Client: ``TimeLimitedCampaignQuestEventEventVO.parseParamObject`` (bundle line 118576);
    ``CastleQuestVO.remainingSeconds`` (bundle line 52592)
    """

    _reads_kl = False

    quest_ids: tuple[EnumOrInt["QuestId"], ...] = Field(
        default=(),
        validation_alias="CQS",
        description="The campaign quests it times, each QID read through int()",
    )

    @classmethod
    def accepts(cls, entry: dict[str, Any]) -> bool:
        # parseParamObject reads CQS.length
        return entry.get("CQS") is not None

    @classmethod
    def _read(
        cls, values: dict[str, Any], entry: dict[str, Any], now: float, events: Mapping[int, SpecialEvent]
    ) -> None:
        super()._read(values, entry, now, events)
        listed = entry["CQS"]
        values["quest_ids"] = [js_int(_dict(quest).get("QID")) for quest in listed] if isinstance(listed, list) else []


class EventAnnouncementEvent(SpecialEvent):
    """
    The event announcement, the teaser for an event to come, with a reward to claim.

    No entry says whether the reward was claimed: the client marks it on the running event when a
    ``car`` answer comes, and so does the library, until the event ends.

    Client: ``EventAnnouncementData.parseCAR`` and ``isClaimed`` (bundle lines 53117-53119)
    """

    reward_collected: bool = Field(default=False, description="Whether you claimed the reward this session")


_EVENT_IDS: dict[int, Event] = {int(e): e for e in Event}

EVENT_CLASSES: dict[Event, type[SpecialEvent]] = {
    Event.BATTLE_FOR_BERIMOND: BerimondEvent,
    Event.NOBILITY_CONTEST: NobilityContestEvent,
    Event.MARAUDERS_CONTEST: MaraudersContestEvent,
    Event.GRAND_NOBILITY_PRIZE: GrandNobilityPrizeEvent,
    Event.WAR_OF_THE_REALMS: AlienInvasionEvent,
    Event.BLOODCROW_INVASION: AlienInvasionEvent,
    Event.NOMAD_INVASION_72: NomadInvasionEvent,
    Event.SAMURAI_INVASION: SamuraiInvasionEvent,
    Event.BERIMOND_INVASION: BerimondInvasionEvent,
    Event.RIFT_RAID: RiftRaidEvent,
    Event.OUTER_REALMS: OuterRealmsEvent,
    Event.IMPERIAL_PATRONAGE: ImperialPatronageEvent,
    Event.GACHA_DECO2X2: GachaEvent,
    Event.ENCHANTED_SNOWGLOBE: GachaEvent,
    Event.SUMMONING_OF_THE_HOLLOW_MOON: GachaEvent,
    Event.SANDS_OF_FORTUNE: GachaEvent,
    Event.KINGS_BANQUET: GachaEvent,
    Event.HALLOWEEN_BANQUET: GachaEvent,
    Event.MIDNIGHT_MARKET: GachaEvent,
    Event.CARNIVAL_OF_MASKS: GachaEvent,
    Event.KINGDOMS_LEAGUE: KingdomsLeagueEvent,
    Event.GLOBAL_EFFECT: GlobalEffectEvent,
    Event.GLOBAL_EFFECT_BUFF: GlobalEffectBuffEvent,
    Event.ALLIANCE_TOURNAMENT: AllianceTournamentEvent,
    Event.GRAND_TOURNAMENT: GrandTournamentEvent,
    Event.WHEEL_OF_FORTUNE: WheelOfFortuneEvent,
    Event.WHEEL_OF_UNIMAGINABLE_AFFLUENCE: WheelOfFortuneEvent,
    **dict.fromkeys(
        (
            Event.TRAVELING_KNIGHTS_19,
            Event.TRAVELING_KNIGHTS_23,
            Event.TRAVELING_KNIGHTS_29,
            Event.TRAVELING_KNIGHTS_30,
            Event.TRAVELING_KNIGHTS_67,
        ),
        TravelingKnightsEvent,
    ),
    **dict.fromkeys((Event.THORN_KING, Event.BLADE_COAST, Event.UNDERWORLD), SeasonEvent),
    Event.BANNER_OF_GLORY: BannerOfGloryEvent,
    Event.PRIME_ALLI_BONUS: AllianceBonusEvent,
    Event.ALLIANCE_PRIME_DAY: AllianceBonusEvent,
    Event.RELIC_ENCHANTER_PRIME_SALE: DiscountSaleEvent,
    Event.SEASON_PASS_PRIME_SALE: DiscountSaleEvent,
    Event.SKIP_FOR_FREE: SkipForFreeEvent,
    Event.GIFT_BOX: GiftEvent,
    Event.EVENT_ANNOUNCEMENT: EventAnnouncementEvent,
    Event.FORTUNE_TELLER: FortuneTellerEvent,
    Event.WORLD_CUP: WorldCupEvent,
    Event.TOURNAMENT: TournamentEvent,
    Event.TIME_LIMITED_CAMPAIGN_EVENT: CampaignEvent,
    Event.TIME_LIMITED_CAMPAIGN_QUEST_EVENT: CampaignQuestEvent,
    **dict.fromkeys(
        (
            Event.TRAVELING_MERCHANT,
            Event.TRAVELING_MERCHANT_EVENT,
            Event.NOMAD_HUNTER,
            Event.DAIMYO_SHOP,
            Event.SAMURAI_ARMORER,
            Event.ARMORER,
            Event.GIFT_PEDDLER,
            Event.EQUIPMENT_TRADER,
            Event.PLAGUE_DOCTORS,
            Event.APPRENTICE_SMITH,
            Event.APPRENTICE_TOKEN_VENDOR,
            Event.WISHING_WELL_COIN_VENDOR,
            Event.RAIDBOSS_SHOP_EVENT,
        ),
        PackageShopEvent,
    ),
    **dict.fromkeys(
        (
            Event.MERCENARY_THORN_KING,
            Event.MERCENARY_BLADE_COAST,
            Event.MERCENARY_UNDERWORLD,
            Event.MERCENARY_STORM_ISLANDS,
            Event.BERIMOND_ARMORER_76,
            Event.BERIMOND_ARMORER_86,
        ),
        MercenaryShopEvent,
    ),
}
"""The model each event's entries are read into; any other event is a plain :class:`SpecialEvent`.

Client: ``CastleSpecialEventFactory.createByEventType`` (bundle line 61602) picks the class from the
event's ``eventType``
"""


POINT_EVENTS: frozenset[Event] = frozenset(
    {
        Event.BATTLE_FOR_BERIMOND,
        Event.WHEEL_OF_FORTUNE,
        Event.ALLIANCE_TOURNAMENT,
        Event.NOBILITY_CONTEST,
        Event.MARAUDERS_CONTEST,
        Event.WAR_OF_THE_REALMS,
        Event.NOMAD_INVASION_72,
        Event.SAMURAI_INVASION,
        Event.GRAND_NOBILITY_PRIZE,
        Event.BERIMOND_INVASION,
        Event.WHEEL_OF_UNIMAGINABLE_AFFLUENCE,
        Event.BLOODCROW_INVASION,
        Event.GACHA_DECO2X2,
        Event.ENCHANTED_SNOWGLOBE,
        Event.SUMMONING_OF_THE_HOLLOW_MOON,
        Event.GRAND_TOURNAMENT,
        Event.SANDS_OF_FORTUNE,
        Event.KINGS_BANQUET,
        Event.HALLOWEEN_BANQUET,
        Event.RIFT_RAID,
        Event.MIDNIGHT_MARKET,
        Event.CARNIVAL_OF_MASKS,
    }
)
"""The events that keep your rank and points, the ones a ``pep`` is answered for.

Client: ``CastleSpecialEventFactory.createByEventType`` (bundle line 61602) builds each event as
its ``eventType`` + ``EventVO``; these are the classes with a ``setRankAndPoints``, which
``PEPCommand.exec`` (bundle line 128213) calls: ``AScoreEventVO`` (bundle line 15044) and its
subclasses (the nobility contest, marauders, Grand Nobility Prize, alliance tournament (bundle line
114412), the invasions (bundle lines 55701, 58926, 114310, 116056), the alliance Grand Tournament
(bundle line 5101) and the gacha events, ``AGachaEventVO``, bundle line 15372), ``FactionEventVO``
(bundle line 7461), ``AllianceRaidbossEventEventVO`` (bundle line 9117) and ``LuckyWheelEventVO``
(bundle line 59687) with ``SaleDaysLuckyWheelEventVO`` (bundle line 117863). Every other event
class is an ``ASpecialEventVO`` (bundle line 2953) without one.
"""


def event_class(event_id: int) -> type[SpecialEvent]:
    """The model an event's entries are read into."""
    return EVENT_CLASSES.get(_EVENT_IDS.get(event_id), SpecialEvent)  # type: ignore[arg-type]


class SpecialEventInfoRequest(BaseRequest):
    """
    Ask for the running events; the server answers with a ``sei``.

    Command: sei
    Payload: {}

    Client: ``C2SSpecialEventInfoVO`` (bundle lines 37406-37407), which has no fields; sent
    after the Outer Realms castle is bought (bundle line 24305)
    """

    command = "sei"


class GetEventPointsRequest(BaseRequest):
    """
    Ask for your rank and points in a running event; the server answers with a ``pep``.

    Command: pep
    Payload: {"EID": event_id}

    Client: ``C2SPointEventGetPointsVO`` (bundle lines 8697-8698), sent as an event's dialog opens
    (e.g. ``CastlePointEventDialog``, bundle line 117419; ``FactionEventRankingsSublayer.show``,
    bundle line 95328) and after a marauders' contest payment (``BKPCommand``, bundle line 128199)
    """

    command = "pep"

    event_id: EnumOrInt[Event] = Field(validation_alias="EID", description="The event, e.g. Event.NOBILITY_CONTEST")

    def accepts_reply(self, payload: Any) -> bool:
        """Whether a pep reply is about this event: its ``EID``, when sent, is the one asked for.

        Client: ``PEPCommand.exec`` (split.js line 646824) applies a reply to the event its ``EID`` names, as sent
        """
        if not isinstance(payload, dict) or "EID" not in payload:
            return True
        return js_whole_number(payload["EID"]) == self.event_id


class GetEventPointsResponse(BaseResponse):
    """
    Your rank and points in an event, pushed as you score and sent in answer to a :class:`GetEventPointsRequest`.

    ``OR``, ``OP`` and ``PT`` are lists, one value per score the event keeps, in this order:

    - a score event (nobility contest, marauders, Grand Nobility Prize, gacha): your own
      (``AScoreEventVO.setRankAndPoints``, bundle line 15044)
    - the alliance tournament: your alliance's, the first only (``AlliTournamentEventVO``, bundle line 114412)
    - Berimond and the Wheel of Fortune: your own, the first only (``FactionEventVO``, bundle line 7461, into your
      league; ``LuckyWheelEventVO``, bundle line 59687)
    - the alien, red alien, nomad and samurai invasions and the alliance Grand Tournament: yours, then your
      alliance's; ``PT`` may be sent, these events do not read it (bundle lines 58926, 114310, 55701, 5101)
    - the Berimond invasion: blue players, red players, then your alliance, ``PT`` per part (bundle line 116056)
    - the Rift Raid: yours, then your alliance's (bundle line 9117), and ``BLPP``

    Client: ``PEPCommand.exec`` (split.js line 646824), which looks the ``EID`` up as sent
    (``CastleSpecialEventData.getActiveEventByEventId``, split.js line 696557, a ``Map.get``) and hands
    the lists to the event's ``setRankAndPoints`` (``AScoreEventVO``, split.js line 80731, reads the first
    of a truthy list); the state applies them the same way (``client.state.get_event``)
    """

    command: ClassVar[str] = GGECommand.PEP

    event_id: SentEventId = Field(validation_alias="EID", description="The event")
    own_ranks: list[ClientInt | None] = Field(
        default_factory=list,
        validation_alias="OR",
        description="Your ranks, one per score in the order above; -1 unranked",
    )
    own_points: list[ClientInt | None] = Field(
        default_factory=list,
        validation_alias="OP",
        description="Your points, one per score in the order above",
    )
    max_points: list[ClientInt | None] | None = Field(
        default=None,
        validation_alias="PT",
        description="The most points each score counts; None when not sent",
    )
    boss_level_points: ClientInt | None = Field(
        default=None,
        validation_alias="BLPP",
        description="The points on the raid boss's current level; None for other events",
    )

    @field_validator("own_ranks", "own_points", mode="before")
    @classmethod
    def _values(cls, value: Any) -> Any:
        return value if isinstance(value, list) else []

    @field_validator("max_points", mode="before")
    @classmethod
    def _maxima(cls, value: Any) -> Any:
        return value if isinstance(value, list) else None


class ShuttingDownEvents(BaseResponse):
    """
    The events that are shutting down: each one's building stays in your castles, with no time left.

    Each push replaces the list before it. Every id is kept, though the client keys its own map by an id
    every fake event shares and so shows only the last event's building.

    Command: sde
    Payload: {"SD": [event_id, ...]}

    Client: ``SDECommand.executeCommand`` (bundle line 127931), ``CastleSpecialEventData.parse_SDE``
    (bundle line 139841), ``FakeEventVO.eventId`` (bundle line 139979),
    ``IsoDataObjectGroupEvent.addSpecialEventBuildings`` (bundle line 80597)
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    command: ClassVar[str] = "sde"

    event_ids: tuple[EnumOrInt[Event], ...] = Field(
        default=(), validation_alias="SD", description="The events shutting down"
    )


class EventEntry(EmpireModel):
    """
    One entry of a ``sei`` or ``tei``: the event it names, and the entry as sent for that event's class to read.

    Client: ``CastleSpecialEventData.parse_SEI`` (bundle line 139849) reads ``int(a.EID)``, ``parseTEI``
    (bundle line 139954) ``int(a.TRID)``, and ``parseServerEventData`` (bundle line 139860) hands the entry
    whole to the event's ``parseData``
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    event_id: EnumOrInt[Event] = Field(description="The event; 0 or less names none")
    entry: dict[str, JsonValue] = Field(
        description="JSON passed through by CastleSpecialEventData.parseServerEventData (bundle line 139860) "
        "for the event's own class to read"
    )

    @field_validator("event_id", mode="before")
    @classmethod
    def _int(cls, value: Any) -> int:
        return js_int(value)


def _entries(rows: Any, key: str) -> tuple[dict[str, Any], ...]:
    # parseServerEventData gives a non-object entry no id, so the client drops it as an unknown event
    if not isinstance(rows, list):
        return ()
    return tuple({"event_id": row.get(key), "entry": row} for row in rows if isinstance(row, dict))


class SpecialEventsResponse(BaseResponse):
    """
    The running events, each entry read over the event it names or adding it.

    Command: sei, as a login section of ``gbd``, a push, a reply, and inside the ``fjf`` reply.

    Client: ``SEICommand.executeCommand`` (bundle line 128417), ``CastleSpecialEventData.parse_SEI``
    (bundle line 139849): ``e ? e.E : null``, each entry by ``int(a.EID)``
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    command: ClassVar[str] = "sei"

    error_code: int = Field(default=0, exclude=True, description="Always 0; the E of a sei is the entries")
    entries: tuple[EventEntry, ...] = Field(
        validation_alias="E", default=(), description="The events' entries, in the order sent"
    )

    @field_validator("entries", mode="before")
    @classmethod
    def _rows(cls, value: Any) -> Any:
        return _entries(value, "EID")


class TriggerEventsResponse(BaseResponse):
    """
    The running trigger events (the Kingdom's League and the global effect events), keyed by ``TRID``.

    They share the special events' id space and tables. An empty list leaves every event as it is.

    Command: tei, as a login section of ``gbd`` and a push.

    Client: ``TEICommand.executeCommand`` (bundle line 128447), ``CastleSpecialEventData.parseTEI``
    (bundle line 139954), which does nothing for an empty ``TE`` and reads each entry by ``int(a.TRID)``
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    command: ClassVar[str] = "tei"

    entries: tuple[EventEntry, ...] = Field(
        validation_alias="TE", default=(), description="The trigger events' entries, in the order sent"
    )

    @field_validator("entries", mode="before")
    @classmethod
    def _rows(cls, value: Any) -> Any:
        return _entries(value, "TRID")


class EventEndedResponse(BaseResponse):
    """
    An event has ended: the client destroys it, so one sent again starts over.

    Command: see, a push.

    Client: ``SEECommand.executeCommand`` (bundle line 128402), ``CastleSpecialEventData.parse_SEE``
    (bundle line 139875), which looks ``EID`` up as sent, without ``int()``, so only a number finds
    the event; ``removeEventById`` (bundle line 139887)
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    command: ClassVar[str] = "see"

    event_id: EnumOrInt[Event] | None = Field(
        validation_alias="EID",
        default=None,
        description="The event that ended; None when the server sent no whole number, which names no event",
    )

    @field_validator("event_id", mode="before")
    @classmethod
    def _as_sent(cls, value: Any) -> Any:
        return js_whole_number(value)


class TriggerEventEndedResponse(BaseResponse):
    """
    A trigger event has ended.

    Command: tee, a push.

    Client: ``TEECommand.executeCommand`` (bundle line 128432), ``CastleSpecialEventData.parseTEE``
    (bundle line 139964): ``int(e && e.TRID ? e.TRID : -1)``, removed when 0 or above
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    command: ClassVar[str] = "tee"

    event_id: EnumOrInt[Event] | None = Field(
        validation_alias="TRID",
        default=None,
        description="The trigger event that ended; None for a falsy or negative TRID, which names none",
    )

    @field_validator("event_id", mode="before")
    @classmethod
    def _truthy_id(cls, value: Any) -> Any:
        event_id = js_int(value if js_truthy(value) else -1)
        return event_id if event_id >= 0 else None


class BerimondFactionJoinedResponse(BaseResponse):
    """
    The reply to joining a Berimond faction: your kingdoms, the events and the castle lists, then which faction.

    Command: fjf, the reply to a faction join.

    Client: ``FJFCommand.executeCommand`` (bundle line 127820) hands ``kpi`` to ``CastleKingdomData.parse_KPI``,
    ``sei`` to ``CastleSpecialEventData.parse_SEI`` and a truthy ``mir`` to ``CastleUserData.parse_MIR``, in
    that order, then picks the choose-faction dialog by ``FID == FactionConst.BLUE_FACTION``
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    command: ClassVar[str] = "fjf"

    kingdoms: KingdomInfoResponse | None = Field(
        validation_alias="kpi", default=None, description="Your kingdoms' unlocks and transfers; None when no object"
    )
    events: SpecialEventsResponse | None = Field(
        validation_alias="sei", default=None, description="The running events; None when no object"
    )
    castle_lists: NameCastleInvitationResponse | None = Field(
        validation_alias="mir",
        default=None,
        description="Your castle lists after the join; None when falsy or no object",
    )
    faction: EnumOrInt[BerimondFaction] = Field(
        validation_alias="FID", default=BerimondFaction.URSIDAE, description="The faction joined"
    )

    @field_validator("kingdoms", "events", "castle_lists", mode="before")
    @classmethod
    def _block(cls, value: Any) -> Any:
        return object_or_none(value)


class SeasonEventResponse(BaseResponse):
    """
    A season event packet; the client accepts it and reads nothing from it.

    The client has no request for it, so it comes only from the server.

    Command: sea

    Client: ``SEACommand.executeCommand`` (bundle line 128389)
    """

    command: ClassVar[str] = "sea"


class GameEvent(EmpireModel):
    """A running event with its in-game title."""

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    event_id: EnumOrInt[Event] = Field(description="The event; its id for one the enum lacks")
    display_name: str = Field(
        description="The in-game title; without one, the event's Event name, or its id for an unknown event"
    )
    details: SerializeAsAny[SpecialEvent] = Field(
        description="The running event, as client.state.get_event() gives it, dumped with its own fields"
    )


class ClaimAnnouncementRewardRequest(BaseRequest):
    """
    Claim the reward of the running event announcement, the teaser for an event to come.

    Command: car
    Payload: {}

    Client: ``C2SEventAnnouncementClaimRewardVO`` (bundle line 91468), sent by
    ``CastleEventTeaserDialog.claimRewards`` (bundle line 91443)
    """

    command = "car"


class ClaimAnnouncementRewardResponse(BaseResponse):
    """
    The answer to an announcement reward claim; the client reads nothing from it.

    Command: car

    Client: ``CARCommand.executeCommand`` (bundle line 125277) calls ``EventAnnouncementData.parseCAR(null)``
    (bundle line 53117), which marks the announcement's reward collected
    """

    command = "car"
