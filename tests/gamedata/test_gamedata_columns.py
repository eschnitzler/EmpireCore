"""
The items text columns the client compares against its constants, the mine type, landmark and resource ids, and the
prebuilt castles' buildings: the real items 790.06 rows (tests/data/gamedata_columns.json), the client's own building
list code run in node over them, and synthetic edge cases.
"""

import json
from collections import Counter
from pathlib import Path

import pytest

from empire_core.combat.solver import FillOptions
from empire_core.enums import AchievementCategory, BuildingGroup, ShopCategory, ToolCategory
from empire_core.gamedata import (
    Building,
    GameData,
    HorizonSettingId,
    LandmarkId,
    MineTypeId,
    PrebuiltCastle,
    ResourceId,
)
from empire_core.gamedata.tables_alliance import AllianceTreasuryDonatableId

REAL = json.loads((Path(__file__).parents[1] / "data" / "gamedata_columns.json").read_text())
CLIENT = REAL.pop("client_prebuilt_castle_buildings")


@pytest.fixture(scope="module")
def real() -> GameData:
    return GameData.parse("790.06", REAL)


def parse(**tables: object) -> GameData:
    return GameData.parse("0.01", dict(tables))


class TestShopCategory:
    def test_every_real_value(self, real: GameData) -> None:
        listed = Counter(real.buildings[int(row["wodID"])].shop_category for row in REAL["buildings"]
                         if "shopCategory" in row)  # fmt: skip
        assert listed == {
            ShopCategory.CIVIL: 56,
            ShopCategory.DECORATIVE_ITEMS: 40,
            ShopCategory.MILITARY: 36,
            ShopCategory.BATTLEMENTS: 24,
            ShopCategory.SEASON_EVENT: 10,
            ShopCategory.TUTORIAL: 1,
            "EXPANSION": 1,
        }
        assert all(type(category) is ShopCategory for category in listed if category != "EXPANSION")

    def test_missing_or_empty_is_not_in_shop(self) -> None:
        data = parse(
            buildings=[{"wodID": "1"}, {"wodID": "2", "shopCategory": ""}, {"wodID": "3", "shopCategory": "STORAGE"}]
        )
        assert [row.shop_category for row in data.buildings.values()] == [
            ShopCategory.NOT_IN_SHOP,
            ShopCategory.NOT_IN_SHOP,
            ShopCategory.BUILDINGS_STOREHOUSE,
        ]


class TestAchievementCategory:
    def test_every_real_value(self, real: GameData) -> None:
        assert Counter(row.category for row in real.achievements.values()) == {
            AchievementCategory.EVENTS: 222,
            AchievementCategory.MILITARY: 186,
            AchievementCategory.ECONOMY: 104,
            "achievement": 44,
            AchievementCategory.CHALLENGES: 41,
        }

    def test_missing_is_empty(self) -> None:
        assert parse(achievements=[{"achievementID": "1"}]).achievements[1].category == ""


class TestItemGroup:
    def test_every_real_unit_and_tool_is_in_the_unit_group(self, real: GameData) -> None:
        groups = Counter(row.group for row in [*real.units.values(), *real.tools.values()])
        assert groups == {BuildingGroup.UNIT: 1100, "": 2}

    def test_every_real_building_group(self, real: GameData) -> None:
        assert {row.group for row in real.buildings.values()} == {
            BuildingGroup.BUILDING,
            BuildingGroup.TOWER,
            BuildingGroup.DEFENCE,
            BuildingGroup.GATE,
            BuildingGroup.MOAT,
            BuildingGroup.FIXED_POSITION_BUILDING,
            BuildingGroup.BACKGROUND,
            "Ground",
        }

    def test_the_asset_name_spells_the_group(self, real: GameData) -> None:
        assert real.tools[611].asset_name == "Workshop_Unit_Ram"
        unknown = parse(units=[{"wodID": "1", "name": "Barracks", "group": "Squad", "type": "Spearman"}])
        assert unknown.units[1].group == "Squad"
        assert unknown.units[1].asset_name == "Barracks_Squad_Spearman"


class TestToolFilter:
    @pytest.mark.parametrize("category", list(ToolCategory))
    def test_each_category_follows_its_filter(self, category: ToolCategory) -> None:
        data = parse(units=[{"wodID": "1", "slotTypes": "1", "toolCategory": category.value.title()}])
        tool = data.tools[1]
        assert tool.tool_category is category
        assert FillOptions().allows_tool(tool)
        assert not FillOptions.model_validate({f"allow_{category.value}_tools": False}).allows_tool(tool)

    def test_no_category_passes_and_an_unknown_one_never_does(self) -> None:
        data = parse(units=[{"wodID": "1", "slotTypes": "1"}, {"wodID": "2", "slotTypes": "1", "toolCategory": "x"}])
        assert FillOptions(allow_basic_tools=False).allows_tool(data.tools[1])
        assert not FillOptions().allows_tool(data.tools[2])


class TestMineType:
    def test_every_real_mine(self, real: GameData) -> None:
        mines = {row.building_id: row.mine_type_id for row in real.buildings.values() if row.mine_type_id}
        assert len(mines) == sum(1 for row in REAL["buildings"] if "mineTypeID" in row) == 18
        assert all(mine_type in real.mine_types for mine_type in mines.values())
        assert Counter(real.buildings[b].name for b in mines) == {"Rubymine": 5, "Coinmine": 10, "MetropolisBooster": 3}

    def test_no_or_unreadable_column_is_no_mine(self) -> None:
        data = parse(buildings=[{"wodID": "1"}, {"wodID": "2", "mineTypeID": "x"}, {"wodID": "3", "mineTypeID": "26a"}])
        assert [row.mine_type_id for row in data.buildings.values()] == [0, 0, MineTypeId(26)]

    def test_survives_the_cache(self, real: GameData, tmp_path: Path) -> None:
        cache_file = tmp_path / "items.json"
        real._write_cache(cache_file)
        cached = GameData._read_cache(cache_file, "790.06")
        assert cached is not None
        assert {b: row.mine_type_id for b, row in cached.buildings.items()} == {
            b: row.mine_type_id for b, row in real.buildings.items()
        }


class TestHorizonLandmarks:
    def test_every_real_setting(self, real: GameData) -> None:
        settings = real.horizon_settings.values()
        assert len(settings) == len(REAL["allianceBattleGroundSettings"])
        assert Counter((row.capital_landmark_id, row.metropolis_landmark_id) for row in settings) == {
            (LandmarkId(3), LandmarkId(2)): 15,
            (0, 0): 3,
        }
        assert all(row.capital_landmark_id in real.landmarks for row in settings if row.capital_landmark_id)

    def test_missing_is_zero(self) -> None:
        setting = parse(allianceBattleGroundSettings=[{"settingID": "1"}]).horizon_settings[HorizonSettingId(1)]
        assert (setting.capital_landmark_id, setting.metropolis_landmark_id) == (0, 0)


class TestTreasuryResource:
    def test_every_real_resource_is_a_resources_row(self, real: GameData) -> None:
        rows = real.alliance_treasury_donatables.values()
        resources = [row.resource_id for row in rows if row.resource_id != -1]
        assert len(resources) == 8
        assert {real.resources[resource].name for resource in resources} == {
            "wood", "stone", "currency1", "currency2", "iron", "oil", "glass", "coal",
        }  # fmt: skip
        assert all(row.currency_id != -1 for row in rows if row.resource_id == -1)

    def test_missing_is_minus_one(self) -> None:
        data = parse(allianceFundsDonatables=[{"allianceFundsDonatableID": "1", "currencyID": "33"}])
        assert data.alliance_treasury_donatables[AllianceTreasuryDonatableId(1)].resource_id == ResourceId(-1)


def _ids(entries: tuple) -> list[list[int]]:
    return [[int(entry.building.building_id), entry.amount] for entry in entries]


class TestPrebuiltCastleBuildings:
    def test_every_real_castle_as_the_client_builds_it(self, real: GameData) -> None:
        castles = {key: castle for key, castle in real.prebuilt_castles.items() if not castle.is_main_castle_copy}
        assert sorted(castles) == sorted(int(castle_id) for castle_id in CLIENT)
        for castle_id, expected in CLIENT.items():
            assert _ids(real.prebuilt_castle_buildings(castles[int(castle_id)])) == expected, castle_id

    def test_a_real_main_castle_copy_raises(self, real: GameData) -> None:
        with pytest.raises(ValueError, match="server sends"):
            real.prebuilt_castle_buildings(real.prebuilt_castles[PrebuiltCastle.CASTLE_TRANSPORTATION])

    def test_a_real_castle_with_its_own_gate_and_wall(self, real: GameData) -> None:
        buildings = real.prebuilt_castle_buildings(real.prebuilt_castles[1])
        amounts = {entry.building.building_id: entry.amount for entry in buildings}
        assert (amounts[Building.FACTION_LOOKOUT_L1], amounts[Building.FACTION_UNITTENT_L1]) == (7, 7)
        assert Building.BASIC_L1_450 not in amounts and Building.CASTLEWALL_L1 not in amounts

    def test_a_real_castle_given_the_base_gate_and_wall(self, real: GameData) -> None:
        buildings = real.prebuilt_castle_buildings(real.prebuilt_castles[4])
        assert [entry.building.building_id for entry in buildings].count(Building.BASIC_L1_450) == 1
        assert [entry.building.building_id for entry in buildings][-1] is Building.CASTLEWALL_L1

    BUILDINGS = [
        {"wodID": "450", "name": "Basic", "group": "Gate", "buildDuration": "30"},
        {"wodID": "501", "name": "Castlewall", "group": "Defence", "wallBonus": "30", "buildDuration": "20"},
        {"wodID": "238", "name": "FactionGate", "group": "Gate", "buildDuration": "5"},
        {"wodID": "234", "name": "FactionPalisade", "group": "Defence", "wallBonus": "20", "buildDuration": "5"},
        {"wodID": "402", "name": "Guard", "group": "Building", "buildDuration": "10", "lowLevelBuildDuration": "50"},
        {"wodID": "403", "name": "Deco", "group": "Building", "buildDuration": "10"},
    ]

    def castle(self, *buildings: str) -> GameData:
        return parse(
            buildings=self.BUILDINGS,
            prebuiltcastles=[{"preBuiltCastleID": "5"}, {"preBuiltCastleID": "6"}],
            buildingPositions=[{"buildingWodID": b, "preBuiltCastleID": "5"} for b in buildings],
        )

    def test_the_base_gate_and_wall_are_added(self) -> None:
        data = self.castle("200", "403", "403", "201")
        assert _ids(data.prebuilt_castle_buildings(data.prebuilt_castles[5])) == [
            [450, 1],
            [501, 1],
            [403, 2],
        ]

    def test_a_gate_and_a_wall_of_its_own_need_none(self) -> None:
        data = self.castle("238", "234", "403")
        assert _ids(data.prebuilt_castle_buildings(data.prebuilt_castles[5])) == [
            [403, 1],
            [238, 1],
            [234, 1],
        ]

    def test_the_low_level_build_time_sorts_it_first(self) -> None:
        data = self.castle("402", "403")
        assert _ids(data.prebuilt_castle_buildings(data.prebuilt_castles[5])) == [
            [402, 1],
            [450, 1],
            [501, 1],
            [403, 1],
        ]

    def test_a_castle_without_buildings_has_none(self) -> None:
        data = self.castle("200", "201")
        assert data.prebuilt_castle_buildings(data.prebuilt_castles[5]) == ()
        assert data.prebuilt_castle_buildings(data.prebuilt_castles[6]) == ()

    def test_a_position_without_a_castle_counts_for_none(self) -> None:
        data = parse(
            buildings=self.BUILDINGS,
            prebuiltcastles=[{"preBuiltCastleID": "5"}],
            buildingPositions=[{"buildingWodID": "402", "preBuiltCastleID": "5"}, {"buildingWodID": "403"}],
        )
        assert data.building_positions[-1].prebuilt_castle_id is None
        assert _ids(data.prebuilt_castle_buildings(data.prebuilt_castles[5])) == [
            [402, 1],
            [450, 1],
            [501, 1],
        ]

    @pytest.mark.parametrize("building", ["999", "x"])
    def test_a_building_the_game_data_lacks_raises(self, building: str) -> None:
        data = self.castle("402", building)
        with pytest.raises(KeyError):
            data.prebuilt_castle_buildings(data.prebuilt_castles[5])

    def test_only_basic_faction_and_palisade_gates_are_gates(self) -> None:
        data = parse(buildings=[*self.BUILDINGS, {"wodID": "78", "name": "Palisadegate", "group": "Gate"},
                                {"wodID": "9", "name": "Basic", "group": "Building"}])  # fmt: skip
        assert [b for b, row in data.buildings.items() if row.is_gate] == [450, 238, 78]


def test_tool_and_building_type_keys_round_trip() -> None:
    from empire_core.gamedata import BuildingDef, BuildingType, ToolCategoryDef, ToolCategoryId, ToolStats, ToolType

    tool = ToolStats.model_validate({"wodID": 1, "type": "Ladder", "name": "Workshop", "group": "Unit"})
    assert tool.tool_type is ToolType.LADDER
    assert tool.asset_name == "Workshop_Unit_Ladder"
    assert ToolStats.model_validate_json(tool.model_dump_json()).tool_type is ToolType.LADDER
    building = BuildingDef.model_validate({"wodID": 171, "type": "Level1"})
    assert building.building_type is BuildingType.LEVEL1
    assert BuildingDef.model_validate_json(building.model_dump_json()).building_type is BuildingType.LEVEL1
    category = ToolCategoryDef.model_validate({"toolCategoryID": "1", "name": "basic"})
    assert category.tool_category_id is ToolCategoryId.BASIC
    assert category.name is ToolCategory.BASIC
    assert BuildingDef.model_validate({"wodID": 171, "type": "FutureType"}).building_type == "FutureType"
    assert ToolStats.model_validate({"wodID": 1, "type": "FutureType"}).tool_type == "FutureType"
