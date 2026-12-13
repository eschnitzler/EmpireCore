# Contributing to EmpireCore

This guide covers how to add new protocol commands and services to EmpireCore.

## Architecture Overview

```
src/empire_core/
├── client/
│   └── client.py          # Main EmpireClient - auto-attaches services
├── protocol/
│   ├── base.py            # BaseRequest, BaseResponse, GGECommand, the registry
│   ├── models.py          # Re-exports every area's models (public namespace)
│   └── packet.py          # Low-level packet parsing
├── map/                   # One package per game area:
│   ├── models/            #   its request/response models
│   └── ...
├── castle/
│   ├── models/            #   castles, details, actions, buildings, support
│   └── service/           #   CastleService, where the area has a service
│                          #   (service.py, or a package of section mixins)
├── ...                    # commanders, army, movements, messages, defense,
│                          # player, attack, spy, alliance, ranking, events
├── combat/                # Wave solver, capacity and bonus math
├── enums/                 # Every game enum, one module per area
├── services/
│   └── base.py            # BaseService
├── network/               # WebSocket connection, receive loop, redaction
├── state/                 # Thread-safe game state
├── texts.py               # The game's texts from its language file
└── utils/                 # event titles and troop data from the CDN
```

Areas import only areas below them (map and quests at the bottom, then ranking,
commanders and castle, events and army, movements and rewards, defense, combat and
player, attack and alliance, messages, and spy at the top); `tests/test_layers.py`
enforces the order for imports and direct references through `self.client` in
services. Read shared snapshots through `self.client.state`. Library code
imports models from their area, never from
`empire_core.protocol.models`.

Design notes for the trickier layers live in [`docs/design/`](https://eschnitzler.github.io/EmpireCore/internals/) —
read [`state_management.md`](https://eschnitzler.github.io/EmpireCore/design/state_management/) before touching
`state/`.

## Adding a New Protocol Command

Protocol models define the request/response structure for GGE commands. Each command has:
- A **request model** (what you send)
- A **response model** (what you receive)

### Step 1: Add the Command Code

Add the command code to `GGECommand` in `protocol/base.py`:

```python
class GGECommand:
    # ... existing commands ...
    
    # Your new command
    XYZ = "xyz"  # Description of what it does
```

The id must be one the game client has: `tests/protocol/test_client_commands.py`
fails for any request, response or `GGECommand` id, or command id the code uses as
a plain string (a handler, a waiter, `state/manager.py`'s tables), missing from
`tests/data/client_commands.json`, a snapshot of the client's `C2S_`/`S2C_`
constants. A weekly workflow fails when the live client's command tables differ from it;
regenerate it with `uv run python scripts/extract_client_commands.py --download`
and commit the diff.

The snapshot also records which requests the client constructs and which replies it
registers a handler for. `--coverage` prints where every command stands (done, ack-only,
remaining, excluded or dead) from the snapshot and the library's models, with the
exclusions, issue owners and commands covered without a model in
`tests/data/client_coverage.json`. When a model finishes a command, drop any exclusion
or owner entry for it; `tests/protocol/test_client_coverage.py` fails on stale exclusions
and on a remaining command with no owner.

### Step 2: Create Request Model

Request models inherit from `BaseRequest` and define:
- `command` class variable (the command code)
- Fields with `Field(validation_alias="X")` for wire format

```python
# <area>/models.py, or <area>/models/<topic>.py

from pydantic import Field

from empire_core.protocol.base import BaseRequest

class YourRequest(BaseRequest):
    """
    Description of what this request does.
    
    Command: xyz
    Payload: {"FID": field_id, "V": value}

    Client: ``C2SYourVO`` (bundle line 12345)
    """
    
    command = "xyz"
    
    field_id: int = Field(validation_alias="FID")
    value: str = Field(validation_alias="V")
```

**Key points:**
- Name the client class that builds the payload in a `Client:` line (see
  [Client reference](#client-reference))
- Declare each wire key once, as `Field(validation_alias="X")`: `EmpireModel`, the base of every
  request, response and wire model, writes the field back under the same key. Never `alias="X"`:
  pyright and Pylance take `alias` as the `__init__` parameter name and would reject the field
  name. Only an `AliasChoices` or `AliasPath` field names its `serialization_alias` itself (tests
  ban bare `alias=` and a repeated `serialization_alias`)
- Build models by field name (`cls(target_id=...)`, not `cls(ID=...)`): mypy and
  pyright both check those calls and reject wire keys
- Add `@classmethod` factory methods for common patterns
- Document the command and payload format

### Step 3: Create Response Model

Response models inherit from `BaseResponse`:

```python
from pydantic import Field

from empire_core.protocol.base import BaseResponse

class YourResponse(BaseResponse):
    """
    Response from xyz command.
    
    Command: xyz
    Payload: {"R": result, "S": success}

    Client: ``XYZCommand.executeCommand`` (bundle line 12345)
    """
    
    command = "xyz"  # Auto-registers in response registry
    
    result: str = Field(validation_alias="R")
    finished: bool = Field(validation_alias="S", default=True)
```

**Key points:**
- Setting `command = "xyz"` auto-registers the response model — registering a
  command twice raises at class-definition time, so pick one that is not
  already in the registry
- Never name a field `success`: `BaseResponse.success` is a property derived
  from the packet's status code, and a same-named field is silently shadowed
  (pydantic warns, and your field becomes unreachable)
- Use `parse_response("xyz", payload)` to parse responses

### Step 4: Export Models

List the new names in the module's `__all__`; the area's `__init__` re-exports
them. To make them public in `empire_core.protocol.models` as well, import them
there from their module and add them to its `__all__`:

```python
# protocol/models.py
from empire_core.map.models.bookmarks import YourRequest, YourResponse

__all__ = [
    # ... existing exports ...
    "YourRequest",
    "YourResponse",
]
```

Importing `empire_core` imports the aggregator (through the client), which is
what fills the response registry: a model module nothing imports never registers.

### Complete Example: Adding a New Command

Here's a complete example adding a hypothetical "get bookmarks" command:

```python
# map/models/bookmarks.py

from __future__ import annotations

from pydantic import ConfigDict, Field

from empire_core.protocol.base import BaseRequest, BaseResponse, Position


class GetBookmarksRequest(BaseRequest):
    """
    Get player's map bookmarks (illustrative command id 'zzb' — 'gbl' itself is already registered by the library).
    
    Command: zzb
    Payload: {} (empty)
    """
    
    command = "zzb"


class Bookmark(BaseResponse):
    """A single bookmark entry."""
    
    model_config = ConfigDict(populate_by_name=True, extra="allow")
    
    bookmark_id: int = Field(validation_alias="BID")
    name: str = Field(validation_alias="N")
    x: int = Field(validation_alias="X")
    y: int = Field(validation_alias="Y")
    kingdom_id: int = Field(validation_alias="KID", default=0)
    
    @property
    def position(self) -> Position:
        return Position(x=self.x, y=self.y, kingdom=self.kingdom_id)


class GetBookmarksResponse(BaseResponse):
    """
    Response containing player's bookmarks.
    
    Command: zzb
    Payload: {"BL": [bookmark, ...]}
    """
    
    command = "zzb"
    
    bookmarks: list[Bookmark] = Field(validation_alias="BL", default_factory=list)


__all__ = [
    "GetBookmarksRequest",
    "GetBookmarksResponse",
    "Bookmark",
]
```

## Adding a New Service

Services provide high-level APIs that use protocol models. They are auto-attached to the client.

### Step 1: Create Service Class

A service lives in its area's `service.py`, one service per area. The example
below is a hypothetical new `bookmarks` area; for an area that already has a
service (`client.map`, `client.castle`, ...), add the method to that class
instead.

A service past ~500 lines is a package, `<area>/service/`: one module per
section (or group of related sections) holding a mixin on `ServiceMixin`
(`services/base.py`), which type-checks as the service and is a plain mixin at
runtime. `service/__init__.py` defines the service from the mixins, with its
`__init__`, events and handlers; helpers several sections use go in a shared
base mixin. Add a method to the mixin of its section.

```python
# bookmarks/service.py

from __future__ import annotations

from empire_core.bookmarks.models import Bookmark, GetBookmarksRequest, GetBookmarksResponse
from empire_core.services.base import BaseService


class BookmarksService(BaseService):
    """
    Service for bookmark operations.

    Reached as client.bookmarks.
    """

    def get_all(self, timeout: float = 5.0) -> list[Bookmark]:
        """
        Get all bookmarks.

        Raises:
            CommandError / EmpireTimeoutError / ConnectionClosedError: see :meth:`EmpireClient.send`
        """
        return self.request(GetBookmarksRequest(), GetBookmarksResponse, timeout=timeout).bookmarks
```

A new area also needs an `__init__.py` (re-exporting its models, never its
service) and a row in the `RANK` table of `tests/test_layers.py`, ranked above
every area it imports.

### Step 2: Attach the Service

Import the service in `client/client.py`, annotate the attribute next to the
others and build it in `_attach_services()`:

```python
from empire_core.bookmarks.service import BookmarksService

class EmpireClient:
    bookmarks: BookmarksService

    def _attach_services(self) -> None:
        ...
        self.bookmarks = BookmarksService(self)
```

Then add it to `SERVICE_TYPES` in `tests/test_smoke.py`.

### Service Patterns

#### Fire-and-forget (no response needed)

```python
def send_chat(self, message: str) -> None:
    request = AllianceChatMessageRequest.create(message)
    self.send(request)  # No wait
```

#### Wait for response

```python
def get_resources(self, castle_id: int) -> CastleResources:
    request = GetResourcesRequest(castle_id=castle_id, kingdom_id=self._require_own_castle(castle_id).kingdom_id)
    return self.request(request, GetResourcesResponse, timeout=5.0)
```

#### Reporting failure

Every service method follows one rule, so callers learn it once:

- transport errors and server errors raise;
- `None` only for a not-found (or nothing-to-do) outcome mapped from a named
  `GGEError`, documented on the method;
- an empty collection only when the collection really is empty;
- invalid arguments raise `ValueError`, or a typed error from `exceptions.py`
  when the caller needs to tell it apart (`NotInAllianceError`, `UnknownCastleError`);
- a malformed reply raises `PacketError`;
- an action the server refuses raises `CommandError` (`BaseService.execute`).

Four kinds of method follow rules of their own, documented on the method:

- a read that sends nothing is a property, or a noun method when it takes an
  argument, never a `get_*` (a `get_*` always sends a request); it reads
  `client.state` and returns `None` while the push or reply it comes from has
  not arrived yet (`client.castle.horses()` before a `gpc`); data every login
  brings is never `None`: before a login its read raises `StateNotLoadedError`;
- a call made of several requests returns a result object naming each outcome
  (`SpyOutcome.COMMAND_FAILED` on a `SpyResult`, the `failed` and `timed_out`
  players of `get_player_details_bulk()`);
- a best-effort fill goes on without a read the server refuses and names it
  (`FilledAttack.unread`);
- a request the server never answers, waiting for a push instead, returns
  `None` when no push came in time (`open_activity_chest()`).

Match server errors on `CommandError.error`, never on a number:

```python
except CommandError as e:
    if e.error is GGEError.NO_PLAYER_FOUND:
        return None
    raise
```

`tests/services/test_failure_rule.py` fails on a bare number in `src/` where a
name belongs: a name ending in `code` or `status` compared with or matched on a
non-zero integer literal, `GGEError(<int>)` or `from_code(<int>)`, and any
comparison on `.code` (compare `.error` instead). A status that is not a
`GGEError` gets an enum of its own, as `VersionCheckStatus` does for `vck`.

#### Subscribe to incoming messages

Declare the event once on the service, typed by the arguments its callbacks
take; `utils/callbacks.py` gives it registration, `.remove`, the lock and
`client.listen()` streaming:

```python
on_message = Event[AllianceChatMessageResponse]()
"""Register a callback for incoming messages. ..."""

def __init__(self, client) -> None:
    super().__init__(client)
    self.on_response("acm", self._handle_message)

def _handle_message(self, response) -> None:
    if isinstance(response, AllianceChatMessageResponse):
        self._fire(self.on_message, response)
```

A consumer registers with `client.<service>.on_message(cb)` and unregisters
with `client.<service>.on_message.remove(cb)`. `_fire` calls a snapshot of the
callbacks on the receive thread and logs one that raises, so a bad consumer
callback neither stops the others nor vanishes.

## BaseService API Reference

```python
class BaseService:
    def __init__(self, client: EmpireClient) -> None:
        self.client = client
    
    @property
    def zone(self) -> str:
        """Get the game zone from client config."""
        return self.client.config.default_zone
    
    def send(
        self, 
        request: BaseRequest, 
        wait: bool = False, 
        timeout: float = 5.0
    ) -> BaseResponse | None:
        """
        Send a request to the server.
        
        Args:
            request: The request model to send
            wait: Whether to wait for a response
            timeout: Timeout in seconds when waiting
            
        Returns:
            The parsed response if wait=True, otherwise None
        """
    
    def on_response(self, command: str, handler: Callable) -> None:
        """
        Register a handler for a specific response type.
        
        Args:
            command: The command code to handle (e.g., "acm")
            handler: Callback that receives the parsed response
        """
```

## Protocol Model Conventions

### Client reference

The game client is the source of truth, so every model with a `command` names
the client code it mirrors in a docstring line: the `C2S...VO` that builds a
request, and the code that reads a reply (the `XXXCommand.executeCommand` or
the parser it hands the reply to), with the bundle or dll line, for example:

```
Client: ``C2SIsoBuyObjectVO`` (bundle line 31940)
Client: ``CastleAttackInfoVO.fillFromParamObject`` (bundle line 30620)
```

Line numbers drift between client releases; the class names do not.

A new or changed model needs its `Client:` line, and a field the client does
not read needs a note saying where it was observed instead.
`tests/protocol/test_client_lines.py` fails for a model without one; a model the
client has no code for goes in its `CLIENT_LESS` list with the reason.

### Field Naming

Use descriptive Python names with the wire key as the `validation_alias`:

```python
# Good
player_id: int = Field(validation_alias="PID")
castle_name: str = Field(validation_alias="CN")

# Bad - don't use the wire names directly
PID: int
CN: str
```

The aliases name a wire key and nothing else. Values the server sends by
position in a list (a castle list row, a building row) have no key: give
those fields no aliases, read the list in a `from_list` / `from_entry`
classmethod, and list the positions in the class docstring.

### Names players know

Public names (classes, methods, properties, parameters, enum members, docs) use
the name the game shows players, from its English language file
(`empire_core.texts`, e.g. `event_title_<id>`), when it has one:
`OuterRealmsEvent` for event 106, not the client's `TempServer`. Keep the
client's code name only where the game shows none, and client class names only
in `Client:` citations; wire keys and command codes never change. The names are
English: `Event.X.display_name("de")` gives what players see in their language.

### Optional Fields

Use `| None` with `default=None`:

```python
error_message: str | None = Field(validation_alias="EM", default=None)
```

### Lists

Use `default_factory=list`:

```python
castles: list[CastleInfo] = Field(validation_alias="C", default_factory=list)
```

### Nested Models

Create separate model classes for nested structures. A nested model that is not a
request or response subclasses `EmpireModel` (from `empire_core.protocol`), as every model does, so its keys
are written back too:

```python
class ChatMessageData(EmpireModel):
    player_name: str = Field(validation_alias="PN")
    message_text: str = Field(validation_alias="MT")

class AllianceChatMessageResponse(BaseResponse):
    command = "acm"
    chat_message: ChatMessageData = Field(validation_alias="CM")
```

### Factory Methods

Add `@classmethod` factory methods for common patterns:

```python
class AskHelpRequest(BaseRequest):
    command = "ahr"

    target_id: int = Field(validation_alias="ID")
    type_id: int = Field(validation_alias="T")

    @classmethod
    def repair(cls, building_id: int) -> "AskHelpRequest":
        """Ask for help repairing a building."""
        return cls(target_id=building_id, type_id=HelpType.REPAIR)

    @classmethod
    def build(cls, building_id: int) -> "AskHelpRequest":
        """Ask for help building a building."""
        return cls(target_id=building_id, type_id=HelpType.BUILD)
```

## Development Setup

```bash
uv sync --extra dev     # `dev` is an extra, not a default group: a plain
                        # `uv sync` leaves you without pytest/ruff/mypy
uv run pre-commit install --hook-type pre-commit --hook-type commit-msg
```

The commit-msg hook matters: commits must follow
[Conventional Commits](https://www.conventionalcommits.org/), because the
release version and changelog are derived from them.

> [!IMPORTANT]
> A breaking change needs a **`BREAKING CHANGE:`** footer (or
> `BREAKING-CHANGE:`). `BREAKING:` alone looks right, passes review, and is
> silently ignored by the release tooling — the change then ships with nothing
> in the changelog telling users why their code stopped working.
>
> ```
> fix(pool): raise instead of returning None when every candidate fails
>
> BREAKING CHANGE: lease() raises LoginError when all candidates fail; None
> now means only "no candidates".
> ```

### Public API and versioning

From 1.0 onward, a fix increments the patch version and a backwards-compatible
feature increments the minor version. An incompatible change needs a major
release and a migration guide. Document the replacement before removing a
public name. Keep the old call working throughout the current major series.

This covers exports in `empire_core.__all__` and the public first-level
modules listed in `tests/test_public_api.py`, including service calls,
keyword arguments and documented return shapes. Preserve generated enum
names when the game changes a label. Review the generator's rename and
removal report before merging an update. Server availability, game balance,
and the contents of a live response can change outside our release cycle.

The release workflow selects versions from conventional commits. Keep
`pyproject.toml` and `uv.lock` at the last published version until it runs.
Use `semantic-release --strict version --print-tag` on a local master branch
to preview the next tag without publishing.

If you change dependencies, run `uv lock` and commit `uv.lock` with the
change; CI installs with `--locked` and will reject a stale lockfile.

## Testing

```bash
uv run pytest                       # the suite
uv run pre-commit run --all-files   # exactly what CI's lint job runs
uv run mypy --strict src            # check the library alone with every strict flag
uv run basedpyright                 # check the library and consumer examples
```

The mypy hook applies the strict flags to `empire_core` and also checks
test and example bodies. Basedpyright checks the full library in standard
mode and the paths listed in `tool.basedpyright.strict` in strict mode.
When a package passes strict checking, add it to that list. For packet
readers, the guards in `protocol.shapes` narrow list elements and mapping
values to `object` until the reader checks each value.

Verify the client still builds every service:

```bash
uv run pytest tests/test_smoke.py
```

### What to test

This library parses bytes from a server we do not control, so a fix is not
finished until a test pins it. **Watch the test fail first** — a test that was
green before your change proves nothing about your change.

- **Drift.** For every accessor a caller is told to use, add a case where the
  server sends the wrong shape or type (a string where an int is documented, a
  dict where a list is). It must skip or degrade with a log, never raise a raw
  `pydantic.ValidationError` or `AttributeError` past the library's API.
- **Silence.** If your code skips or degrades bad input, assert on the log
  record (`caplog`). A silent skip turns a server-side schema change into
  quietly incomplete results, which is far harder to diagnose than a crash.
- **Concurrency.** State is written by the receive thread and read by user
  threads. If you touch it, test it under a concurrent writer — several real
  bugs here only appeared that way.
- **Failure, not just success.** Cover the timeout, the non-zero error code and
  the dropped connection, and assert the exception *type* callers are told to
  catch.

## Guidelines

1. **Log to a named logger** — Use `logging.getLogger(__name__)`; never print. Never swallow an exception without at least logging it
2. **Use type hints** — All public methods should have complete type hints
3. **Document wire format** — Include the command code and payload format in docstrings
4. **Fail loudly and precisely** — Raise the typed exceptions from `empire_core.exceptions` (`CommandError`, `EmpireTimeoutError`, ...) instead of collapsing failures into `None` or `False`. An action the server refuses raises `CommandError` too
5. **Never return an empty collection to mean "it failed"** — `[]` must mean "there is nothing", so a caller can trust it. If the answer is unknown, raise
6. **Degrade loudly** — When you skip a malformed entry, count the skips and log one warning per response. Silently dropping drifted data turns a schema change into a "successful" empty result
7. **Never leak another library's exceptions** — `pydantic.ValidationError`, `socket.error` and friends must not escape the public API; wrap them in an `EmpireError` subclass. Callers are told `except EmpireError` is enough
8. **Swap, don't mutate** — Readers hold references to state containers without a lock. Build the replacement and swap it in rather than editing in place, so nobody observes a half-updated object
9. **Redact credentials before logging** — Frames can carry passwords. Anything that logs raw wire data must go through the redaction helpers, at any log level
10. **Use descriptive names** — Python names should be readable, aliases handle the wire format
11. **Anything public is forever-ish** — Re-export it from `empire_core/__init__.py` and treat deep-module paths as internal. Removing or renaming an exported name is a breaking change and needs the footer above

### Optional live smoke check

Use a dedicated test account. This logs in, reads castles, boosters and
movements, checks session reuse, then disconnects. The account registry
uses the first available active account tagged `test` and also reads
`EMPIRE_ACCOUNT_*` variables. An existing login may be disconnected.
No live step runs in pytest or CI.

```bash
uv run python -m scripts.check_live --accounts accounts.json
```

To observe an existing movement, add `--samples 20` for 20 reads spaced
15 seconds apart. The check never starts a movement or buys a booster.
It reports outbound and return durations only for your own movement with
the same ID and a known, unchanged return-speed booster level. A missing
booster record means the level is unknown. A pair of times alone cannot
establish a general formula.
