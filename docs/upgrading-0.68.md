---
description: Update request dictionaries, game data lookups and service calls when moving from EmpireCore 0.67 to 0.68.
---

# Upgrading from 0.67 to 0.68

Start with any requests you build from dictionaries. Then check calls that read
game data or change an alliance member's rank. The [changelog](changelog.md)
lists every breaking change.

## Check outgoing requests

Unknown top-level keys now raise a Pydantic `ValidationError`. In 0.67 a typo in
an optional field could send the default value alongside the misspelled key.

```python
from empire_core.map import GetMapAreaRequest

bounds = {"x1": 0, "y1": 0, "x2": 2, "y2": 2}

# 0.67 accepted this typo and sent KID=0.
# GetMapAreaRequest.model_validate({**bounds, "kingom": 2})

# 0.68 accepts the field name or its wire alias, KID.
request = GetMapAreaRequest.model_validate({**bounds, "kingdom": 2})
assert request.to_payload()["KID"] == 2
```

Keep local metadata outside the request. For an intentional extension, declare
a typed field and its alias on a request subclass. [Responses](guides/protocol-models.md)
still preserve unknown keys.

## Update game data lookups

With `data = client.load_game_data()`, use a typed ID for a table lookup.
The VIP levels are now a list sorted by level. Indexing by level number can
silently select the wrong row.

```python
from empire_core.gamedata import DefaultCommanderId

# 0.67
# commander = data.default_commanders.get(-14)
# level = data.vip_levels.get(5)

# 0.68
commander = data.default_commanders.get(DefaultCommanderId(-14))
level = next((row for row in data.vip_levels if row.vip_level_id == 5), None)
```

If you have VIP points, use `data.vip_level(points)` directly.

| If your code uses | Update it for 0.68 |
|---|---|
| `effect_caps`, `alliance_buffs`, `attack_slots`, `default_commanders`, `monument_levels` or `relic_effects` | Read these tables through the mapping API. To supply custom rows, use `GameData.parse(version, payload)`. |
| `EffectCapDef.max_total_bonus` | Check for `None` before doing arithmetic. It means uncapped. |
| Text from unit or tool groups | Use `group_name` for the original spelling. For a known string enum, use `.value` when formatting it. |
| `prebuilt_castle_buildings` | Pass the castle definition and iterate the returned entries using `.building` and `.amount`. |
| Commander and equipment bonus values | Treat the values as tuples. Use `effect_value()` to interpret a bonus according to its effect type. |

See [Game data](guides/game-data.md) and [Equipment](guides/equipment.md) for the new types.

## Handle service checks before sending

[Alliance](guides/alliance.md) calls to `kick_member()` and `set_rank()` check
membership and rank permissions locally. Missing member data or a disallowed
change can raise `ValueError` before a request goes out. For an eligible member
who already has the requested rank, `set_rank()` now returns `None` locally.
A server reply of `NO_CHANGE` also returns `None`.

```python
# 0.67 callers could rely on the server to detect an unchanged rank.
# 0.68 can skip the request. Only use the reply when one is present.
alliance = client.alliance.set_rank(player_id, rank)
if alliance is not None:
    refresh_members(alliance)
```

[Messaging](guides/messages.md) now checks the daily outgoing player-message
limit. Once the reported count reaches the limit, `send_message()` raises
`ValueError` without sending. Retrying immediately will hit the same limit.

If you handle only server errors, also handle `GameDataNotLoadedError` when
the library cannot load rank tables, message limits or prices for a ruby
confirmation. Calling `client.load_game_data()` at startup lets you handle
download failures before these operations.

## Switching worlds

The endpoint and zone stay paired across reconnects. Create a new client
for another world instead of editing `client.config.default_zone` on a running
client. See [Getting started](getting-started.md).
