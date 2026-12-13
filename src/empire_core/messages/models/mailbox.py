"""
Mailbox, mail and report protocol models.

Commands:
- sne: New or changed mailbox messages (push)
- rms, mmr, ams, dms, sms: Read, mark read, archive, delete and send mail
- bsd: Spy report (the client's S2C_SPY_LOG_DETAIL)
- mfs: Forward a spy report
- ili, ipl: The players you ignore, and ignoring or unignoring one
"""

from __future__ import annotations

import logging
import re
import time
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, ClassVar

from pydantic import (
    ConfigDict,
    Field,
    ValidatorFunctionWrapHandler,
    field_serializer,
    field_validator,
    model_validator,
)

from empire_core.alliance.models.bookmarks import Bookmark
from empire_core.army.spy_army import SpyArmyBlock
from empire_core.commanders.models.roster import Castellan
from empire_core.enums import BattleLogAttackType, Kingdom, LogResult, MapItemType, MessageType, SpyLogType
from empire_core.gamedata import CollectableRows, EnumOrInt, ScalingCampId
from empire_core.gamedata.ids.events import Event
from empire_core.gamedata.ids.treasure_maps import TreasureMapId
from empire_core.gamedata.lenient import known
from empire_core.map.models import MapObject, TreasureMapOrNone
from empire_core.protocol.base import (
    BasePayload,
    BaseRequest,
    BaseResponse,
    enum_or_none,
    int_entries,
    list_or_empty,
    object_or_none,
    read_or_none,
    readable_list,
)
from empire_core.protocol.js import (
    ClientInt,
    ClientIntOf,
    js_int,
    js_loose_equals,
    js_number_or_none,
    js_parse_int,
    js_truthy,
)
from empire_core.protocol.shapes import is_array, is_record
from empire_core.protocol.text import decode_json_text, encode_json_text

if TYPE_CHECKING:
    from empire_core.gamedata import BerimondSpecialCamp, LegendarySkill, MessageRestrictionDef

logger = logging.getLogger(__name__)

SPY_VALIDITY = 172800
"""``SpyConst.SPY_VALIDITY`` (dll line 19739): seconds a spy report's army stays current."""

# =============================================================================
# SNE - System Notification Event
# =============================================================================

MAX_MAILBOX_SIZE = 50
"""Messages the mailbox holds. Client: ``MessageConst.MAX_MAILBOX_SIZE`` (dll line 19516)"""
MAX_MAILBOX_ARCHIVE_SIZE = 20
"""Archived messages the mailbox holds. Client: ``MessageConst.MAX_MAILBOX_ARCHIVE_SIZE`` (dll line 19516)"""
MAX_MAILBOX_BATTLE_AND_SPY_REPORTS = 25
"""Battle and spy reports the mailbox holds. Client: ``MAX_MAILBOX_BATTLE_AND_SPY_REPORTS`` (dll line 19516)"""
_SPECIAL_EVENT_START = 12
"""The ``SPECIAL_EVENT`` subtype of an event-start teaser. Client: ``MessageConst.SPECIAL_ID_SPECIAL_EVENT_START``"""

# CastleMessageFactory.parseMessage (bundle line 135102) reads these types, and any it has no case for,
# as a MessageUserVO, whose subject is the whole header
_TYPES_WITH_OWN_HEADERS = frozenset(
    {
        MessageType.PLAYER_GIFT, MessageType.ATTACK_COUNT_THRESHOLD, MessageType.SPY_PLAYER, MessageType.PATCH_NOTES,
        MessageType.SPY_NPC, MessageType.CONQUERABLE_AREA, MessageType.BATTLE_LOG, MessageType.ALLIANCE_REQUEST,
        MessageType.ALLIANCE_WAR, MessageType.ALLIANCE_BOOKMARK, MessageType.ATTACK_CANCELLED,
        MessageType.SPY_CANCELLED, MessageType.STARVE_INFO, MessageType.STARVE_VILLAGE_LOST,
        MessageType.STARVE_ISLE_RESOURCE_LOST, MessageType.BUILDING_DISABLED, MessageType.MARKET_CARRIAGE_ARRIVED,
        MessageType.ABO, MessageType.PAYMENT_DOPPLER, MessageType.REBUY, MessageType.SPECIAL_EVENT,
        MessageType.TOURNAMENT_OVER, MessageType.ISLAND_KINGDOM_TITLE, MessageType.ISLAND_KINGDOM_REWARD,
        MessageType.RUIN_INFO, MessageType.THANK_YOU_PACKAGE, MessageType.HIGHSCORE_BONUS, MessageType.PRIVATE_OFFER,
        MessageType.EVENT_ANNOUNCEMENT, MessageType.USER_SURVEY, MessageType.TEXT_ID, MessageType.SUBSCRIPTION,
        MessageType.SYSTEM, MessageType.POPUP, MessageType.DOWNTIME_STATUS, MessageType.ATTACK_ADVISOR_FAILURE,
        MessageType.ATTACK_ADVISOR_SUMMARY, MessageType.DIVISION_CHANGE,
    }
)  # fmt: skip

# AMessageVO.repairSpecialCharacters: a header cut off inside an encoded character ends in "..."
_CUT_ENCODINGS = (
    (re.compile(r"&p.*\.\.\."), "%..."),
    (re.compile(r"&q.*\.\.\."), '"...'),
    (re.compile(r"&1.*\.\.\."), "'..."),
    (re.compile(r"<b.*\.\.\."), "..."),
    (re.compile(r"%5.*\.\.\."), "\\..."),
)


def repair_header(header: str | None) -> str:
    """
    A message header decoded as the client decodes it before reading it.

    Client: ``AMessageVO.repairSpecialCharacters`` (bundle line 3820): chat text
    decoding, then a character cut off mid-encoding at the end of a shortened header
    """
    text = decode_json_text(header)
    for pattern, replacement in _CUT_ENCODINGS:
        text = pattern.sub(replacement.replace("\\", "\\\\"), text)
    return text


_MESSAGE_ROW = (
    "message_id",
    "message_type",
    "header",
    "sender_name",
    "sender_id",
    "seconds_since_sent",
    "is_read",
    "is_archived",
    "is_forwarded",
)


class MessageInfo(BasePayload):
    """One mailbox message: an entry of ``sne``'s ``MSG``.

    Client: ``AMessageVO.loadFromParamArray`` (bundle line 3808), reached through
    ``CastleMessageData.parse_SNE`` and ``CastleMessageFactory.parseMessage`` (bundle line 135102).
    """

    message_id: int = Field(description="Message id")
    message_type: ClientIntOf[EnumOrInt[MessageType]] = Field(
        description="Message type; a plain int for a type the client does not define"
    )
    header: str = Field(
        default="",
        description="Message header; its layout depends on message_type",
    )
    sender_name: str = Field(default="", description="Sender's name")
    sender_id: ClientInt = Field(default=-1, description="Sender's player id")
    seconds_since_sent: int | float | None = Field(
        default=0, description="Seconds since the message was sent; None when the row has no number for it"
    )
    is_read: bool = Field(default=False, description="The message has been read")
    is_archived: bool = Field(default=False, description="The message is archived")
    is_forwarded: bool = Field(default=False, description="The message was forwarded")

    @model_validator(mode="before")
    @classmethod
    def _from_row(cls, data: Any) -> Any:
        if is_array(data) and len(data) >= 2:
            return dict(zip(_MESSAGE_ROW, data, strict=False))
        return data

    @field_validator("seconds_since_sent", mode="before")
    @classmethod
    def _seconds(cls, value: Any) -> Any:
        # The client keeps the row whatever this holds
        return js_number_or_none(value)

    @field_validator("header", "sender_name", mode="before")
    @classmethod
    def _no_text(cls, value: Any) -> Any:
        return "" if value is None else value

    @field_validator("is_read", "is_archived", mode="before")
    @classmethod
    def _one_flag(cls, value: Any) -> bool:
        return js_loose_equals(value, 1)

    @field_validator("is_forwarded", mode="before")
    @classmethod
    def _int_one_flag(cls, value: Any) -> bool:
        return js_int(value) == 1

    @property
    def decoded_header(self) -> str:
        """``header`` decoded as the client decodes it before reading it; see :func:`repair_header`."""
        return repair_header(self.header)

    @property
    def subject(self) -> str | None:
        """
        The subject of player mail, the alliance newsletter and every type the client reads as mail.

        None for the types whose header has a layout of its own (reports, notices, offers).

        Client: ``MessageUserVO.parseMessageHeader`` and ``parseSubject`` (bundle line 61340)
        turn the decoded header's carriage returns and newlines into spaces
        """
        if self.message_type in _TYPES_WITH_OWN_HEADERS:
            return None
        return self.decoded_header.replace("\r", " ").replace("\n", " ")

    @property
    def is_spy_log(self) -> bool:
        """A spy log: a message about a player's area (SPY_PLAYER) or an NPC's (SPY_NPC)."""
        return self.message_type in (MessageType.SPY_PLAYER, MessageType.SPY_NPC)

    def spy_log_header(self) -> SpyLogHeader | None:
        """This message's spy log header, or None when it is no readable spy log."""
        return SpyLogHeader.from_message(self)

    @property
    def is_battle_log(self) -> bool:
        """A battle log: a battle report, read with ``client.messages.get_battle_report``."""
        return self.message_type == MessageType.BATTLE_LOG

    def battle_log_header(self) -> BattleLogHeader | None:
        """This message's battle log header, or None when it is no readable battle log."""
        return BattleLogHeader.from_message(self)

    def patch_note_header(self) -> PatchNoteHeader | None:
        """This message's patch note header, or None when it is no patch note."""
        return PatchNoteHeader.from_message(self)

    def event_announcement_header(self) -> EventAnnouncementHeader | None:
        """This message's event announcement header, or None when it is no event announcement."""
        return EventAnnouncementHeader.from_message(self)

    def special_event_start_header(self) -> SpecialEventStartHeader | None:
        """This message's event-start teaser, or None for other message types or subtypes."""
        return SpecialEventStartHeader.from_message(self)


@dataclass(frozen=True)
class SpyLogHeader:
    """
    What a spy log's header says: ``subtypeSpy+subtypeResult+areaType#kingdomID+ownerID+areaName``.

    The part after ``#`` is ``areaName+areaID`` instead for a sabotage or
    plague doctor log about a player's area that ended in the attacker's
    success or the defender's failure. A number the header lacks, or that
    ``parseInt`` cannot read, is None; so is a subtype or result the client
    defines no constant for.

    It is read from the header as :func:`repair_header` decodes it, as
    ``AMessageVO.loadFromParamArray`` (bundle line 3809) decodes every header
    before parsing it.

    Client: ``CastleMessageFactory.parseMessage`` (bundle line 135102),
    ``MessageSpyPlayerVO.parseMessageHeader`` (bundle lines 137651-137653),
    ``MessageSpyNpcVO.parseMessageHeader`` (bundle lines 137635-137636)
    """

    log_type: SpyLogType | None
    result: LogResult | None
    area_type: int | None = None
    kingdom_id: int | None = None
    owner_id: int | None = None
    area_name: str | None = None
    area_id: int | None = None

    @classmethod
    def from_message(cls, message: MessageInfo) -> SpyLogHeader | None:
        """
        The header of a spy log, or None when the message is no spy log or its header has no ``#`` part.

        ``MessageSpyPlayerVO`` reads nothing from a header without the part
        after ``#``, and ``MessageSpyNpcVO`` throws on one.
        """
        if not message.is_spy_log:
            return None
        head, _, meta = message.decoded_header.partition("#")
        if not meta:
            return None
        subtypes = head.split("+")
        area = meta.split("+")
        raw_type = js_parse_int(subtypes[0])
        raw_result = js_parse_int(subtypes[1]) if len(subtypes) > 1 else None
        log_type = None if raw_type is None else enum_or_none(SpyLogType, raw_type)
        result = None if raw_result is None else enum_or_none(LogResult, raw_result)
        area_type = js_parse_int(subtypes[2]) if len(subtypes) > 2 else None
        if (
            message.message_type == MessageType.SPY_PLAYER
            and raw_type in (SpyLogType.SABOTAGE, SpyLogType.PLAGUE_DOCTOR)
            and raw_result in (LogResult.ATTACKER_SUCCESS, LogResult.DEFENDER_FAILED)
        ):
            return cls(
                log_type,
                result,
                area_type,
                area_name=area[0],
                area_id=js_parse_int(area[1]) if len(area) > 1 else None,
            )
        return cls(
            log_type,
            result,
            area_type,
            kingdom_id=js_parse_int(area[0]),
            owner_id=js_parse_int(area[1]) if len(area) > 1 else None,
            area_name=area[2] if len(area) > 2 else None,
        )

    @property
    def spies_lost(self) -> bool:
        """
        The mission failed: the attacker failed or the defender succeeded.

        Client: ``AMessageSpyVO.isFailedSpyLog`` (bundle line 40204)
        """
        return self.result in (LogResult.ATTACKER_FAILED, LogResult.DEFENDER_SUCCESS)

    @property
    def has_army_report(self) -> bool:
        """
        A military mission that succeeded, whose report lists the spied army.

        Client: ``MessageSpyPlayerVO.hasDetailedSpyLog`` (bundle line 137672),
        ``MessageSpyNpcVO.hasDetailedSpyLog`` (bundle line 137642)
        """
        return self.log_type == SpyLogType.DEFENCE and self.result == LogResult.ATTACKER_SUCCESS


@dataclass(frozen=True)
class BattleLogHeader:
    """
    What a battle log's header says.

    The header is ``areaType+subtypeAttack+subtypeResult[+tMapID[+tMapAreaType]]``,
    then ``#kingdomID+ownerID[+areaName]``.

    A number the header lacks, or that ``parseInt`` cannot read, is None; the
    two treasure map numbers are -1 when the header has none, as the client
    keeps them. An attack type or result the client defines no constant for is None.

    It is read from the header as :func:`repair_header` decodes it.

    Client: ``CastleMessageFactory.parseMessage`` (bundle line 135117),
    ``MessageBattleLogVO.parseMessageHeader`` (bundle lines 135579-135580),
    ``MessageConst.SUBTYPE_META_DATA_SPLITTER`` (dll line 19516)
    """

    area_type: int | None
    attack_type: BattleLogAttackType | None
    result: LogResult | None
    treasure_map_id: TreasureMapId | int | None = -1
    treasure_map_area_type: int | None = -1
    kingdom_id: int | None = None
    owner_id: int | None = None
    area_name: str = ""

    @classmethod
    def from_message(cls, message: MessageInfo) -> BattleLogHeader | None:
        """
        The header of a battle log, or None when the message is no battle log or its header has no ``#`` part.

        ``MessageBattleLogVO`` throws on a header without the part after ``#``.
        """
        if not message.is_battle_log:
            return None
        head, sep, meta = message.decoded_header.partition("#")
        if not sep:
            return None
        subtypes = head.split("+")
        area = meta.split("#")[0].split("+")
        raw_attack = js_parse_int(subtypes[1]) if len(subtypes) > 1 else None
        raw_result = js_parse_int(subtypes[2]) if len(subtypes) > 2 else None
        raw_map = js_parse_int(subtypes[3]) if len(subtypes) > 3 else -1
        return cls(
            area_type=js_parse_int(subtypes[0]),
            attack_type=None if raw_attack is None else enum_or_none(BattleLogAttackType, raw_attack),
            result=None if raw_result is None else enum_or_none(LogResult, raw_result),
            treasure_map_id=None if raw_map is None else known(TreasureMapId, raw_map, warn=False),
            treasure_map_area_type=js_parse_int(subtypes[4]) if len(subtypes) > 4 else -1,
            kingdom_id=js_parse_int(area[0]),
            owner_id=js_parse_int(area[1]) if len(area) > 1 else None,
            area_name=area[2] if len(area) > 2 else "",
        )


@dataclass(frozen=True)
class PatchNoteHeader:
    """
    What a patch note's header says: ``teaserId+patchNoteId+collected``.

    A number the header lacks, or that ``parseInt`` cannot read, is None.

    Client: ``MessageChangelistVO.parseMessageHeader`` (bundle line 136053), reached through
    ``CastleMessageFactory.parseMessage`` (bundle line 135102)
    """

    teaser_id: int | None
    patch_note_id: int | None
    collected: bool = False

    @classmethod
    def from_message(cls, message: MessageInfo) -> PatchNoteHeader | None:
        """The header of a patch note, or None when the message is no patch note."""
        if message.message_type != MessageType.PATCH_NOTES:
            return None
        parts = message.decoded_header.split("+")
        return cls(
            teaser_id=js_parse_int(parts[0]),
            patch_note_id=js_parse_int(parts[1]) if len(parts) > 1 else None,
            collected=len(parts) > 2 and js_parse_int(parts[2]) == 1,
        )


@dataclass(frozen=True)
class EventAnnouncementHeader:
    """
    What an event announcement's header says: ``subtype#eventId#durationTS``.

    ``event`` is None when the header has no event part; ``end_timestamp`` is None when it has
    no end the client can compare, and such an announcement never expires, as for the client.

    Client: ``MessageEventAnnouncementVO.parseMessageHeader`` (bundle line 136509), split on
    ``MessageConst.SUBTYPE_META_DATA_SPLITTER`` (dll line 19516)
    """

    event: Event | int | None
    end_timestamp: int | float | None

    @classmethod
    def from_message(cls, message: MessageInfo) -> EventAnnouncementHeader | None:
        """The header of an event announcement, or None when the message is no event announcement."""
        if message.message_type != MessageType.EVENT_ANNOUNCEMENT:
            return None
        parts = message.decoded_header.split("#")
        return cls(
            event=known(Event, js_int(parts[1])) if len(parts) > 1 else None,
            end_timestamp=js_number_or_none(parts[2]) if len(parts) > 2 else None,
        )

    def is_expired(self, now: float | None = None) -> bool:
        """
        Whether the announced event's time is over, by the wall clock (``now`` in unix seconds).

        Client: ``EventAnnouncementData.isAvailable`` (bundle line 53097), ``now / 1000 > durationTS``
        """
        if self.end_timestamp is None:
            return False
        return (time.time() if now is None else now) > self.end_timestamp


@dataclass(frozen=True)
class SpecialEventStartHeader:
    """
    An event-start teaser: ``SPECIAL_EVENT`` (95), header ``12#eventId+...``.

    ``event`` is None for a missing or unreadable id, with a warning; an unknown event id
    stays an integer. An old teaser does not say the event is still running.

    Client: ``MessageSpecialEventVO.parseMessageHeader``, ``eventStartSubject``
    and ``dialogInfoSpecialEventStart``: parseInt of the first subtype component
    and the first information component, from the decoded header.
    """

    event: Event | int | None

    @classmethod
    def from_message(cls, message: MessageInfo) -> SpecialEventStartHeader | None:
        """Read a start teaser; other message types and subtypes return None."""
        if message.message_type != MessageType.SPECIAL_EVENT:
            return None
        parts = message.decoded_header.split("#")
        if js_parse_int(parts[0].split("+")[0]) != _SPECIAL_EVENT_START:
            return None
        event_id = js_parse_int(parts[1].split("+")[0]) if len(parts) > 1 else None
        if event_id is None:
            logger.warning("Special event start message %s has no readable event id", message.message_id)
        return cls(event=None if event_id is None else known(Event, event_id, warn=False))


class SystemNotificationEvent(BaseResponse):
    """
    New mailbox messages, pushed by the server.

    Command: sne

    Client: ``SNECommand.exec`` (bundle line 125499), ``CastleMessageData.parse_SNE`` (bundle line 134961).
    """

    command = "sne"

    messages: list[MessageInfo] = Field(validation_alias="MSG", default_factory=list, description="The new messages")

    @field_validator("messages", mode="before")
    @classmethod
    def _readable_rows(cls, value: Any) -> Any:
        return readable_list(MessageInfo, value)


class ServerMessage(BaseResponse):
    """
    A server message, pushed by the server; the client shows it in a dialog titled "SERVER MESSAGE".

    Command: smg

    Client: ``SMGCommand.executeCommand`` (bundle line 120952)
    """

    command = "smg"

    text: str = Field(validation_alias="MSG", default="", description="The message")
    big: bool = Field(
        validation_alias="BIG", default=False, description="Whether the client shows it in its large dialog"
    )

    @field_validator("big", mode="before")
    @classmethod
    def _big(cls, value: Any) -> bool:
        return js_loose_equals(value, 1)


class ServerShutdownWarning(BaseResponse):
    """
    The server is about to shut down. The push carries nothing; the client warns that the shutdown comes
    in a minute, a time it fixes itself.

    Command: ssd

    Client: ``SSDCommand.executeCommand`` (bundle line 121018)
    """

    command = "ssd"


# =============================================================================
# BSD - Spy Log Detail
# =============================================================================


class GetSpyReportRequest(BaseRequest):
    """
    Request a spy report from the mailbox.

    Command: bsd
    Payload: {"MID": message_id}

    Client: ``C2SGetSpyLog`` (bundle line 139994), sent by
    ``CastleSpyData.getSpyLog`` (bundle line 139963) for every spy log opened
    """

    command = "bsd"

    message_id: int = Field(
        validation_alias="MID",
        description="The report's message id: MessageInfo.message_id of a spy log, or SpyResult.message_id",
    )


class ForwardSpyLogRequest(BaseRequest):
    """
    Forward a spy report to other players.

    Command: mfs
    Payload: {"MID": message_id, "PID": [player_id, ...]}

    The server answers error 167 (ALREADY_HAS_SPY_REPORT) when a recipient
    has the report already, which the client takes as done.

    Client: ``C2SForwardSpyLogVO`` (bundle lines 128594-128595), whose
    constructor sets ``MID`` before ``PID``; ``MFSCommand.executeCommand``
    (bundle line 125409)
    """

    command = "mfs"

    message_id: int = Field(
        validation_alias="MID",
        description="The report's message id: MessageInfo.message_id of a spy log, or SpyResult.message_id",
    )
    player_ids: list[int] = Field(
        validation_alias="PID",
        description=(
            "Recipients, e.g. your alliance's other members: AllianceMember.player_id from "
            "client.alliance.members.list_local()"
        ),
    )


class SpyReportArea(BasePayload):
    """
    The spied area, a spy report's ``AI`` block.

    Which of the optional keys the client reads depends on the area's type:
    ``RT`` for an outpost, village, monument or resource island, ``DL`` for a
    dungeon or an NPC owner, ``SPC`` for a faction area, ``DAR`` and ``DDCID``
    for a daimyo castle or township, ``ACVC`` and ``AID`` for a Beyond the Horizon tower.

    Client: ``InteractiveMapobjectVO.parseAreaInfoBattleLog`` (bundle line 3638)
    and its overrides: ``OutpostMapobjectVO`` (18787), ``DaimyoCastleMapObjectVO``
    (19652), ``FactionInteractiveMapobjectVO`` (21579), ``MonumentMapobjectVO``
    (21656), ``DaimyoTownshipMapObjectVO`` (21739), ``DungeonMapobjectVO``
    (22058), ``VillageMapobjectVO`` (22627), ``ABGAllianceTowerMapobjectVO``
    (32282), ``ResourceIsleMapobjectVO`` (34610), ``AAlienInvasionMapobjectVO``
    (41548); ``CastleSpyLogVO.parseSpyLog`` (bundle line 60579) for ``DP``,
    ``DL`` and ``RT``; ``MID`` sets ``BasicMapobjectVO.mapID`` (bundle line 8783), a treasure map id
    (``CastleMinuteSkipDialog.onRefreshTreasureMap``, bundle line 7681)
    """

    area_type: MapItemType = Field(validation_alias="AT", description="The area's type")
    x: int = Field(validation_alias="X", description="Map x")
    y: int = Field(validation_alias="Y", description="Map y")
    kingdom: Kingdom = Field(validation_alias="K", default=Kingdom.GREEN, description="The area's kingdom")
    name: str = Field(
        validation_alias="N",
        default="",
        description="The area's name; empty for an NPC area the game names",
    )
    map_id: TreasureMapOrNone | None = Field(
        validation_alias="MID",
        default=None,
        description="The treasure map the area lies on, NO_TREASURE_MAP (-1) for none; None when the report names none",
    )
    skin_id: ClientInt = Field(
        validation_alias="EID",
        default=0,
        description="Unique id of the castle skin item, 0 for none",
    )
    owner_id: int | None = Field(
        validation_alias="DP",
        default=None,
        description="The owner's player id, below 0 for an NPC; for a Berimond invasion camp, its dungeon type",
    )
    level: int | None = Field(
        validation_alias="DL",
        default=None,
        description="The NPC's level, when owner_id is below 0",
    )
    keep_level: ClientInt = Field(validation_alias="KL", default=0, description="Keep level")
    wall_level: ClientInt = Field(validation_alias="WL", default=0, description="Wall level")
    gate_level: ClientInt = Field(validation_alias="GL", default=0, description="Gate level")
    tower_level: ClientInt = Field(validation_alias="TL", default=0, description="Tower level")
    moat_level: ClientInt = Field(validation_alias="ML", default=0, description="Moat level")
    area_subtype: int | None = Field(
        validation_alias="RT",
        default=None,
        description="Outpost type, village type or monument type, or a resource island's isle id",
    )
    special_camp_id: EnumOrInt["BerimondSpecialCamp"] | None = Field(
        validation_alias="SPC", default=None, description="A Battle for Berimond area's special camp"
    )
    daimyo_rank: int | None = Field(
        validation_alias="DAR",
        default=None,
        description="A daimyo castle's or township's rank",
    )
    scaling_camp_id: ScalingCampId | None = Field(
        validation_alias="DDCID",
        default=None,
        description="A daimyo castle's or township's difficulty scaling camp, which sets its level when above 0",
    )
    victory_count: int | None = Field(
        validation_alias="ACVC",
        default=None,
        description="An alliance tower's victory count",
    )
    alliance_id: int | None = Field(
        validation_alias="AID",
        default=None,
        description="The alliance holding an alliance tower",
    )

    @field_validator("name", mode="before")
    @classmethod
    def _no_name(cls, value: Any) -> Any:
        return "" if value is None else value


class SpyReportResponse(BaseResponse):
    """
    A spy report.

    Command: bsd
    Payload::

        {"MID": message_id, "CID": area_object_id, "SID": spy_owner_id, "PID": owner_id,
         "SC": spies, "GC": guards, "SA": accuracy_or_damage, "SR": risk,
         "S": [left, middle, right, keep, stronghold, support, reserve], "AS": seconds_since_spy,
         "B": {castellan}, "LS": [legendary_skill_id, ...], "R": [collectables], "RS": cooldown_seconds,
         "OI": {owner record}, "SO": {owner record}, "AI": {area}, "DAR": daimyo_rank}

    An ``AI`` block whose ``AT``, ``X`` or ``Y`` is missing or not one the
    library knows reads as ``area`` None, where the client builds an empty
    map object or fails: deliberately more lenient, so the rest of the report
    still parses.

    A report with no army lists no defenders because the mission brought
    none back, not because the area is empty. The server answers error 130
    (NO_SPY_DATA) or 66 (NO_SUCH_MESSAGE) when there is no report, which the
    client shows as "no spy data".

    Client: ``BSDCommand.executeCommand`` (bundle lines 125223-125226),
    ``CastleSpyLogVO.parseSpyLog`` (bundle line 60579),
    ``CastleSpyArmyInfoVO.parseArmyInfo`` (bundle line 30699)
    """

    command = "bsd"

    message_id: int | None = Field(validation_alias="MID", default=None, description="The report's message id")
    area_object_id: ClientInt = Field(
        validation_alias="CID",
        default=0,
        description="The spied area's object id, -1 when it has none",
    )
    spy_owner_id: ClientInt = Field(
        validation_alias="SID", default=0, description="Player id of whoever sent the spies"
    )
    owner_id: ClientInt = Field(
        validation_alias="PID",
        default=0,
        description="Player id of the spied area's owner; below 0 for an NPC",
    )
    spy_count: ClientInt = Field(validation_alias="SC", default=0, description="Spies sent")
    guard_count: ClientInt = Field(validation_alias="GC", default=0, description="Guards at the spied area")
    accuracy_or_damage: ClientInt = Field(
        validation_alias="SA",
        default=0,
        description="Accuracy percent, or damage percent for sabotage and plague doctors",
    )
    risk: ClientInt = Field(validation_alias="SR", default=0, description="Risk of being caught, percent")
    army: SpyArmyBlock = Field(
        validation_alias="S",
        default=None,
        description="The spied defenders by the position they hold; None when the report has no army",
    )
    seconds_since_spy: int = Field(
        validation_alias="AS",
        default=-1,
        description="Seconds between the spying and this reply; -1 without an army",
    )
    defending_castellan: Castellan | None = Field(
        validation_alias="B",
        default=None,
        description="The castellan defending the spied area, without its equipment; None when there is none",
    )
    legendary_skill_ids: tuple[EnumOrInt["LegendarySkill"], ...] = Field(
        validation_alias="LS", default=(), description="The defender's Legendary skills"
    )
    resources: CollectableRows = Field(
        validation_alias="R",
        default=(),
        description="What an economy mission saw (CastleSpyLogVO.parseSpyLog reads it with "
        "CollectableParserS2CParamList.createList, bundle line 60579)",
    )
    dungeon_cooldown_seconds: int | None = Field(
        validation_alias="RS",
        default=None,
        description="Seconds until the spied dungeon can be attacked again; 0 or less when it can be now",
    )
    owner: MapObject | None = Field(validation_alias="OI", default=None, description="The spied area owner's record")
    spy_owner: MapObject | None = Field(validation_alias="SO", default=None, description="The spy owner's record")
    area: SpyReportArea | None = Field(validation_alias="AI", default=None, description="The spied area")

    @model_validator(mode="before")
    @classmethod
    def _daimyo_rank_into_the_area(cls, data: Any) -> Any:
        # Client: e.DAR&&(e.AI.DAR=e.DAR)
        if is_record(data) and js_truthy(data.get("DAR")) and is_record(info := data.get("AI")):
            data = {**data, "AI": {**info, "DAR": data["DAR"]}}
        return data

    @field_validator("legendary_skill_ids", mode="before")
    @classmethod
    def _skill_ids(cls, value: Any) -> Any:
        # Client: e.LS&&(this._legendSkills=e.LS) (bundle line 60579), each looked up as sent by getSkillByID
        return int_entries(value, warn=logger, what="Legendary skills of a spy report")

    @field_validator("defending_castellan", mode="wrap")
    @classmethod
    def _castellan_or_none(cls, value: Any, handler: ValidatorFunctionWrapHandler) -> Castellan | None:
        # Client: e.B&&LordFactory.createLord(e.B,!0,!0) (bundle line 60602), which skips the equipment
        if not js_truthy(value):
            return None
        castellan = read_or_none(handler, value, warn=logger, what="the defending castellan of a spy report")
        return None if castellan is None else castellan.model_copy(update={"without_equipment": True})

    @field_validator("owner", "spy_owner", mode="wrap")
    @classmethod
    def _owner_or_none(cls, value: Any, handler: ValidatorFunctionWrapHandler) -> MapObject | None:
        value = object_or_none(value)
        if value is None:
            return None
        return read_or_none(handler, value, warn=logger, what="an owner record of a spy report")

    @field_validator("area", mode="wrap")
    @classmethod
    def _area_or_none(cls, value: Any, handler: ValidatorFunctionWrapHandler) -> SpyReportArea | None:
        value = object_or_none(value)
        if value is None:
            return None
        return read_or_none(handler, value, warn=logger, what="the spied area of a spy report")

    @model_validator(mode="after")
    def _no_age_without_an_army(self) -> SpyReportResponse:
        # Client: parseArmyInfo keeps AS only for a non-empty S, else sets -1
        if self.army is None:
            self.seconds_since_spy = -1
        return self

    @property
    def has_army(self) -> bool:
        """Whether the report lists the spied army."""
        return self.army is not None

    @property
    def remaining_validity_seconds(self) -> int:
        """
        Seconds the army stays current, counted from this reply; 0 without an army.

        Client: ``CastleSpyArmyInfoVO.remainingSpyInfoTime`` (bundle line 30702),
        ``SpyConst.SPY_VALIDITY`` (dll line 19739)
        """
        if self.seconds_since_spy == -1:
            return 0
        return max(0, SPY_VALIDITY - self.seconds_since_spy)

    @property
    def is_fresh(self) -> bool:
        """Whether the army was still current when the report was read."""
        return self.remaining_validity_seconds > 0


# =============================================================================
# Mail
# =============================================================================

MAX_SUBJECT_LENGTH = 20
"""Characters the client's subject field takes. Client: ``MessageConst.MAX_LENGTH_SUBJECT`` (dll line 19516)"""
MAX_TEXT_LENGTH = 1300
"""Characters the client's text field takes. Client: ``MessageConst.MAX_LENGTH_TEXT`` (dll line 19516)"""
MIN_TEXT_LENGTH = 3
"""Non-whitespace characters a text needs. Client: ``ClientConstMessage.MINIMUM_LENGTH`` (bundle line 44219)"""


class ReadMessageRequest(BaseRequest):
    """
    Read a message's body.

    Command: rms
    Payload: {"MID": message_id}

    Client: ``C2SReadMessagesVO`` (bundle line 19620), sent by
    ``CastleMessageData.getBodyForTextMessage`` (bundle line 134908)
    """

    command = "rms"

    message_id: int = Field(validation_alias="MID", description="The message's MessageInfo.message_id")


class ReadMessageResponse(BaseResponse):
    """
    A message's body.

    Command: rms

    Client: ``RMSCommand.executeCommand`` (bundle line 125455) hands ``MTXT`` and
    ``ABI`` on; ``CastleReadDialog.displayCurrentMessage`` (bundle line 138112)
    decodes ``MTXT`` as chat text. Only the attack order dialogs read ``ABI``, through
    ``CastleBookmarkData.parseBookmarkObject`` (bundle lines 53040, 91271, 33427-33429)
    """

    command = "rms"

    body: str | None = Field(validation_alias="MTXT", default=None, description="The body, still encoded")
    bookmark: Bookmark | None = Field(
        validation_alias="ABI",
        default=None,
        description="An alliance attack order's bookmark; None for other messages",
    )

    @field_validator("bookmark", mode="wrap")
    @classmethod
    def _bookmark(cls, value: Any, handler: ValidatorFunctionWrapHandler) -> Bookmark | None:
        # parseBookmarkObject reads nothing from a falsy block
        if object_or_none(value) is None:
            return None
        return read_or_none(handler, value, warn=logger, what="the bookmark of a message")

    @property
    def decoded_body(self) -> str:
        """The body decoded as chat text."""
        return decode_json_text(self.body)


class MarkMessageReadRequest(BaseRequest):
    """
    Mark a message read.

    Command: mmr
    Payload: {"MID": message_id}

    The client has no handler for an mmr answer.

    Client: ``C2SMarkMessageReadVO`` (bundle line 90970), sent when a message is opened (bundle line 90961)
    """

    command = "mmr"

    message_id: int = Field(validation_alias="MID", description="The message's MessageInfo.message_id")


class ArchiveMessageRequest(BaseRequest):
    """
    Move a message to the archive.

    Command: ams
    Payload: {"MID": message_id}

    Client: ``C2SArchiveMessageVO`` (bundle line 135032), sent by
    ``CastleMessageData.archiveMessage`` (bundle line 134988)
    """

    command = "ams"

    message_id: int = Field(validation_alias="MID", description="The message's MessageInfo.message_id")


class ArchiveMessageResponse(BaseResponse):
    """
    The archived message.

    Command: ams

    Client: ``AMSCommand.executeCommand`` (bundle line 125141), ``CastleMessageData.parseAMS`` (bundle line 134962)
    """

    command = "ams"

    message_id: int | None = Field(validation_alias="MID", default=None, description="The archived message")


class DeleteMessageRequest(BaseRequest):
    """
    Delete one message.

    Command: dms
    Payload: {"MID": message_id}

    Client: ``C2SDeleteMessageVO`` (bundle line 135068), sent by
    ``CastleMessageData.deleteMessage`` (bundle line 134987)
    """

    command = "dms"

    message_id: int = Field(validation_alias="MID", description="The message's MessageInfo.message_id")


class DeleteMessagesRequest(BaseRequest):
    """
    Delete several messages.

    Command: dms
    Payload: {"MIDS": [message_id, ...]}

    Client: ``C2SDeleteMessagesVO`` (bundle line 106651), sent by the inbox's
    delete-all (bundle line 39344)
    """

    command = "dms"

    message_ids: list[int] = Field(validation_alias="MIDS", description="The messages' MessageInfo.message_id values")


class DeleteMessagesResponse(BaseResponse):
    """
    The deleted messages.

    Command: dms

    Client: ``DMSCommand.exec`` (bundle line 125282) reads ``MID`` as one id or a list of ids
    """

    command = "dms"

    message_ids: list[int] = Field(validation_alias="MID", default_factory=list, description="The deleted messages")

    @field_validator("message_ids", mode="before")
    @classmethod
    def _one_or_many(cls, value: Any) -> Any:
        # getMessageVOById compares loosely, so "5" finds message 5; an id that is no whole number finds none
        entries = value if is_array(value) else [value]
        numbers = [js_number_or_none(v) for v in entries if v is not None and not isinstance(v, bool)]
        return [int(n) for n in numbers if n is not None and n == int(n)]


class SendMessageRequest(BaseRequest):
    """
    Send a message to a player.

    Command: sms
    Payload: {"RN": receiver_name, "MH": subject, "TXT": text}; subject and text encoded as chat text

    Client: ``C2SSendMessageVO`` (bundle line 135085), sent by
    ``CastleMessageData.sendNewMessage`` (bundle line 134986)
    """

    command = "sms"

    receiver_name: str = Field(validation_alias="RN", description="The receiving player's name")
    subject: str = Field(validation_alias="MH", description="The subject, encoded")
    text: str = Field(validation_alias="TXT", description="The text, encoded")

    @classmethod
    def create(cls, receiver_name: str, subject: str, text: str) -> SendMessageRequest:
        """A message, subject and text encoded as ``C2SSendMessageVO`` encodes them."""
        return cls(receiver_name=receiver_name, subject=encode_json_text(subject), text=encode_json_text(text))


class SendMessageResponse(BaseResponse):
    """
    The answer to sending a message.

    Command: sms

    Client: ``SMSCommand.executeCommand`` (bundle line 125470); on error 70
    (``USAGE_OF_BADWORDS``) it reads the first bad word from ``BW``
    """

    command = "sms"


class GetIgnoredPlayersRequest(BaseRequest):
    """
    Request the players you ignore.

    Command: ili
    Payload: {}

    Client: ``C2SGetIgnoredPlayersVO`` (bundle line 135077, no fields), sent by
    ``CastleMessageData.getIgnoredPlayer`` (bundle line 135009)
    """

    command = "ili"


class IgnoredPlayer(BasePayload):
    """
    A player you ignore, an entry of ``IPS``.

    Client: ``CastleMessageData.parse_IPS`` (bundle line 135012)
    """

    player_id: ClientInt = Field(validation_alias="PID", default=0, description="The player")
    name: str = Field(validation_alias="N", default="", description="The player's name")


class IgnoreList(BasePayload):
    """
    The players you ignore, the ``ili`` block.

    Client: ``CastleMessageData.parse_IPS`` (bundle line 135012), which replaces the list whole
    """

    players: list[IgnoredPlayer] = Field(
        validation_alias="IPS", default_factory=list, description="The players you ignore"
    )

    @field_validator("players", mode="before")
    @classmethod
    def _readable_players(cls, value: Any) -> Any:
        return readable_list(IgnoredPlayer, value)


class IgnoredPlayersResponse(BaseResponse, IgnoreList):
    """
    The players you ignore.

    Command: ili
    Payload: {"IPS": [{"PID": player_id, "N": name}, ..]}

    Client: ``ILICommand.executeCommand`` (bundle line 125319)
    """

    command = "ili"


class IgnorePlayerRequest(BaseRequest):
    """
    Ignore a player, or stop ignoring one.

    Command: ipl
    Payload: {"IPID": player_id, "IGN": 1 or 0}

    Client: ``C2SIgnorePlayerVO`` (bundle line 60860); ``PlayerIgnoreList_Item.unignorePlayer``
    (bundle line 106828) sends ``IGN`` 0
    """

    command = "ipl"

    player_id: int = Field(validation_alias="IPID", description="The player to ignore or unignore")
    ignore: bool = Field(validation_alias="IGN", default=True, description="Ignore; False unignores. Sent as 1 or 0")

    @field_serializer("ignore")
    def _flag(self, value: bool) -> int:
        return 1 if value else 0


class IgnorePlayerResponse(BaseResponse):
    """
    The players you ignore after the change.

    Command: ipl
    Payload: {"ili": {"IPS": [..]}}

    Client: ``IPLCommand.executeCommand`` (bundle line 125334) passes ``ili.IPS`` to ``parse_IPS``
    """

    command = "ipl"

    ignore_list: IgnoreList = Field(
        validation_alias="ili", default_factory=IgnoreList, description="The players you ignore now"
    )


class GetWorldLinkRequest(BaseRequest):
    """
    Ask for the link to a new world a mail announces (``gil``).

    Client: ``C2SGetInstanceLink`` (bundle line 137154), sent by ``CastleNewServerAnnounceDialogProperties``
    (bundle line 137138) with the zone and website ids of the announcing mail
    (``MessageConst.SPECIAL_ID_ANNOUNCE_INSTANCE``, bundle line 137001)
    """

    command = "gil"

    website_id: int = Field(validation_alias="WID", description="The announced world's website id")
    zone_id: int = Field(validation_alias="ZID", description="The announced world's zone id")


class WorldLinkResponse(BaseResponse):
    """
    The link to the announced world.

    Client: ``GILCommand.executeCommand`` (bundle line 128173)
    """

    command = "gil"

    url: str = Field(validation_alias="L", description="The world's link")


class MessagesSentToday(BaseResponse):
    """
    How many messages of each limited type you have sent today; ``GameData.message_restrictions`` sets
    each type's daily limit.

    Command: mcd, as a login section of ``gbd`` and a push.

    Client: ``MCDCommand.executeCommand`` (bundle line 125415), ``CastleMessageData.parse_MCD`` (bundle line 135013),
    which reads ``MTC`` only when set
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(frozen=True)

    command = "mcd"

    sent: dict[MessageType | int, int] = Field(
        validation_alias="MTC", default_factory=dict, description="Messages sent today, by message type"
    )

    @field_validator("sent", mode="before")
    @classmethod
    def _rows(cls, value: Any) -> Any:
        if is_record(value):
            return value
        rows = [row for row in list_or_empty(value) if is_array(row) and len(row) > 1]
        return {known(MessageType, js_int(row[0])): js_int(row[1]) for row in rows}

    def limit_reached(self, restriction: MessageRestrictionDef) -> bool:
        """
        Whether today's messages of the restriction's type use up its daily limit, e.g. a player message's
        from ``GameData.message_restriction(MessageType.USER_OUT)``.

        Client: ``CastleMessageData.parse_MCD`` (split.js line 672695) counts each type's messages into its
        restriction; ``CastlePlayerInfoDialog.updateMessageRestrictions`` (split.js line 21769) compares them
        """
        sent = 0 if restriction.message_type is None else self.sent.get(restriction.message_type, 0)
        return restriction.limit_reached(sent)


__all__ = [
    "MessagesSentToday",
    "GetWorldLinkRequest",
    "WorldLinkResponse",
    "GetIgnoredPlayersRequest",
    "IgnoredPlayer",
    "IgnoreList",
    "IgnoredPlayersResponse",
    "IgnorePlayerRequest",
    "IgnorePlayerResponse",
    "MAX_SUBJECT_LENGTH",
    "MAX_TEXT_LENGTH",
    "MIN_TEXT_LENGTH",
    "ReadMessageRequest",
    "ReadMessageResponse",
    "MarkMessageReadRequest",
    "ArchiveMessageRequest",
    "ArchiveMessageResponse",
    "DeleteMessageRequest",
    "DeleteMessagesRequest",
    "DeleteMessagesResponse",
    "SendMessageRequest",
    "SendMessageResponse",
    "MAX_MAILBOX_SIZE",
    "MAX_MAILBOX_ARCHIVE_SIZE",
    "MAX_MAILBOX_BATTLE_AND_SPY_REPORTS",
    "repair_header",
    "ForwardSpyLogRequest",
    "GetSpyReportRequest",
    "MessageInfo",
    "SPY_VALIDITY",
    "SpyLogHeader",
    "BattleLogHeader",
    "PatchNoteHeader",
    "EventAnnouncementHeader",
    "SpecialEventStartHeader",
    "SpyReportArea",
    "SpyReportResponse",
    "ServerMessage",
    "ServerShutdownWarning",
    "SystemNotificationEvent",
]
