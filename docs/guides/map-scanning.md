---
description: Scan a kingdom for castles, outposts and capitals, and re-scan it cheaply.
---

# Map scanning

`client.map.scan_kingdom` finds a kingdom's castles, outposts, capitals and
other map objects. It discovers the kingdom breadth-first from your castle's
position, up to the kingdom's edge, and a full scan can take a few minutes.
`client.map.map_size(kingdom)` gives that edge in tiles: the server names the
map's size when the connection opens, and Berimond's size is fixed.

```python
from empire_core import Kingdom, MapItemType

result = client.map.scan_kingdom(Kingdom.GREEN, item_types=[MapItemType.CASTLE])
print(f"{len(result.items)} items, {len(result.failed_chunks)} failed chunks")
```

!!! danger "Always check `failed_chunks`"

    A partial scan is not an empty kingdom, and only this field tells them
    apart.

## What a scan returns

A `ScanResult` holds:

| Field | What it is |
|---|---|
| `items` | Every `MapAreaItem` found, read by its area type's layout; empty with [`on_chunk`](#keeping-only-what-you-need). |
| `owners` | The owner records (`MapObject`) the chunks sent, by player id; empty with `on_chunk`. |
| `kingdom` | The kingdom scanned; every item carries it too. |
| `failed_chunks` | Chunks that still failed after their retries, or were left unscanned by a timeout, a cancel or a dropped connection. |
| `content_chunks` | Chunks that answered and held items. |

An item's `owner_id` is below 0 for an NPC owner. `NPCOwner` (in
`empire_core.enums`) names those ids, e.g. `NPCOwner.ROBBER_BARON` or
`NPCOwner.OUTPOST` for an unclaimed outpost.

Requests go out back to back, as the game client sends its map requests; a
live scan of 289 chunks at about 17 requests a second ran without a refusal.
A chunk that times out, or is refused with a cooldown, is retried after a short
backoff. `chunk_delay` adds a fixed wait before every request if you want one.

A session that drops mid-scan ends the scan with what it has, the rest in
`failed_chunks`. The drop, a close by the server or a reset connection, is
logged once, as a warning naming the client and the cause, and
reported by `client.on_disconnect`; the scan adds one INFO line with the
number of chunks it left, and the chunks themselves only at DEBUG.

## Re-scanning cheaply

Feed `content_chunks` back into `scan_chunks()` to re-scan a known region
without paying for the breadth-first discovery again, which takes roughly a
third fewer requests. Run a full `scan_kingdom()` now and then to pick up
content in chunks that were empty before.

```python
discovery = client.map.scan_kingdom(Kingdom.GREEN, item_types=[MapItemType.CASTLE])

fresh = client.map.scan_chunks(
    Kingdom.GREEN, list(discovery.content_chunks), item_types=[MapItemType.CASTLE]
)
```

```mermaid
flowchart LR
    A[scan_kingdom<br/>breadth-first discovery] -->|content_chunks| B[scan_chunks<br/>known chunks only]
    B -->|often| B
    B -.->|now and then| A
```

## Scanning around a castle

`client.map.scan_around(x, y, radius, kingdom, item_types)` reads the map rows
within `radius` tiles of a position, nearest first. Rows without a player
owner, such as robber baron castles, are kept. A radius up to 50 is one request;
a larger one is read chunk by chunk, so check `failed_chunks` as for any scan.
`MapAreaItem.distance_to(x, y)` measures as the game does, to one decimal,
except that it does not wrap round the map's x edge.

```python
from empire_core import Kingdom, MapItemType

castle = next(c for c in client.state.get_castles() if c.kingdom_id == Kingdom.GREEN)
nearby = client.map.scan_around(castle.x, castle.y, 40, Kingdom.GREEN, [MapItemType.DUNGEON])
for dungeon in nearby.items:
    print(dungeon.x, dungeon.y, dungeon.distance_to(castle.x, castle.y))
```

## Scanning with several accounts

The server limits the request rate per account, and each client keeps one
request in flight, so one client scans a kingdom at roughly the pace of its
round trips. `scan_kingdom_with` spreads one scan over several logged-in
clients, each on its own thread. Lease them from an
[`AccountPool`](multiple-accounts.md):

```python
from contextlib import ExitStack

from empire_core import Kingdom
from empire_core.map import scan_kingdom_with

with ExitStack() as leases:
    clients = [leases.enter_context(pool.leased(tag="scanner")) for _ in range(4)]
    result = scan_kingdom_with(clients, Kingdom.GREEN)
    # or re-scan known chunks: scan_kingdom_with(clients, Kingdom.GREEN, chunks=discovery.content_chunks)
print(f"{len(result.items)} items, {len(result.failed_chunks)} failed chunks")
```

Without `chunks` the clients discover the kingdom together from the castle
there of the first client that has one; with `chunks` they scan those. Pass
each client once. Every other argument
means what it means for `scan_kingdom()`. Each client takes the next chunk
nobody has taken yet, so the chunks interleave and a slow client takes fewer.
The result merges every client's chunks; `items` and `content_chunks` come in
the order the chunks answered.

A chunk that fails on one client is asked again by a client that has not
tried it, and a client whose session drops, or whose account has not unlocked
the kingdom, leaves the scan while the others take over its chunk. Only a
chunk every remaining client has failed, or one left when no client remains, a
`timeout` passes or `cancel` is set, ends in `failed_chunks`; when every client
left because it has not unlocked the kingdom, that `CommandError` is raised to
you. `on_chunk` is called from the clients' threads, one call at a time, so it
needs no lock of its own. An exception it raises, or a `KeyboardInterrupt`
while you wait, stops every client after the request it has in flight and is
raised to you; no chunk reaches `on_chunk` after it.

Parsing a chunk's reply holds the GIL, so threads in one process overlap
their waits for replies but not their parsing: one process never scans faster
than the parse time of every chunk added up (`scripts/bench_map_parse.py`
times one chunk). `scripts/bench_multi_scan.py`
measures it offline with made-up 50 ms replies and 289 live-shaped chunks:

| Clients | Wall time |
|---|---|
| 1 | 16.7 s |
| 8, threads in one process | 2.4 s |
| 8, separate processes | 2.1 s |

With replies at 20 ms the one process stays at about 2.2 s, the parse time,
while separate processes reach 1.1 s. A live scan with 8 accounts in separate
processes took 2.9 s, against about 16 s for one account. If you need more
than one process can parse, run a scan per process, each with its interleaved
slice `chunks[i::n]` of a discovery's `content_chunks`.

Concurrent scans of the same kingdom are not merged into one: each call scans
on its own clients.

## Keeping only what you need

Use `scan_kingdom` or `scan_chunks` for full models and owner records. To
keep only coordinates, owner IDs and item types, use `scan_positions`.
It releases each chunk's models as the scan advances. Rows stay in scan
order, including repeated coordinates.

```python
result = client.map.scan_positions(Kingdom.GREEN, item_types=[])
for row in result.positions:
    print(row.x, row.y, row.owner_id, row.item_type)

if result.failed_chunks:
    retry = client.map.scan_positions(result.kingdom, chunks=result.failed_chunks, item_types=[])
```

Omitting `chunks` discovers the kingdom. Pass `result.content_chunks` to
revisit populated chunks. The same filters apply to all three methods.

For a custom projection or a running count, pass `on_chunk`. The scan then
returns empty `items` and `owners`:

```python
wanted_players = {1234, 5678}
castles: dict[tuple[int, int], int] = {}

def keep_castles(chunk, items, owners):
    for item in items:
        if item.owner_id in wanted_players:
            castles[(item.x, item.y)] = item.owner_id

result = client.map.scan_kingdom(Kingdom.GREEN, on_chunk=keep_castles)
```

`on_chunk` is called for every chunk that answered, empty ones too; failed
chunks are still in `failed_chunks`, and `content_chunks` is filled as usual.
An exception raised by `on_chunk` ends the scan.

A scanned item's `raw_data`, its row as the server sent it, is `None`: pass
`keep_raw_data=True` to keep it.

To compare memory use on Linux, run the following in the repository.
Each mode processes the same synthetic map in a fresh process. The output
includes elapsed seconds, retained RSS growth in MiB after collection, and
the longest automatic generation-2 pause in milliseconds. The full scan
needs about 2 GiB. Add `--chunks 10` for a smaller run.

```bash
for mode in full positions callback stream; do
    uv run python -m scripts.bench_map_memory "$mode"
done
```

`callback` retains the four fields as plain tuples. `stream` counts rows.

## Cancelling a scan

Pass a `threading.Event` as `cancel` to `scan_kingdom()` or `scan_chunks()`.
Once it is set, the scan stops before its next chunk and returns what it has,
with the chunks it did not scan in `failed_chunks`, as a timeout does:

```python
import threading

stop = threading.Event()
result = client.map.scan_kingdom(Kingdom.GREEN, cancel=stop)
# on another thread: stop.set()
```

The chunk in flight is not abandoned: it ends with its reply or its
`request_timeout`, so its reply cannot reach the next map request. The same
event can cancel spy missions too (see [Spy](spy.md)).

## The session leaves its castle

A scan moves the session off the castle it had joined, as the game reads
the map only from the world map: `client.castle.is_on_map` turns true.
`get_joined_area()` still names the castle, as the game keeps it; the
library also keeps the mines, construction slots and buildings as the castle
last sent them. `client.army` methods
join their castle again themselves; anything else castle-scoped needs
`client.castle.select()` first.

## Other map calls

- `client.map.find_next(area_type)` finds the nearest object of one area type,
  with the map rows around it.
- `client.map.find_next_enemy_castle(x, y, index=0)` finds an enemy castle
  near a position, as the game's "search enemy" button does. The button asks
  with `index` 0 to 9 in turn, so each press finds another castle; pass
  `min_level` and `max_level` to narrow it. Outposts count: on a live
  account, the first three indexes found three players' outposts. The request names no kingdom;
  pass `kingdom` for the one the reply's rows are read in.
- `client.map.find_next_tower()` finds the next Berimond tower, the button's
  search in Berimond.

Each find returns `None` when nothing matches, and `found()` on the reply
gives the row it found.
- `client.map.scan_map_area(x1, y1, x2, y2)` reads one rectangle of the map;
  as in the game, a side reaching more than 100 tiles past `x1` (or `y1`) is cut to 100.
- `client.castle.join_area(x, y)` joins an outpost, capital, metropolis or
  Berimond camp by its position.

## Treasure maps

The treasure hunt's map and each season's map (Thorn King, Blade Coast,
Underworld) come with the login and with every treasure map reply.
`client.map.treasure_maps` holds them by map id: pieces found, progress,
each node's state, the camp's storage and units, and the units and goods on
their way. `client.map.treasure_hunt_map_id` is the treasure hunt's current
map, -1 once none is left.

- `client.map.get_treasure_maps(map_id=-1)` asks for them again.
- `client.map.buy_treasure_map_pieces(map_id, amount, spend_rubies=True)` buys
  missing pieces.
- `client.map.finish_treasure_map(map_id)` closes a map whose end node fell
  (`TreasureMapProgress.DESTROYED_END_NODE`), which the game sends by itself.
- `client.movements.transfer_goods_to_treasure_map`,
  `transfer_units_to_treasure_map`, `skip_treasure_map_transfer` (rubies) and
  `skip_treasure_map_transfer_time` (a minute skip item) send to a season's map
  camp, as the season dialog does.

## Runnable example

```python title="examples/kingdom_scan.py"
--8<-- "examples/kingdom_scan.py"
```

**API:** [`MapService`](../reference/map.md#empire_core.map.service.MapService),
[`ScanResult`](../reference/map.md#empire_core.map.scanner.ScanResult),
[`scan_kingdom_with`](../reference/map.md#empire_core.map.scanner.scan_kingdom_with),
[`MapAreaItem`](../reference/map.md#empire_core.map.models.items.MapAreaItem)
