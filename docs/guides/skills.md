---
description: Generals, their abilities and skills, and the player's Legendary and sceat skills.
---

# Skills and generals

`client.commanders.generals` covers the generals you own, which you assign to commanders,
and `client.player.skills` covers your own skill trees.

## Generals

```python
for general in client.commanders.generals.get():
    print(general.general_id, general.star_level, general.ability_ids)
```

Give a commander a general, or take it away with `general=None`, then choose
the general's abilities as `(slot, ability)` pairs, `None` to clear a slot. A general's slots are its
`attack_slots` and `defense_slots` in the game data, and `general_slot_abilities(slot)` lists the
abilities each offers. A general's `selected_abilities` are its slots, each a
`SelectedAbility` whose `ability_id` is a `GeneralAbility`, or None when empty:

```python
from empire_core.commanders import General

data = client.load_game_data()
slot = data.generals[General.TORIL].attack_slots[0]
ability = data.general_slot_abilities(slot)[0][0]
client.commanders.generals.assign(commander_id=3, general=General.TORIL)
client.commanders.generals.set_abilities(General.TORIL, [(slot, ability.ability_id)])
```

Use `unlock_skill`, `reset_skills` and `add_xp` on `client.commanders.generals` to
change a general's skill tree. Pass one of `data.general_xp_items`, such as
`CurrencyId.GENERALS_XP_250`, to `add_xp`. General, ability and skill ids differ
between client releases, so look them up by name. You can assign a general
using its game data row or a result from `client.commanders.generals.get()`.

```python
data = client.load_game_data()
toril = data.general("Toril")
if toril is not None:
    client.commanders.generals.assign(commander_id=3, general=toril)
```

See [Lookups by name](game-data.md#lookups-by-name) for the rest.

## Unlocking generals and their stars

A general is unlocked with its own shards, and gains a star at every tenth level with its own or the
universal shards. Both check the shards you hold first and raise `ValueError` when the client would not
offer the action:

```python
from empire_core.gamedata import Currency, General

client.commanders.generals.unlock(General.TORIL)
toril = next(g for g in client.commanders.generals.get() if g.general_id == General.TORIL)
client.commanders.generals.upgrade_stars(toril, Currency.UNIVERSAL_GENERAL_SHARD)
```

The generals hub's characters spin a tombola for shards, for an offering or for free:

```python
from empire_core.gamedata import GeneralsHubCharacter

for character in client.commanders.generals.get_hub():
    print(character.character_id, character.free_spins, character.cooldown_ends_at)
spin = client.commanders.generals.spin_hub(GeneralsHubCharacter.FAT_KING, Currency.OFFERING_TO_LUDWIG, free=True)
```

## Player skills

```python
skills = client.player.skills.get()
print(skills.legendary_skill_ids, skills.total_points, skills.reset_count)
```

`legendary_skill_ids` are `LegendarySkill` members and `sceat_skill_ids` `SceatSkill`
members, as is the `skill_id` of each sceat skill still being activated
(`activating`); a general's `skill_ids` are `GeneralSkill` members.

The login data carries the list too, and state keeps the last one the server
sent, so `client.player.skills.current` reads it without a request (None before
the login data).

The server sends the skill list again after every change. To follow it, register
a callback. It also runs for the reply to `client.player.skills.get()`.

```python
client.player.on_skill_list(lambda s: print("skills now", s.sceat_skill_ids))
```

Remove it with `client.player.on_skill_list.remove(callback)`.

### Spending and resetting Legendary skill points

```python
from empire_core.gamedata import LegendarySkill

client.player.skills.add_legendary_point(LegendarySkill.GATE_REDUCTION_T0_G1_L1)
print(client.player.skills.available_points)
print(client.player.skills.spent_points)

client.player.skills.reset()
```

`client.player.skills.add_legendary_point` buys one level, the next of a skill you hold or the first
of one you don't, and swaps it into `client.player.skills.current`. A refusal (tier
locked, a missing skill, too few points) raises `CommandError`.

`client.player.skills.reset` is free once its 15-day cooldown has run out. Inside it the
reset costs rubies, so it raises `ValueError` with the price unless you pass
`spend_rubies=True`. Sceat skills, which cost tokens or rubies, are not bought here.

**API:** [`GeneralsService`](../reference/commanders.md#commandersgenerals), [`PlayerSkillsService`](../reference/player.md#playerskills)
