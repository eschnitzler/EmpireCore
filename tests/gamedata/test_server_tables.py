"""The items tables with server-defined columns, sampled from items v790.09."""

from empire_core.enums import Kingdom
from empire_core.gamedata import Event, GameData, MainQuest, QuestId, Tool, Unit

PAIRING = {"eventID": "71", "minDifficultyID": "1", "maxDifficultyID": "11"}
PAYLOAD = {
    "bossdungeons": [{"kID": "2", "countVictories": "-1", "dungeonlevel": "21", "lootc1": "10000", "lootc2": "50"}],
    "mainquests": [{"mainQuestID": "3", "IDsForRunning": "95", "IDsForDone": "106"}],
    "eventAutoScalingUnitPairings": [
        {**PAIRING, "unitPairID": "3", "playerWodID": "601", "mappingWodID": "606"},
        {**PAIRING, "unitPairID": "4", "playerWodID": "999999", "mappingWodID": "606"},
    ],
    "eventAutoScalingToolPairings": [
        {**PAIRING, "toolPairID": "2", "playerWodID": "644", "mappingWodID": "626"},
    ],
}


def test_bosses_by_kingdom_and_chapters_by_main_quest():
    data = GameData.parse("790.09", PAYLOAD)
    boss = data.boss_dungeons[Kingdom(2)]
    assert boss.kingdom is Kingdom(2)
    assert (boss.victories, boss.level, boss.loot_coins, boss.loot_rubies) == (-1, 21, 10000, 50)
    chapter = data.main_quests[MainQuest(3)]
    assert chapter.main_quest_id is MainQuest(3)
    assert chapter.announced_quest_ids == ()
    assert chapter.running_quest_ids[0] is QuestId(95)
    assert chapter.done_quest_ids[0] is QuestId(106)


def test_pairings_distinguish_units_from_tools_and_preserve_future_ids(tmp_path):
    data = GameData.parse("790.09", PAYLOAD)
    cache = tmp_path / "items.trimmed.json"
    data._write_cache(cache)
    restored = GameData._read_cache(cache, data.version)
    assert restored is not None
    for loaded in (data, restored):
        unit = loaded.scaling_unit_pairings[3]
        tool = loaded.scaling_tool_pairings[2]
        assert unit.event_id is tool.event_id is Event(71)
        assert (unit.minimum_difficulty_id, unit.maximum_difficulty_id) == (1, 11)
        assert unit.player_unit is Unit(601) and unit.mapped_unit is Unit(606)
        assert tool.player_tool is Tool(644) and tool.mapped_tool is Tool(626)
        assert loaded.scaling_unit_pairings[4].player_unit == 999999
        assert loaded.raw("eventAutoScalingUnitPairings") == PAYLOAD["eventAutoScalingUnitPairings"]


def test_unreadable_rows_do_not_hide_other_pairings():
    rows = [None, {"toolPairID": "4", "playerWodID": "4"}, *PAYLOAD["eventAutoScalingToolPairings"]]
    data = GameData.parse("790.09", {"eventAutoScalingToolPairings": rows})
    assert list(data.scaling_tool_pairings) == [2]
