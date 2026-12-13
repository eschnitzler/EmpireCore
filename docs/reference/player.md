# Player

Use `client.player` to find players, read your profile and register callbacks.
Account settings, boosters, loot boxes, protection, skills, standing, titles
and training each have a service on `client.player`.

Read `client.player.skills.current` for the last skill list or call
`client.player.skills.get()` to ask the server for a fresh one. Register
`client.player.on_skill_list(callback)` to receive each update.

Global effect boosts can be purchased with
`client.player.boosters.activate_global_effect(effect_id, spend_rubies=True)`.
With ruby purchase confirmation enabled in the game, the SDK confirms the
server challenge once because this call explicitly authorizes spending.
The method requires a running booster event offering that effect.
This spends rubies: inspect `state.get_event(Event.GLOBAL_EFFECT_BUFF)` for
the offer's `cost` and `boost_value` before opting in. The method waits for
the purchase acknowledgement; `player.boosters.global_effects` changes when
the separate `bie` push arrives. After a timeout, check fresh state before
trying again.

## `player.service`

::: empire_core.player.service
    options:
      members: [PlayerDetailsBulkResult, PlayerService]

## `player.account`

::: empire_core.player.service.account.PlayerAccountService
    options:
      show_root_heading: true

## `player.boosters`

::: empire_core.player.service.boosters.PlayerBoostersService
    options:
      show_root_heading: true

## `player.loot_boxes`

::: empire_core.player.service.loot_boxes.PlayerLootBoxesService
    options:
      show_root_heading: true

## `player.protection`

::: empire_core.player.service.protection.PlayerProtectionService
    options:
      show_root_heading: true

## `player.skills`

::: empire_core.player.service.skills.PlayerSkillsService
    options:
      show_root_heading: true

## `player.standing`

::: empire_core.player.service.standing.PlayerStandingService
    options:
      show_root_heading: true

## `player.titles`

::: empire_core.player.service.titles.PlayerTitlesService
    options:
      show_root_heading: true

## `player.training`

::: empire_core.player.service.training.PlayerTrainingService
    options:
      show_root_heading: true

## `player.models.account`

::: empire_core.player.models.account

## `player.models.boosters`

::: empire_core.player.models.boosters

## `player.models.economy`

::: empire_core.player.models.economy

## `player.models.feasts`

::: empire_core.player.models.feasts

## `player.models.info`

::: empire_core.player.models.info

## `player.models.profile`

::: empire_core.player.models.profile

## `player.models.progress`

::: empire_core.player.models.progress

## `player.titles`

::: empire_core.player.titles
