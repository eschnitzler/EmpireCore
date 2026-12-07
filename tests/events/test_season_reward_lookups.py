"""The Kingdom's League rank lookups, against the client's own functions run in node on the items' rows."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from empire_core.events.models import KingdomsLeagueEvent
from empire_core.gamedata import GameData, KingdomsLeagueRewardSetId

# Rows of the items 790.06 and the answers of getSeasonEndRewardForRank and getSeasonMedalForRank (split.js lines
# 707304, 707410) for each reward set, league and rank
CLIENT = json.loads((Path(__file__).parents[1] / "data" / "season_reward_lookups.json").read_text())
REAL = GameData.parse("790.06", {table: CLIENT[table] for table in ("seasonEndRewards", "seasonMedals")})


def league(reward_set: int, league_type: int) -> KingdomsLeagueEvent:
    return KingdomsLeagueEvent(
        event_id=601, reward_set_id=KingdomsLeagueRewardSetId(reward_set), league_type_id=league_type
    )


def end_rewards(*rows: dict[str, str]) -> GameData:
    return GameData.parse("test", {"seasonEndRewards": list(rows)})


def band(event: KingdomsLeagueEvent, rank: int, data: GameData) -> int | None:
    row = event.end_reward_for_rank(rank, game_data=data)
    return None if row is None else row.end_reward_id


def medal(rank: int, data: GameData) -> int | None:
    found = KingdomsLeagueEvent.medal_for_rank(rank, game_data=data)
    return None if found is None else found.medal_id


@pytest.mark.parametrize("key", list(CLIENT["endRewards"]))
def test_the_end_reward_for_each_rank_is_the_clients(key):
    reward_set, league_type = map(int, key.split(","))
    event = league(reward_set, league_type)

    found = [event.end_reward_for_rank(rank, game_data=REAL) for rank in CLIENT["ranks"]]

    assert [None if row is None else row.end_reward_id for row in found] == CLIENT["endRewards"][key]


def test_the_medal_for_each_rank_is_the_clients():
    assert [medal(rank, REAL) for rank in CLIENT["ranks"]] == CLIENT["medals"]


class TestEndRewardEdges:
    def test_a_band_reaches_up_to_the_next_row_of_the_league(self):
        data = end_rewards(
            {"id": "1", "rewardSetID": "7", "minHighscoreRank": "1"},
            {"id": "2", "rewardSetID": "7", "minHighscoreRank": "11"},
        )
        event = league(7, 1)

        assert [band(event, rank, data) for rank in (1, 10, 11, 99)] == [1, 1, 2, 2]

    def test_a_next_row_of_another_league_leaves_the_band_open(self):
        # the bound comes from the next row of the whole table, not the next of the league
        data = end_rewards(
            {"id": "1", "rewardSetID": "7", "leaguetypeID": "1", "minHighscoreRank": "1"},
            {"id": "2", "rewardSetID": "7", "leaguetypeID": "2", "minHighscoreRank": "1"},
            {"id": "3", "rewardSetID": "7", "leaguetypeID": "1", "minHighscoreRank": "11"},
        )
        event = league(7, 1)

        assert band(event, 50, data) == 1

    def test_a_rank_below_every_band_gets_the_last(self):
        data = end_rewards(
            {"id": "1", "rewardSetID": "7", "minHighscoreRank": "5"},
            {"id": "2", "rewardSetID": "7", "minHighscoreRank": "11"},
            {"id": "3", "rewardSetID": "8", "minHighscoreRank": "1"},
        )

        assert band(league(7, 1), 2, data) == 2

    def test_no_row_of_the_league_is_none(self):
        data = end_rewards({"id": "1", "rewardSetID": "7", "leaguetypeID": "2", "minHighscoreRank": "1"})

        assert band(league(7, 1), 1, data) is None
        assert band(league(7, 1), 1, end_rewards()) is None


class TestMedalEdges:
    def test_the_first_medal_in_the_tables_order_wins(self):
        data = GameData.parse(
            "test",
            {
                "seasonMedals": [
                    {"medalID": "3", "minHighscoreRank": "10"},
                    {"medalID": "1", "minHighscoreRank": "1"},
                    {"medalID": "7", "minHighscoreRank": "20"},
                ]
            },
        )

        assert (medal(1, data), medal(15, data), medal(25, data)) == (3, 7, 7)

    def test_without_a_wood_medal_a_rank_past_every_medal_earns_none(self):
        data = GameData.parse("test", {"seasonMedals": [{"medalID": "1", "minHighscoreRank": "1"}]})

        assert medal(2, data) is None
