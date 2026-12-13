"""Offline regression checks for the opt-in live check."""

from empire_core import Movement
from scripts.check_live import LegTracker


def leg(direction: int, total: int, owner: int = 5, mid: int = 77) -> Movement:
    return Movement.model_validate({"MID": mid, "OID": owner, "local_player_id": 5, "D": direction, "TT": total})


def test_match_only_own_round_trips_with_the_same_booster():
    tracker = LegTracker()
    assert not tracker.observe([leg(0, 30)], 1)
    assert not tracker.observe([leg(1, 20, owner=9), leg(1, 20, mid=2)], 1)
    assert tracker.observe([leg(1, 20)], 1) == [(30, 20)]
    assert not tracker.observe([leg(1, 20)], 1)
    assert not tracker.observe([leg(0, 30)], 1)
    assert not tracker.observe([leg(1, 20)], 2)
    assert not tracker.observe([leg(0, 30)], None)
    assert not tracker.observe([leg(1, 20)], None)


def test_unusable_times_and_missing_ids_do_not_match():
    tracker = LegTracker()
    tracker.observe([leg(0, 0), leg(0, 5, mid=-1)], 3)
    assert not tracker.observe([leg(1, 10), leg(1, 10, mid=-1)], 3)
