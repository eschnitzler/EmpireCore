"""
Effect values read with the value class the client registers for an effect's type; the expected readings are
what the client's own ``parseFromValueArray`` and ``parseFromValueString`` give for the same input.
"""

import math

import pytest

from empire_core.combat.bonuses import Bonus, parse_bonus_entries
from empire_core.commanders.models.equipment import EquipmentBonus, RelicBonus
from empire_core.commanders.models.roster import AlienEquipment, CommanderEffect
from empire_core.enums import Building, GeneralAbility, Tool, Unit
from empire_core.gamedata import (
    VALUE_CLASSES,
    EffectAmount,
    EffectAmounts,
    EffectCurrencyValues,
    EffectIdList,
    EffectMap,
    EffectTools,
    EffectType,
    EffectWodValues,
    GameData,
    UnitOrTool,
    read_effect_value,
)
from empire_core.gamedata.ids import CurrencyId

WOD = EffectType.RECRUITMENT_COST_DECREASE
SIMPLE = EffectType.CONQUER_SPEED_BONUS
MAP = EffectType.ATTACK_BONUS_UNIT
CURRENCY = EffectType.CURRENCY_LOOT_BOOST


class TestReaders:
    def test_a_simple_value_is_its_first_number(self) -> None:
        assert read_effect_value(SIMPLE, array=(25,)) == EffectAmount(value=25)
        assert read_effect_value(SIMPLE, array=((33,),)) == EffectAmount(value=33)
        assert read_effect_value(SIMPLE, text="12.5x") == EffectAmount(value=12.5)
        assert math.isnan(read_effect_value(SIMPLE, array=()).value)  # type: ignore[union-attr]

    @pytest.mark.parametrize(
        ("array", "expected"),
        [
            ((686, 30, 687, 30), {Unit.KINGSSPEERMAN: 30, Unit.KINGSBOWMAN: 30}),
            (((686, 30, 687, 30),), {Unit.KINGSSPEERMAN: 30}),
            (((686, 30), (687, "x")), {Unit.KINGSSPEERMAN: 30, Unit.KINGSBOWMAN: math.nan}),
            ((5,), {}),
            ((None, 5), {0: 5}),
            ((5, None), {Unit.VETERAN_SABERSLASHER: 0}),
            (((None, 5),), {0: 5}),
            (((5,),), {Unit.VETERAN_SABERSLASHER: math.nan}),
        ],
    )
    def test_a_wod_array_reads_flat_or_in_pairs(self, array: tuple, expected: dict) -> None:
        found = read_effect_value(WOD, array=array)
        assert isinstance(found, EffectWodValues)
        assert list(found.values) == list(expected)
        assert [str(v) for v in found.values.values()] == [str(float(v)) for v in expected.values()]

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("686+30#687+30", {686: 30.0, 687: 30.0}),
            ("686,30,687,30", {686: 30.0}),
            ("686+abc", {686: "abc"}),
            ("x+5#7", {7: None}),
        ],
    )
    def test_a_wod_text_reads_its_parts(self, text: str, expected: dict) -> None:
        assert read_effect_value(WOD, text=text) == EffectWodValues(values=expected)

    def test_a_currency_boost_reads_one_pair(self) -> None:
        expected = EffectCurrencyValues(values={CurrencyId.RIFT_SHARD: 5})
        assert read_effect_value(CURRENCY, array=(88, 5)) == expected
        assert read_effect_value(CURRENCY, array=((88, 5),)) == expected
        assert read_effect_value(CURRENCY, text="88,5") == expected

    def test_a_map_pairs_its_elements(self) -> None:
        unit_map = EffectMap[UnitOrTool]
        assert read_effect_value(MAP, array=(686, 2, 687)) == unit_map(
            values={Unit.KINGSSPEERMAN: 2, Unit.KINGSBOWMAN: 0}
        )
        assert read_effect_value(MAP, array=((686, 2),)) == unit_map(values={})
        assert read_effect_value(MAP, text="686+2#687") == unit_map(values={686: 2, 687: 0})
        assert read_effect_value(MAP, text="x+2#686") == unit_map(values={686: 0})
        assert read_effect_value(MAP, text="686") == unit_map(values={686: 0})

    def test_the_other_classes(self) -> None:
        assert read_effect_value(EffectType.ENABLE_UNITS, text="686#x") == EffectIdList[UnitOrTool](ids=(686,))
        assert read_effect_value(61, text="a#b") == EffectTools(tools=("a", "b"))
        mind = EffectType.MIND_CLARITY_EVEN_WAVE
        assert read_effect_value(mind, array=(1, 2)) == EffectAmounts(values=(1, 2))

    @pytest.mark.parametrize(
        ("effect_type", "array", "expected"),
        [
            (EffectType.ENABLE_UNITS, (620.0, 686), (Tool.SHIELDS, Unit.KINGSSPEERMAN)),
            (EffectType.ENABLE_BUILDINGS, (1,), (Building.HOSPITAL_L1,)),
            (EffectType.UNLOCK_ABILITY, (10011,), (GeneralAbility.POWER_SURGE_L1,)),
            (EffectType.DISABLE_UNITS, (620,), (620,)),
        ],
    )
    def test_ids_are_typed_by_the_effect_type(self, effect_type: int, array: tuple, expected: tuple) -> None:
        found = read_effect_value(effect_type, array=array)
        assert isinstance(found, EffectIdList)
        assert found.ids == expected
        assert [type(found_id) for found_id in found.ids] == [type(item) for item in expected]

    def test_map_keys_are_typed_by_the_effect_type(self) -> None:
        support = read_effect_value(EffectType.ATTACK_SUPPORT_UNITS, array=(686.0, 30))
        assert isinstance(support, EffectMap) and list(support.values) == [Unit.KINGSSPEERMAN]
        assert type(next(iter(support.values))) is Unit
        queue = read_effect_value(EffectType.CRAFTING_QUEUE_PRODUCTION_BOOST, array=(3, 20))
        assert isinstance(queue, EffectMap) and queue.values == {3: 20}

    def test_an_array_or_a_text_is_needed(self) -> None:
        with pytest.raises(ValueError):
            read_effect_value(SIMPLE)
        with pytest.raises(ValueError):
            read_effect_value(SIMPLE, array=(), text="")


@pytest.fixture(scope="module")
def data() -> GameData:
    return GameData.parse(
        "0.01",
        {
            "effects": [
                {"effectID": "1", "name": "a", "effectTypeID": str(int(WOD))},
                {"effectID": "2", "name": "b", "effectTypeID": str(int(SIMPLE))},
                {"effectID": "4", "name": "c", "effectTypeID": str(int(MAP))},
            ],
            "equipment_effects": [
                {"equipmentEffectID": "900", "effectID": "1"},
                {"equipmentEffectID": "901", "effectID": "4"},
            ],
            "relicEffects": [{"id": "5", "effectID": "2"}, {"id": "6", "effectID": "1"}],
        },
    )


class TestPacketValues:
    def test_a_commander_effect_reads_its_array(self, data: GameData) -> None:
        effect = CommanderEffect.model_validate([1, [686, 30], "AB"])
        assert effect.effect_value(data) == EffectWodValues(values={686: 30})
        assert CommanderEffect.model_validate([3, [1]]).effect_value(data) is None

    def test_an_equipment_bonus_reads_its_array_wrapped_once_more(self, data: GameData) -> None:
        assert EquipmentBonus.model_validate([900, [686, 30]]).effect_value(data) == EffectWodValues(values={686: 30})
        assert EquipmentBonus.model_validate([2, 25]).effect_value(data) == EffectAmount(value=25)
        assert EquipmentBonus.model_validate([3, 25]).effect_value(data) is None

    def test_an_object_in_a_value_keeps_the_bonus(self, data: GameData) -> None:
        bonus = EquipmentBonus.model_validate([2, [1, {"x": 2}]])
        assert bonus.values == (1, {"x": 2})
        assert bonus.effect_value(data) == EffectAmount(value=1)
        assert parse_bonus_entries([[bonus.effect_id, bonus.values]]) == [Bonus(effect_id=2, value=1, raw_values=(1,))]

    def test_an_alien_bonus_reads_its_array_as_sent(self, data: GameData) -> None:
        alien = AlienEquipment.model_validate([[[900, [686, 30, 687, 20]]], [[900, [686, 30, 687, 20]]]])
        expected = EffectWodValues(values={686: 30, 687: 20})
        assert alien.hero_bonuses[0].effect_value(data) == expected
        assert alien.bonuses[0].effect_value(data) == expected
        unit_map = AlienEquipment.model_validate([[901, [686, 30]]]).bonuses[0].effect_value(data)
        assert unit_map == EffectMap[UnitOrTool](values={Unit.KINGSSPEERMAN: 30})

    def test_an_alien_value_that_is_no_array_is_indexed_as_javascript_does(self, data: GameData) -> None:
        number, text, obj, missing = AlienEquipment.model_validate(
            [[2, 25], [900, "686,30"], [2, {"x": 2}], [2]]
        ).bonuses
        assert math.isnan(number.effect_value(data).value)  # type: ignore[union-attr]
        assert text.effect_value(data) == EffectWodValues(values={6: math.nan, 3: 0})
        assert math.isnan(obj.effect_value(data).value)  # type: ignore[union-attr]
        with pytest.raises(ValueError):
            missing.effect_value(data)

    def test_a_relic_bonus_reads_its_text(self, data: GameData) -> None:
        assert RelicBonus.model_validate([5, 84, [116.2]]).effect_value(data) == EffectAmount(value=116.2)
        assert RelicBonus.model_validate([6, 84, "686+30#687+5"]).effect_value(data) == EffectWodValues(
            values={686: 30, 687: 5}
        )
        assert RelicBonus.model_validate([5, 84]).effect_value(data) is None
        assert math.isnan(RelicBonus.model_validate([5, 84, []]).effect_value(data).value)  # type: ignore[union-attr]
        assert RelicBonus.model_validate([1, 84, [1]]).effect_value(data) is None


def test_the_registry_holds_the_types_the_client_registers_a_class_for() -> None:
    assert sorted(int(effect_type) for effect_type in VALUE_CLASSES) == [
        47, 51, 57, 61, 70, 71, 72, 79, 90, 102, 116, 148, 149, 150, 154,
        168, 169, 170, 178, 188, 193, 208, 213, 214, 221, 1019, 1026,
    ]  # fmt: skip
