"""Events look their rows up in the event minigame tables of items v790.06 (tests/data/event_tables.json)."""

import json
from pathlib import Path

import pytest

from empire_core.events.models import (
    EVENT_CLASSES,
    FortuneTellerEvent,
    GrandNobilityPrizeEvent,
    ImperialPatronageEvent,
    NobilityContestEvent,
    TravelingKnightsEvent,
    WheelOfFortuneEvent,
)
from empire_core.gamedata import (
    AffluenceWheelWinClassDef,
    ArtifactLeagueId,
    DonationTypeId,
    Event,
    GameData,
    PointEventTypeId,
    WheelOfFortuneWinClassDef,
)

ITEMS = json.loads((Path(__file__).parents[1] / "data" / "event_tables.json").read_text())
DATA = GameData.parse("790.06", ITEMS)


def event(event_id: int, entry: dict[str, object]) -> object:
    return EVENT_CLASSES[Event(event_id)].from_entry(event_id, entry, None, 0.0, {})


class TestFortuneTeller:
    @pytest.mark.parametrize(("tries", "reading"), [(1, 1), (14, 14), (15, 1), (0, None)])
    def test_the_reading_follows_the_tries(self, tries, reading):
        found = event(int(Event.FORTUNE_TELLER), {"FTDC": tries})
        assert isinstance(found, FortuneTellerEvent)
        row = found.reading(game_data=DATA)
        assert (None if row is None else row.class_id) == reading

    def test_the_reading_has_its_price(self):
        found = event(int(Event.FORTUNE_TELLER), {"FTDC": 2})
        assert isinstance(found, FortuneTellerEvent)
        row = found.reading(game_data=DATA)
        assert row is not None and row.cost_rubies == 300


class TestTravelingKnights:
    def test_the_league_names_its_artifact(self):
        found = event(int(Event.TRAVELING_KNIGHTS_19), {"ALID": 2, "PF": 3})
        assert isinstance(found, TravelingKnightsEvent)
        assert found.artifact_league_id == ArtifactLeagueId(2)
        league = found.artifact_league(game_data=DATA)
        artifact = found.artifact(game_data=DATA)
        assert league is not None and (league.min_level, league.part_price_rubies) == (30, 990)
        assert artifact is not None and (artifact.artifact_type, artifact.parts) == ("GrailReloaded", 11)

    def test_an_unknown_league_has_no_artifact(self):
        found = event(int(Event.TRAVELING_KNIGHTS_19), {"ALID": 99})
        assert isinstance(found, TravelingKnightsEvent)
        assert (found.artifact_league(game_data=DATA), found.artifact(game_data=DATA)) == (None, None)


class TestImperialPatronage:
    def test_the_settings_name_the_reward_steps(self):
        found = event(int(Event.IMPERIAL_PATRONAGE), {"DSI": 2})
        assert isinstance(found, ImperialPatronageEvent)
        steps = found.reward_steps(DonationTypeId(1), game_data=DATA)
        assert [step.donation_reward_id for step in steps] == list(range(21, 31))

    def test_without_settings_there_are_no_steps(self):
        found = event(int(Event.IMPERIAL_PATRONAGE), {})
        assert isinstance(found, ImperialPatronageEvent)
        assert found.reward_steps(DonationTypeId(1), game_data=DATA) == ()

    def test_settings_the_data_lacks_raise(self):
        found = event(int(Event.IMPERIAL_PATRONAGE), {"DSI": 99})
        assert isinstance(found, ImperialPatronageEvent)
        with pytest.raises(KeyError):
            found.reward_steps(DonationTypeId(1), game_data=DATA)


class TestPointEvents:
    def test_the_contest_finds_its_league_quest(self):
        found = event(int(Event.NOBILITY_CONTEST), {"PET": 1, "LID": 2, "SC": 2})
        assert isinstance(found, NobilityContestEvent)
        assert found.point_event_type == PointEventTypeId(1)
        quest = found.point_event_quest(game_data=DATA)
        assert quest.quest_id == 3
        assert quest.reward_points(found.point_scale)[1:] == tuple(
            2 * points for points in quest.points_for_rewards[1:]
        )

    def test_a_contest_without_a_quest_raises(self):
        found = event(int(Event.NOBILITY_CONTEST), {"PET": 999})
        assert isinstance(found, NobilityContestEvent)
        with pytest.raises(KeyError):
            found.point_event_quest(game_data=DATA)

    @pytest.mark.parametrize("wheel", [Event.WHEEL_OF_FORTUNE, Event.WHEEL_OF_UNIMAGINABLE_AFFLUENCE])
    def test_a_wheel_rewards_win_classes(self, wheel):
        found = event(int(wheel), {"PET": 1, "LID": 1, "SC": 2})
        assert isinstance(found, WheelOfFortuneEvent)
        classes = found.reward_win_classes(game_data=DATA)
        # LuckyWheelData and SaleDaysLuckyWheelData.getActivityRewardThresholds over items 790.06, run in node
        assert [row.win_class_id for row in classes] == [2, 4, 6]
        rows = (
            AffluenceWheelWinClassDef if wheel == Event.WHEEL_OF_UNIMAGINABLE_AFFLUENCE else WheelOfFortuneWinClassDef
        )
        assert all(isinstance(row, rows) for row in classes)

    def test_the_grand_nobility_prize_scores_each_upcoming_event(self):
        found = event(int(Event.GRAND_NOBILITY_PRIZE), {"LID": 1, "UE": [71, 72]})
        assert isinstance(found, GrandNobilityPrizeEvent)
        conditions = found.score_conditions(game_data=DATA)
        assert {Event.WAR_OF_THE_REALMS, Event(72)} <= set(conditions)

    def test_an_upcoming_event_without_conditions_raises(self):
        found = event(int(Event.GRAND_NOBILITY_PRIZE), {"LID": 1, "UE": [999]})
        assert isinstance(found, GrandNobilityPrizeEvent)
        with pytest.raises(KeyError):
            found.score_conditions(game_data=DATA)
