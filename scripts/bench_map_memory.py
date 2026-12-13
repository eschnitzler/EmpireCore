"""Measure retained memory and GC cost on the repository's synthetic map fixture, on Linux.

Run each mode in a fresh process using python -m scripts.bench_map_memory MODE.
"""

import argparse
import gc
import json
import sys
import time
from pathlib import Path

from empire_core.enums import Kingdom
from empire_core.map.scanner import MapScanner
from empire_core.protocol.packet import Packet
from scripts.bench_map_parse import DENSE_REPLY, _OneReply, crowded


def rss():
    return int(Path("/proc/self/status").read_text().split("VmRSS:")[1].split()[0]) / 1024


class Replies(_OneReply):
    def __init__(self):
        super().__init__({})
        # Generate a template once. Each request decodes a fresh payload with different owners.
        self.frame = json.dumps(crowded(json.loads(DENSE_REPLY.read_text()), 1))
        self.count = 0

    def request_packet(self, request, response_command, timeout=5.0):
        payload = json.loads(self.frame)
        self.count += 1
        for i, owner in enumerate(payload["OI"]):
            index = self.count * 250 + i
            owner["OID"] = 2_000_000 + index
            owner["E"].update(BGC1=index // 41 % 41, BGC2=index % 41)
        return Packet(raw_data="", is_xml=False, command_id="gaa", payload=payload)


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["full", "stream", "callback", "positions"])
    ap.add_argument("--chunks", type=int, default=290, choices=range(1, 401), metavar="N")
    args = ap.parse_args()
    client = Replies()
    scanner = MapScanner(client)  # type: ignore[arg-type]
    coords = [(i % 20, i // 20) for i in range(args.chunks)]
    pauses: list[float] = []
    tick = 0.0

    def observe(phase, info):
        nonlocal tick
        if info["generation"] == 2:
            if phase == "start":
                tick = time.perf_counter()
            else:
                pauses.append(round(1000 * (time.perf_counter() - tick), 3))

    counts = [0, 0, 0]
    positions: list[tuple[int, int, int | None, int]] = []

    def consume(chunk, items, owners):
        counts[0] += len(items)
        counts[1] += len(owners)
        counts[2] += 1
        if args.mode == "callback":
            positions.extend((row.x, row.y, row.owner_id, row.item_type) for row in items)

    gc.collect()
    before = len(gc.get_objects())
    initial = rss()
    gc.callbacks.append(observe)
    t = time.perf_counter()
    try:
        if args.mode == "positions":
            compact = scanner.scan_positions(Kingdom.GREEN, chunks=coords, item_types=[])
            elapsed = time.perf_counter() - t
            assert not compact.failed_chunks and compact.content_chunks == tuple(coords)
            counts[0] = len(compact.positions)
        else:
            full = scanner.scan_chunks(
                Kingdom.GREEN, coords, item_types=[], on_chunk=None if args.mode == "full" else consume
            )
            elapsed = time.perf_counter() - t
            assert not full.failed_chunks and full.content_chunks == tuple(coords)
            if args.mode == "full":
                counts[:2] = len(full.items), len(full.owners)
            else:
                assert counts[2] == len(coords) and not full.items and not full.owners
            if args.mode == "callback":
                assert len(positions) == counts[0]
            assert counts[1] == 250 * len(coords)
    finally:
        gc.callbacks.remove(observe)
    assert client.count == len(coords) and counts[0] > 0
    t = time.perf_counter()
    gc.collect()
    print(
        json.dumps(
            dict(
                python=sys.version.split()[0],
                mode=args.mode,
                chunks=client.count,
                items=counts[0],
                wall_s=round(elapsed, 3),
                full_gc_ms=round(1000 * (time.perf_counter() - t), 3),
                max_gen2_ms=max(pauses, default=0),
                rss_delta_mib=round(rss() - initial, 2),
                tracked=len(gc.get_objects()) - before,
            )
        )
    )


if __name__ == "__main__":
    run()
