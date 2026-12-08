"""Attack-side request and reply models, checked against the payloads the game client builds."""

import json

import pytest
from pydantic import ValidationError

from empire_core.gamedata import EMPTY_SLOT, Currency, CurrencyId, Tool, TreasureMapNodeId, Unit, WodAmount
from empire_core.protocol.base import json_text
from empire_core.protocol.models import (
    AttackPreset,
    AttackType,
    AttackWave,
    AutoSkipCooldownType,
    CreateAttackRequest,
    GetDungeonAttackInfoRequest,
    GetPresetsRequest,
    GetPresetsResponse,
    Kingdom,
    LootPriority,
    MinuteSkipDungeonRequest,
    MinuteSkipDungeonResponse,
    PresetArmy,
    RenamePresetRequest,
    RenamePresetResponse,
    SavePresetRequest,
    SendSpyRequest,
    SkipDungeonCooldownRequest,
    SkipDungeonCooldownResponse,
    SpyScreenInfoRequest,
    SpyType,
    WaveFlank,
    parse_response,
)


class TestDungeonCooldownSkips:
    def test_minute_skip_sends_the_client_keys_with_kingdom_as_string(self):
        request = MinuteSkipDungeonRequest(minute_skip=Currency.SKIP_5_MINUTES, kingdom_id=Kingdom.ICE, x=100, y=200)
        payload = request.to_payload()
        assert list(payload.items()) == [("X", 100), ("Y", 200), ("MID", -1), ("NID", -1), ("MST", "MS2"), ("KID", "2")]

    def test_minute_skip_on_a_treasure_map_node(self):
        request = MinuteSkipDungeonRequest(
            minute_skip=Currency.SKIP_1_MINUTE,
            kingdom_id=Kingdom.GREEN,
            x=5,
            y=6,
            map_id=3,
            node_id=TreasureMapNodeId(12),
        )
        assert request.to_payload()["MID"] == 3
        assert request.to_payload()["NID"] == 12
        assert json.loads(request.to_packet().split("%")[5])["KID"] == "0"

    def test_minute_skip_takes_a_key_and_keeps_one_the_enum_lacks(self):
        known = MinuteSkipDungeonRequest(minute_skip="MS7", kingdom_id=Kingdom.GREEN, x=5, y=6)
        newer = MinuteSkipDungeonRequest(minute_skip="MS8", kingdom_id=Kingdom.GREEN, x=5, y=6)
        assert known.minute_skip is Currency.SKIP_24_HOURS
        assert newer.minute_skip == "MS8" and not isinstance(newer.minute_skip, Currency)
        assert json.loads(known.to_packet().split("%")[5])["MST"] == "MS7"

    def test_full_skip_sends_the_client_keys_with_kingdom_as_number(self):
        request = SkipDungeonCooldownRequest(x=100, y=200, kingdom_id=Kingdom.ICE)
        assert list(request.to_payload().items()) == [("X", 100), ("Y", 200), ("KID", 2), ("MID", -1), ("NID", -1)]

    def test_full_skip_on_a_treasure_map_node(self):
        payload = SkipDungeonCooldownRequest(
            x=1, y=2, kingdom_id=Kingdom.GREEN, map_id=7, node_id=TreasureMapNodeId(4)
        ).to_payload()
        assert (payload["MID"], payload["NID"]) == (7, 4)

    def test_replies_carry_the_dungeon_row(self):
        row = [2, 100, 200, -1, 12, 0, 0]
        assert isinstance(parse_response("msd", {"AI": row}), MinuteSkipDungeonResponse)
        assert isinstance(parse_response("sdc", {"AI": row}), SkipDungeonCooldownResponse)
        area = SkipDungeonCooldownResponse.model_validate({"AI": row}).area
        assert area is not None
        assert (area.x, area.y, area.victory_count, area.attack_cooldown_seconds) == (100, 200, 12, 0)
        minute_skip = MinuteSkipDungeonResponse.model_validate({"AI": [2, 1, 2, -1, 3, 540, 0]}).area
        assert minute_skip is not None and minute_skip.attack_cooldown_seconds == 540
        assert not hasattr(SkipDungeonCooldownResponse.model_validate({"AI": row}), "rubies_spent")


# Live capture of a gas reply for an account with one untouched slot
LIVE_GAS = {"S": [{"S": 0, "A": None, "SN": None}]}

# Inputs and outputs of the client's FightPresetVO, run in node
SEVEN_ARRAYS = "[[1,2],[3,4,5,6],[],[10,20,11,21],[12,22],[13,23],[7,8,-1]]"
SIX_ARRAYS = "[[1,2],[],[],[10,20],[],[]]"
WAVE_SAVED_AS = "[[1,2],[],[3,4],[10,20,11,5],[],[12,7]]"


class TestBuildingWithMappings:
    """A flank and a preset take ``{unit: amount}`` where they hold slots; mypy checks these calls too."""

    def test_a_flank_takes_units_and_tools_by_amount(self):
        flank = WaveFlank(units={Unit.SWORDMAN: 100}, tools={Tool.RAM: 5})
        assert flank.units == (WodAmount(Unit.SWORDMAN, 100),)
        assert flank.tools == (WodAmount(Tool.RAM, 5),)
        assert flank.to_payload() == {"T": [[611, 5]], "U": [[601, 100]]}

    def test_a_preset_takes_its_slots_by_amount(self):
        preset = PresetArmy(left_units={Unit.SWORDMAN: 5}, middle_tools=[WodAmount(Tool.RAM, 1), EMPTY_SLOT])
        assert preset.left_units == (WodAmount(Unit.SWORDMAN, 5),)
        assert preset.middle_tools == (WodAmount(Tool.RAM, 1), EMPTY_SLOT)


class TestAttackPresets:
    def test_get_presets_sends_an_empty_payload(self):
        assert GetPresetsRequest().to_payload() == {}

    def test_live_reply_with_an_empty_slot(self):
        response = parse_response("gas", LIVE_GAS)
        assert isinstance(response, GetPresetsResponse)
        assert [preset.index for preset in response.presets] == [0]
        assert response.presets[0].name is None
        assert response.presets[0].army() is None

    def test_seven_arrays_carry_support_tools(self):
        preset = GetPresetsResponse.model_validate({"S": [{"S": 2, "SN": "Farm", "A": SEVEN_ARRAYS}]}).presets[0]
        army = preset.army()
        assert army is not None
        assert preset.name == "Farm"
        assert army.support_tools == (7, 8, None)
        assert army.middle_tools[0] == (1, 2)
        assert army.left_tools[1] == (5, 6)
        assert army.right_tools == ()
        assert army.middle_units[1] == (11, 21)

    def test_six_arrays_have_no_support_tools(self):
        army = AttackPreset.model_validate({"S": 0, "A": SIX_ARRAYS}).army()
        assert army is not None
        assert army.support_tools == (None, None, None)

    def test_unparsable_army_reads_as_none(self):
        assert AttackPreset.model_validate({"S": 0, "A": "not json"}).army() is None

    def test_null_entries_are_skipped(self):
        response = GetPresetsResponse.model_validate({"S": [None, {"S": 1}]})
        assert [preset.index for preset in response.presets] == [1]

    def test_save_from_wave_matches_the_client(self):
        wave = AttackWave.model_validate(
            {
                "M": {"T": [[1, 2], [-1, 0]], "U": [[10, 20], [-1, 0], [11, 5]]},
                "L": {"T": [[-1, 0]], "U": [[-1, 0], [-1, 0]]},
                "R": {"T": [[3, 4]], "U": [[12, 7]]},
            }
        )
        request = SavePresetRequest.create(3, PresetArmy.from_wave(wave))
        assert request.command == "sas"
        assert request.to_payload() == {"S": 3, "A": WAVE_SAVED_AS}

    def test_save_from_a_padded_wave_drops_the_empty_slots(self):
        wave = AttackWave(middle=WaveFlank(tools=(EMPTY_SLOT,) * 3, units=(WodAmount(10, 20),) + (EMPTY_SLOT,) * 5))
        assert PresetArmy.from_wave(wave).to_arrays() == [[], [], [], [10, 20], [], []]

    def test_save_round_trips_through_the_reply(self):
        army = AttackPreset.model_validate({"S": 0, "A": SIX_ARRAYS}).army()
        assert army is not None
        assert SavePresetRequest.create(0, army).to_payload()["A"] == SIX_ARRAYS

    def test_upan_keys_follow_the_vo(self):
        # C2SUpdatePresetNameVO initialises S, then sets SN as typed
        request = RenamePresetRequest(index=2, name="Farm 'n' go")
        assert list(request.to_payload().items()) == [("S", 2), ("SN", "Farm 'n' go")]

    def test_upan_reply_is_registered(self):
        assert isinstance(parse_response("upan", {}), RenamePresetResponse)


class TestAttackRequestShapes:
    def test_cra_keys_follow_the_client_order(self):
        request = CreateAttackRequest(
            commander_id=0, source_x=1, source_y=2, target_x=3, target_y=4, waves=[AttackWave()]
        )
        # C2SCreateArmyAttackMovementVO initialises SX..CD, then sets A, BKS, AST, RW, ASCT
        assert list(request.to_payload()) == [
            "SX", "SY", "TX", "TY", "KID", "LID", "WT", "HBW", "BPC", "ATT", "AV",
            "LP", "FC", "PTT", "SD", "ICA", "CD", "A", "BKS", "AST", "RW", "ASCT",
        ]  # fmt: skip

    def test_csm_keys_follow_the_client_order(self):
        # C2SCreateSpyMovementVO declares SID, TX, TY, SC, ST, SE, HBW, KID, PTT, SD
        request = SendSpyRequest(
            castle_id=5,
            target_x=3,
            target_y=4,
            spy_count=2,
            spy_type=SpyType.ECO,
            accuracy_or_damage=80,
            horse_booster_id=-1,
            target_kingdom=Kingdom.ICE,
            feathers=1,
            slowdown=7,
        )
        assert list(request.to_payload().items()) == [
            ("SID", 5), ("TX", 3), ("TY", 4), ("SC", 2), ("ST", 1),
            ("SE", 80), ("HBW", -1), ("KID", 2), ("PTT", 1), ("SD", 7),
        ]  # fmt: skip

    def test_ssi_keys_follow_the_client_order(self):
        # C2SGetSpyInfo declares TX, TY, KID
        request = SpyScreenInfoRequest(target_x=3, target_y=4, target_kingdom=Kingdom.STORM)
        assert list(request.to_payload().items()) == [("TX", 3), ("TY", 4), ("KID", 4)]

    def test_collector_boosters_are_currency_amount_pairs(self):
        # CastleFightScreenVO.addCollectorBooster pushes [boosterKey, amount]
        request = CreateAttackRequest(
            commander_id=0,
            source_x=1,
            source_y=2,
            target_x=3,
            target_y=4,
            waves=[AttackWave()],
            collector_booster={CurrencyId.SAMURAI_MEDAL_BOOSTER: 2, CurrencyId.SHOGUN_POINTS_BOOSTER: 0},
        )
        assert request.to_payload()["BKS"] == [[31, 2], [32, 0]]

    def test_a_cra_goes_out_byte_for_byte_with_its_empty_slots(self):
        # getSlotList sends [-1, 0] per empty slot, toolsSupportWodIds -1 per empty support slot
        sent = (
            '{"SX":1,"SY":2,"TX":3,"TY":4,"KID":0,"LID":0,"WT":0,"HBW":-1,"BPC":0,"ATT":0,"AV":0,"LP":0,'
            '"FC":0,"PTT":0,"SD":0,"ICA":0,"CD":99,'
            '"A":[{"L":{"T":[[-1,0]],"U":[[601,10],[-1,0],[601,10]]},"R":{"T":[],"U":[]},"M":{"T":[],"U":[]}}],'
            '"BKS":[[31,2]],"AST":[-1,1,-1],"RW":[[601,3],[-1,0]],"ASCT":0}'
        )
        request = CreateAttackRequest.model_validate(json.loads(sent))
        assert request.waves[0].left.units[1].item is None
        assert request.support_tools == (None, 1, None)
        assert json_text(request.to_payload()) == sent

        built = CreateAttackRequest(
            commander_id=0,
            source_x=1,
            source_y=2,
            target_x=3,
            target_y=4,
            waves=[
                AttackWave(
                    left=WaveFlank(
                        tools=(EMPTY_SLOT,), units=(WodAmount(Unit(601), 10), EMPTY_SLOT, WodAmount(Unit(601), 10))
                    )
                )
            ],
            collector_booster={CurrencyId.SAMURAI_MEDAL_BOOSTER: 2},
            support_tools=(None, Tool(1), None),
            yard_wave=WodAmount.slots({Unit(601): 3}) + (EMPTY_SLOT,),
        )
        assert json_text(built.to_payload()) == sent

    def test_wave_keys_follow_the_client_order(self):
        # CastleAttackWaveVO.getWaveInfoObject builds {L, R, M}, each {T, U}
        wave = AttackWave().model_dump(by_alias=True)
        assert list(wave) == ["L", "R", "M"]
        assert list(wave["L"]) == ["T", "U"]


class TestAttackInfoBlocks:
    def test_gaa_gui_and_gli_are_typed(self):
        from empire_core.protocol.models import GetAttackInfoResponse

        info = GetAttackInfoResponse.model_validate(
            {
                "gaa": {"AI": [2, 620, 231, -1, 4, 30, 0], "OI": [{"OID": 7, "L": 12, "LL": 3}, "junk"]},
                "gui": {"I": [["10", "4"], [11, 2], [11, 1]], "SHI": [[620, 5], [621, 0]]},
                "gli": {"C": [{"ID": 3, "N": "c"}], "B": [{"ID": 1}]},
            }
        )

        assert info.target_area.area is not None and info.target_area.area.victory_count == 4
        assert [(o.owner_id, o.level, o.legendary_level) for o in info.owner_records()] == [(7, 12, 3)]
        assert info.inventory() == {10: 4, 11: 3}
        assert info.stronghold_inventory() == {620: 5}
        assert [c.commander_id for c in info.commander_roster.commanders] == [3]
        assert [c.commander_id for c in info.commander_roster.castellans] == [1]

    def test_the_castellan_follows_the_client_abe_or_b(self):
        from empire_core.protocol.models import GetAttackInfoResponse

        spied = {"S": [[[10, 1]], [], [], [], [], []], "AS": 5}
        castellan = {"ID": 4, "WID": 2}

        def picked(**blocks: object) -> int | None:
            chosen = GetAttackInfoResponse.model_validate({**spied, **blocks}).defending_castellan()
            return chosen.commander_id if chosen else None

        assert picked(abe={"ID": 9}, B=castellan) == 9
        assert picked(B=castellan) == 4
        assert picked(abe=None, B=castellan) == 4
        # {} is truthy in JavaScript, so the client never falls back to B, and builds no castellan from it
        assert picked(abe={}, B=castellan) is None
        assert picked(abe={"N": "no id"}, B=castellan) is None

    def test_the_castellan_comes_without_its_equipment(self):
        from empire_core.protocol.models import Castellan, GetAttackInfoResponse

        # parseArmyInfo builds it with createLord(castellan, true, true), which skips EQ and AIE;
        # the gli roster's entries keep theirs
        entry = {"ID": 4, "WID": 1, "EQ": [], "AIE": [[37, [10]]]}
        info = GetAttackInfoResponse.model_validate({"S": [[[10, 1]]], "B": entry, "gli": {"B": [entry]}})
        castellan = info.defending_castellan()
        assert castellan is not None and castellan.without_equipment
        assert castellan.alien_equipment is not None and not castellan.uses_alien_equipment
        assert info.commander_roster.castellans[0].uses_alien_equipment

        for block in ("abe", "spied_castellan"):
            named = GetAttackInfoResponse.model_validate({"S": [[[10, 1]]], block: Castellan(commander_id=7)})
            chosen = named.defending_castellan()
            assert chosen is not None and chosen.without_equipment

    def test_spy_positions_are_read_through_int(self):
        from empire_core.protocol.models import GetAttackInfoResponse

        # fillFromWodAmountArray skips non-arrays and reads int(i[0]), int(i[1]);
        # UnitInventoryList.addUnit skips an amount of 0
        info = GetAttackInfoResponse.model_validate({"S": [[[487, "20"], "junk", [488, "x"]], "junk", [[10, 1]]]})

        army = info.spy_army
        assert army is not None
        assert (army.left, army.middle, army.right, army.keep) == (((487, 20),), (), ((10, 1),), ())

    def test_a_null_spy_block_is_no_report(self):
        from empire_core.protocol.models import GetAttackInfoResponse

        info = GetAttackInfoResponse.model_validate({"S": None, "AS": 30, "LS": [5]})

        assert info.spy_army is None
        assert (info.spy_age_seconds, info.defender_legendary_skill_ids) == (-1, ())

    def test_a_legend_skill_that_is_not_an_id_costs_only_itself(self, caplog):
        from empire_core.protocol.models import GetAttackInfoResponse

        info = GetAttackInfoResponse.model_validate({"S": [[[487, 20]]], "LS": [101, None, 102]})

        assert info.defender_legendary_skill_ids == (101, 102)
        assert "Skipped 1/3 Legendary skills of an attack pre-calculation that are not ids" in caplog.text

    def test_attacker_effects_are_typed(self):
        from empire_core.combat import Bonus
        from empire_core.protocol.models import GetAttackInfoResponse

        info = GetAttackInfoResponse.model_validate({"AE": [[66, [30.0], "CI"], "junk", [67]]})

        assert [(e.effect_id, e.values, e.source) for e in info.attacker_effects] == [(66, (30.0,), "CI"), (67, (), "")]
        assert info.attacker_bonuses() == [Bonus(effect_id=66, value=30.0, raw_values=(30.0,))]


class TestReviewedLeniency:
    """Values the client converts or skips must cost at most their own entry."""

    def test_odd_commander_values_are_read_like_the_client(self):
        from empire_core.protocol.models import Commander, CommanderRoster

        assert Commander.model_validate({"ID": 1, "W": "n/a", "N": 5}).wins == 0
        assert Commander.model_validate({"DLID": -3}).commander_id == -3
        roster = CommanderRoster.model_validate({"C": [{"N": "x"}, {"ID": 2}], "B": None})
        assert [c.commander_id for c in roster.commanders] == [2]
        assert CommanderRoster.model_validate(None).commanders == []

    def test_a_bad_owner_record_or_row_costs_only_itself(self):
        from empire_core.protocol.models import GetAttackInfoResponse

        info = GetAttackInfoResponse.model_validate(
            {"gaa": {"AI": [[99], 2, 3, 4], "OI": [{"OID": 5, "L": None}, {"OID": 6, "N": ["x"]}]}}
        )
        assert info.target_area.area is None
        assert [(o.owner_id, o.level) for o in info.owner_records()] == [(5, 0)]

    def test_the_castellan_source_also_follows_field_names(self):
        from empire_core.protocol.models import Castellan, GetAttackInfoResponse

        info = GetAttackInfoResponse.model_validate({"S": [[[1, 2]]], "spied_castellan": Castellan(commander_id=7)})
        again = GetAttackInfoResponse.model_validate(info.model_dump())
        for response in (info, again):
            castellan = response.defending_castellan()
            assert castellan is not None and castellan.commander_id == 7

    def test_cra_keeps_its_movement_id_and_leader_when_the_wrapper_breaks(self):
        from empire_core.protocol.models import CreateAttackResponse

        reply = CreateAttackResponse.model_validate(
            {"AAM": {"M": {"MID": 9.5}, "UM": {"L": {"ID": 3}}}, "gcu": {"C1": 10.5}}
        )
        assert reply.attack_movement is None
        assert reply.movement_id == 9
        assert reply.leader is not None and reply.leader.commander_id == 3
        assert reply.currencies is not None and reply.currencies.coins == 10.5

    def test_cra_keeps_its_movement_when_an_area_row_breaks(self):
        from empire_core.protocol.models import CreateAttackResponse

        reply = CreateAttackResponse.model_validate({"AAM": {"M": {"MID": 9, "TA": [1, 2]}, "UM": {"L": {"ID": 3}}}})
        assert reply.attack_movement is not None and reply.attack_movement.movement.target_area is None
        assert reply.movement_id == 9
        assert reply.leader is not None and reply.leader.commander_id == 3

    def test_cra_without_a_movement_id_names_no_movement(self, caplog):
        from empire_core.protocol.models import CreateAttackResponse

        reply = CreateAttackResponse.model_validate({"AAM": {"M": {"T": 0}}})
        assert reply.attack_movement is None and reply.movement_id is None
        assert caplog.records == []

    def test_equipment_effects_and_messages_the_client_still_reads(self):
        from empire_core.protocol.models import CommanderEffect, Equipment, SystemNotificationEvent

        item = Equipment.model_validate([1, 2, 1, 3, "graphic", [[5, [10]]], 0, 0, 0, 1.5, -1, 0])
        assert (item.graphic, item.duration_seconds, len(item.bonuses)) == ("graphic", 1.5, 1)
        assert CommanderEffect.model_validate([5, [10], 7]).source == ""
        event = SystemNotificationEvent.model_validate(
            {"MSG": [[1, 2, "h", "s", None, 1.5, 0, 0, 0], {"not": "a row"}, [3, 4, "h", "s", 9, 0, 0, 0, 0]]}
        )
        assert [(m.message_id, m.sender_id) for m in event.messages] == [(1, 0), (3, 9)]


class TestInputEnums:
    """Finite inputs take the client's constants (CombatConst, AutoSkipCooldownConst, ClientConstCastle)."""

    def test_enum_values_match_the_client_constants(self):
        assert [m.value for m in LootPriority] == list(range(12))
        assert (LootPriority.NO, LootPriority.IRON, LootPriority.BEEF) == (0, 8, 11)
        assert [(m.name, m.value) for m in AutoSkipCooldownType] == [("OFF", 0), ("MINUTE_SKIP", 1), ("RUBIES", 2)]
        assert [(m.name, m.value) for m in SpyType] == [("MILITARY", 0), ("ECO", 1), ("SABOTAGE", 2), ("PLAGUE", 3)]

    def test_cra_sends_enum_inputs_as_their_numbers(self):
        request = CreateAttackRequest(
            commander_id=0,
            source_x=1,
            source_y=2,
            target_x=3,
            target_y=4,
            kingdom_id=Kingdom.ICE,
            attack_type=AttackType.OUTPOST_CONQUER,
            loot_priority=LootPriority.IRON,
            auto_skip_cooldown=AutoSkipCooldownType.MINUTE_SKIP,
        )
        payload = request.to_payload()
        assert (payload["KID"], payload["ATT"], payload["LP"], payload["ASCT"]) == (2, 1, 8, 1)
        sent = json.loads(request.to_packet().split("%")[5])
        assert (sent["KID"], sent["ATT"], sent["LP"], sent["ASCT"]) == (2, 1, 8, 1)

    def test_cra_refuses_values_the_client_does_not_define(self):
        base = {"LID": 0, "SX": 1, "SY": 2, "TX": 3, "TY": 4}
        for field, value in (("LP", 12), ("ATT", 4), ("ASCT", 3)):
            with pytest.raises(ValidationError):
                CreateAttackRequest.model_validate({**base, field: value})
        assert CreateAttackRequest.model_validate({**base, "LP": 5, "ATT": 3, "ASCT": 2}).to_payload()["LP"] == 5

    def test_a_kingdom_the_client_does_not_define_is_refused(self):
        base = {"LID": 0, "SX": 1, "SY": 2, "TX": 3, "TY": 4}
        with pytest.raises(ValidationError):
            CreateAttackRequest.model_validate({**base, "KID": 11})
        with pytest.raises(ValidationError):
            GetDungeonAttackInfoRequest.model_validate({"SX": 1, "SY": 2, "TX": 3, "TY": 4, "KID": 11})
        request = CreateAttackRequest.model_validate({**base, "KID": 10})
        assert request.kingdom_id is Kingdom.BERIMOND
        assert json.loads(request.to_packet().split("%")[5])["KID"] == 10

    def test_csm_takes_a_spy_type(self):
        request = SendSpyRequest(
            castle_id=5, target_x=3, target_y=4, target_kingdom=Kingdom.FIRE, spy_type=SpyType.SABOTAGE
        )
        payload = request.to_payload()
        assert (payload["KID"], payload["ST"]) == (3, 2)
        assert SendSpyRequest(castle_id=5, target_x=3, target_y=4).to_payload()["ST"] == 0
        with pytest.raises(ValidationError):
            SendSpyRequest.model_validate({"SID": 5, "TX": 3, "TY": 4, "ST": 4})

    def test_minute_skip_sends_an_enum_kingdom_as_its_number_string(self):
        request = MinuteSkipDungeonRequest(minute_skip="MS2", kingdom_id=Kingdom.ICE, x=100, y=200)
        assert request.to_payload()["KID"] == "2"
        assert json.loads(request.to_packet().split("%")[5])["KID"] == "2"


def test_a_gcu_that_is_not_an_object_reads_as_no_currencies():
    # CurrencyData.parseGCU reads the block only when it is set
    from empire_core.protocol.models import CreateAttackResponse

    assert CreateAttackResponse.model_validate({"gcu": [1]}).currencies is None
