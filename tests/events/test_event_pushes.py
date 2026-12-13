"""The event pushes: sei and tei entries, see and tee ends."""

import pytest
from pydantic import ValidationError

from empire_core.attack import RagePointsResponse
from empire_core.events import (
    AllianceCampInfo,
    GachaFreeChestResponse,
    GrandTournamentQuestStatus,
    GrandTournamentQuestUpdate,
)
from empire_core.events.models import (
    EventEndedResponse,
    EventEntry,
    GetEventPointsResponse,
    SpecialEvent,
    SpecialEventsResponse,
    TriggerEventEndedResponse,
    TriggerEventsResponse,
)
from empire_core.gamedata import Event
from empire_core.protocol.models import parse_response


class TestEventEntries:
    def test_unknown_event_json_round_trips_without_changing_scalar_types(self):
        packet = {"EID": 987654, "values": [True, None, {"mixed": [1, "2", 3.5]}]}
        entry = EventEntry.model_validate({"event_id": packet["EID"], "entry": packet})
        event = SpecialEvent.from_entry(entry.event_id, entry.entry, None, 0, {})
        refreshed = SpecialEvent.from_entry(entry.event_id, {"extra": "x"}, event, 1, {})
        assert refreshed.raw["values"] == (True, None, {"mixed": (1, "2", 3.5)})
        assert refreshed.model_dump(mode="json")["raw"] == {**packet, "extra": "x"}
        assert SpecialEvent.model_validate_json(refreshed.model_dump_json()).raw == refreshed.raw

    def test_event_entries_reject_non_json_objects(self):
        with pytest.raises(ValidationError):
            EventEntry.model_validate({"event_id": 1, "entry": {"nested": [object()]}})

    def test_sei_entries_keep_the_entry_whole_and_read_the_id_through_int(self):
        # parse_SEI: int(a.EID); the entry goes whole to the event's parseData
        events = parse_response(
            "sei", {"E": [{"EID": "83", "RS": 60}, {"EID": 60.0, "RS": 5, "KL": 1}, {"RS": 60}, None]}
        )
        assert isinstance(events, SpecialEventsResponse)
        assert [(e.event_id, e.entry) for e in events.entries] == [
            (Event(83), {"EID": "83", "RS": 60}),
            (60, {"EID": 60.0, "RS": 5, "KL": 1}),
            (0, {"RS": 60}),
        ]

    @pytest.mark.parametrize("body", [{}, {"E": None}, {"E": "x"}])
    def test_no_entries(self, body):
        assert SpecialEventsResponse.model_validate(body).entries == ()

    def test_tei_entries_are_keyed_by_trid(self):
        events = TriggerEventsResponse.model_validate({"TE": [{"TRID": 612, "RS": 10}]})
        assert [(e.event_id, e.entry) for e in events.entries] == [(612, {"TRID": 612, "RS": 10})]


class TestEventEnds:
    @pytest.mark.parametrize(("value", "expected"), [(83, 83), (83.0, 83), ("83", None), (83.5, None), (True, None)])
    def test_a_see_names_its_event_as_sent(self, value, expected):
        # parse_SEE: _activeEvents.get(e.EID), no int(), so only a number finds the event
        assert EventEndedResponse.model_validate({"EID": value}).event_id == expected

    @pytest.mark.parametrize(("value", "expected"), [("612", 612), (0, None), (None, None), (-3, None), (7.9, 7)])
    def test_a_tee_reads_a_truthy_trid_through_int(self, value, expected):
        # parseTEE: int(e && e.TRID ? e.TRID : -1), removed when 0 or above
        assert TriggerEventEndedResponse.model_validate({"TRID": value}).event_id == expected
        assert TriggerEventEndedResponse.model_validate({}).event_id is None

    @pytest.mark.parametrize(
        ("model", "body"),
        [
            (RagePointsResponse, {}),
            (AllianceCampInfo, {"ACID": 11}),
            (GachaFreeChestResponse, {}),
            (GrandTournamentQuestStatus, {"AQS": []}),
            (GrandTournamentQuestUpdate, {"AQS": []}),
            (GetEventPointsResponse, {}),
        ],
    )
    def test_a_push_names_its_event_as_sent(self, model, body):
        # getActiveEventByEventId (split.js 696557) is a Map.get: 72.0 finds event 72, "72" finds none
        assert model.model_validate({**body, "EID": 72.0}).event_id is Event.NOMAD_INVASION_72
        for value in ("72", 72.5, True, None, float("inf"), float("nan")):
            with pytest.raises(ValidationError):
                model.model_validate({**body, "EID": value})
