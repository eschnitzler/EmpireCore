"""The effect cap, alliance buff, attack slot, default commander, VIP, monument, sceat skill tree and name change
tables, whole, from items v790.06, against the client's own parsers and lookups run in node
(tests/data/typed_int_tables_client.json)."""

import json
import logging
from pathlib import Path

import pytest

from empire_core.enums import AllianceBuffType, CollectableKind
from empire_core.gamedata import (
    General,
    AllianceBuffId,
    DefaultCommanderId,
    EffectCapId,
    GameData,
    SceatSkillTreeId,
)
from empire_core.player.models.credentials import PlayerNameChangeInfoResponse

DATA = Path(__file__).parents[1] / "data"
ITEMS = json.loads((DATA / "typed_int_tables.json").read_text())
CLIENT = json.loads((DATA / "typed_int_tables_client.json").read_text())

TABLES = {
    "effect_caps": "effectCaps",
    "alliance_buffs": "alliancebuffs",
    "attack_slots": "attackSetupSlots",
    "default_commanders": "lords",
    "monument_levels": "monuments",
    "sceat_skill_trees": "sceatSkillTrees",
    "player_name_changes": "playerNameChanges",
}


@pytest.fixture(scope="module")
def data() -> GameData:
    return GameData.parse(ITEMS["version"], ITEMS)


def parse(**tables: object) -> GameData:
    return GameData.parse("test", {**ITEMS, **tables})


@pytest.mark.parametrize(("attribute", "items_table"), TABLES.items())
def test_every_row_is_read(data, caplog, attribute, items_table):
    with caplog.at_level(logging.WARNING):
        table = getattr(data, attribute)
        assert len(table) == len(ITEMS[items_table])
    assert caplog.records == []


def test_every_vip_level_is_read(data):
    assert len(data.vip_levels) == len(ITEMS["viplevels"])


def test_the_tables_survive_the_cache(data, tmp_path):
    data._write_cache(tmp_path / "cache.json")

    again = GameData._read_cache(tmp_path / "cache.json", ITEMS["version"])

    assert again is not None
    for attribute in TABLES:
        assert dict(getattr(again, attribute)) == dict(getattr(data, attribute))
    assert again.vip_levels == data.vip_levels


class TestEffectCaps:
    def test_every_cap_has_the_clients_ceiling(self, data):
        assert [[cap.cap_id, cap.max_total_bonus] for cap in data.effect_caps.values()] == CLIENT["effectCaps"]

    def test_a_cap_without_a_ceiling_is_uncapped(self, data):
        assert data.effect_caps[EffectCapId(99)].is_uncapped
        assert not data.effect_caps[EffectCapId(0)].is_uncapped

    @pytest.mark.parametrize(("text", "ceiling"), [("0", None), ("", None), ("x", None), ("12.9", 12), ("1e3", 1000)])
    def test_the_ceiling_is_read_as_int_or_no_ceiling(self, text, ceiling):
        data = parse(effectCaps=[{"capID": "7", "maxTotalBonus": text}])

        assert data.effect_caps[EffectCapId(7)].max_total_bonus == ceiling

    def test_an_effect_names_its_cap(self):
        data = parse(effects=[{"effectID": "1", "capID": "33"}])

        assert data.effect_caps[data.effects[1].cap_id].max_total_bonus == 30

    @pytest.mark.parametrize(("text", "cap"), [(None, -1), ("", -1), ("12.9", 12), ("1e3", 1), ("x", 0)])
    def test_an_effects_cap_is_read_as_the_client_reads_it(self, text, cap):
        row = {"effectID": "1"} if text is None else {"effectID": "1", "capID": text}

        assert parse(effects=[row]).effects[1].cap_id == cap


class TestEffects:
    def test_empty_columns_read_as_the_clients_defaults(self):
        effect = parse(
            effects=[{"effectID": "1", "name": "", "effectTypeID": "", "capID": "", "isPvPFight": "", "isPvEFight": ""}]
        ).effects[1]

        assert (effect.name, effect.effect_type_id, effect.cap_id) == ("", 0, -1)
        assert (effect.is_pvp_fight, effect.is_pve_fight) == (False, False)

    @pytest.mark.parametrize(("text", "flag"), [("1", True), ("1x", True), ("0", False), ("2", False), ("x", False)])
    def test_a_fight_flag_is_one(self, text, flag):
        effect = parse(effects=[{"effectID": "1", "isPvPFight": text, "isPvEFight": text}]).effects[1]

        assert (effect.is_pvp_fight, effect.is_pve_fight) == (flag, flag)

    def test_an_effect_survives_the_cache(self, tmp_path):
        data = parse(effects=[{"effectID": "1", "effectTypeID": "3", "isPvPFight": "1"}, {"effectID": "2"}])
        data._write_cache(tmp_path / "cache.json")

        again = GameData._read_cache(tmp_path / "cache.json", "test")

        assert again is not None and dict(again.effects) == dict(data.effects)


class TestAllianceBuffs:
    def test_every_level_reads_as_the_client_does(self, data):
        rows = [
            [
                row.alliance_buff_id,
                row.series_id,
                row.level,
                row.max_level,
                row.duration_seconds,
                row.required_buff_id,
                len(row.effects),
            ]
            for row in data.alliance_buffs.values()
        ]

        assert rows == CLIENT["allianceBuffs"]

    def test_every_cost_column_is_kept(self, data):
        for item in ITEMS["alliancebuffs"]:
            columns = [key for key in item if key.startswith("cost")]
            costs = data.alliance_buffs[AllianceBuffId(int(item["allianceBuffID"]))].costs
            assert len(costs) == len(columns), item["allianceBuffID"]
            assert all(cost.kind is not CollectableKind.OTHER for cost in costs)

    def test_a_required_level_is_a_buff_level(self, data):
        required = {row.required_buff_id for row in data.alliance_buffs.values()} - {-1}

        assert required
        assert all(buff_id in data.alliance_buffs for buff_id in required)

    def test_empty_columns_read_as_the_clients_defaults(self):
        data = parse(alliancebuffs=[{"allianceBuffID": "1", "duration": "", "requiredBuffID": ""}])

        buff = data.alliance_buffs[AllianceBuffId(1)]
        assert (buff.duration_seconds, buff.required_buff_id) == (-1, -1)

    def test_the_series_is_typed(self, data):
        assert data.alliance_buffs[AllianceBuffId(0)].series_id is AllianceBuffType(0)


class TestAttackSlots:
    def test_each_slot_has_the_clients_ruby_price(self, data):
        assert [[index, slot.cost_rubies] for index, slot in data.attack_slots.items()] == CLIENT["attackSlots"]

    def test_a_slot_costs_each_goods_above_zero_in_the_clients_order(self):
        row = {"slotID": "1", "costC2": "0", "costC1": "5000", "costWood": "10x", "costStone": "", "costFood": "-3"}
        slot = parse(attackSetupSlots=[row]).attack_slots[1]

        assert [(cost.kind, cost.amount) for cost in slot.costs] == [
            (CollectableKind.WOOD, 10),
            (CollectableKind.COINS, 5000),
        ]
        assert slot.cost_rubies == 0


class TestDefaultCommanders:
    def test_every_commander_reads_as_the_client_does(self, data):
        rows = [[row.commander_id, row.commander_type, len(row.effects)] for row in data.default_commanders.values()]

        assert rows == CLIENT["lords"]

    def test_by_its_negative_id(self, data):
        commander = data.get_default_commander(DefaultCommanderId(-13))

        assert commander is not None and commander.commander_type == "Shadow"
        assert data.get_default_commander(DefaultCommanderId(1)) is None

    def test_a_commander_names_the_levels_it_covers_and_its_general(self, data):
        shadow = data.default_commanders[DefaultCommanderId(-160)]
        baron = data.default_commanders[DefaultCommanderId(-15)]

        assert (shadow.min_level, shadow.max_level, shadow.shown_level, shadow.general_id) == (1, 9, 1, -1)
        assert (baron.min_level, baron.max_level, baron.general_id) == (-1, -1, General.WOLF_KING)

    @pytest.mark.parametrize(("lord_id", "key"), [("2.9", 2), ("1e3", 1000), ("", 0), (None, 0)])
    def test_a_commander_is_keyed_by_the_clients_int_of_its_id(self, lord_id, key):
        row = {"type": "Shadow"} if lord_id is None else {"lordID": lord_id, "type": "Shadow"}
        data = parse(lords=[row])

        assert list(data.default_commanders) == [key]
        assert data.default_commanders[DefaultCommanderId(key)].commander_id == key

    def test_a_camp_names_its_commander_from_the_table(self):
        data = parse(dungeons=[{"countVictories": "0", "kID": "0", "lordID": "-13"}, {"lordID": "-9999"}])

        assert data.dungeons[0].commander is data.default_commanders[DefaultCommanderId(-13)]
        assert data.dungeons[1].commander is None


class TestVipLevels:
    def test_every_level_spans_the_clients_points(self, data):
        rows = [[level.vip_level_id, level.min_points, level.max_points] for level in data.vip_levels]

        assert rows == CLIENT["vipLevels"]

    @pytest.mark.parametrize(("points", "level"), CLIENT["vipByPoints"])
    def test_points_reach_the_clients_level(self, data, points, level):
        found = data.vip_level(points)

        assert (found.vip_level_id if found is not None else None) == level

    def test_levels_listed_out_of_order_are_walked_in_order(self):
        rows = [
            {"vipLevelID": "2", "thresholdMin": "10", "thresholdMax": "19"},
            {"vipLevelID": "1", "thresholdMin": "0", "thresholdMax": "9"},
        ]
        data = parse(viplevels=rows)

        assert [data.vip_level(points).vip_level_id for points in (5, 15, 50)] == [1, 2, 2]  # type: ignore[union-attr]

    def test_a_level_without_an_id_is_level_minus_one(self):
        rows = [
            {"vipLevelID": "2", "thresholdMin": "10", "thresholdMax": "19"},
            {"thresholdMin": "0", "thresholdMax": "9"},
        ]
        data = parse(viplevels=rows)

        assert [level.vip_level_id for level in data.vip_levels] == [-1, 2]
        assert data.vip_level(5) is data.vip_levels[0]

    def test_of_two_rows_for_one_level_the_first_listed_is_walked_first(self):
        rows = [
            {"vipLevelID": "1", "thresholdMin": "0", "thresholdMax": "9"},
            {"vipLevelID": "1", "thresholdMin": "100", "thresholdMax": "199"},
        ]
        data = parse(viplevels=rows)

        assert [(level.min_points, level.max_points) for level in data.vip_levels] == [(0, 9), (100, 199)]
        assert data.vip_level(5) is data.vip_levels[0]
        assert data.vip_level(150) is data.vip_levels[1]


class TestMonumentLevels:
    def test_every_level_reads_as_the_client_does(self, data):
        rows = [[row.level, row.glory_bonus, row.required_points] for row in data.monument_levels.values()]

        assert rows == CLIENT["monuments"]

    @pytest.mark.parametrize(("points", "level"), CLIENT["monumentByPoints"])
    def test_points_reach_the_clients_level(self, data, points, level):
        found = data.monument_level(points)

        assert (found.level if found is not None else None) == level


class TestSceatSkillTrees:
    def test_every_tree_names_its_tab(self, data):
        assert [[tree, row.tab_id] for tree, row in data.sceat_skill_trees.items()] == CLIENT["sceatSkillTrees"]

    def test_a_skill_without_a_tree_names_none(self):
        data = parse(sceatSkills=[{"skillID": "1", "skillGroupID": "1", "level": "1"}])

        assert data.sceat_skills[1].skill_tree_id == -1

    def test_empty_columns_read_as_the_clients_defaults(self):
        data = parse(sceatSkills=[{"skillID": "1", "skillGroupID": "", "level": "", "skillTreeID": "", "tier": ""}])

        skill = data.sceat_skills[1]
        assert (skill.skill_group_id, skill.level, skill.skill_tree_id, skill.tier) == (0, 0, -1, 0)

    def test_a_legendary_skill_without_a_tree_names_none(self):
        data = parse(legendskills=[{"skillID": "1"}, {"skillID": "2", "skillTreeID": "", "level": "", "tier": "x"}])

        assert [data.legendary_skills[skill].skill_tree_id for skill in (1, 2)] == [-1, -1]
        assert (data.legendary_skills[2].level, data.legendary_skills[2].tier) == (0, 0)

    def test_a_tier_names_its_tree(self):
        data = parse(sceatSkillTiers=[{"tierID": "1", "skillTreeID": "4", "tier": "1"}])

        tier = data.sceat_skill_tier(SceatSkillTreeId(4), 1)
        assert tier is not None and tier.skill_tree_id in data.sceat_skill_trees


class TestPlayerNameChanges:
    @pytest.mark.parametrize(("changes", "rubies"), CLIENT["nameChangeCosts"])
    def test_the_next_change_costs_the_clients_price(self, data, changes, rubies):
        info = PlayerNameChangeInfoResponse.model_validate({"PNCC": changes})

        assert info.cost_rubies(data) == rubies
