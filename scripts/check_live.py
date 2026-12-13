"""Read-only smoke check for one explicitly tagged test account.

Run outside pytest with python -m scripts.check_live --accounts accounts.json.
"""

import argparse
import asyncio
import logging
import sys
from collections.abc import Sequence
from pathlib import Path

from empire_core import AsyncAccountPool, EmpireError, Movement
from empire_core.accounts import AccountRegistry
from empire_core.enums import BoosterId


class LegTracker:
    """Pair observed travel times for the same movement with a known, unchanged booster level."""

    def __init__(self) -> None:
        self._outbound: dict[int, int] = {}
        self._level: int | None = None

    def observe(self, movements: Sequence[Movement], level: int | None) -> list[tuple[int, int]]:
        if level != self._level:
            self._outbound.clear()
            self._level = level
        pairs: list[tuple[int, int]] = []
        if level is None:
            return pairs
        for movement in movements:
            key = movement.movement_id
            if not movement.is_mine or key < 0 or movement.total_time <= 0:
                continue
            if movement.direction == 0:
                self._outbound[key] = movement.total_time
            elif movement.is_returning and (outbound := self._outbound.pop(key, None)) is not None:
                pairs.append((outbound, movement.total_time))
        return pairs


async def check(registry: AccountRegistry, samples: int) -> None:
    tracker = LegTracker()
    async with AsyncAccountPool(registry, keep_alive=True) as pool:
        async with pool.leased(tag="test") as client:
            castles = await client.run(lambda c: c.castle.get_all(timeout=10))
            if not castles or not client.is_logged_in:
                raise RuntimeError("No castle list")
            print("Login and castle list OK")
            await client.run(lambda c: c.player.boosters.get(timeout=10))
            for index in range(samples):
                if index:
                    await asyncio.sleep(15)
                moves = await client.run(lambda c: c.movements.get_movements(timeout=10))
                # A boi can be partial. Use the merged state, including the login snapshot.
                boost = client.state.get_boosts().booster(BoosterId.RETURNING_SPEED)
                level = None if boost is None else (boost.level if boost.is_active() else 0)
                if index == 0:
                    print("Return-speed level", level if level is not None else "unknown")
                for outbound, returning in tracker.observe(moves, level):
                    print(f"Level {level}, outbound {outbound}s, returning {returning}s")
            username = client.username
        async with pool.leased(username=username, tag="test", login=False) as reused:
            if not reused.is_logged_in:
                raise RuntimeError("Lost pooled session")
            print("Movement read and session reuse OK")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accounts", type=Path, required=True)
    parser.add_argument("--samples", type=int, choices=range(1, 41), default=1, metavar="1..40")
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    registry = AccountRegistry()
    try:
        registry.load(args.accounts)
        asyncio.run(check(registry, args.samples))
    except (EmpireError, OSError, RuntimeError, ValueError) as exc:
        print(f"Check failed ({type(exc).__name__})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
