---
description: Migrate flat service calls and cached properties to their 1.0 locations.
---

# Upgrading from 0.68 to 1.0

Install Pydantic 2.11 or newer. The minimum Python version is still 3.10.

## Update service calls

Five areas now group related actions and state. Replace the part after
`client.` using the tables below. Keep the arguments and keywords.
Update any bound methods, mocks and patches that use the old names too.

```python
# 0.68
villages = client.castle.get_villages()
skills = client.player.skills

# 1.0
villages = client.castle.villages.get()
skills = client.player.skills.current
```

Check cached reads even if your code still runs. For example,
`client.castle.villages` now holds a service. Read the cached village list
through `client.castle.villages.list`. Use `client.castle.villages.get()`
when you want to send a fresh request. No forwarding aliases remain.

The same paths apply in an async call such as
`await client.run(lambda c: c.castle.villages.get())`. For the new
compact scan result, see [Map scanning](guides/map-scanning.md#keeping-only-what-you-need).
The existing full scans and their callbacks remain available.

## Castle

| 0.68 | 1.0 |
| --- | --- |
| `castle.boost_construction_item` | `castle.construction_items.boost` |
| `castle.bribe_tax_collector` | `castle.tax.bribe_collector` |
| `castle.build` | `castle.buildings.build` |
| `castle.buildings` | `castle.buildings.placed` |
| `castle.buy_expansion` | `castle.buildings.buy_expansion` |
| `castle.buy_private_village` | `castle.villages.buy` |
| `castle.cancel_crafting` | `castle.crafting.cancel` |
| `castle.close_gate` | `castle.gates.close` |
| `castle.collect_mine` | `castle.collections.collect_mine` |
| `castle.collect_mission` | `castle.missions.collect` |
| `castle.collect_resource_cart` | `castle.collections.collect_cart` |
| `castle.collect_resource_citizen` | `castle.collections.collect_citizen` |
| `castle.collect_tax` | `castle.tax.collect` |
| `castle.collect_wishing_well` | `castle.wishing_well.collect` |
| `castle.construction_item_expiry` | `castle.construction_items.expiry` |
| `castle.construction_item_space` | `castle.construction_items.space` |
| `castle.construction_items` | `castle.construction_items.inventory` |
| `castle.construction_list` | `castle.buildings.queue` |
| `castle.convert_catalysts` | `castle.fusion_forge.convert_catalysts` |
| `castle.craft_construction_item` | `castle.crafting.craft_item` |
| `castle.crafting_queues` | `castle.crafting.queues` |
| `castle.decoration_storages` | `castle.decorations.storages` |
| `castle.destroy_building` | `castle.buildings.destroy` |
| `castle.disassemble_construction_item` | `castle.construction_items.disassemble` |
| `castle.equip_construction_item` | `castle.construction_items.equip` |
| `castle.expired_construction_items` | `castle.construction_items.expired` |
| `castle.finish_construction` | `castle.buildings.finish` |
| `castle.finish_construction_crafting` | `castle.crafting.finish_item` |
| `castle.finish_research` | `castle.research.finish` |
| `castle.finish_wishing_well` | `castle.wishing_well.finish` |
| `castle.fuse_decoration` | `castle.fusion_forge.fuse` |
| `castle.fusion_forges` | `castle.fusion_forge.forges` |
| `castle.get_brewery_production` | `castle.brewery.get_production` |
| `castle.get_build_queue` | `castle.buildings.get_queue` |
| `castle.get_construction_crafting` | `castle.crafting.get_construction_queue` |
| `castle.get_construction_item_expiry` | `castle.construction_items.get_expiry` |
| `castle.get_construction_item_space` | `castle.construction_items.get_space` |
| `castle.get_construction_items` | `castle.construction_items.get_inventory` |
| `castle.get_crafting_queues` | `castle.crafting.get_queues` |
| `castle.get_decoration_storages` | `castle.decorations.get_storages` |
| `castle.get_expired_construction_items` | `castle.construction_items.get_expired` |
| `castle.get_feast_cost_reduction` | `castle.buildings.get_feast_cost_reduction` |
| `castle.get_fusion_forges` | `castle.fusion_forge.get_forges` |
| `castle.get_fusion_targets` | `castle.fusion_forge.get_targets` |
| `castle.get_kingdoms` | `castle.kingdoms.get` |
| `castle.get_landmark_progress` | `castle.landmarks.get_progress` |
| `castle.get_research` | `castle.research.get` |
| `castle.get_tax_info` | `castle.tax.get` |
| `castle.get_transportation_buildings` | `castle.buildings.get_transportation` |
| `castle.get_upgradable_buildings` | `castle.buildings.get_upgradable` |
| `castle.get_villages` | `castle.villages.get` |
| `castle.get_wishing_well` | `castle.wishing_well.get` |
| `castle.kingdoms` | `castle.kingdoms.info` |
| `castle.laboratories` | `castle.landmarks.laboratories` |
| `castle.laboratory_reset` | `castle.landmarks.laboratory_reset` |
| `castle.level_up_fusion_forge` | `castle.fusion_forge.level_up` |
| `castle.list_missions` | `castle.missions.get` |
| `castle.mark_expired_construction_items_seen` | `castle.construction_items.mark_expired_seen` |
| `castle.mark_storage_seen` | `castle.decorations.mark_storage_seen` |
| `castle.mercenary_missions` | `castle.missions.list` |
| `castle.mines` | `castle.collections.mines` |
| `castle.monument_reset` | `castle.landmarks.monument_reset` |
| `castle.monuments` | `castle.landmarks.monuments` |
| `castle.move_building` | `castle.buildings.move` |
| `castle.move_construction_slot` | `castle.buildings.move_slot` |
| `castle.move_crafting_slot` | `castle.crafting.move_slot` |
| `castle.move_to_district` | `castle.buildings.move_to_district` |
| `castle.open_gate` | `castle.gates.open` |
| `castle.open_gate_quote` | `castle.gates.quote` |
| `castle.open_treasure_chest` | `castle.collections.open_treasure_chest` |
| `castle.place_stored_decoration` | `castle.decorations.place` |
| `castle.placed_construction_items` | `castle.construction_items.placed` |
| `castle.refill_fusion_forge` | `castle.fusion_forge.refill` |
| `castle.refresh_mission` | `castle.missions.refresh` |
| `castle.remove_construction_item` | `castle.construction_items.remove` |
| `castle.remove_from_district` | `castle.buildings.remove_from_district` |
| `castle.remove_private_village` | `castle.villages.remove` |
| `castle.repair_all` | `castle.buildings.repair_all` |
| `castle.repair_building` | `castle.buildings.repair` |
| `castle.research` | `castle.research.info` |
| `castle.resource_cart` | `castle.collections.cart` |
| `castle.resource_carts` | `castle.collections.carts` |
| `castle.resource_pool` | `castle.collections.pool` |
| `castle.royal_towers` | `castle.landmarks.royal_towers` |
| `castle.sell_decoration` | `castle.decorations.sell` |
| `castle.sell_stored_decoration` | `castle.decorations.sell_stored` |
| `castle.set_brewery_production` | `castle.brewery.set_production` |
| `castle.set_mead_priority` | `castle.brewery.set_mead_priority` |
| `castle.skip_construction_crafting_time` | `castle.crafting.skip_item` |
| `castle.skip_construction_time` | `castle.buildings.skip` |
| `castle.skip_crafting` | `castle.crafting.skip` |
| `castle.skip_research` | `castle.research.skip` |
| `castle.start_crafting` | `castle.crafting.start` |
| `castle.start_mission` | `castle.missions.start` |
| `castle.start_research` | `castle.research.start` |
| `castle.start_tax` | `castle.tax.start` |
| `castle.start_wishing_well` | `castle.wishing_well.start` |
| `castle.store_decoration` | `castle.decorations.store` |
| `castle.tax` | `castle.tax.info` |
| `castle.unlock_crafting_slot` | `castle.crafting.unlock_slot` |
| `castle.unlock_kingdom` | `castle.kingdoms.unlock` |
| `castle.upgrade_building` | `castle.buildings.upgrade` |
| `castle.upgrade_defense` | `castle.buildings.upgrade_defense` |
| `castle.upgrade_private_village` | `castle.villages.upgrade` |
| `castle.upgrade_wishing_well` | `castle.wishing_well.upgrade` |
| `castle.villages` | `castle.villages.list` |
| `castle.wishing_well` | `castle.wishing_well.status` |
| `castle.wishing_well_level` | `castle.wishing_well.level` |

## Alliance

| 0.68 | 1.0 |
| --- | --- |
| `alliance.accept_invitation` | `alliance.membership.accept_invitation` |
| `alliance.activate_tower_buffs` | `alliance.horizon.activate_tower_buffs` |
| `alliance.add_bookmark` | `alliance.bookmarks.add` |
| `alliance.answer_application` | `alliance.membership.answer_application` |
| `alliance.apply` | `alliance.membership.apply` |
| `alliance.auto_join` | `alliance.membership.auto_join` |
| `alliance.change_bookmark` | `alliance.bookmarks.change` |
| `alliance.change_diplomacy` | `alliance.diplomacy.change` |
| `alliance.convert_jade_statuettes` | `alliance.horizon.convert_jade_statuettes` |
| `alliance.create_topic` | `alliance.forum.create_topic` |
| `alliance.delete_bookmark` | `alliance.bookmarks.delete` |
| `alliance.delete_reply` | `alliance.forum.delete_reply` |
| `alliance.delete_topic` | `alliance.forum.delete_topic` |
| `alliance.donate` | `alliance.treasury.donate` |
| `alliance.find_recruits` | `alliance.membership.find_recruits` |
| `alliance.forge` | `alliance.treasury.forge` |
| `alliance.found` | `alliance.membership.found` |
| `alliance.get_applications` | `alliance.membership.get_applications` |
| `alliance.get_bookmarks` | `alliance.bookmarks.get` |
| `alliance.get_centers_of_power` | `alliance.horizon.get_centers_of_power` |
| `alliance.get_centers_of_power_detail` | `alliance.horizon.get_centers_of_power_detail` |
| `alliance.get_citadels` | `alliance.horizon.get_citadels` |
| `alliance.get_donation_resources` | `alliance.treasury.get_donation_resources` |
| `alliance.get_forum_topics` | `alliance.forum.get_topics` |
| `alliance.get_horizon_alliance_influence` | `alliance.horizon.get_alliance_influence` |
| `alliance.get_horizon_entry` | `alliance.horizon.get_entry` |
| `alliance.get_horizon_entry_conditions` | `alliance.horizon.get_entry_conditions` |
| `alliance.get_horizon_performance` | `alliance.horizon.get_performance` |
| `alliance.get_horizon_player_influence` | `alliance.horizon.get_player_influence` |
| `alliance.get_invitation` | `alliance.membership.get_invitation` |
| `alliance.get_local_members` | `alliance.members.list_local` |
| `alliance.get_local_online_members` | `alliance.members.list_local_online` |
| `alliance.get_member` | `alliance.members.get` |
| `alliance.get_member_cargo_points` | `alliance.treasury.get_member_cargo_points` |
| `alliance.get_members` | `alliance.members.list` |
| `alliance.get_oasis_settlement` | `alliance.horizon.get_oasis_settlement` |
| `alliance.get_online_members` | `alliance.members.list_online` |
| `alliance.get_topic` | `alliance.forum.get_topic` |
| `alliance.get_tower_buffs` | `alliance.horizon.get_tower_buffs` |
| `alliance.get_tower_castles` | `alliance.horizon.get_tower_castles` |
| `alliance.get_towers` | `alliance.horizon.get_towers` |
| `alliance.get_unread_topic_count` | `alliance.forum.get_unread_topic_count` |
| `alliance.help_all` | `alliance.help.all` |
| `alliance.help_member` | `alliance.help.member` |
| `alliance.help_requests` | `alliance.help.requests` |
| `alliance.horizon_performance` | `alliance.horizon.performance` |
| `alliance.increase_tower_buffs` | `alliance.horizon.increase_tower_buffs` |
| `alliance.invite` | `alliance.membership.invite` |
| `alliance.jade_phase` | `alliance.horizon.jade_phase` |
| `alliance.join_open` | `alliance.membership.join_open` |
| `alliance.kick_member` | `alliance.membership.kick` |
| `alliance.leave` | `alliance.membership.leave` |
| `alliance.refuse_diplomacy` | `alliance.diplomacy.refuse` |
| `alliance.rename` | `alliance.settings.rename` |
| `alliance.reply` | `alliance.forum.reply` |
| `alliance.request_build_help` | `alliance.help.request_build` |
| `alliance.request_heal_help` | `alliance.help.request_heal` |
| `alliance.request_recruit_help` | `alliance.help.request_recruit` |
| `alliance.request_repair_help` | `alliance.help.request_repair` |
| `alliance.send_oasis_trade` | `alliance.horizon.send_oasis_trade` |
| `alliance.set_announcement` | `alliance.settings.set_announcement` |
| `alliance.set_auto_war` | `alliance.diplomacy.set_auto_war` |
| `alliance.set_description` | `alliance.settings.set_description` |
| `alliance.set_emblem` | `alliance.settings.set_emblem` |
| `alliance.set_language` | `alliance.settings.set_language` |
| `alliance.set_looking_for_alliance` | `alliance.membership.set_looking_for_alliance` |
| `alliance.set_looking_for_members` | `alliance.membership.set_looking_for_members` |
| `alliance.set_rank` | `alliance.membership.set_rank` |
| `alliance.set_topic_visibility` | `alliance.forum.set_topic_visibility` |
| `alliance.upgrade` | `alliance.settings.upgrade` |
| `alliance.upgrade_citadel` | `alliance.horizon.upgrade_citadel` |

## Player

| 0.68 | 1.0 |
| --- | --- |
| `player.account_deletion` | `player.account.deletion` |
| `player.achievements` | `player.standing.achievements` |
| `player.activate_global_effect_boost` | `player.boosters.activate_global_effect` |
| `player.activate_training_program` | `player.training.activate` |
| `player.add_legendary_skill_point` | `player.skills.add_legendary_point` |
| `player.assign_title` | `player.titles.assign` |
| `player.available_skill_points` | `player.skills.available_points` |
| `player.boosted_global_effects` | `player.boosters.global_effects` |
| `player.boosts` | `player.boosters.current` |
| `player.buy_level` | `player.standing.buy_level` |
| `player.buy_level_cost` | `player.standing.buy_level_cost` |
| `player.buy_premium_flag` | `player.account.buy_premium_flag` |
| `player.buy_sceat_skill` | `player.skills.buy_sceat` |
| `player.cancel_email_change` | `player.account.cancel_email_change` |
| `player.cancel_peace_mode` | `player.protection.cancel_peace_mode` |
| `player.cargo_points` | `player.standing.cargo_points` |
| `player.change_coat_of_arms` | `player.account.change_coat_of_arms` |
| `player.change_email` | `player.account.change_email` |
| `player.change_password` | `player.account.change_password` |
| `player.change_player_name` | `player.account.change_name` |
| `player.coat_of_arms` | `player.account.coat_of_arms` |
| `player.coat_of_arms_symbols` | `player.account.coat_of_arms_symbols` |
| `player.credentials_status` | `player.account.credentials_status` |
| `player.gallantry_points` | `player.titles.gallantry_points` |
| `player.get_achievements` | `player.standing.get_achievements` |
| `player.get_boosts` | `player.boosters.get` |
| `player.get_cargo_points` | `player.standing.get_cargo_points` |
| `player.get_loot_boxes` | `player.loot_boxes.get` |
| `player.get_player_name_change_info` | `player.account.get_name_change_info` |
| `player.get_protection` | `player.protection.get` |
| `player.get_skills` | `player.skills.get` |
| `player.get_storm_islands_info` | `player.standing.get_storm_islands_info` |
| `player.get_title_ranks` | `player.titles.get_ranks` |
| `player.get_training_programs` | `player.training.get_programs` |
| `player.get_vip_status` | `player.standing.get_vip_status` |
| `player.glory_points` | `player.titles.glory_points` |
| `player.hire_booster` | `player.boosters.hire` |
| `player.hold_feast` | `player.boosters.hold_feast` |
| `player.loot_boxes` | `player.loot_boxes.current` |
| `player.might` | `player.standing.might` |
| `player.might_to_next_rank` | `player.standing.might_to_next_rank` |
| `player.next_might_rank` | `player.standing.next_might_rank` |
| `player.officer_training` | `player.training.active` |
| `player.open_loot_box` | `player.loot_boxes.open` |
| `player.player_name_change_info` | `player.account.name_change_info` |
| `player.premium_flag` | `player.account.premium_flag` |
| `player.prolong_training_program` | `player.training.prolong` |
| `player.protection` | `player.protection.current` |
| `player.reroll_training_programs` | `player.training.reroll` |
| `player.resend_verification_link` | `player.account.resend_verification_link` |
| `player.reset_skills` | `player.skills.reset` |
| `player.revoke_title` | `player.titles.revoke` |
| `player.select_titles` | `player.titles.select` |
| `player.set_credentials` | `player.account.set_credentials` |
| `player.set_migration_password` | `player.account.set_migration_password` |
| `player.skills` | `player.skills.current` |
| `player.skip_sceat_skill_activation` | `player.skills.skip_sceat_activation` |
| `player.spent_skill_points` | `player.skills.spent_points` |
| `player.start_berimond_protection` | `player.protection.start_berimond` |
| `player.start_peace_mode` | `player.protection.start_peace_mode` |
| `player.storm_islands` | `player.standing.storm_islands` |
| `player.title_ids` | `player.titles.ids` |
| `player.title_ranks` | `player.titles.ranks` |
| `player.training_programs` | `player.training.programs` |
| `player.unlock_symbol` | `player.account.unlock_symbol` |

## Commanders

| 0.68 | 1.0 |
| --- | --- |
| `commanders.add_general_xp` | `commanders.generals.add_xp` |
| `commanders.assign_general` | `commanders.generals.assign` |
| `commanders.clear_general_flags` | `commanders.generals.clear_flags` |
| `commanders.get_generals` | `commanders.generals.get` |
| `commanders.get_generals_hub` | `commanders.generals.get_hub` |
| `commanders.reset_general_skills` | `commanders.generals.reset_skills` |
| `commanders.set_general_abilities` | `commanders.generals.set_abilities` |
| `commanders.spin_generals_hub` | `commanders.generals.spin_hub` |
| `commanders.unlock_general` | `commanders.generals.unlock` |
| `commanders.unlock_general_skill` | `commanders.generals.unlock_skill` |
| `commanders.upgrade_general_stars` | `commanders.generals.upgrade_stars` |

## Events

| 0.68 | 1.0 |
| --- | --- |
| `events.abort_raid` | `events.rift_raid.abort` |
| `events.apply_charge_camp_effect` | `events.charge_camp.apply_effect` |
| `events.berimond_kingdom_status` | `events.berimond.kingdom_status` |
| `events.buy_wheel_of_fortune_jackpot` | `events.wheel.buy_jackpot` |
| `events.cancel_grand_tournament_quest` | `events.tournament.cancel_quest` |
| `events.change_wheel_of_fortune_mode` | `events.wheel.change_mode` |
| `events.complete_grand_tournament_quest` | `events.tournament.complete_quest` |
| `events.current_server` | `events.special_servers.current` |
| `events.donate_items` | `events.imperial_patronage.donate` |
| `events.donated_points` | `events.imperial_patronage.donated_points` |
| `events.get_berimond_balance` | `events.berimond.get_balance` |
| `events.get_berimond_points` | `events.berimond.get_points` |
| `events.get_berimond_targets` | `events.berimond.get_targets` |
| `events.get_charge_camp_effects` | `events.charge_camp.get_effects` |
| `events.get_daimyo_areas` | `events.daimyo.get_areas` |
| `events.get_daimyo_contracts` | `events.daimyo.get_contracts` |
| `events.get_daimyo_war_efforts` | `events.daimyo.get_war_efforts` |
| `events.get_grand_tournament_contributions` | `events.tournament.get_contributions` |
| `events.get_grand_tournament_status` | `events.tournament.get_status` |
| `events.get_horizon_rank` | `events.special_servers.get_horizon_rank` |
| `events.get_horizon_timers` | `events.special_servers.get_horizon_timers` |
| `events.get_imperial_patronage_progress` | `events.imperial_patronage.get_progress` |
| `events.get_outer_realms_collector_points` | `events.special_servers.get_outer_realms_collector_points` |
| `events.get_outer_realms_ranks` | `events.special_servers.get_outer_realms_ranks` |
| `events.get_own_points` | `events.scores.get_own_points` |
| `events.get_player_performance` | `events.special_servers.get_player_performance` |
| `events.get_previous_special_server_runs` | `events.special_servers.get_previous_runs` |
| `events.get_rift_raid_status` | `events.rift_raid.get_status` |
| `events.get_scores` | `events.scores.get` |
| `events.increase_wheel_of_fortune_win_class` | `events.wheel.increase_win_class` |
| `events.join_berimond` | `events.berimond.join` |
| `events.join_season_camp` | `events.seasons.join_camp` |
| `events.league_id` | `events.scores.league_id` |
| `events.open_season_map` | `events.seasons.open_map` |
| `events.reroll_charge_camp_effect` | `events.charge_camp.reroll_effect` |
| `events.reroll_grand_tournament_quest` | `events.tournament.reroll_quest` |
| `events.running_score_events` | `events.scores.running` |
| `events.scoreboard` | `events.scores.scoreboard` |
| `events.select_raid_boss` | `events.rift_raid.select_boss` |
| `events.select_special_server_castle` | `events.special_servers.select_castle` |
| `events.skip_grand_tournament_cooldown` | `events.tournament.skip_cooldown` |
| `events.special_server_castles` | `events.special_servers.castles` |
| `events.spin_wheel_of_fortune` | `events.wheel.spin` |
| `events.start_grand_tournament_quest` | `events.tournament.start_quest` |
| `events.unlock_season_camp` | `events.seasons.unlock_camp` |
