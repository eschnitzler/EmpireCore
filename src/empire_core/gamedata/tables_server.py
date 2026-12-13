"""Server-defined columns in items v790.09, with no matching row parsers in the game bundle."""

from __future__ import annotations

from typing import TYPE_CHECKING, NewType

from pydantic import Field, field_validator

from empire_core.enums import EquipmentSlot, Kingdom, MapItemType, Rareness, WearerType

from .collectables import Collectable
from .lenient import GameDataId
from .models import _Row
from .tables import EventDifficultyId, _int_list

if TYPE_CHECKING:
    from .ids import Event, MainQuest, QuestId, Tool, Unit

ScalingUnitPairId = NewType("ScalingUnitPairId", int)
ScalingToolPairId = NewType("ScalingToolPairId", int)


class BossDungeonDef(_Row):
    """
    The boss dungeon for one kingdom. The row gives loot and timers but no defending army.

    Client: neither the pinned nor the current bundle reads ``bossdungeons``. Names and values
    follow the items columns without inferring the server's combat calculation.
    """

    kingdom: GameDataId[Kingdom] = Field(validation_alias="kID", description="Kingdom containing the dungeon")
    victories: int = Field(validation_alias="countVictories", description="Victory count, including the -1 sentinel")
    level: int = Field(validation_alias="dungeonlevel", description="Dungeon level")
    cooldown_delay: int | None = Field(validation_alias="cooldownDelay", default=None, description="Cooldown delay")
    player_cooldown_delay: int | None = Field(
        validation_alias="playerCooldownDelay", default=None, description="Cooldown delay for one player"
    )
    attack_delay_range: int | None = Field(
        validation_alias="attackDelayRange", default=None, description="Attack delay range"
    )
    loot_coins: int | None = Field(validation_alias="lootc1", default=None, description="Coin loot")
    loot_rubies: int | None = Field(validation_alias="lootc2", default=None, description="Ruby loot")
    loot_food: int | None = Field(validation_alias="lootFood", default=None, description="Food loot")
    loot_wood: int | None = Field(validation_alias="lootWood", default=None, description="Wood loot")
    loot_stone: int | None = Field(validation_alias="lootStone", default=None, description="Stone loot")
    attack_strength: float | None = Field(
        validation_alias="attackStrength", default=None, description="Attack strength as listed"
    )


class MainQuestDef(_Row):
    """
    A chapter in the quest book and the quest ids associated with each stage.

    Client: ``CastleQuestBookMainQuestListVO.parseListsFromParamObject`` (bundle line 52419)
    receives chapter ids from the server. The client does not read the ``mainquests`` rows.
    """

    main_quest_id: GameDataId["MainQuest"] = Field(validation_alias="mainQuestID", description="Chapter")
    announced_quest_ids: tuple[GameDataId["QuestId"], ...] = Field(
        validation_alias="IDsForAnnounced", default=(), description="Quest ids for the announced chapter"
    )
    running_quest_ids: tuple[GameDataId["QuestId"], ...] = Field(
        validation_alias="IDsForRunning", default=(), description="Quest ids for the running chapter"
    )
    done_quest_ids: tuple[GameDataId["QuestId"], ...] = Field(
        validation_alias="IDsForDone", default=(), description="Quest ids for the finished chapter"
    )

    @field_validator("announced_quest_ids", "running_quest_ids", "done_quest_ids", mode="before")
    @classmethod
    def _quests(cls, value: object) -> list[int]:
        return _int_list(value)


class _ScalingPairing(_Row):
    event_id: GameDataId["Event"] = Field(validation_alias="eventID", description="The event")
    minimum_difficulty_id: EventDifficultyId = Field(
        validation_alias="minDifficultyID", description="First difficulty of the pairing"
    )
    maximum_difficulty_id: EventDifficultyId = Field(
        validation_alias="maxDifficultyID", description="Last difficulty of the pairing"
    )


class ScalingUnitPairingDef(_ScalingPairing):
    """
    One unit mapping over a range of event difficulties.

    Client: ``CastleEventDifficultyScalingData`` (bundle line 145211) reads the camps and
    difficulties. The ``eventAutoScalingUnitPairings`` rows are server-defined.
    """

    unit_pair_id: ScalingUnitPairId = Field(validation_alias="unitPairID", description="Unit pairing id")
    player_unit: GameDataId["Unit"] = Field(validation_alias="playerWodID", description="Player unit")
    mapped_unit: GameDataId["Unit"] = Field(validation_alias="mappingWodID", description="Mapped unit")


class ScalingToolPairingDef(_ScalingPairing):
    """
    One tool mapping over a range of event difficulties.

    Client: ``CastleEventDifficultyScalingData`` (bundle line 145211) reads the camps and
    difficulties. The ``eventAutoScalingToolPairings`` rows are server-defined.
    """

    tool_pair_id: ScalingToolPairId = Field(validation_alias="toolPairID", description="Tool pairing id")
    player_tool: GameDataId["Tool"] = Field(validation_alias="playerWodID", description="Player tool")
    mapped_tool: GameDataId["Tool"] = Field(validation_alias="mappingWodID", description="Mapped tool")


EquipmentDropId = NewType("EquipmentDropId", int)
EquipmentEffectStrengthId = NewType("EquipmentEffectStrengthId", int)
RelicLootOptionId = NewType("RelicLootOptionId", int)
RelicLootTombolaId = NewType("RelicLootTombolaId", int)


class EquipmentWearerDef(_Row):
    """
    An equipment wearer and its listed drop rate.

    Client: ``EquipmentConst`` (dll line 19249) names wearer ids. The client does not read
    ``equipment_wearers`` or calculate drops.
    """

    wearer: GameDataId[WearerType] = Field(validation_alias="wearerID", description="Who wears the equipment")
    name: str = Field(description="Name used by the items file")
    drop_rate: int = Field(validation_alias="dropRate", description="Listed drop rate")


class EquipmentSlotDef(_Row):
    """
    An equipment slot and its listed bonuses.

    Client: ``EquipmentConst.SLOT_*`` (dll line 19249) names slot ids. The client does not
    read the ``equipment_slots`` rows.
    """

    slot: GameDataId[EquipmentSlot] = Field(validation_alias="slotID", description="Slot on the wearer")
    name: str = Field(description="Name used by the items file")
    drop_rate: int | None = Field(validation_alias="dropRate", default=None, description="Drop rate when listed")
    bonus: int = Field(description="Slot bonus as listed")
    appearance_count: int = Field(validation_alias="appearanceCount", description="Number of appearances")


class EquipmentDropDef(_Row):
    """
    An equipment or gem drop, including rows called Nothing.

    Client: ``WorldConst.AREA_TYPE_*`` (dll line 20003) and ``EquipmentConst.RARENESS_*``
    (dll line 19249) name the area and rarity ids. The client has no ``equipment_drops`` parser.
    """

    drop_id: EquipmentDropId = Field(validation_alias="dropID", description="Equipment drop row")
    name: str = Field(description="Name used by the items file")
    drop_chance: int = Field(validation_alias="dropChance", description="Raw drop weight, which can exceed 100")
    level_factor: int = Field(validation_alias="levelFactor", description="Level factor as listed")
    minimum_level: int = Field(validation_alias="minLevel", description="Minimum level")
    maximum_level: int = Field(validation_alias="maxLevel", description="Maximum level")
    kingdoms: tuple[GameDataId[Kingdom], ...] = Field(validation_alias="kID", description="Kingdoms listed")
    area_types: tuple[GameDataId[MapItemType], ...] = Field(
        validation_alias="areaTypeID", description="Area types, including the -1 sentinel"
    )
    rarity: GameDataId[Rareness] | None = Field(
        validation_alias="rarenessID", default=None, description="Equipment rarity when listed"
    )
    gem_level: int | None = Field(validation_alias="gemLevelID", default=None, description="Gem level when listed")
    magic_find_strength: int = Field(validation_alias="magicFindStrength", description="Magic find strength")

    @field_validator("kingdoms", "area_types", mode="before")
    @classmethod
    def _ids(cls, value: object) -> list[int]:
        return _int_list(value)


class EquipmentEffectStrengthDef(_Row):
    """
    The strength of a bonus. Some rows list just an id and bonus.

    Client: ``EquipmentConst.RARENESS_*`` (dll line 19249) names rarity ids. The client has no
    ``equipment_effectstrengths`` parser.
    """

    strength_id: EquipmentEffectStrengthId = Field(validation_alias="strengthID", description="Bonus strength row")
    drop_rate: int | None = Field(validation_alias="dropRate", default=None, description="Drop rate when listed")
    primary: bool | None = Field(default=None, description="Primary bonus flag when listed")
    rarity: GameDataId[Rareness] | None = Field(
        validation_alias="rarenessID", default=None, description="Equipment rarity when listed"
    )
    single_bonus: int | None = Field(validation_alias="singleBonus", default=None, description="Bonus when listed")


class RelicLootOptionDef(_Row):
    """
    One weighted option in a relic draw.

    Client: ``CollectableItemRelicVO.parseXmlObject`` (bundle line 10481) reads the
    ``relicEquipments`` value. The server handles the draw from ``relicLootOptions``.
    """

    option_id: RelicLootOptionId = Field(validation_alias="id", description="Relic option row")
    tombola_id: RelicLootTombolaId = Field(validation_alias="tombolaID", description="Draw containing this option")
    shares: int = Field(description="Shares in the draw")
    reward: Collectable = Field(validation_alias="relicEquipments", description="Relic reward")

    @field_validator("reward", mode="before")
    @classmethod
    def _reward(cls, value: object) -> object:
        if isinstance(value, str):
            (reward,) = Collectable.from_reward_row({"relicEquipments": value}, {})
            return reward
        return value
