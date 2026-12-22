---
description: Every error EmpireCore raises, and why an empty result always means nothing there.
---

# Error handling

Calls that wait for a reply raise typed exceptions instead of returning
`None`, so a timeout, a dropped connection and a refusal by the server are
told apart. All of them inherit from `EmpireError`.

```python
from empire_core import CommandError, ConnectionClosedError, EmpireTimeoutError, GGEError

try:
    castles = client.castle.get_all()
except CommandError as e:
    print(f"refused: {e.command} code {e.code} ({e.error})")
    if e.error is GGEError.NOT_ENOUGH_RESOURCES:
        ...
except EmpireTimeoutError:
    ...                                             # no reply in time
except ConnectionClosedError:
    ...                                             # dropped while waiting
```

`CommandError.error` is the matching `GGEError` member, or `None` for a code
this library does not know yet, so branch on it instead of on numbers.

Once the game's texts are loaded, the message ends with the text the game
shows for the code, and `e.game_message(lang)` gives it; see
[Game texts](texts.md#error-messages).

## Account bans

```python
from empire_core import AccountBannedError
from empire_core.texts import get_texts

get_texts("ru")  # Explicitly load the language before login.
try:
    client.login(retry=False)
except AccountBannedError as exc:
    print(exc.code, exc.remaining_seconds, exc.deleted, exc.ban_source)
    print(exc.game_message("ru"))
```

For `lli` code 27, `ban_source` preserves the `BSRC` string, including unknown
values. Missing or non-string sources give `None`. `GDPR` takes precedence.
Otherwise `LLICommand.handleBannedUser` calls `BanMessageHelper.getBanTextId`
with dates enabled: `server` selects `generic_login_banned_server`, `other`
selects `generic_login_banned_other_date`, and all other sources select
`generic_login_banned` for at least 28 days or `generic_login_banned_2` otherwise.

The exception uses only cached texts, falling back to `errorCode_27` and then
`None`. Expiry uses local time (`HH:MM` today, `YYYY-MM-DD HH:MM` otherwise)
calculated from the original refusal. If `RS` is unavailable or out of range,
the date placeholder remains in the template.

## The hierarchy

```mermaid
classDiagram
    direction LR
    EmpireError <|-- NetworkError
    NetworkError <|-- ConnectionClosedError
    EmpireError <|-- LoginError
    LoginError <|-- LoginCooldownError
    LoginError <|-- AccountBannedError
    LoginError <|-- WrongServerError
    LoginError <|-- ClientVersionError
    EmpireError <|-- CommandError
    CommandError <|-- AttackInProgressError
    CommandError <|-- MessageUnavailableError
    EmpireError <|-- EmpireTimeoutError
    EmpireError <|-- PacketError
    EmpireError <|-- AttackBelowMinimumError
    EmpireError <|-- GameDataNotLoadedError
    EmpireError <|-- AmbiguousLookupError
    EmpireError <|-- ReceiveThreadError
    EmpireError <|-- PoolExhaustedError
    EmpireError <|-- UnknownCastleError
    EmpireError <|-- NotInAllianceError
    EmpireError <|-- UnsendableGoodsError
    EmpireError <|-- PremiumCommanderCostError
    EmpireError <|-- LoginBonusUnavailableError
```

| Error | When |
|---|---|
| `NetworkError` | `connect()` or a send failed, or a CDN-backed helper could not reach the CDN |
| `ConnectionClosedError` | The connection dropped while a call waited; the error that ended it is its `__cause__` and `client.connection.close_error` |
| `EmpireTimeoutError` | No reply in time; also a builtin `TimeoutError` |
| `CommandError` | The server answered with a non-zero error code |
| `PacketError` | A reply could not be parsed |
| `LoginError` and subclasses | The login failed; see [Getting started](../getting-started.md#log-in) |
| `ReceiveThreadError` | A call that waits for a reply was made on the receive thread |
| `GameDataNotLoadedError` | An API needs the game data and it cannot be loaded |
| `AmbiguousLookupError` | A [game-data lookup](game-data.md) matched several rows |
| `AttackBelowMinimumError` | An attack carries fewer units than the client allows |
| `AttackInProgressError` | One of your attacks is already on its way to that target |
| `PoolExhaustedError` | No account in the [pool](multiple-accounts.md) was free |
| `UnknownCastleError` | A castle id, or a source position, is not one of your castles; also a `ValueError` |
| `NotInAllianceError` | A call about your own alliance, such as `get_local_members()`, while you are in none; also a `LookupError` |
| `UnsendableGoodsError` | A [market send](movements.md#goods-one-tab-per-send) carries goods the client would not send; also a `ValueError` |
| `PremiumCommanderCostError` | A send led by the [premium commander](commanders.md#the-premium-commander) may cost rubies and `spend_rubies` is not set; also a `ValueError` |
| `LoginBonusUnavailableError` | The [login bonus](rewards.md#daily-login-bonus) was asked for below 1200 XP, or before the player data arrived; the server would not answer |

The library does not leak `pydantic.ValidationError` or raw socket exceptions
past its own API: catching `EmpireError` covers everything.

## A refused action raises

Action helpers, such as `client.castle.select()` or
`client.equipment.equip()`, return nothing once the server accepts the action
and raise `CommandError` with the game's message when it refuses. Match
`CommandError.error` to tell a game-rule refusal from the rest; a transport
failure raises its own error (`EmpireTimeoutError`, `ConnectionClosedError`).

## `None` means a named not-found

A method returns `None` only where the server answers with an error that
means "nothing there", such as `NO_PLAYER_FOUND` for `client.map.find_next_tower()`
or `NO_SPY_DATA` for `client.spy.get_report()`. Each such method says so in its
docstring; any other error code raises `CommandError`. Invalid arguments raise
`ValueError`, and a reply the library cannot read raises `PacketError`.

Four kinds of method follow rules of their own, each documented on the method:

- A read that sends nothing (a property or noun method on the service, never a
  `get_*`) returns `None` while the push or reply it comes from has not
  arrived: `client.castle.horses()` before a `gpc` named the castle. Data every
  login brings is never `None`; read before a login, it raises
  `StateNotLoadedError` (`client.player.local_player`).
- A call made of several requests returns a result object that names each
  outcome: a `SpyResult` with `SpyOutcome.COMMAND_FAILED` and its `error`, or
  the `failed` and `timed_out` players of `client.player.get_player_details_bulk()`.
- `client.attack.fill_attack()` reads the target on a best-effort basis: a read
  the server refuses is named in the result's `unread`, keyed by `TargetRead`
  with its `CommandError`, so a fill that lacks target data never passes for a
  complete one. A timeout or a dropped connection still raises.
- [`client.rewards.open_activity_chest()`](rewards.md#activity-chest) sends a
  request the server never answers and waits for the push that follows: it
  returns `None` when none came in time, since only that push tells the chest
  opened.

```python
from empire_core import GGEError
from empire_core.combat import TargetRead

attack = client.attack.fill_attack(castle_id, target_x=700, target_y=710)
refusal = attack.unread.get(TargetRead.PRECALCULATION)
if refusal is not None and refusal.error is GGEError.INVALID_AREA:
    ...   # the server would not pre-calculate this target; the map tile filled it
```

## An empty result means nothing there

An empty collection always means "nothing there", never "the lookup failed".
`get_troop_ids()` raises on a CDN outage rather than return an empty list.
Where an exact answer depends on data that may be missing, ask first:

```python
from empire_core import troop_data_available

if not troop_data_available():
    ...   # troop counts would include equipment; treat them as approximate
```

**API:** [Exceptions](../reference/exceptions.md)
