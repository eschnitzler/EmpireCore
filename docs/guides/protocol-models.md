---
description: Build and send any request model directly, and parse its typed reply.
---

# Protocol models

The services cover the common commands. For everything else, and for full
control, send the request models yourself. Every command has a request model
(what you send) and a response model (what comes back), exported from the
command's area package.

```python
from empire_core.alliance import AllianceChatMessageRequest
from empire_core.castle import GetCastlesRequest, GetCastlesResponse

request = AllianceChatMessageRequest.create("Hello 100%!")
client.frame(request)
# once the login has joined room 1:
# '%xt%EmpireEx_21%acm%1%{"M":"Hello 100&percnt;!"}%'

client.send(request)                                     # fire and forget
response = client.send(GetCastlesRequest(), wait=True)   # or wait for the reply
castles = client.request(GetCastlesRequest(), GetCastlesResponse)
```

`client.frame(request)` is the frame as this session sends it, in its zone and
the room it joined. `request.to_packet(zone=..., room_id=...)` builds one for
any zone and room.

## Three ways to send

| Call | Returns | On a server refusal |
|---|---|---|
| `client.send(request)` | `None`, without waiting | nothing: no reply is awaited |
| `client.send(request, wait=True)` | the parsed response | raises `CommandError` |
| `client.request(request, ResponseType)` | the response, checked to be `ResponseType` | raises `CommandError` |

Waiting calls also raise `EmpireTimeoutError`, `ConnectionClosedError`,
`NetworkError` or `PacketError`; see [Error handling](errors.md). How a reply
is matched to its request is drawn on
[Login and requests](../internals/login-and-requests.md#requests-and-replies).

## Models

Models are pydantic v2 models with snake_case fields; each field's wire key is
its alias, and both are accepted when you build one:

```python
from empire_core import AttackWave, WaveFlank
from empire_core.gamedata import Unit

AttackWave(left=WaveFlank(units={Unit.SWORDMAN: 100}))
AttackWave.model_validate({"L": {"U": [[601, 100]]}})   # the same wave, from its wire form
```

Prefer field names: mypy (with pydantic's plugin) and pyright, and so Pylance,
check those calls for missing fields, wrong types and typos, and reject wire keys.

`model_dump(by_alias=True)` gives the wire form back. The
[API reference](../reference/index.md) lists every model's fields with their
wire keys and descriptions.

As of v0.68.0, request models reject unknown top-level keys with a
`ValidationError`. When migrating a dictionary, correct misspelled keys and
remove any local metadata before calling `model_validate`. Use either the
field name or its wire alias for each value. To send an extension, declare it
on a request subclass with a typed field and its wire alias. Responses still
preserve unknown keys.

## Subscribing to parsed responses

Use the same command and callback to detach a handler before returning a pooled
client. Registrations survive close and reconnect.

```python
client.castle.on_response("gcl", on_castles)
try:
    process_updates()
finally:
    client.castle.remove_response_handler("gcl", on_castles)
```

Each removal drops one matching registration. Removing an absent handler does
nothing. A response already being dispatched may still reach the handler.

## Subscribing to raw packets

Services register typed handlers for the pushes they care about. To see every
packet of one command yourself, subscribe on the connection:

```python
def on_packet(packet):
    print(packet.command_id, packet.payload)

client.connection.subscribe("acm", on_packet)
client.connection.unsubscribe("acm", on_packet)
```

Subscribers run on the receive thread and must not wait for replies there.

!!! info "Adding a command"

    [Contributing](../contributing.md) explains how to add a request and
    response model, and the tests that check each one against the game
    client's own command list.

**API:** [Protocol](../reference/protocol.md)
