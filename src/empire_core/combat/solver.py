"""
The soldier half of the client's wave auto-fill.

Ported from ``AFillFlankStrategy.fillFlankWithSoldiers`` and
``StrongestDefenceCounterRatioConsideredFlankStrategy.pickSoldierStack``: pick
the unit whose stack best counters whichever of the defender's melee or ranged
defense is the weaker share, place it, repeat until the flank is full.

Tools are not placed yet, so a wave built here carries units only.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Generator, Iterable, Mapping, Sequence
from contextlib import contextmanager
from typing import TYPE_CHECKING, ClassVar

from pydantic import ConfigDict, Field

from empire_core.army.models.units import AttackWave, WaveFlank
from empire_core.enums import Flank, TargetRead
from empire_core.exceptions import CommandError
from empire_core.gamedata import EMPTY_SLOT, EnumOrInt, GameData, ToolCategory, ToolStats, WodAmount, WodAmountSlots
from empire_core.protocol.base import EmpireModel

from .capacity import (
    TOOL_SLOT_LEVELS_FLANK,
    TOOL_SLOT_LEVELS_MIDDLE,
    UNIT_SLOT_LEVELS_FLANK,
    UNIT_SLOT_LEVELS_MIDDLE,
    YARD_SLOTS,
    WaveCapacity,
    max_wave_count,
)
from .effects import AttackerFlankEffects, DefenderFlankEffects
from .tools import TargetContext, ToolStrategy, check_flank, default_tool_strategies, fill_flank_with_tools

if TYPE_CHECKING:
    from empire_core.gamedata import RaidBoss, UnitStats


logger = logging.getLogger(__name__)


class FillOptions(EmpireModel):
    """
    Which flanks to fill and which units and tools may be used.

    Every filter defaults to allowed, matching the client's
    ``AutoFillOptions.createNewUnitFilter`` and ``createNewToolFilter``. Turning
    one off excludes what carries that cost or category: ``allow_ruby_cost=False``
    keeps units whose healing costs rubies out of the wave, ``allow_event_tools=False``
    keeps event tools out. ``waves`` and ``fill_yard`` are the client's per-wave
    checkboxes: it fills each selected wave in send order and leaves the others as
    they are. ``use_tools`` is the library's own.

    Client: ``AutoFillOptions`` (bundle line 26311),
    ``AttackDialogAutoFill.autoFillSelectedWaves`` (bundle line 101320)
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid")

    fill_left: bool = True
    fill_middle: bool = True
    fill_right: bool = True
    use_tools: bool = Field(default=True, description="Place tools on the flanks; False fills soldiers only")
    fill_yard: bool = Field(default=True, description="Fill the courtyard wave; False leaves every slot empty")
    waves: frozenset[int] | None = Field(
        default=None,
        description="The 0-based indexes of the waves to fill, the rest left empty; None fills every wave",
    )
    allow_coin_cost: bool = True
    allow_ruby_cost: bool = True
    allow_mead: bool = True
    allow_beef: bool = True
    use_melee: bool = True
    use_ranged: bool = True
    allow_basic_tools: bool = True
    allow_premium_tools: bool = True
    allow_elite_tools: bool = True
    allow_event_tools: bool = True
    allow_combo_tools: bool = True

    def allows_tool(self, tool: ToolStats) -> bool:
        """
        Whether the tool filters let a tool into the fill.

        A tool without a category always passes; one whose category the client
        does not name never does.

        Client: ``AFillWaveStrategy.createFilteredInventory`` (bundle line 101383)
        """
        allowed: dict[ToolCategory, bool] = {
            ToolCategory.BASIC: self.allow_basic_tools,
            ToolCategory.PREMIUM: self.allow_premium_tools,
            ToolCategory.ELITE: self.allow_elite_tools,
            ToolCategory.EVENT: self.allow_event_tools,
            ToolCategory.COMBO: self.allow_combo_tools,
        }
        category = tool.tool_category
        return not category or (isinstance(category, ToolCategory) and allowed[category])


class Inventory:
    """
    A mutable pool of units to draw a wave from.

    The solver deducts what it places, so one inventory can fill several waves
    in sequence without double-spending a unit.
    """

    def __init__(self, stacks: Mapping[int, int] | Iterable[tuple[int, int]]) -> None:
        self.counts: dict[int, int] = {wod_id: count for wod_id, count in dict(stacks).items() if count > 0}

    def available(self, wod_id: int) -> int:
        return self.counts.get(wod_id, 0)

    def soldier_count(self, *, game_data: GameData | None = None) -> int:
        """How many actual units are left, ignoring tools and boost items."""
        game_data = game_data if game_data is not None else GameData.require()
        return sum(count for wod_id, count in self.counts.items() if game_data.is_unit(wod_id))

    def deduct(self, wod_id: int, limit: int) -> int:
        """
        Take up to ``limit`` of a unit out of the pool.

        Returns:
            How many were actually taken
        """
        taken = min(max(0, limit), self.counts.get(wod_id, 0))
        if taken:
            remaining = self.counts[wod_id] - taken
            if remaining:
                self.counts[wod_id] = remaining
            else:
                del self.counts[wod_id]
        return taken

    @contextmanager
    def filtered(self, keep: Callable[[int], bool]) -> Generator[Inventory, None, None]:
        """
        A copy holding only the stacks ``keep`` accepts, spent from inside the block.

        Its counts replace those stacks when the block ends; a block that raises
        leaves this inventory as it was.

        Client: ``AFillWaveStrategy.createFilteredInventory`` and
        ``applyInventoryChanges`` (bundle lines 221038 and 221028)
        """
        part = Inventory({wod_id: count for wod_id, count in self.counts.items() if keep(wod_id)})
        yield part
        self.counts = {wod_id: count for wod_id, count in self.counts.items() if not keep(wod_id)} | part.counts

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Inventory({len(self.counts)} kinds, {sum(self.counts.values())} units)"


def _is_eligible(unit: UnitStats, options: FillOptions) -> bool:
    """The client's per-unit filter chain."""
    if not (unit.is_offensive or unit.is_allround):
        return False
    if unit.healing_cost_coins > 0 and not options.allow_coin_cost:
        return False
    if unit.healing_cost_rubies > 0 and not options.allow_ruby_cost:
        return False
    if unit.mead_supply > 0 and not options.allow_mead:
        return False
    if unit.beef_supply > 0 and not options.allow_beef:
        return False
    return True


def pick_soldier_stack(
    free_items: int,
    inventory: Inventory,
    *,
    attacker: AttackerFlankEffects | None = None,
    defender: DefenderFlankEffects | None = None,
    options: FillOptions | None = None,
    unit_attack_bonuses: Mapping[int, float] | None = None,
    game_data: GameData | None = None,
) -> tuple[int, int] | None:
    """
    Choose one stack for a flank slot and take it out of the inventory.

    The choice weighs the best melee stack against the best ranged stack by the
    defender's opposite defense share, so the attack lands where the defense is
    thinner. With no defender information both shares are 1.0 and the stronger
    stack simply wins.

    Args:
        free_items: Remaining troop capacity of the flank
        inventory: Pool to draw from; the chosen stack is deducted
        game_data: Loaded unit stats
        attacker: Attacker multipliers (unbuffed when omitted)
        defender: The defender's strength on this flank, if known
        options: Unit filters
        unit_attack_bonuses: Per-unit attack bonuses from active global
            effects, from ``global_unit_attack_bonuses``

    Returns:
        ``(wod_id, count)`` placed, or None when nothing is eligible
    """
    game_data = game_data if game_data is not None else GameData.require()
    attacker = attacker or AttackerFlankEffects()
    options = options or FillOptions()

    if free_items <= 0:
        return None

    melee_defense = defender.melee_defense_value(0.0, attacker.defender_range_reduction) if defender else 0.0
    range_defense = defender.range_defense_value(attacker.defender_range_reduction, 0.0) if defender else 0.0
    total = melee_defense + range_defense
    melee_share = melee_defense / total if total > 0 else 1.0
    range_share = range_defense / total if total > 0 else 1.0

    best_melee = best_ranged = 0
    best_melee_id = best_ranged_id = 0

    # Scanned in wod-id order: the comparisons are strict, so a tie goes to
    # whichever unit comes first, and the client's own inventory order is not
    # reproducible here.
    for wod_id, available in sorted(inventory.counts.items()):
        unit = game_data.get_unit(wod_id)
        if unit is None or not _is_eligible(unit, options):
            continue
        value = attacker.soldier_stack_attack_value(
            unit, free_items, available, (unit_attack_bonuses or {}).get(wod_id, 0.0)
        )
        if unit.is_melee and options.use_melee:
            if value > best_melee:
                best_melee, best_melee_id = value, wod_id
        elif unit.is_ranged and options.use_ranged:
            if value > best_ranged:
                best_ranged, best_ranged_id = value, wod_id

    if best_melee + best_ranged == 0:
        return None
    if best_melee == 0:
        chosen = best_ranged_id
    elif best_ranged == 0:
        chosen = best_melee_id
    else:
        # Counter the defense that is proportionally weaker.
        chosen = best_melee_id if best_melee * range_share >= best_ranged * melee_share else best_ranged_id

    taken = inventory.deduct(chosen, free_items)
    if not taken:
        return None
    return chosen, taken


def fill_flank_with_soldiers(
    capacity: int,
    slots: int,
    inventory: Inventory,
    *,
    attacker: AttackerFlankEffects | None = None,
    defender: DefenderFlankEffects | None = None,
    options: FillOptions | None = None,
    unit_attack_bonuses: Mapping[int, float] | None = None,
    game_data: GameData | None = None,
) -> list[tuple[int, int]]:
    """
    Fill one flank's unit slots.

    Stops early when a slot cannot be filled, as the client does, so a partly
    filled flank is a normal result rather than an error.

    Args:
        capacity: The flank's troop capacity
        slots: How many unlocked unit slots the flank has
        inventory: Pool to draw from; placed stacks are deducted
        game_data: Loaded unit stats
        attacker: Attacker multipliers
        defender: The defender's strength on this flank, if known
        options: Unit filters
        unit_attack_bonuses: Per-unit attack buffs from active global effects

    Returns:
        ``(wod_id, count)`` per filled slot
    """
    game_data = game_data if game_data is not None else GameData.require()
    placed: list[tuple[int, int]] = []
    free = capacity
    for _slot in range(max(0, slots)):
        if free <= 0 or inventory.soldier_count(game_data=game_data) <= 0:
            break
        stack = pick_soldier_stack(
            free,
            inventory,
            attacker=attacker,
            defender=defender,
            options=options,
            unit_attack_bonuses=unit_attack_bonuses,
            game_data=game_data,
        )
        if stack is None:
            break
        placed.append(stack)
        free -= stack[1]
    return placed


def fill_wave(
    inventory: Inventory,
    capacity: WaveCapacity,
    *,
    attacker: AttackerFlankEffects | Mapping[Flank, AttackerFlankEffects] | None = None,
    defense: Mapping[Flank, DefenderFlankEffects] | None = None,
    options: FillOptions | None = None,
    unit_attack_bonuses: Mapping[int, float] | None = None,
    strategies: Sequence[ToolStrategy] | None = None,
    area_type: int | None = None,
    space_id: int | None = None,
    target_is_player: bool = True,
    active_raid_boss_id: EnumOrInt["RaidBoss"] | None = None,
    game_data: GameData | None = None,
) -> AttackWave:
    """
    Build one wave, flank by flank.

    Follows the client's order: each flank takes tools first, then soldiers,
    then ``check_flank`` returns the tools if no unit ended up on that flank.
    Tools come first because a placed tool changes the defense the soldiers are
    then picked against.

    Args:
        inventory: Pool to draw from; placed stacks are deducted
        game_data: Loaded unit and tool stats
        capacity: The wave's size, from :meth:`WaveCapacity.for_level`
        attacker: Attacker multipliers, shared or keyed by flank
        defense: Defender strength per flank, if known
        options: Which flanks to fill and which units to allow
        unit_attack_bonuses: Per-unit attack buffs from active global effects
        strategies: The tool strategy pool; the client's five when omitted.
            Pass an empty list for a unit-only wave.
        area_type: The target's area type, which scopes a tool's effects
        space_id: The kingdom the target sits in, which some tools are limited to
        target_is_player: Whether the target belongs to another player
        active_raid_boss_id: The boss of the alliance raid-boss event running
            now, None when none is. A tool whose effects are all tied to other
            raid bosses is not carried

    Returns:
        An :class:`AttackWave` ready for ``send_attack``. Each container holds
        one :class:`WodAmount` per slot, locked slots included, with
        ``EMPTY_SLOT`` (``[-1, 0]`` on the wire) for an empty one, as the client sends it.

    Client: ``CastleAttackWaveVO.getWaveInfoObject`` (bundle line 99930) and
    ``CastleFightItemContainer.getSlotList`` (bundle line 20573), which lists
    every slot of the container's ``CombatConst.ITEMS_*`` table (dll lines
    18864-18876), unlocked ones first
    """
    game_data = game_data if game_data is not None else GameData.require()
    options = options or FillOptions()
    # The client fills left, then right, then middle. The order is visible in
    # the output because the flanks share one inventory and one per-wave tool
    # budget.
    wanted = {
        Flank.LEFT: options.fill_left,
        Flank.RIGHT: options.fill_right,
        Flank.MIDDLE: options.fill_middle,
    }

    units: dict[Flank, list[WodAmount]] = {}
    tools: dict[Flank, list[WodAmount]] = {}
    # One per-tool-type budget for the whole wave, as getSumOfToolsByTool reads
    # all three containers.
    used_per_type: dict[str, int] = {}

    def allowed(wod_id: int) -> bool:
        tool = game_data.get_tool(wod_id)
        return tool is None or options.allows_tool(tool)

    with inventory.filtered(allowed) as usable:
        for flank, should_fill in wanted.items():
            units[flank] = []
            tools[flank] = []
            if not should_fill:
                continue

            defender = (defense or {}).get(flank)
            # A fresh pool per flank: a strategy that retires on one flank is
            # available again on the next.
            if not options.use_tools:
                pool: list[ToolStrategy] = []
            elif strategies is None:
                pool = list(default_tool_strategies())
            else:
                pool = list(strategies)
            tools_placed = fill_flank_with_tools(
                capacity.tool_capacity(flank),
                capacity.tool_slots(flank),
                capacity.tool_slot_type(flank),
                usable,
                pool,
                attacker=attacker.get(flank) if isinstance(attacker, Mapping) else attacker,
                defender=defender,
                target=TargetContext(
                    area_type=area_type,
                    space_id=space_id,
                    is_player=target_is_player,
                    active_raid_boss_id=active_raid_boss_id,
                ),
                used_per_type=used_per_type,
                game_data=game_data,
            )
            placed_tools = tools_placed.placed
            placed_units = fill_flank_with_soldiers(
                capacity.soldier_capacity(flank),
                capacity.unit_slots(flank),
                usable,
                # The tools just placed have dented this flank's defense, and the
                # client scores its soldiers against the dented values.
                attacker=tools_placed.effects,
                defender=defender,
                options=options,
                unit_attack_bonuses=unit_attack_bonuses,
                game_data=game_data,
            )
            check_flank(placed_tools, placed_units, usable, game_data=game_data, used_per_type=used_per_type)

            units[flank] = [WodAmount(item=wod_id, amount=count) for wod_id, count in placed_units]
            tools[flank] = [WodAmount(item=wod_id, amount=count) for wod_id, count in placed_tools]

    for flank in wanted:
        middle = flank == Flank.MIDDLE
        unit_slots = len(UNIT_SLOT_LEVELS_MIDDLE if middle else UNIT_SLOT_LEVELS_FLANK)
        tool_slots = len(TOOL_SLOT_LEVELS_MIDDLE if middle else TOOL_SLOT_LEVELS_FLANK)
        units[flank] += [EMPTY_SLOT] * (unit_slots - len(units[flank]))
        tools[flank] += [EMPTY_SLOT] * (tool_slots - len(tools[flank]))

    return AttackWave(
        left=WaveFlank(units=tuple(units[Flank.LEFT]), tools=tuple(tools[Flank.LEFT])),
        middle=WaveFlank(units=tuple(units[Flank.MIDDLE]), tools=tuple(tools[Flank.MIDDLE])),
        right=WaveFlank(units=tuple(units[Flank.RIGHT]), tools=tuple(tools[Flank.RIGHT])),
    )


def fill_yard_wave(
    inventory: Inventory,
    capacity: int,
    *,
    slots: int = YARD_SLOTS,
    defender: DefenderFlankEffects | None = None,
    attacker: AttackerFlankEffects | None = None,
    options: FillOptions | None = None,
    unit_attack_bonuses: Mapping[int, float] | None = None,
    game_data: GameData | None = None,
) -> tuple[WodAmount, ...]:
    """
    Fill the courtyard wave, which goes out in ``cra``'s RW field.

    ``AFillWaveStrategy.fillYardContainer`` fills it with soldiers only - no
    tools. The library also accepts courtyard attacker effects so scoring
    includes the strength bonuses the client's auto-fill omits.

    Args:
        inventory: Pool to draw from
        game_data: Loaded unit stats
        capacity: The yard's capacity, from :func:`yard_capacity`
        slots: How many unit slots the yard offers; all eight are open from
            level 0
        defender: The yard's defenders, if known
        attacker: Courtyard attack multipliers
        options: Unit filters
        unit_attack_bonuses: Per-unit attack buffs from active global effects

    Returns:
        One :class:`WodAmount` per slot, in slot order, for the RW field.
        The client sends every slot, so an empty one goes out as ``[-1, 0]`` (``EMPTY_SLOT``).
    """
    game_data = game_data if game_data is not None else GameData.require()
    stacks = fill_flank_with_soldiers(
        capacity,
        slots,
        inventory,
        attacker=attacker,
        defender=defender,
        options=options,
        unit_attack_bonuses=unit_attack_bonuses,
        game_data=game_data,
    )
    filled = tuple(WodAmount(item=wod_id, amount=count) for wod_id, count in stacks)
    return filled + (EMPTY_SLOT,) * (slots - len(filled))


def fill_waves(
    inventory: Inventory,
    *,
    level: int,
    attacker_level: int | None = None,
    conquer: bool = False,
    wave_bonus: int = 0,
    flank_bonus_percent: float = 0.0,
    front_bonus_percent: float = 0.0,
    tool_bonus: float = 0.0,
    attacker: AttackerFlankEffects | Mapping[Flank, AttackerFlankEffects] | None = None,
    defense: Mapping[Flank, DefenderFlankEffects] | None = None,
    options: FillOptions | None = None,
    unit_attack_bonuses: Mapping[int, float] | None = None,
    area_type: int | None = None,
    space_id: int | None = None,
    target_is_player: bool = True,
    active_raid_boss_id: EnumOrInt["RaidBoss"] | None = None,
    game_data: GameData | None = None,
) -> list[AttackWave]:
    """
    Fill every wave the attack may carry, front to back.

    Sizes itself the way the client does: each flank's capacity and slots follow
    the level of whoever owns the target, while the number of waves follows the
    attacker's own level. Filling stops at the first wave that comes out empty. A
    wave ``options.waves`` leaves out stays empty in its place, so every wave keeps
    its index; ``send_attack`` drops the empty ones.

    Args:
        inventory: Pool to draw from; shared across every wave
        game_data: Loaded unit stats
        level: The target owner's level, which sizes each flank
        attacker_level: The attacker's own level, which decides how many waves
            an attack carries; defaults to the target's level
        conquer: A conquest attack carries extra waves
        wave_bonus: Extra waves from the ADDITIONAL_WAVE Legendary skill
        flank_bonus_percent: Percentage bonus to units on each side flank
        front_bonus_percent: Percentage bonus to units in the middle
        tool_bonus: Extra flank tool capacity
        attacker: Attacker multipliers, shared or keyed by flank
        defense: Defender strength per flank, if known
        options: Which flanks to fill and which units to allow
        unit_attack_bonuses: Per-unit attack buffs from active global effects
        area_type: The target's area type, which scopes a tool's effects
        space_id: The kingdom the target sits in, which some tools are limited to
        target_is_player: Whether the target belongs to another player
        active_raid_boss_id: The boss of the alliance raid-boss event running
            now, None when none is. A tool whose effects are all tied to other
            raid bosses is not carried

    Returns:
        One :class:`AttackWave` per wave in send order, up to the first one the pool could not fill
    """
    game_data = game_data if game_data is not None else GameData.require()
    capacity = WaveCapacity.for_level(
        level,
        flank_bonus_percent=flank_bonus_percent,
        front_bonus_percent=front_bonus_percent,
        tool_bonus=tool_bonus,
    )
    waves: list[AttackWave] = []
    wave_count = max_wave_count(
        attacker_level if attacker_level is not None else level,
        conquer=conquer,
        bonus=wave_bonus,
    )
    selected = options.waves if options is not None else None
    for index in range(wave_count):
        if selected is not None and index not in selected:
            waves.append(AttackWave())
            continue
        wave = fill_wave(
            inventory,
            capacity,
            attacker=attacker,
            defense=defense,
            options=options,
            unit_attack_bonuses=unit_attack_bonuses,
            area_type=area_type,
            space_id=space_id,
            target_is_player=target_is_player,
            active_raid_boss_id=active_raid_boss_id,
            game_data=game_data,
        )
        if not wave.is_complete():
            break
        waves.append(wave)
    return waves


def wave_limit_violations(
    waves: Sequence[AttackWave],
    capacity: WaveCapacity,
    *,
    yard: Sequence[WodAmount] | None = None,
    yard_capacity: int | None = None,
) -> list[str]:
    """
    Which of an attack's containers hold more than they may.

    The client refuses to send at all when any wave's unit container or the
    courtyard is over capacity - ``exceedsUnitLimit()`` and ``exceedsLimit()``,
    both of which are ``freeItems < 0``. It shows a blocking dialog instead. A
    hand-built army can trip this; the solver cannot.

    Args:
        waves: The waves about to be sent
        capacity: The capacities those waves were sized against
        yard: The courtyard wave, if one is being sent
        yard_capacity: Its capacity, from :func:`yard_capacity`

    Returns:
        One readable line per overfull container, empty when the attack is legal
    """
    problems: list[str] = []
    for index, wave in enumerate(waves):
        for name, flank, side in (
            ("L", Flank.LEFT, wave.left),
            ("M", Flank.MIDDLE, wave.middle),
            ("R", Flank.RIGHT, wave.right),
        ):
            units = sum(slot.amount for slot in side.units)
            allowed = capacity.soldier_capacity(flank)
            if units > allowed:
                problems.append(f"wave {index} {name}: {units} units, limit {allowed}")
            tools = sum(slot.amount for slot in side.tools)
            allowed = capacity.tool_capacity(flank)
            if tools > allowed:
                problems.append(f"wave {index} {name}: {tools} tools, limit {allowed}")
    if yard is not None and yard_capacity is not None:
        placed = sum(slot.amount for slot in yard if slot.item is not None)
        if placed > yard_capacity:
            problems.append(f"courtyard: {placed} units, limit {yard_capacity}")
    return problems


class FilledAttack(EmpireModel):
    """
    A complete attack: its waves and its courtyard wave.

    ``waves`` goes in the ``A`` field of a ``cra`` and ``yard`` in ``RW``.
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(arbitrary_types_allowed=True)

    waves: list[AttackWave] = Field(default_factory=list)
    yard: WodAmountSlots = Field(default=(), description="The courtyard wave's unit slots, for send_attack's yard_wave")
    min_soldiers: int = Field(default=0, description="The fewest units the waves must carry together")
    unread: dict[TargetRead, CommandError] = Field(
        default_factory=dict,
        description=(
            "What ``fill_attack`` filled without, each with the server's refusal; its ``error`` names the ``GGEError``"
        ),
    )

    def unit_count(self) -> int:
        """Units committed across every wave and the courtyard."""
        return sum(wave.unit_count() for wave in self.waves) + sum(slot.amount for slot in self.yard)

    def wave_unit_count(self) -> int:
        """Units across the waves alone, which is what the minimum counts."""
        return sum(wave.unit_count() for wave in self.waves)


__all__ = [
    "FillOptions",
    "FilledAttack",
    "Inventory",
    "fill_flank_with_soldiers",
    "fill_wave",
    "fill_waves",
    "fill_yard_wave",
    "pick_soldier_stack",
    "wave_limit_violations",
]
