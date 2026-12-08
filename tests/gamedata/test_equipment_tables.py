"""
The equipment and relic tables, read as the client reads them: the real items 790.06 rows
(tests/data/equipment_tables.json) and synthetic edge cases.
"""

import json
import math
from pathlib import Path

import pytest

from empire_core.enums import CollectableKind, EquipmentSlot, EquipmentType, Rareness, RelicEffectType, WearerType
from empire_core.gamedata import (
    Currency,
    EquipmentEffect,
    EquipmentEffectValue,
    EquipmentDef,
    EquipmentId,
    EquipmentSetBonus,
    EquipmentSetId,
    GameData,
    RelicBlueprintId,
    RelicCategoryId,
    RelicEffectId,
    RelicEffectListId,
    RelicTypeId,
    WorldMapSkinId,
)

REAL = json.loads((Path(__file__).parents[1] / "data" / "equipment_tables.json").read_text())

TABLES = {
    "equipments": "equipments",
    "equipment_rarenesses": "equipment_rarenesses",
    "gem_levels": "gemlevels",
    "world_map_skins": "worldmapskins",
    "relic_types": "relicTypes",
    "relic_categories": "relicCategories",
    "relic_effects": "relicEffects",
    "relic_effect_lists": "relicEffectLists",
    "relic_blueprints": "relicBluePrints",
    "relic_power_ratings": "relicEffectPowerRatings",
    "relic_power_distributions": "relicPowerDistributions",
    "relic_enchanter_levels": "relicEnchanters",
}


@pytest.fixture(scope="module")
def real() -> GameData:
    return GameData.parse("790.06", REAL)


def parse(**tables: object) -> GameData:
    return GameData.parse("0.01", dict(tables))


@pytest.mark.parametrize(("attribute", "items_table"), TABLES.items())
def test_every_real_row_reads(real: GameData, attribute: str, items_table: str) -> None:
    assert len(getattr(real, attribute)) == len(REAL[items_table])


def test_every_table_survives_the_cache(real: GameData, tmp_path: Path) -> None:
    cache_file = tmp_path / "items.json"
    real._write_cache(cache_file)
    cached = GameData._read_cache(cache_file, "790.06")
    assert cached is not None
    for attribute in TABLES:
        assert dict(getattr(cached, attribute)) == dict(getattr(real, attribute)), attribute
    assert cached.equipment_sets == real.equipment_sets


class TestEquipments:
    def test_a_real_set_piece(self, real: GameData) -> None:
        item = real.equipments[EquipmentId(804)]
        assert (item.slot_id, item.wearer_id, item.rareness_id) == (
            EquipmentSlot.ARMOR,
            WearerType.COMMANDER,
            Rareness.UNIQUE,
        )
        assert item.set_id == 38 and item.has_set
        assert item.effects[0] == EquipmentEffectValue(
            equipment_effect_id=EquipmentEffect.WALL_REDUCTION_30_COMMANDER, values=((33,),)
        )
        assert (item.graphic, item.duration_seconds, item.is_permanent) == ("-1", 0, True)
        assert (item.equipment_type, item.can_slot_gem, item.skin_id) == (EquipmentType.GENERATED, True, -1)

    def test_a_real_item_sells_for_its_sell_columns(self, real: GameData) -> None:
        item = real.equipments[EquipmentId(855)]
        assert item.duration_seconds == 24 * 3600 and not item.is_permanent
        assert item.sell_price_override == 128
        assert [(c.kind, c.amount) for c in item.sell_currencies] == [(CollectableKind.COINS, 128)]
        sold = {c.item for r in real.equipments.values() for c in r.sell_currencies if c.item is not None}
        assert sold == {Currency.RIFT_SHARD, Currency.OFFERING_SHARD}

    def test_the_alien_hero_text_reads_as_its_first_number(self, real: GameData) -> None:
        hero = real.equipments[EquipmentId(78)]
        assert hero.slot_id is EquipmentSlot.HERO and hero.rareness_id is Rareness.HERO_UNIQUE
        assert hero.equipment_type == 235

    def test_effects_split_at_the_first_plus_only(self) -> None:
        data = parse(equipments=[{"equipmentID": "1", "effects": "538&93+5#95+5,539&100,7&x"}])
        assert [(e.equipment_effect_id, e.values) for e in data.equipments[1].effects] == [
            (538, ((93, 5),)),
            (539, ((100,),)),
            (7, ((None,),)),
        ]

    def test_an_effect_without_a_value_leaves_the_row_out(self) -> None:
        data = parse(equipments=[{"equipmentID": "1", "effects": "5"}, {"equipmentID": "2"}])
        assert list(data.equipments) == [2]

    def test_defaults_follow_the_client(self) -> None:
        item = parse(equipments=[{"equipmentID": "3", "unique": "1", "rarenessID": "4"}]).equipments[3]
        assert (item.rareness_id, item.slot_id, item.wearer_id) == (-1, None, None)
        assert (item.set_id, item.reuse_asset_of_equipment_id, item.star_level) == (-1, -1, -1)
        assert (item.can_slot_gem, item.effects, item.sell_currencies) == (True, (), ())
        assert parse(equipments=[{"equipmentID": "3", "canSlotGem": "x"}]).equipments[3].can_slot_gem is False

    def test_an_unreadable_duration_is_none(self) -> None:
        item = parse(equipments=[{"equipmentID": "3", "duration": "x"}]).equipments[3]
        assert item.duration_seconds is None and not item.is_permanent

    def test_a_row_built_by_name_or_read_back_from_its_dump_keeps_its_values(self) -> None:
        raw = parse(equipments=[{"equipmentID": "3", "duration": "2", "rarenessID": "4"}]).equipments[3]
        assert (raw.duration_seconds, raw.rareness_id) == (7200, Rareness.LEGENDARY)
        assert EquipmentDef.model_validate(raw.model_dump(by_alias=True)) == raw
        assert EquipmentDef.model_validate(raw.model_dump()) == raw
        by_name = EquipmentDef(equipment_id=EquipmentId(1), duration_seconds=3600, rareness_id=Rareness.EPIC)
        assert (by_name.duration_seconds, by_name.rareness_id) == (3600, Rareness.EPIC)


class TestEquipmentSets:
    def test_every_real_set_row_adds_its_bonuses(self, real: GameData) -> None:
        bonuses = sum(len(s.bonuses) for s in real.equipment_sets.values())
        assert bonuses == sum(len(row["effects"].split(",")) for row in REAL["equipment_sets"])
        assert len(real.equipment_sets) == len({row["setID"] for row in REAL["equipment_sets"]})

    def test_a_set_reaches_its_bonuses_in_order(self) -> None:
        data = parse(
            equipment_sets=[
                {"setID": "38", "neededItems": "2", "effects": "300&5"},
                {"setID": "38", "neededItems": "x", "effects": "301&7,,302&1"},
                {"neededItems": "1", "effects": "303&1"},
            ]
        )
        assert list(data.equipment_sets) == [38]
        found = data.equipment_sets[EquipmentSetId(38)]
        assert found.bonuses == (
            EquipmentSetBonus(equipment_effect_id=300, values=((5,),), needed_items=2),
            EquipmentSetBonus(equipment_effect_id=301, values=((7,),), needed_items=0),
            EquipmentSetBonus(equipment_effect_id=302, values=((1,),), needed_items=0),
        )
        assert [b.equipment_effect_id for b in found.reached(1)] == [301, 302]


class TestRarenessesAndGems:
    def test_a_real_rareness(self, real: GameData) -> None:
        legendary = real.equipment_rarenesses[Rareness.HERO_LEGENDARY]
        assert (legendary.name, legendary.secondary_attributes, legendary.sale_value) == ("legendaryHero", 1, 7500)
        assert (legendary.might_value, legendary.slot_ids) == (250, (EquipmentSlot.HERO,))
        assert real.equipment_rarenesses[Rareness.UNIQUE].might_value == -1

    def test_real_gem_levels(self, real: GameData) -> None:
        level = real.gem_levels[2]
        assert (level.sale_value, level.insert_cost_coins, level.craft_success_chance) == (50, 2500, 80)
        assert (level.craft_cost_coins, level.craft_cost_rubies, level.removal_cost_rubies) == (1000, 250, 200)
        assert (real.gem_levels[13].craft_success_chance, real.gem_levels[13].craft_cost_coins) == (0, 0)

    def test_an_unreadable_gem_cost_is_none(self) -> None:
        level = parse(gemlevels=[{"gemLevelID": "1", "saleValue": "x", "craftCostC1": "y"}]).gem_levels[1]
        assert (level.sale_value, level.insert_cost_coins, level.craft_cost_coins) == (None, None, None)

    def test_a_real_world_map_skin(self, real: GameData) -> None:
        assert real.world_map_skins[WorldMapSkinId(1)].name == "Sundial"
        skin = parse(worldmapskins=[{"skinID": "2", "definesMoat": "1", "increasedSize": "0"}]).world_map_skins[2]
        assert (skin.defines_moat, skin.increased_size, skin.defines_resources) == (True, False, False)


class TestRelics:
    def test_a_real_relic_type(self, real: GameData) -> None:
        gem = real.relic_types[RelicTypeId(31)]
        assert (gem.name, gem.wearer_id, gem.slot_id, gem.is_gem) == ("relicPVE", WearerType.COMMANDER, -1, True)
        assert gem.slottable_slot_ids == (1, 2, 3, 4)
        assert real.relic_types[RelicTypeId(161)].slot_id is EquipmentSlot.HERO

    def test_a_relic_effect_value_is_cut_to_a_whole_number(self, real: GameData) -> None:
        effect = real.relic_effects[RelicEffectId(103)]
        assert (effect.effect_id, effect.minimum_value, effect.maximum_value) == (2103, 4, 18)
        assert (effect.relic_effect_type, effect.value_text_type) == (RelicEffectType.NORMAL, "relicDecrease")
        bare = parse(relicEffects=[{"id": "1", "minimumValue": "x"}]).relic_effects[1]
        assert (bare.effect_id, bare.minimum_value, bare.maximum_value) == (-1, None, -1)

    def test_resolve_relic_effect_goes_through_the_relic_table(self, real: GameData) -> None:
        data = parse(relicEffects=[{"id": "4", "effectID": "1"}], effects=[{"effectID": "1", "name": "a"}])
        effect = data.resolve_relic_effect(4)
        assert effect is not None and effect.effect_id == 1
        assert data.resolve_relic_effect(1) is None

    def test_a_real_blueprint_and_its_list(self, real: GameData) -> None:
        blueprint = real.relic_blueprints[RelicBlueprintId(1)]
        assert (blueprint.relic_type_id, blueprint.normal_amount, blueprint.special_amount) == (1, 3, 0)
        assert blueprint.normal_relic_effect_list_id == 1 and blueprint.special_relic_effect_list_id == -1
        assert blueprint.base_relic_effect_ids == (4, 5)
        effects = real.relic_effect_lists[RelicEffectListId(1)].relic_effect_ids
        assert effects == (101, 102, 103, 104, 105, 106, 107)

    def test_a_category_reads_its_ratings_as_the_client_splits_them(self, real: GameData) -> None:
        assert real.relic_categories[RelicCategoryId(2)].needed_ratings == ((2,), (2,))
        category = parse(relicCategories=[{"id": "9", "neededRatings": "1,2#x"}]).relic_categories[9]
        assert category.needed_ratings == ((1, 2), (None,))
        assert parse(relicCategories=[{"id": "9"}]).relic_categories[9].needed_ratings == ((None,),)

    def test_star_ratings_count_the_thresholds_reached(self, real: GameData) -> None:
        assert [real.relic_star_rating(power) for power in (0, 39, 40, 65, 100, 500)] == [1, 1, 2, 3, 7, 7]
        assert real.relic_star_rating(math.nan) == 0
        assert parse().relic_star_rating(50) == 0

    def test_real_enchanter_levels(self, real: GameData) -> None:
        level = real.relic_enchanter_levels[2]
        assert (level.normal_effect_boost, level.chance) == (0.1, 95)
        assert (level.cost_coins, level.cost_rubies, level.cost_relic_fragments) == (134113, 500, 348)
        assert real.max_relic_enchanter_level == 50
        assert parse().max_relic_enchanter_level == 0
        odd = parse(relicEnchanters=[{"level": "3", "chance": "x"}]).relic_enchanter_levels[3]
        assert math.isnan(odd.chance) and odd.normal_effect_boost == 0

    def test_real_power_distributions(self, real: GameData) -> None:
        assert real.relic_power_distributions[1].shares == 1
        assert sum(row.shares for row in real.relic_power_distributions.values()) > 0
