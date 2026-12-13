"""Server-defined columns in items v790.09, with no matching row parsers in the game bundle."""

from __future__ import annotations

from typing import TYPE_CHECKING, NewType

from pydantic import Field, field_validator

from empire_core.enums import Kingdom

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
