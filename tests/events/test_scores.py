"""Tests for client.events.scores.get and the scoreboard lookup."""

from __future__ import annotations

from typing import Any

import pytest

from empire_core.enums import RankingType
from empire_core.events import EVENT_SCOREBOARDS, EventScore, EventScores
from empire_core.exceptions import CommandError, EventNotRunningError, ReplyMismatchError
from empire_core.gamedata.ids import Event
from empire_core.state import events as event_state
from empire_core.state.manager import GameState
from tests.service_helpers import conn, make_client, xt_packet


def _running(script: dict[str, Any] | None = None, *entries: dict[str, Any]):
    # Every entry runs for an hour, and Berimond is unlocked, unless the test says otherwise
    client = make_client(script, state=GameState())  # type: ignore[arg-type]
    client._on_packet(xt_packet("sei", {"E": [{"RS": 3600, "UL": 1, **entry} for entry in entries]}))
    return client


def _owner(oid: int, name: str, aid: int = 0, alliance: str = "") -> dict[str, Any]:
    return {"OID": oid, "N": name, "L": 70, "AID": aid, "AN": alliance}


class TestScoreboards:
    def test_the_boards_are_the_dialogs_lists(self):
        assert EVENT_SCOREBOARDS[Event.BATTLE_FOR_BERIMOND].player_lists == (RankingType.BATTLE_FOR_BERIMOND,)
        alien = EVENT_SCOREBOARDS[Event.WAR_OF_THE_REALMS]
        assert alien.alliance_list is RankingType.WAR_OF_THE_REALMS_ALLIANCE
        assert EVENT_SCOREBOARDS[Event.NOMAD_INVASION_72].player_lists == ()
        assert EVENT_SCOREBOARDS[Event.BERIMOND_INVASION].lists == (
            RankingType.BERIMOND_INVASION_PLAYER_URSIDAE,
            RankingType.BERIMOND_INVASION_PLAYER_GERBRANDT,
            RankingType.BERIMOND_INVASION_ALLIANCE,
        )

    def test_only_the_grand_nobility_prize_and_donation_events_are_leaderboards(self):
        leaderboards = {e for e, board in EVENT_SCOREBOARDS.items() if board.is_leaderboard}
        assert leaderboards == {Event.GRAND_NOBILITY_PRIZE, Event.IMPERIAL_PATRONAGE}

    def test_every_event_has_a_board_and_a_source(self):
        assert all(board.lists and board.source for board in EVENT_SCOREBOARDS.values())

    def test_the_keys_are_the_client_event_ids(self):
        ids = {int(e) for e in EVENT_SCOREBOARDS}
        assert ids == {3, 60, 62, 71, 72, 80, 83, 85, 103, 123}

    def test_the_accessor(self):
        client = make_client()

        assert client.events.scores.scoreboard(Event.SAMURAI_INVASION).alliance_list is RankingType.SAMURAI_ALLIANCE
        with pytest.raises(ValueError, match="no scoreboard; these do: Event.BATTLE_FOR_BERIMOND, "):
            client.events.scores.scoreboard(Event.WHEEL_OF_FORTUNE)

    def test_the_lookup_loads_only_the_event_ids(self):
        import subprocess
        import sys

        code = (
            "import sys, empire_core.events as e\n"
            "assert e.EVENT_SCOREBOARDS\n"
            "assert 'empire_core.gamedata.ids.events' in sys.modules\n"
            "assert 'empire_core.gamedata.ids.units' not in sys.modules\n"
        )
        subprocess.run([sys.executable, "-c", code], check=True)


class TestHighscoreBoards:
    def test_your_own_page_in_your_league_by_default(self):
        reply = {"LT": 30, "LID": 2, "LR": 640, "L": [[11, 900, _owner(5, "Someone", 3, "Allies")]]}
        client = _running({"hgh": xt_packet("hgh", reply)}, {"EID": 3, "LID": 2})

        scores = client.events.scores.get(Event.BATTLE_FOR_BERIMOND)

        assert conn(client).request_payloads == [("hgh", {"LT": 30, "LID": 2, "SV": "-1"})]
        assert (scores.event, scores.list_type, scores.league_id, scores.total) == (
            Event.BATTLE_FOR_BERIMOND,
            RankingType.BATTLE_FOR_BERIMOND,
            2,
            640,
        )
        assert scores.scores == [
            EventScore(
                rank=11, points=900, name="Someone", player_id=5, alliance_id=3, alliance_name="Allies", level=70
            )
        ]

    def test_the_top_and_a_name(self):
        client = _running({"hgh": [xt_packet("hgh", {"L": []}), xt_packet("hgh", {"L": []})]}, {"EID": 60, "LID": 4})

        client.events.scores.get(Event.NOBILITY_CONTEST, rank=1)
        client.events.scores.get(Event.NOBILITY_CONTEST, name="Someone")

        assert conn(client).request_payloads == [
            ("hgh", {"LT": 40, "LID": 4, "SV": "1"}),
            ("hgh", {"LT": 40, "LID": 4, "SV": "Someone"}),
        ]

    def test_league_one_when_the_sei_gave_none(self):
        # AScoreEventVO starts at _leagueID=1
        client = _running({"hgh": xt_packet("hgh", {"L": []})}, {"EID": 62})

        client.events.scores.get(Event.MARAUDERS_CONTEST)

        assert conn(client).request_payloads == [("hgh", {"LT": 41, "LID": 1, "SV": "-1"})]

    def test_another_league(self):
        client = _running({"hgh": xt_packet("hgh", {"L": []})}, {"EID": 3, "LID": 2})

        client.events.scores.get(Event.BATTLE_FOR_BERIMOND, league_id=4, rank=1)

        assert conn(client).request_payloads == [("hgh", {"LT": 30, "LID": 4, "SV": "1"})]

    def test_an_invasion_board_takes_its_league_from_its_part(self):
        # AAlienInvasionEventVO.parseData: the player board from SP, the alliance board from A
        entry = {"EID": 71, "LID": 9, "SP": {"LID": 3}, "A": {"LID": 5}}
        client = _running({"hgh": [xt_packet("hgh", {"L": []}), xt_packet("hgh", {"L": []})]}, entry)

        client.events.scores.get(Event.WAR_OF_THE_REALMS)
        client.events.scores.get(Event.WAR_OF_THE_REALMS, alliance=True)

        assert conn(client).request_payloads == [
            ("hgh", {"LT": 44, "LID": 3, "SV": "-1"}),
            ("hgh", {"LT": 45, "LID": 5, "SV": "-1"}),
        ]

    def test_alliance_rows(self):
        reply = {"LT": 47, "LID": 1, "LR": 12, "L": [[1, 5000, [77, "Allies", 40, 123]], [2, 10, [78, 12345, 3, 0]]]}
        client = _running({"hgh": xt_packet("hgh", reply)}, {"EID": 72, "A": {"LID": 1}})

        scores = client.events.scores.get(Event.NOMAD_INVASION_72, alliance=True)

        assert scores.scores == [
            EventScore(rank=1, points=5000, name="Allies", alliance_id=77, alliance_name="Allies", member_count=40),
            EventScore(rank=2, points=10, name="12345", alliance_id=78, alliance_name="12345", member_count=3),
        ]

    def test_berimond_invasion_needs_a_faction(self):
        client = _running({"hgh": xt_packet("hgh", {"L": []})}, {"EID": 85, "FB": {"LID": 2}, "FR": {"LID": 3}})

        with pytest.raises(
            ValueError, match="BERIMOND_INVASION_PLAYER_URSIDAE or RankingType.BERIMOND_INVASION_PLAYER_GERBRANDT"
        ):
            client.events.scores.get(Event.BERIMOND_INVASION)
        client.events.scores.get(Event.BERIMOND_INVASION, list_type=RankingType.BERIMOND_INVASION_PLAYER_GERBRANDT)

        assert conn(client).request_payloads == [("hgh", {"LT": 55, "LID": 3, "SV": "-1"})]

    def test_rows_that_cannot_be_read_are_skipped(self):
        reply = {"L": [None, [3, 20, None], [4]], "LID": 0}
        client = _running({"hgh": xt_packet("hgh", reply)}, {"EID": 60})

        scores = client.events.scores.get(Event.NOBILITY_CONTEST)

        assert scores.league_id is None
        assert [(s.rank, s.points, s.name, s.player_id) for s in scores.scores] == [(3, 20, "", 0), (4, 0, "", 0)]


class TestLeaderboards:
    def test_your_own_page(self):
        reply = {"LT": 53, "LID": 3, "T": 900, "L": [{"R": 41, "S": 1200, "P": "Someone", "A": "Allies", "I": 7}]}
        client = _running({"llsw": xt_packet("llsw", reply)}, {"EID": 83, "LID": 3})

        scores = client.events.scores.get(Event.GRAND_NOBILITY_PRIZE, page_size=8)

        assert conn(client).request_payloads == [("llsw", {"LT": 53, "LID": 3, "M": 8, "SI": ""})]
        assert (scores.league_id, scores.total) == (3, 900)
        expected = EventScore(rank=41, points=1200, name="Someone", alliance_name="Allies", instance_id=7)
        assert scores.scores == [expected]

    def test_a_page_from_a_rank(self):
        client = _running({"llsp": xt_packet("llsp", {"LT": 53, "L": [], "T": 0})}, {"EID": 83, "LID": 2})

        client.events.scores.get(Event.GRAND_NOBILITY_PRIZE, rank=1)

        assert conn(client).request_payloads == [("llsp", {"LT": 53, "LID": 2, "M": 10, "R": 1})]

    def test_the_donation_board_has_no_league(self):
        client = _running({"llsw": xt_packet("llsw", {"LT": 79, "L": [], "T": 0})}, {"EID": 123, "LID": 5})

        client.events.scores.get(Event.IMPERIAL_PATRONAGE)

        assert conn(client).request_payloads == [("llsw", {"LT": 79, "LID": -1, "M": 10, "SI": ""})]

    def test_a_name_pages_to_its_first_hit(self):
        script = {
            "slse": xt_packet("slse", {"LT": 53, "L": [{"LID": 2, "L": []}, {"LID": 4, "L": ["977", "978"]}]}),
            "llsw": xt_packet("llsw", {"LT": 53, "LID": 4, "L": [], "T": 50}),
        }
        client = _running(script, {"EID": 83, "LID": 3})

        scores = client.events.scores.get(Event.GRAND_NOBILITY_PRIZE, name="Someone")

        assert conn(client).request_payloads == [
            ("slse", {"LT": 53, "SV": "Someone"}),
            ("llsw", {"LT": 53, "LID": 4, "M": 10, "SI": "977"}),
        ]
        assert scores.league_id == 4

    def test_a_name_with_no_hit_is_an_empty_page(self):
        client = _running({"slse": xt_packet("slse", {"LT": 53, "L": []})}, {"EID": 83})

        scores = client.events.scores.get(Event.GRAND_NOBILITY_PRIZE, name="Nobody")

        assert scores == EventScores(
            event=Event.GRAND_NOBILITY_PRIZE, list_type=RankingType.GRAND_NOBILITY_PRIZE, league_id=None
        )
        assert [c for c, _ in conn(client).request_payloads] == ["slse"]


class TestRefusals:
    def test_an_event_that_is_not_running(self):
        client = _running(None, {"EID": 60})

        with pytest.raises(EventNotRunningError) as caught:
            client.events.scores.get(Event.BATTLE_FOR_BERIMOND)

        assert caught.value.event_id == 3
        assert conn(client).request_payloads == []

    def test_an_event_a_see_ended(self):
        client = _running(None, {"EID": 3, "LID": 1})
        client._on_packet(xt_packet("see", {"EID": 3}))

        with pytest.raises(EventNotRunningError):
            client.events.scores.get(Event.BATTLE_FOR_BERIMOND)

    def test_a_board_the_event_does_not_have(self):
        client = _running(None, {"EID": 72}, {"EID": 3})

        with pytest.raises(ValueError, match="no player board"):
            client.events.scores.get(Event.NOMAD_INVASION_72)
        with pytest.raises(ValueError, match="no alliance board"):
            client.events.scores.get(Event.BATTLE_FOR_BERIMOND, alliance=True)
        with pytest.raises(ValueError, match="no board"):
            client.events.scores.get(Event.BATTLE_FOR_BERIMOND, list_type=RankingType.NOBILITY_CONTEST)

    def test_rank_and_name_together(self):
        client = _running(None, {"EID": 3})

        with pytest.raises(ValueError, match="not both"):
            client.events.scores.get(Event.BATTLE_FOR_BERIMOND, rank=1, name="x")
        with pytest.raises(ValueError, match="empty"):
            client.events.scores.get(Event.BATTLE_FOR_BERIMOND, name="")

    def test_a_server_refusal_raises(self):
        client = _running({"llsw": xt_packet("llsw", {}, error_code=145)}, {"EID": 83})

        with pytest.raises(CommandError):
            client.events.scores.get(Event.GRAND_NOBILITY_PRIZE)


class TestRunningScoreEvents:
    def test_only_events_with_a_board_in_sei_order(self):
        client = _running(None, {"EID": 85}, {"EID": 7}, {"EID": 3})

        assert client.events.scores.running == [Event.BERIMOND_INVASION, Event.BATTLE_FOR_BERIMOND]


class TestClientDivergencesFixed:
    def test_another_league_opens_on_its_top(self):
        # CastleGenericHighscoreDialog.scrollLeagueUp: "-1" only in your own league
        hgh = [xt_packet("hgh", {"L": []}), xt_packet("hgh", {"L": []})]
        client = _running({"hgh": hgh}, {"EID": 60, "LID": 2})

        client.events.scores.get(Event.NOBILITY_CONTEST, league_id=3)
        client.events.scores.get(Event.NOBILITY_CONTEST, league_id=2)

        assert conn(client).request_payloads == [
            ("hgh", {"LT": 40, "LID": 3, "SV": "1"}),
            ("hgh", {"LT": 40, "LID": 2, "SV": "-1"}),
        ]

    def test_a_locked_berimond_opens_on_the_top_of_league_one(self):
        # FactionRankingComponent.generateProperties: isLocked?1:ownLeagueID, isLocked?1:-1
        client = _running({"hgh": xt_packet("hgh", {"L": []})}, {"EID": 3, "LID": 3, "UL": 0})

        client.events.scores.get(Event.BATTLE_FOR_BERIMOND)

        assert conn(client).request_payloads == [("hgh", {"LT": 30, "LID": 1, "SV": "1"})]

    def test_a_reply_for_another_board_of_the_event_is_read_as_that_board(self):
        reply = {"LT": 45, "LID": 1, "L": [[1, 50, [77, "Allies", 9, 0]]]}
        client = _running({"hgh": xt_packet("hgh", reply)}, {"EID": 71})

        scores = client.events.scores.get(Event.WAR_OF_THE_REALMS)

        assert scores.list_type is RankingType.WAR_OF_THE_REALMS_ALLIANCE
        assert (scores.scores[0].alliance_id, scores.scores[0].member_count) == (77, 9)

    def test_a_reply_for_another_list_is_refused(self):
        # An alliance search's reply (LT 11) taken by an event request
        reply = {"LT": 11, "LID": 6, "SV": "x", "L": [[1, 900, [77, "Allies", 40, 0]]]}
        client = _running({"hgh": xt_packet("hgh", reply)}, {"EID": 60})

        with pytest.raises(ReplyMismatchError) as caught:
            client.events.scores.get(Event.NOBILITY_CONTEST)

        assert (caught.value.expected, caught.value.received) == (40, 11)

    def test_an_event_whose_time_ran_out_is_not_running(self, monkeypatch):
        # CastleSpecialEventData.executeUpdateForEvents removes it at remainingEventTimeInSeconds<=0
        now = [1000.0]
        monkeypatch.setattr(event_state, "_clock", lambda: now[0])
        client = _running(None, {"EID": 3, "RS": 60, "LID": 2}, {"EID": 60, "RS": 600})

        now[0] += 61

        assert list(client.state.get_events()) == [60]
        assert client.events.scores.running == [Event.NOBILITY_CONTEST]
        with pytest.raises(EventNotRunningError):
            client.events.scores.league_id(3)
        with pytest.raises(EventNotRunningError):
            client.events.scores.get(Event.BATTLE_FOR_BERIMOND)

    def test_an_event_never_given_an_end_has_ended(self):
        # ASpecialEventVO starts at _endTimestamp=0
        client = make_client(state=GameState())  # type: ignore[arg-type]
        client._on_packet(xt_packet("sei", {"E": [{"EID": 3}]}))

        assert list(client.state.get_events()) == []

    def test_the_parts_are_rebuilt_at_league_one(self):
        client = _running(None, {"EID": 80, "SP": {"LID": 4}, "A": {"LID": 2}}, {"EID": 71, "SP": {"LID": 4}})
        client._on_packet(xt_packet("sei", {"E": [{"EID": 80, "RS": 60, "SP": {}}, {"EID": 71, "RS": 60, "A": {}}]}))

        parts = ((80, "SP"), (80, "A"), (71, "SP"), (71, "A"))
        leagues = [client.events.scores.league_id(e, part) for e, part in parts]

        # SamuraiInvasionEventVO rebuilds every part; AAlienInvasionEventVO only the parts sent
        assert leagues == [1, 1, 4, 1]

    def test_a_see_forgets_the_leagues_and_a_re_added_event_starts_over(self):
        client = _running(None, {"EID": 71, "LID": 3, "SP": {"LID": 4}})
        client._on_packet(xt_packet("see", {"EID": 71}))
        client._on_packet(xt_packet("sei", {"E": [{"EID": 71, "RS": 60}]}))

        assert (client.events.scores.league_id(71), client.events.scores.league_id(71, "SP")) == (1, 1)
        assert client.state.get_event(71).parts == {}

    def test_rank_starts_at_one(self):
        client = _running(None, {"EID": 3})

        with pytest.raises(ValueError, match="rank starts at 1"):
            client.events.scores.get(Event.BATTLE_FOR_BERIMOND, rank=0)

    def test_alliance_with_a_player_board_is_refused(self):
        client = _running(None, {"EID": 85})

        with pytest.raises(ValueError, match="not BERIMOND_INVASION's alliance board"):
            client.events.scores.get(
                Event.BERIMOND_INVASION, alliance=True, list_type=RankingType.BERIMOND_INVASION_PLAYER_URSIDAE
            )

    def test_an_event_without_a_board(self):
        client = _running(None, {"EID": 15})

        with pytest.raises(ValueError, match="no scoreboard"):
            client.events.scores.get(Event.WHEEL_OF_FORTUNE)
