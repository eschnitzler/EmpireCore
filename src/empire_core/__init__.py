"""
EmpireCore - Python library for Goodgame Empire automation.

A name is public when it is in the ``__all__`` of this package or of a
first-level package or module: each game area (``empire_core.map``,
``empire_core.castle``, ...) and ``enums``, ``gamedata``, ``combat``,
``protocol``, ``state``, ``services``, ``accounts``, ``config``, ``pool`` and
``exceptions``. The modules inside them, and ``empire_core.client``,
``empire_core.network`` and ``empire_core.utils`` as a whole, are private and may move in any
release::

    from empire_core import EmpireClient, Kingdom, MapItemType, ScanResult
    from empire_core.castle import GetCastlesRequest, GetCastlesResponse
"""

from importlib.metadata import PackageNotFoundError, version

from empire_core.accounts import Account, account_registry
from empire_core.alliance.models.info import AllianceInfo, AllianceMember
from empire_core.army.models.units import AttackWave, WaveFlank
from empire_core.castle.models.castles import CastleInfo
from empire_core.client.async_client import AsyncEmpireClient
from empire_core.client.client import EmpireClient
from empire_core.client.stream import ClientEvent, EventStream
from empire_core.commanders.models.equipment import Equipment
from empire_core.commanders.models.roster import Castellan, Commander
from empire_core.config import (
    EmpireConfig,
    NetworkInstance,
    fetch_client_version,
    fetch_network_instances,
    instance_for_zone,
    parse_network_instances,
)
from empire_core.enums import (
    AttackType,
    EquipmentSlot,
    GGEError,
    Kingdom,
    LootPriority,
    MapItemType,
    MovementType,
    NPCOwner,
    Resource,
    SessionLocation,
    SpyOutcome,
    SpyStep,
    SpyType,
)
from empire_core.events.models import GameEvent
from empire_core.exceptions import (
    AccountBannedError,
    AmbiguousLookupError,
    AttackBelowMinimumError,
    AttackInProgressError,
    ClientVersionError,
    CommandError,
    ConnectionClosedError,
    EmpireError,
    EmpireTimeoutError,
    EventHasNoPointsError,
    EventNotRunningError,
    EventStreamOverflowError,
    GameDataNotLoadedError,
    LoginBonusUnavailableError,
    LoginCooldownError,
    LoginError,
    MessageUnavailableError,
    NetworkError,
    NotEnoughSpecialCurrencyError,
    NotInAllianceError,
    PacketError,
    PremiumCommanderCostError,
    ProductionSlotsNeededError,
    ReceiveThreadError,
    ReplyMismatchError,
    SpecialServerUnavailableError,
    StateNotLoadedError,
    UnknownCastleError,
    UnsendableGoodsError,
    VersionCheckStatus,
    WrongServerError,
)
from empire_core.gamedata import GameData, ToolStats, UnitStats
from empire_core.gamedata.troops import get_troop_ids, troop_data_available
from empire_core.map.models.areas import MapObject
from empire_core.map.models.items import MapAreaItem
from empire_core.map.models.world import MapSize
from empire_core.map.scanner import MapPosition, PositionScanResult, ScanResult
from empire_core.messages.models import SpyReportArea, SpyReportResponse
from empire_core.movements.tracked import Movement, MovementResources
from empire_core.pool import AccountPool, AsyncAccountPool, PoolExhaustedError
from empire_core.protocol.packet import Packet
from empire_core.protocol.text import decode_json_text, encode_json_text
from empire_core.spy.service import SpyHandle, SpyResult, SpyService
from empire_core.state.models import Castle, Player, Resources

try:
    __version__ = version(__package__ or "empire-core")
except PackageNotFoundError:  # pragma: no cover - exercised in tests via monkeypatch
    # Imported from a source checkout / vendored tree with no installed
    # distribution metadata (e.g. PYTHONPATH=src). Import must still succeed.
    __version__ = "0.0.0.dev0"

__all__ = [
    "EmpireClient",
    "AsyncEmpireClient",
    "ClientEvent",
    "EventStream",
    "EmpireConfig",
    "NetworkInstance",
    "fetch_client_version",
    "fetch_network_instances",
    "instance_for_zone",
    "parse_network_instances",
    "AccountPool",
    "AsyncAccountPool",
    "Account",
    "account_registry",
    # Exceptions
    "EmpireError",
    "NetworkError",
    "ConnectionClosedError",
    "LoginError",
    "LoginCooldownError",
    "AccountBannedError",
    "WrongServerError",
    "SpecialServerUnavailableError",
    "ClientVersionError",
    "VersionCheckStatus",
    "PacketError",
    "EmpireTimeoutError",
    "CommandError",
    "AttackBelowMinimumError",
    "AttackInProgressError",
    "MessageUnavailableError",
    "ProductionSlotsNeededError",
    "NotEnoughSpecialCurrencyError",
    "GameDataNotLoadedError",
    "StateNotLoadedError",
    "AmbiguousLookupError",
    "UnknownCastleError",
    "EventNotRunningError",
    "EventHasNoPointsError",
    "NotInAllianceError",
    "EventStreamOverflowError",
    "ReplyMismatchError",
    "UnsendableGoodsError",
    "PremiumCommanderCostError",
    "LoginBonusUnavailableError",
    "GGEError",
    "PoolExhaustedError",
    "ReceiveThreadError",
    # State models (live game state for the logged-in account)
    "Player",
    "Castle",
    "Resources",
    "Movement",
    "MovementResources",
    # Protocol models (parsed server responses)
    "Packet",
    "CastleInfo",
    "AllianceInfo",
    "AllianceMember",
    "MapAreaItem",
    "MapObject",
    "SpyReportArea",
    "SpyReportResponse",
    "Commander",
    "Castellan",
    "Equipment",
    "AttackWave",
    "WaveFlank",
    # Services / results
    "MapPosition",
    "PositionScanResult",
    "ScanResult",
    "MapSize",
    "GameData",
    "UnitStats",
    "ToolStats",
    "SpyService",
    "SpyResult",
    "SpyHandle",
    "SpyOutcome",
    "SpyStep",
    # Enums
    "Kingdom",
    "SessionLocation",
    "AttackType",
    "LootPriority",
    "SpyType",
    "EquipmentSlot",
    "MapItemType",
    "MovementType",
    "NPCOwner",
    "Resource",
    "GameEvent",
    # Helpers
    "decode_json_text",
    "encode_json_text",
    "troop_data_available",
    "get_troop_ids",
]
