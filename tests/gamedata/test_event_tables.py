"""The event minigame and scaling tables of items v790.06 (tests/data/event_tables.json), every row against the client's
own parsers and lookups run in node (tests/data/event_tables_client.json).

The fixture holds each table whole, trimmed to the columns the client reads, except ``lootBoxTombolas``: of its 8685
rows only those of the tombolas a mystery box names.
"""

import json
import math
from pathlib import Path

import pytest

from empire_core.enums import Kingdom, LootBoxRewardCategory, MysteryBoxKey, WearerType
from empire_core.gamedata import (
    AffluenceWheelWinClassId,
    ArtifactLeagueId,
    CollectorEventOptionId,
    DisassemblingTombolaId,
    DonationRewardSetId,
    DonationTypeId,
    EventDifficultyId,
    EventSkinId,
    FortuneTellerClassId,
    GameData,
    PointEventQuestDef,
    PointEventQuestId,
    PointEventTypeId,
    ScoreCondition,
    WheelOfFortuneWinClassId,
)
from empire_core.gamedata.ids import Effect, Event, LootBox

DATA_DIR = Path(__file__).parents[1] / "data"
ITEMS = json.loads((DATA_DIR / "event_tables.json").read_text())
CLIENT = json.loads((DATA_DIR / "event_tables_client.json").read_text())


@pytest.fixture(scope="module")
def data() -> GameData:
    return GameData.parse("790.06", ITEMS)


def parse(**tables: object) -> GameData:
    return GameData.parse("test", {**ITEMS, **tables})


def conditions(rows: tuple[ScoreCondition, ...]) -> list[list[object]]:
    return [[row.points, row.name, row.amount, row.target] for row in rows]


TABLES = {
    "event_difficulty_scalings": "eventAutoScalings",
    "event_difficulty_effects": "eventAutoScalingLordEffects",
    "event_skins": "eventSkins",
    "fortune_teller_classes": "fortuneTellerClasses",
    "affluence_wheel_win_classes": "saleDaysLuckyWheelClasses",
    "affluence_wheel_reward_sets": "saleDaysLuckyWheelRewardSets",
    "collector_event_options": "collectorEventOptions",
    "collector_event_rewards": "collectorEventRewards",
    "donation_types": "donationTypes",
    "donation_rewards": "donationRewards",
    "artifacts": "artifacts",
    "artifact_leagues": "artifactsLeagues",
    "point_event_types": "pointeventtypes",
    "point_event_quests": "pointeventquests",
    "grand_nobility_prize_quests": "longtermpointeventquests",
    "loot_box_tombolas": "lootBoxTombolas",
    "loot_box_key_tombolas": "lootBoxKeyTombolas",
    "disassembling_tombolas": "constructionItemDisassemblingTombolas",
}


@pytest.mark.parametrize(("attribute", "table"), TABLES.items())
def test_every_row_reads(data, attribute, table):
    assert len(getattr(data, attribute)) == len(ITEMS[table])


class TestDifficultyScaling:
    def test_every_scaling(self, data):
        rows = [
            [row.difficulty_id, row.npc_defense_score_multiplier] for row in data.event_difficulty_scalings.values()
        ]
        assert rows == CLIENT["scalings"]

    def test_every_difficulty_effect(self, data):
        expected = dict(CLIENT["difficulty_effects"])
        assert {
            difficulty: [
                [
                    row.effect_row_id,
                    row.difficulty_id,
                    row.effect_group,
                    row.effect_id,
                    row.min_value,
                    row.max_value,
                    row.wearer,
                ]
                for row in data.difficulty_effects(EventDifficultyId(difficulty))
            ]
            for difficulty in expected
        } == {int(key): value for key, value in expected.items()}

    def test_an_effect_is_typed(self, data):
        effect = data.difficulty_effects(EventDifficultyId(1))[0]
        assert (effect.effect_id, effect.wearer) == (Effect.DIFFICULTY_SCALING_WALL_BONUS, WearerType.CASTELLAN)

    def test_a_difficulty_without_effects_has_none(self, data):
        assert data.difficulty_effects(EventDifficultyId(999)) == ()

    def test_missing_columns_read_as_the_client_defaults(self):
        effect = parse(eventAutoScalingLordEffects=[{"eventAutoScalingLordEffectID": "5"}]).event_difficulty_effects[5]
        assert (effect.difficulty_id, effect.effect_group, effect.effect_id, effect.wearer) == (0, "0", 0, 0)


class TestEventSkins:
    def test_every_skin(self, data):
        rows = [
            [row.skin_id, list(row.kingdoms), row.skin, row.has_castle_skin, row.has_world_map_skin]
            for row in data.event_skins.values()
        ]
        assert rows == CLIENT["skins"]

    @pytest.mark.parametrize(("value", "expected"), [("0", False), ("1", True), ("true", True), ("", False)])
    def test_any_flag_but_zero_is_true(self, value, expected):
        skin = parse(eventSkins=[{"eventSkinID": "1", "hasIsoSkin": value}]).event_skins[EventSkinId(1)]
        assert skin.has_castle_skin is expected

    def test_kingdoms_default_to_the_main_one(self):
        skin = parse(eventSkins=[{"eventSkinID": "1", "kIDs": "2,x"}, {"eventSkinID": "2"}]).event_skins
        assert (skin[EventSkinId(1)].kingdoms, skin[EventSkinId(2)].kingdoms) == ((Kingdom.ICE, None), (Kingdom.GREEN,))


class TestFortuneTeller:
    def test_every_class(self, data):
        rows = [
            [row.class_id, list(row.reward_ids), row.cost_rubies, row.top_reward_id]
            for row in data.fortune_teller_classes.values()
        ]
        assert rows == CLIENT["fortune_teller"]

    def test_the_classes_count_the_tries(self, data):
        assert data.fortune_teller_classes[FortuneTellerClassId(14)].cost_rubies > 0


class TestAffluenceWheel:
    def test_every_win_class(self, data):
        rows = [
            [
                row.win_class_id,
                row.spins_to_next_class,
                row.rubies_per_skipped_spin,
                list(row.preview_reward_ids),
                row.is_activity_reward_threshold,
            ]
            for row in data.affluence_wheel_win_classes.values()
        ]
        assert rows == CLIENT["affluence_win_classes"]

    def test_every_reward_set(self, data):
        rows = [[row.reward_set_id, list(row.reward_ids)] for row in data.affluence_wheel_reward_sets.values()]
        assert rows == CLIENT["affluence_reward_sets"]

    def test_only_reward_ids_above_zero_count(self):
        rows = [{"saleDaysLuckyWheelRewardSetID": "1", "rewardIDs": "5,0,-2,x,7"}]
        assert parse(saleDaysLuckyWheelRewardSets=rows).affluence_wheel_reward_sets[1].reward_ids == (5, 7)

    def test_a_threshold_column_of_zero_still_counts(self):
        rows = [{"saleDaysLuckyWheelClassID": "1", "activityRewardThreshold": "0"}, {"saleDaysLuckyWheelClassID": "2"}]
        classes = parse(saleDaysLuckyWheelClasses=rows).affluence_wheel_win_classes
        assert [classes[AffluenceWheelWinClassId(i)].is_activity_reward_threshold for i in (1, 2)] == [True, False]


class TestWheelOfFortune:
    def test_the_threshold_classes(self, data):
        classes = data.wheel_of_fortune_win_classes
        assert [row.win_class_id for row in classes.values() if row.is_activity_reward_threshold] == [2, 4, 6]

    def test_previews_keep_reward_ids_above_zero(self):
        rows = [{"luckyWheelClassID": "1", "normalPreview": "5,0,x", "hardcorePreview": "770,-1,"}]
        win_class = parse(luckywheelclasses=rows).wheel_of_fortune_win_classes[WheelOfFortuneWinClassId(1)]
        assert (win_class.preview_reward_ids, win_class.pro_mode_preview_reward_ids) == ((5,), (770,))


class TestCollectorEvent:
    def test_every_option_and_its_steps(self, data):
        rows = [
            [
                row.option_id,
                row.currency_id,
                row.key_currency_id,
                row.key_boost,
                row.key_limit,
                row.key_package_id,
                row.base_boost,
                row.start_currency_amount,
                row.daily_currency_increase,
                row.skin_name,
                row.color,
                [
                    [step.reward_row_id, step.min_currency_amount, step.reward_id]
                    for step in data.collector_event_reward_steps(row.option_id)
                ],
            ]
            for row in data.collector_event_options.values()
        ]
        assert rows == CLIENT["collector_options"]

    def test_missing_columns_read_as_the_client_defaults(self):
        option = parse(collectorEventOptions=[{"collectorEventOptionID": "1"}]).collector_event_options[1]
        assert (option.skin_name, option.color, option.currency_id) == ("Default", 0xFF88FF, 0)

    @pytest.mark.parametrize(("value", "expected"), [(181818, 0x181818), ("1E190D", 0x1E190D), (0, 0xFF88FF)])
    def test_a_colour_reads_as_hex(self, value, expected):
        option = parse(collectorEventOptions=[{"collectorEventOptionID": "1", "collectorEventColor": value}])
        assert option.collector_event_options[1].color == expected

    def test_a_colour_that_is_no_hex_number_is_none(self):
        option = parse(collectorEventOptions=[{"collectorEventOptionID": "1", "collectorEventColor": "zz"}])
        assert option.collector_event_options[1].color is None

    def test_every_step_is_kept(self):
        rows = [
            {"collectorEventRewardsID": "1", "eventOptionID": "1", "minCurrencyAmount": "20"},
            {"collectorEventRewardsID": "1", "eventOptionID": "1", "minCurrencyAmount": "10"},
            {"eventOptionID": "1", "minCurrencyAmount": "30"},
        ]
        data = parse(collectorEventOptions=[{"collectorEventOptionID": "1"}], collectorEventRewards=rows)
        steps = data.collector_event_reward_steps(CollectorEventOptionId(1))
        assert [(step.reward_row_id, step.min_currency_amount) for step in steps] == [(1, 10), (1, 20), (0, 30)]

    def test_steps_of_a_missing_run_raise(self):
        data = parse(
            collectorEventOptions=[], collectorEventRewards=[{"collectorEventRewardsID": "1", "eventOptionID": "1"}]
        )
        with pytest.raises(KeyError):
            data.collector_event_reward_steps(CollectorEventOptionId(1))


class TestDonations:
    def test_every_type(self, data):
        assert [[row.donation_type_id, row.name] for row in data.donation_types.values()] == CLIENT["donation_types"]

    def test_every_reward(self, data):
        rows = [
            [row.donation_reward_id, row.reward_set_id, row.donation_type_id, row.min_points, row.reward_id]
            for row in data.donation_rewards.values()
        ]
        assert rows == CLIENT["donation_rewards"]

    def test_every_reward_set_and_type(self, data):
        rows = [
            [
                reward_set,
                donation_type,
                [row.donation_reward_id for row in data.donation_reward_steps(reward_set, donation_type)],
            ]
            for reward_set, donation_type, _ in CLIENT["donation_reward_lists"]
        ]
        assert rows == CLIENT["donation_reward_lists"]

    def test_a_missing_column_is_minus_one_and_no_number_is_zero(self):
        reward = parse(donationRewards=[{"donationRewardID": "1", "minPoints": "x"}]).donation_rewards[1]
        assert (reward.reward_set_id, reward.donation_type_id, reward.min_points) == (-1, -1, 0)

    def test_settings_name_their_reward_set(self, data):
        setting = data.donation_settings[3]
        assert setting.reward_set_id == DonationRewardSetId(3)
        assert data.donation_reward_steps(setting.reward_set_id, DonationTypeId(1))


class TestArtifacts:
    def test_every_league_and_its_artifact(self, data):
        rows = []
        for league in data.artifact_leagues.values():
            artifact = data.artifacts.get(league.artifact_id) if league.artifact_id is not None else None
            rows.append(
                [
                    league.league_id,
                    league.min_level,
                    league.max_level,
                    league.part_price_rubies,
                    list(league.reward_ids),
                    league.artifact_id,
                    None if artifact is None else artifact.artifact_type,
                    None if artifact is None else artifact.parts,
                ]
            )
        assert rows == CLIENT["artifact_leagues"]

    def test_unreadable_columns_are_none(self):
        league = parse(artifactsLeagues=[{"artifactsLeagueID": "1", "minLevel": "x"}]).artifact_leagues
        row = league[ArtifactLeagueId(1)]
        assert (row.min_level, row.max_level, row.part_price_rubies, row.artifact_id) == (None, None, None, None)


class TestPointEvents:
    def test_every_type(self, data):
        rows = [[row.point_event_type_id, list(row.quest_ids)] for row in data.point_event_types.values()]
        assert rows == CLIENT["point_event_types"]

    def test_every_type_league_and_sub_type(self, data):
        for point_event_type, league, sub_type, expected in CLIENT["point_event_quests"]:
            if not isinstance(expected, dict):
                with pytest.raises(KeyError):
                    data.point_event_quest(PointEventTypeId(point_event_type), league, sub_type)
                continue
            quest = data.point_event_quest(PointEventTypeId(point_event_type), league, sub_type)
            assert {
                "quest": quest.quest_id,
                "kingdom": quest.kingdom,
                "conditions": conditions(quest.conditions),
                "topX": list(quest.top_x),
                "thresholds": list(quest.reward_points(2)),
                "disableRanking": quest.has_hidden_ranking,
            } == expected

    def test_a_quest_whose_points_and_conditions_differ_is_left_out(self):
        rows = [
            {"pointEventQuestID": "1", "conditions": "a+1#b+2", "pointsPerTier": "1"},
            {"pointEventQuestID": "2", "conditions": "a+1", "pointsPerTier": "1"},
        ]
        assert [quest.quest_id for quest in parse(pointeventquests=rows).point_event_quests] == [PointEventQuestId(2)]

    @staticmethod
    def quests(*rows: dict[str, str]) -> GameData:
        quests = [{"conditions": "a+1", "pointsPerTier": "1", **row} for row in rows]
        return parse(pointeventtypes=[{"pointEventTypeID": "1", "pointEventQuestIDs": "1,2"}], pointeventquests=quests)

    def test_rows_sharing_an_id_are_tried_in_order(self):
        data = self.quests(
            {"pointEventQuestID": "1", "leaguetypeID": "1", "kID": "1"},
            {"pointEventQuestID": "1", "leaguetypeID": "2", "kID": "2"},
            {"pointEventQuestID": "1", "leaguetypeID": "2", "kID": "3"},
        )
        assert [data.point_event_quest(PointEventTypeId(1), league).kingdom for league in (1, 2)] == [1, 2]

    def test_the_type_order_comes_before_the_row_order(self):
        data = self.quests(
            {"pointEventQuestID": "2", "leaguetypeID": "1", "kID": "2"},
            {"pointEventQuestID": "1", "leaguetypeID": "1", "kID": "1"},
        )
        assert data.point_event_quest(PointEventTypeId(1), 1).quest_id == 1

    def test_an_unreadable_sub_type_fits_no_lookup(self):
        data = self.quests({"pointEventQuestID": "1", "leaguetypeID": "1", "subType": "x"})
        assert data.point_event_quests[0].sub_type is None
        with pytest.raises(KeyError):
            data.point_event_quest(PointEventTypeId(1), 1, 0)

    def test_a_missing_sub_type_is_zero(self):
        data = self.quests({"pointEventQuestID": "1", "leaguetypeID": "1"})
        assert data.point_event_quest(PointEventTypeId(1), 1).sub_type == 0

    def test_a_condition_without_parts_reads_as_the_client_does(self):
        quest = PointEventQuestDef.model_validate({"pointEventQuestID": "1", "pointsPerTier": "x"})
        assert conditions(quest.conditions) == [[None, "", 0, -1]]

    @pytest.mark.parametrize(("value", "expected"), [("0", False), ("1", True), ("x", True), ("", False)])
    def test_a_hidden_ranking_is_anything_but_zero(self, value, expected):
        quest = PointEventQuestDef.model_validate(
            {"pointEventQuestID": "1", "conditions": "a+1", "pointsPerTier": "1", "hasInvisibleRanking": value}
        )
        assert quest.has_hidden_ranking is expected


class TestGrandNobilityPrize:
    def test_every_league(self, data):
        rows = [
            [
                league,
                [[event, conditions(found)] for event, found in data.grand_nobility_prize_conditions(league).items()],
            ]
            for league, _ in CLIENT["grand_nobility_prize"]
        ]
        assert rows == CLIENT["grand_nobility_prize"]

    def test_events_are_typed(self, data):
        assert Event.WAR_OF_THE_REALMS in data.grand_nobility_prize_conditions(1)

    def test_every_row_of_the_league_counts_whatever_its_id(self):
        rows = [
            {
                "pointEventQuestID": "1",
                "leaguetypeID": "1",
                "subEventID": "71",
                "conditions": "a+1",
                "pointsPerTier": "1",
            },
            {
                "pointEventQuestID": "1",
                "leaguetypeID": "2",
                "subEventID": "71",
                "conditions": "b+1",
                "pointsPerTier": "2",
            },
            {"leaguetypeID": "1", "subEventID": "72", "conditions": "c+1", "pointsPerTier": "3"},
        ]
        data = parse(longtermpointeventquests=rows)
        assert {event: conditions(found) for event, found in data.grand_nobility_prize_conditions(1).items()} == {
            71: [[1, "a", 1, -1]],
            72: [[3, "c", 1, -1]],
        }
        assert conditions(data.grand_nobility_prize_conditions(2)[Event(71)]) == [[2, "b", 1, -1]]


def test_the_listed_tables_survive_the_cache(data, tmp_path):
    data._write_cache(tmp_path / "cache.json")

    again = GameData._read_cache(tmp_path / "cache.json", data.version)

    assert again is not None
    assert again.collector_event_rewards == data.collector_event_rewards
    assert again.point_event_quests == data.point_event_quests
    assert again.grand_nobility_prize_quests == data.grand_nobility_prize_quests


class TestLootBoxes:
    def test_every_draw(self, data):
        rows = [
            [row.entry_id, row.tombola_id, row.reward_category, list(row.reward_ids), row.shares]
            for row in data.loot_box_tombolas.values()
        ]
        assert rows == CLIENT["loot_box_tombolas"]

    def test_every_key_draw(self, data):
        rows = [
            [row.entry_id, row.tombola_id, row.rare_keys, row.epic_keys, row.legendary_keys, row.shares]
            for row in data.loot_box_key_tombolas.values()
        ]
        assert rows == CLIENT["loot_box_key_tombolas"]

    def test_every_box_and_key(self, data):
        keys = list(MysteryBoxKey)
        for loot_box, key, expected in CLIENT["loot_box_draws"]:
            draws = data.loot_box_draws(loot_box, keys[key])
            assert [draw.entry.entry_id for draw in draws] == [entry for entry, _ in expected]
            assert all(
                math.isclose(draw.chance_percent, chance) for draw, (_, chance) in zip(draws, expected, strict=True)
            )

    def test_every_box_key_chance(self, data):
        for loot_box, *chances in CLIENT["loot_box_key_chances"]:
            found = data.loot_box_key_chances(loot_box)
            assert list(found) == [MysteryBoxKey.RARE, MysteryBoxKey.EPIC, MysteryBoxKey.LEGENDARY]
            assert all(math.isclose(a, b) for a, b in zip(found.values(), chances, strict=True))

    def test_boxes_name_typed_tombolas(self, data):
        box = data.loot_boxes[LootBox(1)]
        assert data.loot_box_draws(box.loot_box_id, MysteryBoxKey.LEGENDARY)
        assert all(
            draw.entry.reward_category is LootBoxRewardCategory.LEGENDARY
            for draw in data.loot_box_draws(box.loot_box_id, MysteryBoxKey.LEGENDARY)
        )

    @pytest.mark.parametrize(
        ("value", "expected"), [("2", "Rare"), ("5", ""), ("0", "0"), ("Epic", "Epic"), ("x", "x")]
    )
    def test_a_category_reads_as_the_client_does(self, value, expected):
        rows = [{"entryID": "1", "rewardCategory": value}]
        assert parse(lootBoxTombolas=rows).loot_box_tombolas[1].reward_category == expected

    def test_draws_of_an_unknown_category_stay_with_every_key(self):
        rows = [{"entryID": "1", "tombolaID": "11", "rewardCategory": "x", "shares": "5"}]
        draws = parse(lootBoxTombolas=rows).loot_box_draws(LootBox(1), MysteryBoxKey.LEGENDARY)
        assert [(draw.entry.entry_id, draw.chance_percent) for draw in draws] == [(1, 100.0)]

    def test_draws_without_shares_raise(self):
        rows = [{"entryID": "1", "tombolaID": "11", "rewardCategory": "1"}]
        with pytest.raises(ValueError):
            parse(lootBoxTombolas=rows).loot_box_draws(LootBox(1), MysteryBoxKey.COMMON)

    def test_key_draws_without_shares_raise(self):
        with pytest.raises(ValueError):
            parse(lootBoxKeyTombolas=[]).loot_box_key_chances(LootBox(1))

    def test_a_box_without_a_name_reads_as_the_client_does(self):
        assert parse(lootBoxes=[{"lootBoxID": "1"}]).loot_boxes[LootBox(1)].name == "0"

    def test_an_unknown_box_raises(self, data):
        with pytest.raises(KeyError):
            data.loot_box_draws(999, MysteryBoxKey.COMMON)

    def test_draws_give_their_rewards(self):
        rows = [{"entryID": "1", "tombolaID": "11", "rewardCategory": "1", "rewardIDs": "7", "shares": "1"}]
        data = parse(lootBoxTombolas=rows, rewards=[{"rewardID": "7", "addC1": "50"}])
        (draw,) = data.loot_box_draws(LootBox(1), MysteryBoxKey.COMMON)
        assert [reward.amount for reward in draw.rewards] == [50]


class TestDisassemblingTombolas:
    def test_every_tombola(self, data):
        expected = {int(key): value for key, value in CLIENT["disassembling_tombolas"]}
        assert {
            tombola: [
                [row.tombola_id, row.shares, row.reward_id]
                for row in data.disassembling_tombola(DisassemblingTombolaId(tombola))
            ]
            for tombola in expected
        } == expected
