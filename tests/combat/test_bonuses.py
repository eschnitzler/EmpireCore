"""Effect resolution: parsing, area and fight scoping, and the cap semantics."""

from typing import ClassVar

from empire_core.combat import (
    AttackerFlankEffects,
    Bonus,
    CombatEffectType,
    EffectResolver,
    alliance_buff_bonuses,
    attack_dialog_bonuses,
    attacker_flank_effects,
    commander_bonuses,
    construction_item_bonuses,
    effect_value_bonuses,
    equipment_set_bonuses,
    general_passive_bonuses,
    general_skill_bonuses,
    global_effect_bonuses,
    global_unit_attack_bonuses,
    legendary_skill_value,
    parse_bonus_entries,
    sceat_skill_bonuses,
)
from empire_core.gamedata import (
    AllianceBuffId,
    DefaultCommanderDef,
    EffectDef,
    EquipmentSetId,
    GameData,
    GlobalEffect,
    GlobalEffectDef,
)
from empire_core.protocol.models import Commander

# Effect ids invented for the test; effect *types* are the real ones.
PAYLOAD = {
    "units": [],
    "effecttypes": [
        {"effectTypeID": "36", "name": "attackBonus", "sortCategory": "1"},
        {"effectTypeID": "9", "name": "meleeBonus", "sortCategory": "1"},
        {"effectTypeID": "23", "name": "offensiveMeleeBonus", "sortCategory": "1"},
        {"effectTypeID": "28", "name": "attackUnitAmountFlank", "sortCategory": "4"},
        {"effectTypeID": "19", "name": "wallReduction", "sortCategory": "1"},
        {"effectTypeID": "99", "name": "someEconomyThing", "sortCategory": "7"},
    ],
    "effects": [
        {"effectID": "100", "name": "atk", "effectTypeID": "36", "capID": "10"},
        {"effectID": "101", "name": "atkAlso", "effectTypeID": "36", "capID": "10"},
        {"effectID": "102", "name": "atkOtherCap", "effectTypeID": "36", "capID": "11"},
        {"effectID": "103", "name": "atkUncapped", "effectTypeID": "36", "capID": "99"},
        {"effectID": "110", "name": "melee", "effectTypeID": "9", "capID": "10"},
        {"effectID": "111", "name": "offMelee", "effectTypeID": "23", "capID": "10"},
        {"effectID": "120", "name": "flankUnits", "effectTypeID": "28", "capID": "99"},
        {"effectID": "130", "name": "wallRed", "effectTypeID": "19", "capID": "99"},
        {"effectID": "140", "name": "econ", "effectTypeID": "99", "capID": "99"},
        # Scoped: castles only, and a PvE-only variant.
        {"effectID": "150", "name": "atkCastlesOnly", "effectTypeID": "36", "capID": "99", "areaTypeID": "1,3"},
        {"effectID": "151", "name": "atkPvEOnly", "effectTypeID": "36", "capID": "99", "isPvEFight": "1"},
        {"effectID": "152", "name": "atkPvPOnly", "effectTypeID": "36", "capID": "99", "isPvPFight": "1"},
        {"effectID": "160", "name": "atkOneSpace", "effectTypeID": "36", "capID": "99", "spaceIDs": "10"},
        {
            "effectID": "161",
            "name": "atkWarOnly",
            "effectTypeID": "36",
            "capID": "99",
            "playerRelation": "allianceInWar",
        },
        {"effectID": "162", "name": "atkOneBoss", "effectTypeID": "36", "capID": "99", "raidBossID": "7"},
    ],
    "relicEffects": [
        # Same ids as the plain effects above, deliberately pointing elsewhere:
        # this is the real overlap that makes the id space matter.
        {"id": "100", "effectID": "120", "minimumValue": "5", "maximumValue": "35"},
        {"id": "120", "effectID": "100", "minimumValue": "5", "maximumValue": "35"},
    ],
    "effectCaps": [
        {"capID": "10", "maxTotalBonus": "50"},
        {"capID": "11", "maxTotalBonus": "20"},
        {"capID": "99"},
    ],
    "gems": [
        {"gemID": "400", "setID": "38", "triggerChance": "100", "effects": "100&12,120&5"},
        {"gemID": "401", "wearerID": "2", "effects": "110&8"},
    ],
    "equipment_effects": [
        # 300 maps to the melee effect; 301 and 302 to the capped attack
        # effect, 301 escaping its cap. 100 has no row, so it falls back.
        {"equipmentEffectID": "300", "effectID": "110", "wearerID": "2", "itemGroupID": "1", "bonus": "10"},
        {"equipmentEffectID": "301", "effectID": "100", "wearerID": "2", "ignoreCap": "1", "bonus": "10"},
        {"equipmentEffectID": "302", "effectID": "100", "wearerID": "2", "ignoreCap": "0", "bonus": "10"},
    ],
}


def data() -> GameData:
    return GameData.parse("test", PAYLOAD)


def resolver() -> EffectResolver:
    return EffectResolver(data())


class TestParsing:
    def test_plain_pair(self):
        assert parse_bonus_entries([[100, 25]]) == [Bonus(effect_id=100, value=25)]

    def test_commander_effect_shape(self):
        # Live gli shape: [effect_id, [value], source_tag]
        assert parse_bonus_entries([[111, [40.0], "AB"]]) == [Bonus(effect_id=111, value=40.0, raw_values=(40.0,))]

    def test_relic_bonus_shape(self):
        # A relic item's row: [relic_effect_id, power, [value]]
        assert parse_bonus_entries([[4, 86, [116.3]]]) == [Bonus(effect_id=4, value=116.3, raw_values=(116.3,))]

    def test_junk_entries_are_skipped(self):
        parsed = parse_bonus_entries([[100, 5], "nope", [], [999], [None, [1]], 42])
        assert parsed == [Bonus(effect_id=100, value=5)]

    def test_empty_input(self):
        assert parse_bonus_entries([]) == []
        # A missing block is normal; the parser takes it.
        assert parse_bonus_entries(None) == []  # type: ignore[arg-type]


class TestAccumulation:
    def test_unknown_effects_contribute_nothing(self):
        assert resolver().accumulate([Bonus(effect_id=999999, value=99)], 36) == 0.0

    def test_bonuses_of_one_cap_are_summed(self):
        total = resolver().accumulate([Bonus(effect_id=100, value=10), Bonus(effect_id=101, value=15)], 36)
        assert total == 25

    def test_a_cap_limits_its_own_group(self):
        # Cap 10 tops out at 50.
        total = resolver().accumulate([Bonus(effect_id=100, value=40), Bonus(effect_id=101, value=40)], 36)
        assert total == 50

    def test_separate_caps_add_beyond_either_ceiling(self):
        # 50 from cap 10, 20 from cap 11, and cap 99 is uncapped: the group
        # totals are added with no further ceiling.
        total = resolver().accumulate(
            [
                Bonus(effect_id=100, value=90),
                Bonus(effect_id=102, value=90),
                Bonus(effect_id=103, value=7),
            ],
            36,
        )
        assert total == 50 + 20 + 7

    def test_cap_without_a_ceiling_is_uncapped(self):
        total = resolver().accumulate([Bonus(effect_id=103, value=500), Bonus(effect_id=103, value=500)], 36)
        assert total == 1000

    def test_a_ceiling_of_zero_is_no_ceiling(self):
        # EffectCapVO.parseXml (split.js line 575856): int(maxTotalBonus) || Number.MAX_VALUE
        payload = {
            **PAYLOAD,
            "effects": [{"effectID": "1", "effectTypeID": "36", "capID": "5"}],
            "effectCaps": [{"capID": "5", "maxTotalBonus": "0"}],
        }
        bonuses = [Bonus(effect_id=1, value=40), Bonus(effect_id=1, value=40)]

        assert EffectResolver(GameData.parse("test", payload)).accumulate(bonuses, 36) == 80

    def test_an_effect_without_a_cap_is_uncapped(self):
        payload = {**PAYLOAD, "effects": [{"effectID": "1", "effectTypeID": "36"}]}
        bonuses = [Bonus(effect_id=1, value=400), Bonus(effect_id=1, value=400)]

        assert EffectResolver(GameData.parse("test", payload)).accumulate(bonuses, 36) == 800

    def test_ignore_cap(self):
        bonuses = [Bonus(effect_id=100, value=40), Bonus(effect_id=101, value=40)]
        assert resolver().accumulate(bonuses, 36, ignore_cap=True) == 80

    def test_other_effect_types_are_not_counted(self):
        total = resolver().accumulate([Bonus(effect_id=100, value=10), Bonus(effect_id=110, value=10)], 36)
        assert total == 10

    def test_economy_effects_are_dropped(self):
        bonuses = [Bonus(effect_id=140, value=10)]
        assert resolver().accumulate(bonuses, 99) == 0.0
        assert resolver().accumulate(bonuses, 99, include_economy=True) == 10


class TestScoping:
    def test_area_scoped_effect_only_counts_for_its_areas(self):
        bonuses = [Bonus(effect_id=150, value=30)]

        assert resolver().accumulate(bonuses, 36, area_type=1) == 30
        assert resolver().accumulate(bonuses, 36, area_type=2) == 0.0
        # Unknown target area keeps everything rather than guessing.
        assert resolver().accumulate(bonuses, 36) == 30

    def test_unscoped_effect_counts_everywhere(self):
        assert resolver().accumulate([Bonus(effect_id=100, value=5)], 36, area_type=99) == 5

    def test_space_scoped_effect(self):
        bonuses = [Bonus(effect_id=160, value=10)]

        assert resolver().accumulate(bonuses, 36, space_id=10) == 10
        assert resolver().accumulate(bonuses, 36, space_id=0) == 0.0
        # Unknown space keeps it rather than guessing.
        assert resolver().accumulate(bonuses, 36) == 10

    def test_player_relation_scoped_effect(self):
        bonuses = [Bonus(effect_id=161, value=10)]

        assert resolver().accumulate(bonuses, 36, relation="allianceInWar") == 10
        assert resolver().accumulate(bonuses, 36, relation="sameAlliance") == 0.0
        assert resolver().accumulate(bonuses, 36) == 10

    def test_raid_boss_scoped_effect(self):
        bonuses = [Bonus(effect_id=162, value=10)]

        assert resolver().accumulate(bonuses, 36, raid_boss_id=7) == 10
        assert resolver().accumulate(bonuses, 36, raid_boss_id=8) == 0.0

    def test_an_unconditioned_effect_survives_every_filter(self):
        bonuses = [Bonus(effect_id=100, value=10)]

        assert (
            resolver().accumulate(
                bonuses,
                36,
                area_type=2,
                player_target=False,
                space_id=3,
                relation="samePlayer",
                raid_boss_id=1,
            )
            == 10
        )

    def test_pve_and_pvp_flags(self):
        pve = [Bonus(effect_id=151, value=10)]
        pvp = [Bonus(effect_id=152, value=10)]

        assert resolver().accumulate(pve, 36, player_target=False) == 10
        assert resolver().accumulate(pve, 36, player_target=True) == 0.0
        assert resolver().accumulate(pvp, 36, player_target=True) == 10
        assert resolver().accumulate(pvp, 36, player_target=False) == 0.0
        # Unknown target kind keeps both.
        assert resolver().accumulate(pve, 36) == 10


class TestCombatQuantities:
    def test_attack_multiplier_sums_three_effect_types(self):
        # attackBonus 10 + meleeBonus 5 + offensiveMeleeBonus 20 = 35%
        bonuses = [
            Bonus(effect_id=100, value=10),
            Bonus(effect_id=110, value=5),
            Bonus(effect_id=111, value=20),
        ]

        assert resolver().attack_multiplier(bonuses, melee=True) == 1.35
        # Ranged reads different types, so the melee-only bonuses do not apply.
        assert resolver().attack_multiplier(bonuses, melee=False) == 1.10

    def test_no_bonuses_means_an_unbuffed_multiplier(self):
        assert resolver().attack_multiplier([], melee=True) == 1.0

    def test_flank_unit_bonus_is_a_percentage(self):
        assert resolver().flank_unit_bonus([Bonus(effect_id=120, value=50)]) == 50

    def test_fortification_reductions_are_fractions(self):
        wall, gate, moat = resolver().fortification_reductions([Bonus(effect_id=130, value=25)])

        assert wall == 0.25
        assert (gate, moat) == (0.0, 0.0)


class TestIdSpaces:
    def test_the_same_id_means_different_things(self):
        # id 100 is an attack bonus as a plain effect, but points at the flank
        # unit amount effect as a relic effect.
        plain = Bonus(effect_id=100, value=10)
        relic = Bonus(effect_id=100, value=10, via_relic=True)
        r = resolver()

        plain_effect, relic_effect = r.effect_for(plain), r.effect_for(relic)

        assert plain_effect is not None and relic_effect is not None
        assert plain_effect.effect_type_id == CombatEffectType.ATTACK_BONUS
        assert relic_effect.effect_type_id == CombatEffectType.ATTACK_UNIT_AMOUNT_FLANK

    def test_a_relic_bonus_is_not_counted_in_the_plain_space(self):
        relic = [Bonus(effect_id=100, value=10, via_relic=True)]

        assert resolver().accumulate(relic, CombatEffectType.ATTACK_BONUS) == 0.0
        assert resolver().accumulate(relic, CombatEffectType.ATTACK_UNIT_AMOUNT_FLANK) == 10

    def test_unknown_relic_id_contributes_nothing(self):
        assert resolver().accumulate([Bonus(effect_id=99999, value=5, via_relic=True)], 36) == 0.0

    def test_an_equipment_id_resolves_through_its_row(self):
        # Equipment effect 300 is the melee effect 110, not plain effect 300.
        effect = resolver().effect_for(Bonus(effect_id=300, value=10, via_equipment=True))

        assert effect is not None and effect.effect_id == 110
        assert resolver().effect_for(Bonus(effect_id=300, value=10)) is None

    def test_an_equipment_id_without_a_row_is_a_plain_effect_id(self):
        effect = resolver().effect_for(Bonus(effect_id=100, value=10, via_equipment=True))

        assert effect is not None and effect.effect_id == 100

    def test_an_ignore_cap_bonus_has_its_own_uncapped_group(self):
        # Cap 10 tops out at 50. The ignoreCap bonus stacks beside that group
        # (EquipmentBonusVO.capID is -1) instead of spending its budget.
        bonuses = [
            Bonus(effect_id=302, value=40, via_equipment=True),
            Bonus(effect_id=301, value=40, via_equipment=True),
            Bonus(effect_id=101, value=10),
            Bonus(effect_id=301, value=30, via_equipment=True),
        ]

        assert resolver().accumulate(bonuses, 36) == 50 + 70

    def test_ignore_cap_is_read_as_the_client_reads_a_boolean(self):
        game = data()

        assert game.equipment_effects[301].ignore_cap is True
        assert game.equipment_effects[302].ignore_cap is False
        assert game.equipment_effects[300].ignore_cap is False


class TestCommanderBonuses:
    def test_bonuses_come_from_effects_area_effects_and_equipment(self):
        commander = Commander.model_validate(
            {
                "ID": 1,
                "E": [[110, [40.0], "AB"]],
                "AE": [[120, [50.0], "RH"]],
                # equipmentTypeID 1 = not a relic, so equipment effect ids.
                "EQ": [[6406756464, 1, 2, 5, -1, [[300, [10.0]], [100, 5.0]], -1, -1, 0, -1, -1, 1]],
            }
        )

        bonuses = commander_bonuses(commander, game_data=data())

        # LordVO.getUniqueBoni adds the equipment slots before E and AE
        assert bonuses == [
            Bonus(effect_id=300, value=10.0, via_equipment=True, raw_values=(10.0,)),
            Bonus(effect_id=100, value=5.0, via_equipment=True, raw_values=(5.0,)),
            Bonus(effect_id=110, value=40.0, raw_values=(40.0,)),
            Bonus(effect_id=120, value=50.0, raw_values=(50.0,)),
        ]
        # 40 from effect 110 plus 10 from equipment effect 300, which is 110 too.
        assert resolver().accumulate(bonuses, CombatEffectType.MELEE_BONUS) == 50.0
        assert resolver().accumulate(bonuses, CombatEffectType.ATTACK_BONUS) == 5.0

    def test_relic_equipment_bonuses_are_tagged(self):
        # equipmentTypeID 3 = relic.
        commander = Commander.model_validate(
            {"ID": 1, "EQ": [[6291449662, 6, 2, 15, -1, [[100, 91, [13.7]]], -1, -1, 0, -1, -1, 3]]}
        )

        bonuses = commander_bonuses(commander, game_data=data())

        assert bonuses == [Bonus(effect_id=100, value=13.7, via_relic=True, raw_values=(13.7,))]
        # Resolved in the relic space, this is a flank unit bonus, not an
        # attack bonus.
        assert resolver().flank_unit_bonus(bonuses) == 13.7
        assert resolver().attack_multiplier(bonuses, melee=True) == 1.0

    def test_aci_area_effects_replace_the_commanders_own(self):
        commander = Commander.model_validate({"ID": 1, "E": [[110, [40.0], "AB"]], "AE": [[120, [50.0], "RH"]]})
        aci = [Bonus(effect_id=120, value=30.0)]

        assert commander_bonuses(commander, area_effects=aci, game_data=data()) == [
            Bonus(effect_id=110, value=40.0, raw_values=(40.0,)),
            Bonus(effect_id=120, value=30.0),
        ]
        # LordVO's areaEffects setter ignores an empty list.
        assert commander_bonuses(commander, area_effects=[], game_data=data()) == commander_bonuses(
            commander, game_data=data()
        )

    def test_a_slotted_gem_adds_its_bonuses(self):
        # Index 10 is the gem id; its effects are plain effect ids.
        commander = Commander.model_validate(
            {"ID": 1, "EQ": [[1, 2, 2, 5, -1, [[300, [10.0]]], -1, -1, 0, -1, 400, 1]]}
        )

        bonuses = commander_bonuses(commander, game_data=data())

        assert bonuses == [
            Bonus(effect_id=300, value=10.0, via_equipment=True, raw_values=(10.0,)),
            Bonus(effect_id=100, value=12.0),
            Bonus(effect_id=120, value=5.0),
        ]
        assert resolver().accumulate(bonuses, CombatEffectType.ATTACK_BONUS) == 12.0
        assert resolver().flank_unit_bonus(bonuses) == 5.0

    def test_a_gem_missing_from_the_table_adds_nothing(self):
        commander = Commander.model_validate({"ID": 1, "EQ": [[1, 2, 2, 5, -1, [], -1, -1, 0, -1, 999, 1]]})

        assert commander_bonuses(commander, game_data=data()) == []

    def test_a_relic_gem_adds_its_relic_bonuses(self):
        # EQ[12] = [relic_type, relic_category, might, gem]; the gem's bonuses
        # at gem[4] are relic rows, so relic id 120 is attack effect 100.
        gem = [77, 5, 2, 900, [[120, 60, [7.5]]], 0]
        commander = Commander.model_validate(
            {"ID": 1, "EQ": [[1, 2, 2, 15, -1, [[100, 91, [13.7]]], -1, -1, 0, -1, -1, 3, [5, 2, 1200, gem]]]}
        )

        bonuses = commander_bonuses(commander, game_data=data())

        assert bonuses == [
            Bonus(effect_id=100, value=13.7, via_relic=True, raw_values=(13.7,)),
            Bonus(effect_id=120, value=7.5, via_relic=True, raw_values=(7.5,)),
        ]
        assert resolver().accumulate(bonuses, CombatEffectType.ATTACK_BONUS) == 7.5

    def test_a_relic_item_with_index_12_ignores_the_index_10_gem(self):
        # RelicEquipmentVO replaces the index 10 gem with EQ[12][3], here empty.
        commander = Commander.model_validate(
            {"ID": 1, "EQ": [[1, 2, 2, 15, -1, [], -1, -1, 0, -1, 400, 3, [5, 2, 1200, []]]]}
        )

        assert commander_bonuses(commander, game_data=data()) == []

    def test_a_short_relic_item_keeps_its_index_10_gem(self):
        commander = Commander.model_validate({"ID": 1, "EQ": [[1, 2, 2, 15, -1, [], -1, -1, 0, -1, 401, 3]]})

        assert commander_bonuses(commander, game_data=data()) == [Bonus(effect_id=110, value=8.0)]

    def test_a_bare_commander_grants_nothing(self):
        assert commander_bonuses(Commander.model_validate({"ID": 1}), game_data=data()) == []

    def test_malformed_equipment_is_skipped(self):
        commander = Commander.model_validate({"ID": 1, "EQ": [[1, 2], "junk", [1, 2, 3, 4, 5, "not a list"]]})
        assert commander_bonuses(commander, game_data=data()) == []


# The lords rows of items v786.03
DEFAULT_LORDS = [
    {"lordID": "-14", "type": "Premium", "wearerID": "2", "effects": "57&23,61&19,62&19"},
    {
        "lordID": "-15",
        "generalID": "106",
        "type": "Dungeongeneral",
        "wearerID": "2",
        "effects": "57&14,58&12,61&12,62&10",
    },
]


def lords_data() -> GameData:
    return GameData.parse("786.03", {**PAYLOAD, "lords": DEFAULT_LORDS})


class TestDefaultCommanderBonuses:
    """DefaultLordVO.getUniqueBoni: the lords row's effects, then E and AE."""

    def test_a_robber_baron_attack_commander_has_its_row_effects(self):
        commander = Commander.model_validate({"DLID": -15, "WID": 2})
        assert commander_bonuses(commander, game_data=lords_data()) == [
            Bonus(effect_id=57, value=14.0, via_equipment=True),
            Bonus(effect_id=58, value=12.0, via_equipment=True),
            Bonus(effect_id=61, value=12.0, via_equipment=True),
            Bonus(effect_id=62, value=10.0, via_equipment=True),
        ]

    def test_the_premium_commander_has_its_row_effects_e_and_ae_and_no_equipment(self):
        commander = Commander.model_validate(
            {"ID": -14, "E": [[110, [5.0], "AB"]], "AE": [[120, [50.0], "RH"]], "EQ": [item(38, slot=1)]}
        )
        assert commander_bonuses(commander, game_data=lords_data()) == [
            Bonus(effect_id=57, value=23.0, via_equipment=True),
            Bonus(effect_id=61, value=19.0, via_equipment=True),
            Bonus(effect_id=62, value=19.0, via_equipment=True),
            Bonus(effect_id=110, value=5.0, raw_values=(5.0,)),
            Bonus(effect_id=120, value=50.0, raw_values=(50.0,)),
        ]

    def test_a_default_castellan_built_without_equipment_has_no_row_effects(self):
        # getDefaultLordWithoutEquipmentByID returns the row parsed with parseFromXml(row, false)
        commander = Commander.model_validate(
            {"ID": -14, "E": [[110, [5.0], "AB"]], "AE": [[120, [50.0], "RH"]], "without_equipment": True}
        )
        assert commander_bonuses(commander, game_data=lords_data()) == [
            Bonus(effect_id=110, value=5.0, raw_values=(5.0,)),
            Bonus(effect_id=120, value=50.0, raw_values=(50.0,)),
        ]

    def test_aci_area_effects_replace_its_own(self):
        commander = Commander.model_validate({"ID": -14, "AE": [[120, [50.0], "RH"]]})
        aci = [Bonus(effect_id=121, value=3.0)]
        assert commander_bonuses(commander, area_effects=aci, game_data=lords_data())[-1] == aci[0]

    def test_a_default_commander_without_a_row_grants_nothing(self):
        commander = Commander.model_validate({"ID": -99, "E": [[110, [5.0], "AB"]]})
        assert commander_bonuses(commander, game_data=lords_data()) == []


SET_PAYLOAD = dict(
    PAYLOAD,
    effecttypes=[
        *PAYLOAD["effecttypes"],
        {"effectTypeID": "10", "name": "rangeBonus", "sortCategory": "1"},
        {"effectTypeID": "179", "name": "attackUnitAmountReinforcementBonus", "sortCategory": "4"},
        {"effectTypeID": "180", "name": "attackUnitAmountReinforcementBoost", "sortCategory": "4"},
    ],
    effects=[
        *PAYLOAD["effects"],
        {"effectID": "170", "name": "range", "effectTypeID": "10", "capID": "99"},
        {"effectID": "171", "name": "yardBonus", "effectTypeID": "179", "capID": "99"},
        {"effectID": "172", "name": "yardBoost", "effectTypeID": "180", "capID": "99"},
    ],
    equipment_sets=[
        # Set 38 grants equipment effect 300 (melee) from 2 pieces and 301 (uncapped attack) from 3
        {"ID": "1", "setID": "38", "neededItems": "2", "effects": "300&5"},
        {"ID": "2", "setID": "38", "neededItems": "3", "effects": "301&7,300&1"},
        {"ID": "3", "setID": "39", "neededItems": "1", "effects": "302&2"},
    ],
)


def set_data() -> GameData:
    return GameData.parse("test", SET_PAYLOAD)


def item(set_id: int, gem_id: int = -1, slot: int = 1, equipment_type: int = 1) -> list:
    return [1, slot, 2, 5, -1, [], -1, set_id, 0, -1, gem_id, equipment_type]


class TestEquipmentSetBonuses:
    def test_set_rows_are_grouped_by_set_in_order(self):
        bonuses = set_data().equipment_sets[EquipmentSetId(38)].bonuses
        assert [(bonus.equipment_effect_id, bonus.needed_items) for bonus in bonuses] == [(300, 2), (301, 3), (300, 3)]

    def test_worn_set_items_reach_each_threshold(self):
        commander = Commander.model_validate({"ID": 1, "EQ": [item(38, slot=1), item(38, slot=2)]})
        assert commander_bonuses(commander, game_data=set_data()) == [
            Bonus(effect_id=300, value=5.0, via_equipment=True)
        ]

        commander = Commander.model_validate({"ID": 1, "EQ": [item(38, slot=1), item(38, slot=2), item(38, slot=3)]})
        assert equipment_set_bonuses(commander.worn_items(), game_data=set_data()) == [
            Bonus(effect_id=300, value=5.0, via_equipment=True),
            Bonus(effect_id=301, value=7.0, via_equipment=True),
            Bonus(effect_id=300, value=1.0, via_equipment=True),
        ]

    def test_set_bonuses_come_after_the_area_effects(self):
        commander = Commander.model_validate({"ID": 1, "AE": [[120, [50.0], "RH"]], "EQ": [item(39, slot=1)]})
        assert commander_bonuses(commander, game_data=set_data()) == [
            Bonus(effect_id=120, value=50.0, raw_values=(50.0,)),
            Bonus(effect_id=302, value=2.0, via_equipment=True),
        ]

    def test_a_set_gem_counts_once_however_many_items_hold_it(self):
        # Gem 400 belongs to set 38
        one_item = Commander.model_validate({"ID": 1, "EQ": [item(38, gem_id=400, slot=1)]})
        assert Bonus(effect_id=300, value=5.0, via_equipment=True) in commander_bonuses(one_item, game_data=set_data())

        two_gems = Commander.model_validate(
            {"ID": 1, "EQ": [item(-1, gem_id=400, slot=1), item(-1, gem_id=400, slot=2)]}
        )
        assert equipment_set_bonuses(two_gems.worn_items(), game_data=set_data()) == []

    def test_items_without_a_set_and_relic_gems_count_toward_none(self):
        relic = [*item(38, gem_id=400, slot=2, equipment_type=3), [5, 2, 1200, []]]
        commander = Commander.model_validate({"ID": 1, "EQ": [item(-1, slot=1), relic]})
        assert equipment_set_bonuses(commander.worn_items(), game_data=set_data()) == []

    def test_only_worn_items_count(self):
        # Two items for the same slot: the later one is worn
        commander = Commander.model_validate({"ID": 1, "EQ": [item(38, slot=1), item(38, slot=1)]})
        assert equipment_set_bonuses(commander.worn_items(), game_data=set_data()) == []

    def test_set_bonuses_resolve_through_the_equipment_effect_table(self):
        commander = Commander.model_validate({"ID": 1, "EQ": [item(38, slot=1), item(38, slot=2), item(38, slot=3)]})
        bonuses = commander_bonuses(commander, game_data=set_data())
        assert EffectResolver(set_data()).accumulate(bonuses, CombatEffectType.MELEE_BONUS) == 6.0
        assert EffectResolver(set_data()).accumulate(bonuses, CombatEffectType.ATTACK_BONUS) == 7.0


class TestAreaTypeBelowZero:
    """``BonusVO.matchesConditions`` checks the area type and the space only above -1."""

    def test_an_area_type_below_zero_keeps_every_effect(self):
        bonuses = [Bonus(effect_id=150, value=10.0), Bonus(effect_id=151, value=5.0)]
        resolver = EffectResolver(set_data())
        castle = attacker_flank_effects(resolver, bonuses, area_type=1, player_target=True)
        camp = attacker_flank_effects(resolver, bonuses, area_type=2, player_target=False)
        assert (castle.melee_bonus, camp.melee_bonus) == (1.1, 1.05)
        assert attacker_flank_effects(resolver, bonuses, area_type=-1, player_target=True).melee_bonus == 1.1
        assert attacker_flank_effects(resolver, bonuses, area_type=-1).melee_bonus == 1.15
        assert attacker_flank_effects(resolver, bonuses, area_type=-1) == attacker_flank_effects(resolver, bonuses)

    def test_a_space_below_zero_keeps_every_effect(self):
        effect = EffectDef.model_validate({"effectID": "160", "effectTypeID": "36", "spaceIDs": "10"})
        assert not effect.applies_to_space(3)
        assert effect.applies_to_space(10)
        assert effect.applies_to_space(-1)
        assert effect.applies_to_space(None)


# =============================================================================
# Non-equipment bonus sources
# =============================================================================

SOURCE_PAYLOAD = dict(
    PAYLOAD,
    constructionItems=[
        # The real shape: the flank unit limit item grants +2% per level, so
        # level 15 is the +30% a player sees on the flanks.
        {"constructionItemID": "440", "name": "attackUnitAmountFlank", "level": "15", "effects": "120&30"},
        {"constructionItemID": "1", "name": "barracksCost", "level": "1", "effects": "140&5"},
    ],
    alliancebuffs=[{"allianceBuffID": "7", "allianceBuffSeriesID": "3", "level": "4", "effects": "100&12"}],
    globalEffects=[{"globalEffectID": "5", "name": "attackBoost", "effects": "100&13,110&4"}],
    sceatSkills=[{"skillID": "41", "level": "1", "effects": "100&6"}],
    generalSkills=[{"skillID": "10110201", "generalID": "101", "name": "Aspect", "effects": "110&9"}],
    legendskills=[
        {"skillID": "1", "level": "1", "effectType": "gateReduction", "totalEffectValue": "3"},
        {"skillID": "2", "level": "2", "effectType": "gateReduction", "totalEffectValue": "7"},
        {"skillID": "9", "level": "1", "effectType": "wallReduction", "totalEffectValue": "5"},
    ],
)


def source_data() -> GameData:
    return GameData.parse("test", SOURCE_PAYLOAD)


def spec_bonuses(effects: str | None) -> list[Bonus]:
    """The bonuses of an ``effects`` column, read through a row that has one."""
    return effect_value_bonuses(GlobalEffectDef.model_validate({"globalEffectID": 1, "effects": effects}).effects)


class TestEffectSpec:
    def test_single_and_multiple(self):
        assert spec_bonuses("66&30") == [Bonus(effect_id=66, value=30)]
        assert spec_bonuses("100&13,110&4") == [
            Bonus(effect_id=100, value=13),
            Bonus(effect_id=110, value=4),
        ]

    def test_junk_is_skipped(self):
        assert spec_bonuses("66&30,broken,&,7&") == [Bonus(effect_id=66, value=30)]
        assert spec_bonuses(None) == []

    def test_an_equipment_effect_is_marked(self):
        row = DefaultCommanderDef.model_validate({"lordID": "-14", "effects": "12&5"})

        assert effect_value_bonuses(row.effects) == [Bonus(effect_id=12, value=5, via_equipment=True)]


class TestSources:
    def test_construction_items(self):
        game = source_data()

        bonuses = construction_item_bonuses([440], game_data=game)

        assert bonuses == [Bonus(effect_id=120, value=30)]
        # Resolves as a flank unit limit, which is what the item is named for.
        assert EffectResolver(game).flank_unit_bonus(bonuses) == 30

    def test_unknown_ids_are_ignored(self):
        assert construction_item_bonuses([999999], game_data=source_data()) == []

    def test_alliance_global_sceat_and_general_sources(self):
        game = source_data()

        assert alliance_buff_bonuses([AllianceBuffId(7)], game_data=game) == [Bonus(effect_id=100, value=12)]
        assert global_effect_bonuses([5], game_data=game) == [
            Bonus(effect_id=100, value=13),
            Bonus(effect_id=110, value=4),
        ]
        assert sceat_skill_bonuses([41], game_data=game) == [Bonus(effect_id=100, value=6)]
        assert general_skill_bonuses([10110201], game_data=game) == [Bonus(effect_id=110, value=9)]

    def test_sources_combine_into_one_total(self):
        game = source_data()
        r = EffectResolver(game)
        bonuses = [
            *alliance_buff_bonuses([AllianceBuffId(7)], game_data=game),
            *global_effect_bonuses([5], game_data=game),
            *sceat_skill_bonuses([41], game_data=game),
        ]

        # Effect 100 is an attack bonus in cap 10, which tops out at 50.
        assert r.accumulate(bonuses, CombatEffectType.ATTACK_BONUS) == 12 + 13 + 6

    def test_general_passives_leave_out_ability_skills(self):
        # GeneralVO.getPassiveSkills drops a skill with an unlockAbility (178)
        # effect, whatever else it carries.
        payload = dict(
            SOURCE_PAYLOAD,
            effects=[*PAYLOAD["effects"], {"effectID": "170", "name": "unlock", "effectTypeID": "178", "capID": "99"}],
            generalSkills=[
                {"skillID": "1", "generalID": "101", "effects": "110&9"},
                {"skillID": "2", "generalID": "101", "effects": "170&5,120&40"},
            ],
        )
        game = GameData.parse("test", payload)

        assert general_passive_bonuses([1, 2, 999], game_data=game) == [Bonus(effect_id=110, value=9)]

    def test_the_attack_dialog_list_joins_commander_area_and_general(self):
        game = source_data()
        commander = Commander.model_validate({"ID": 1, "E": [[100, [3.0], "A"]], "AE": [[120, [50.0], "RH"]]})
        area = [Bonus(effect_id=110, value=7)]

        bonuses = attack_dialog_bonuses(commander, area_effects=area, general_skill_ids=[10110201], game_data=game)

        assert bonuses == [
            Bonus(effect_id=100, value=3.0, raw_values=(3.0,)),
            Bonus(effect_id=110, value=7),
            Bonus(effect_id=110, value=9),
        ]
        assert attack_dialog_bonuses(None, area_effects=area, game_data=game) == area

    def test_legend_skills_sum_by_effect_type_name(self):
        game = source_data()

        assert legendary_skill_value([1, 2], "gateReduction", game_data=game) == 10
        assert legendary_skill_value([1, 9], "wallReduction", game_data=game) == 5
        assert legendary_skill_value([1], "moatReduction", game_data=game) == 0
        assert legendary_skill_value([999], "gateReduction", game_data=game) == 0


class TestAttackerFlankEffects:
    def test_built_from_a_commander_s_bonuses(self):
        game = source_data()
        r = EffectResolver(game)
        # attackBonus 10 + meleeBonus 5 + offensiveMeleeBonus 20 = +35% melee,
        # attackBonus alone for ranged, plus a wall reduction.
        bonuses = [
            Bonus(effect_id=100, value=10),
            Bonus(effect_id=110, value=5),
            Bonus(effect_id=111, value=20),
            Bonus(effect_id=130, value=25),
        ]

        effects = attacker_flank_effects(r, bonuses)

        assert effects.melee_bonus == 1.35
        assert effects.range_bonus == 1.10
        assert effects.wall_reduction == 0.25
        assert (effects.gate_reduction, effects.moat_reduction) == (0.0, 0.0)

    # A support tool with every column getAttackerFlankEffectVO reads, and an
    # attackBonus (36) effect of its own.
    SUPPORT_TOOL: ClassVar[dict] = {
        "wodID": "700",
        "name": "Banner",
        "typ": "Attack",
        "slotTypes": "10",
        "wallBonus": "10",
        "offMeleeBonus": "5",
        "offRangeBonus": "3",
        "defRangeBonus": "20",
        "effects": "100&15",
    }
    COMMANDER: ClassVar[list] = [
        Bonus(effect_id=100, value=10),
        Bonus(effect_id=110, value=5),
        Bonus(effect_id=111, value=20),
        Bonus(effect_id=130, value=25),
    ]

    def test_legend_skills_and_support_tools_join_the_commander(self):
        game = GameData.parse("test", dict(SOURCE_PAYLOAD, units=[self.SUPPORT_TOOL]))
        tool = game.get_tool(700)
        assert tool is not None

        effects = attacker_flank_effects(
            EffectResolver(game), self.COMMANDER, legendary_skill_ids=[1, 2, 9], legendary=True, support_tools=[tool]
        )

        # FightScreenHelper.getAttackerFlankEffectVO in node, for the same
        # commander terms, Legendary skills and tool.
        assert (
            effects.melee_bonus,
            effects.range_bonus,
            effects.wall_reduction,
            effects.gate_reduction,
            effects.moat_reduction,
            effects.defender_range_reduction,
        ) == (1.55, 1.28, 0.4, 0.1, 0.0, 0.2)

    def test_legend_skills_need_a_legendary_fight(self):
        effects = attacker_flank_effects(
            EffectResolver(source_data()), self.COMMANDER, legendary_skill_ids=[1, 2, 9], legendary=False
        )

        # The same getAttackerFlankEffectVO run with isLegendaryFight false.
        assert (effects.melee_bonus, effects.range_bonus, effects.wall_reduction, effects.gate_reduction) == (
            1.35,
            1.1,
            0.25,
            0.0,
        )

    def test_no_bonuses_is_an_unbuffed_attack(self):
        effects = attacker_flank_effects(EffectResolver(source_data()), [])

        assert effects.melee_bonus == 1.0
        assert effects.range_bonus == 1.0

    def test_scoping_is_passed_through(self):
        game = source_data()
        r = EffectResolver(game)
        # Effect 150 is scoped to area types 1 and 3.
        bonuses = [Bonus(effect_id=150, value=30)]

        assert attacker_flank_effects(r, bonuses, area_type=1).melee_bonus == 1.30
        assert attacker_flank_effects(r, bonuses, area_type=2).melee_bonus == 1.0

    def test_a_buffed_attacker_changes_which_unit_wins(self):
        # The whole point of wiring this in: multipliers decide the pick.
        from empire_core.combat import Inventory, pick_soldier_stack
        from empire_core.gamedata import GameData

        units = GameData.parse(
            "test",
            {
                "units": [
                    {"wodID": 1, "role": "melee", "meleeAttack": "100", "fightType": "0"},
                    {"wodID": 2, "role": "ranged", "rangeAttack": "120", "fightType": "0"},
                ]
            },
        )
        unbuffed = pick_soldier_stack(10, Inventory({1: 100, 2: 100}), game_data=units)
        melee_buffed = pick_soldier_stack(
            10, Inventory({1: 100, 2: 100}), attacker=AttackerFlankEffects(melee_bonus=2.0), game_data=units
        )

        assert (unbuffed or (0, 0))[0] == 2
        assert (melee_buffed or (0, 0))[0] == 1


class TestGlobalUnitAttackBonus:
    """The only thing that buffs a unit's attack value."""

    PAYLOAD = dict(
        PAYLOAD,
        effecttypes=[*PAYLOAD["effecttypes"], {"effectTypeID": "148", "name": "attackBonusUnit"}],
        effects=[
            *PAYLOAD["effects"],
            {"effectID": "273", "name": "attackBonusUnit", "effectTypeID": "148", "capID": "99"},
        ],
        # Live shape: a per-unit map, not a single value.
        globalEffects=[
            {"globalEffectID": "5", "name": "attackBoostSpeermanBowman", "effects": "273&602+13#608+13"},
            {"globalEffectID": "9", "name": "attackBoostElite", "effects": "273&9+60#10+60"},
            {"globalEffectID": "1", "name": "CooldownReduction", "effects": "100&50"},
            {
                "globalEffectID": "11",
                "name": "attackBoostLowLevels",
                "effects": "273&602+13",
                "minLevel": 10,
                "maxLevel": "30",
            },
        ],
    )

    def data(self):
        return GameData.parse("test", self.PAYLOAD)

    def test_per_unit_map_is_parsed(self):
        bonuses = global_unit_attack_bonuses([5], game_data=self.data())

        assert bonuses == {602: 13.0, 608: 13.0}

    def test_only_active_effects_count(self):
        assert global_unit_attack_bonuses([], game_data=self.data()) == {}
        assert global_unit_attack_bonuses([999], game_data=self.data()) == {}

    def test_effects_of_other_types_are_ignored(self):
        # Effect 100 is an attack bonus, not a per-unit one.
        assert global_unit_attack_bonuses([1], game_data=self.data()) == {}

    def test_several_active_effects_combine(self):
        bonuses = global_unit_attack_bonuses([5, 9], game_data=self.data())

        assert bonuses == {602: 13.0, 608: 13.0, 9: 60.0, 10: 60.0}

    def test_a_live_strength_replaces_the_tables(self):
        # the GLOBAL_EFFECT event sends [id, seconds_left, strength]; one scalar lands on every unit
        # in the map.
        bonuses = global_unit_attack_bonuses([[5, 3600, 25]], game_data=self.data())

        assert bonuses == {602: 25.0, 608: 25.0}

    def test_a_strength_of_minus_one_leaves_the_table_alone(self):
        assert global_unit_attack_bonuses([[5, 3600, -1]], game_data=self.data()) == {602: 13.0, 608: 13.0}

    def test_an_effect_is_skipped_outside_its_level_bracket(self):
        game = self.data()

        assert global_unit_attack_bonuses([11], player_level=20, game_data=game) == {602: 13.0}
        assert global_unit_attack_bonuses([11], player_level=70, game_data=game) == {}
        assert global_unit_attack_bonuses([11], player_level=5, game_data=game) == {}
        # No level to check against, so the bracket is not applied.
        assert global_unit_attack_bonuses([11], game_data=game) == {602: 13.0}

    def test_an_absent_ceiling_is_not_a_bar(self):
        assert global_unit_attack_bonuses([5], player_level=70, game_data=self.data()) == {602: 13.0, 608: 13.0}

    def test_a_boosted_effect_adds_the_boost_to_its_strength(self):
        # addBuffStrengthValue: the effect's strength plus the booster's BV, on every unit
        boosts: dict[GlobalEffect | int, float] = {GlobalEffect.ATTACK_BOOST_SPEERMAN_BOWMAN: 50.0}

        assert global_unit_attack_bonuses([5], boosts=boosts, game_data=self.data()) == {602: 63.0, 608: 63.0}
        assert global_unit_attack_bonuses([[5, 47884, 10]], boosts=boosts, game_data=self.data()) == {
            602: 60.0,
            608: 60.0,
        }

    def test_the_boost_lands_on_the_first_units_strength_as_an_int(self):
        # setEffectStrength writes one value for every key, and EffectValueMap parses it with parseInt
        game = GameData.parse(
            "test",
            dict(self.PAYLOAD, globalEffects=[{"globalEffectID": "5", "effects": "273&602+13#608+99"}]),
        )

        assert global_unit_attack_bonuses([5], boosts={5: 2.5}, game_data=game) == {602: 15.0, 608: 15.0}
        assert global_unit_attack_bonuses([5], game_data=game) == {602: 13.0, 608: 99.0}

    def test_only_the_boosted_effects_are_boosted(self):
        bonuses = global_unit_attack_bonuses(
            [5, 9], boosts={GlobalEffect.ATTACK_BOOST_SPEERMAN_BOWMAN: 7}, game_data=self.data()
        )

        assert bonuses == {602: 20.0, 608: 20.0, 9: 60.0, 10: 60.0}
        assert global_unit_attack_bonuses([9], boosts={5: 50.0}, game_data=self.data()) == {9: 60.0, 10: 60.0}

    def test_the_buff_is_added_before_the_multiplier(self):
        # The client adds the flat buff to the raw attack, then multiplies.
        from empire_core.gamedata import UnitStats

        unit = UnitStats.model_validate({"wodID": 602, "role": "melee", "meleeAttack": "100"})
        effects = AttackerFlankEffects(melee_bonus=2.0)

        plain = effects.soldier_stack_attack_value(unit, 10, 10)
        buffed = effects.soldier_stack_attack_value(unit, 10, 10, attack_bonus=13)

        assert plain == 2000
        assert buffed == (100 + 13) * 2 * 10

    def test_the_buff_never_lifts_a_unit_off_the_floor(self):
        # buffedMeleeAttack guards on the raw column: a melee unit with no melee
        # attack is worth nothing, buffed or not.
        from empire_core.gamedata import UnitStats

        unit = UnitStats.model_validate({"wodID": 602, "role": "melee", "meleeAttack": "0"})

        assert AttackerFlankEffects().soldier_stack_attack_value(unit, 10, 10, attack_bonus=13) == 0

    def test_a_commander_carrying_the_same_effect_type_does_not_buff_units(self):
        # Verified in the client: buffedMeleeAttack reads only the active
        # global-effect event, so a lord-side type 148 bonus does nothing here.
        game = self.data()
        commander_side = EffectResolver(game).accumulate([Bonus(effect_id=273, value=195)], 148)

        assert commander_side == 195  # it resolves...
        assert global_unit_attack_bonuses([], game_data=game) == {}  # ...but never reaches a unit


class TestKeyedEffectValues:
    """A wod-id-keyed effect sends [wod_id, value]; the id is not the strength."""

    PAYLOAD = dict(
        PAYLOAD,
        effecttypes=[*PAYLOAD["effecttypes"], {"effectTypeID": "148", "name": "attackBonusUnit"}],
        effects=[
            *PAYLOAD["effects"],
            # A live relic row: despite the name it sits in the plain table.
            {
                "effectID": "22001",
                "name": "relicAttackBonusUnitKingsguardAttacker",
                "effectTypeID": "148",
                "capID": "99",
            },
        ],
    )

    def game(self):
        return GameData.parse("test", self.PAYLOAD)

    def test_the_strength_is_the_value_not_the_wod_id(self):
        # [wod_id 602, 13%] - a naive read makes this a 602% bonus.
        bonus = parse_bonus_entries([[22001, 86, [602, 13]]])[0]

        assert bonus.raw_values == (602.0, 13.0)
        assert bonus.strength(148) == 13.0
        assert EffectResolver(self.game()).accumulate([bonus], 148) == 13.0

    def test_a_live_keyed_entry_from_the_wire(self):
        # Straight out of an aci capture: effect 97 unitSpeedBoost, type 102,
        # four units at 6/6/5/5. The first number is a wod id.
        payload = dict(
            self.PAYLOAD,
            effecttypes=[*self.PAYLOAD["effecttypes"], {"effectTypeID": "102", "name": "unitSpeedBoost"}],
            effects=[
                *self.PAYLOAD["effects"],
                {"effectID": "97", "name": "unitSpeedBoost", "effectTypeID": "102", "capID": "99"},
            ],
        )
        game = GameData.parse("test", payload)
        bonus = parse_bonus_entries([[97, [628, 6.0, 630, 6.0, 631, 5.0, 636, 5.0], "RH"]])[0]

        assert bonus.strength(102) == 6.0
        assert EffectResolver(game).accumulate([bonus], 102) == 6.0

    def test_support_unit_effects_read_the_unit_count(self):
        # EquippableEffectValueSupportUnits, types 47 and 51: [wod_id 655, 10 units]
        for effect_type in (47, 51):
            assert parse_bonus_entries([[1, [655, 10.0]]])[0].strength(effect_type) == 10.0

    def test_a_currency_boost_reads_its_value(self):
        # EffectValueCurrencyBoost, type 168, also takes the pair nested once
        assert parse_bonus_entries([[1, [31, 25.0]]])[0].strength(168) == 25.0
        assert parse_bonus_entries([[1, [[31, 25.0]]]])[0].strength(168) == 25.0

    def test_a_reserve_unit_mutation_reads_its_value(self):
        # EffectValueMutateReserveUnit, type 214
        assert parse_bonus_entries([[1, [620, 3.0]]])[0].strength(214) == 3.0

    def test_an_id_list_effect_keeps_its_first_number(self):
        # EffectValueIdList's strength getter returns idList[0], so for these
        # types the first number really is the value.
        bonus = parse_bonus_entries([[90, [12.0, 34.0]]])[0]

        assert bonus.strength(90) == 12.0

    def test_an_unkeyed_effect_still_reads_its_first_number(self):
        bonus = parse_bonus_entries([[100, 86, [40.0]]])[0]

        assert bonus.strength(36) == 40.0

    def test_a_keyed_spec_string_is_parsed_as_pairs(self):
        bonus = spec_bonuses("22001&602+13#608+13")[0]

        assert bonus.raw_values == (602.0, 13.0, 608.0, 13.0)
        assert bonus.strength(148) == 13.0


class TestEffectTypeIds:
    def test_keyed_effect_types_are_the_clients_map_valued_types(self):
        from empire_core.combat.bonuses import KEYED_EFFECT_TYPES

        # EffectTypeEnum registrations with a map or wod-id value (bundle line 1322).
        assert KEYED_EFFECT_TYPES == {47, 51, 70, 71, 72, 102, 148, 149, 150, 154, 168, 188, 208, 213, 214, 1026}
        assert all(isinstance(t, CombatEffectType) for t in KEYED_EFFECT_TYPES)

    def test_defender_and_tool_types_match_the_client(self):
        assert (CombatEffectType.WALL_BONUS, CombatEffectType.GATE_BONUS, CombatEffectType.MOAT_BONUS) == (6, 7, 8)
        assert (CombatEffectType.DEFENSE_BONUS, CombatEffectType.DEFENSE_BOOST_YARD) == (31, 32)
        assert (CombatEffectType.DEFENSE_BOOST_FRONT, CombatEffectType.DEFENSE_BOOST_FLANK) == (49, 50)
        assert (CombatEffectType.UNLOCK_ABILITY, CombatEffectType.CRAFTING_QUEUE_PRODUCTION_BOOST) == (178, 188)
        assert (CombatEffectType.MELEE_DEFENSE_MALUS, CombatEffectType.RANGE_DEFENSE_MALUS) == (215, 217)
