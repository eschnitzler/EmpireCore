# CHANGELOG

<!-- version list -->

## Unreleased

- **client**: Expose the login ban source (`BSRC`) on `LoginResponse` and
  `AccountBannedError` and select the client's ban message from cached texts.

## v0.68.0 (2026-12-13)

### Bug Fixes

- **alliance**: Refuse a kick or rerank your rank may not make with ValueError
  ([`0bc15a3`](https://github.com/eschnitzler/EmpireCore/commit/0bc15a37db97133c056a6d16042c00449ff80560))

- **client**: Keep queued requests on the session that started them
  ([#675](https://github.com/eschnitzler/EmpireCore/issues/675),
  [`e997910`](https://github.com/eschnitzler/EmpireCore/commit/e997910fce5f0b3c5c47bab56d4e46d94060ce13))

- **client**: Keep the login, commands and pings on the connection's zone
  ([#682](https://github.com/eschnitzler/EmpireCore/issues/682),
  [`a6f43aa`](https://github.com/eschnitzler/EmpireCore/commit/a6f43aa5e4cdccbecab5ff7a5ebe44939ec3d24d))

- **client**: Publish login success only while the session still belongs to the attempt
  ([#679](https://github.com/eschnitzler/EmpireCore/issues/679),
  [`925c5f1`](https://github.com/eschnitzler/EmpireCore/commit/925c5f19b8a02a0599270be769f9c064d715bf57))

- **commanders**: Read a relic bonus's empty value as the client does
  ([`da2cc88`](https://github.com/eschnitzler/EmpireCore/commit/da2cc8838464ce79227be3457c1f8bdcab772e9b))

- **commanders**: Read a whole-number float slot or wearer as its id
  ([`a6a938e`](https://github.com/eschnitzler/EmpireCore/commit/a6a938e2a3a85efa5b228fcff88263a33d6ac506))

- **commanders**: Read alien and temporary bonuses with their value as sent
  ([`8fe30ca`](https://github.com/eschnitzler/EmpireCore/commit/8fe30cab60f6b256b19adb219c853289f58aa960))

- **commanders**: Read an alien bonus value that is no array as JavaScript does
  ([`a739fcc`](https://github.com/eschnitzler/EmpireCore/commit/a739fcc266d0ae5c46af0fd3030917909d1a5032))

- **commanders**: Require complete VIP data before granting a free send
  ([`fc9e591`](https://github.com/eschnitzler/EmpireCore/commit/fc9e5915216828c297440c43630d4321b3fc1722))

- **config**: Reject inconsistent retry delays before assigning them
  ([#683](https://github.com/eschnitzler/EmpireCore/issues/683),
  [`7aaf248`](https://github.com/eschnitzler/EmpireCore/commit/7aaf24830dd058fa20205250f49d41df14e85455))

- **events**: Raise for donation settings or a collector run the data lacks
  ([`edbb8e1`](https://github.com/eschnitzler/EmpireCore/commit/edbb8e15c02f61492e9a542447c9ef367e76e8ea))

- **gamedata**: Convert an equipments row's hours and rarity only for a raw row
  ([`c858fe1`](https://github.com/eschnitzler/EmpireCore/commit/c858fe1cf956c6393422d1710091d724a8d017ed))

- **gamedata**: Keep a bonus whose value array holds an object
  ([`c1fe507`](https://github.com/eschnitzler/EmpireCore/commit/c1fe5074592255ee71d0484b032205362e4a32f0))

- **gamedata**: Keep every collector reward and quest row the client keeps
  ([`327e44f`](https://github.com/eschnitzler/EmpireCore/commit/327e44f832c423fd892fd6ad4cf3bf1d8d18423d))

- **gamedata**: Keep every VIP level row in the client's order
  ([`b179cc1`](https://github.com/eschnitzler/EmpireCore/commit/b179cc1fa789df551575c8d8e7a43fdd4e08e2ed))

- **gamedata**: Read a collector event colour given as a number as hex
  ([`f3de935`](https://github.com/eschnitzler/EmpireCore/commit/f3de935ebd4435e3d32a3840a225de603427fbce))

- **gamedata**: Read a Legendary skill without a tree as tree -1
  ([`401ab9f`](https://github.com/eschnitzler/EmpireCore/commit/401ab9f8baa724f28f2b52501e949a0eba5b2d90))

- **gamedata**: Read a nameless loot box as the client does and re-cite the contest
  ([`0fae34f`](https://github.com/eschnitzler/EmpireCore/commit/0fae34f0f4073baa2086e91b5891fba5cb45410a))

- **gamedata**: Read a null in a unit value array as Number(null), 0
  ([`1b83d4c`](https://github.com/eschnitzler/EmpireCore/commit/1b83d4c1105607a4439ecca229ac6f5658253237))

- **gamedata**: Read a sceat skill without a tree as tree -1
  ([`8682fd7`](https://github.com/eschnitzler/EmpireCore/commit/8682fd7d64203ef409c8650e9b2199f15e779d02))

- **gamedata**: Read an effect's columns as EffectVO does
  ([`0561ce7`](https://github.com/eschnitzler/EmpireCore/commit/0561ce7b25a5aa89a6ffc0180918963cf0ff4689))

- **gamedata**: Read empty sceat skill and alliance buff columns as the client's defaults
  ([`2b6ced7`](https://github.com/eschnitzler/EmpireCore/commit/2b6ced7b7ecd97a9e03476a94e1f635b4dc6df73))

- **gamedata**: Read the default commanders once for the table and the camps
  ([`fa46d20`](https://github.com/eschnitzler/EmpireCore/commit/fa46d2055207e46b39d14bc994514c53b8e5879b))

- **map**: Skip sharing owner blocks with mutable extras
  ([#684](https://github.com/eschnitzler/EmpireCore/issues/684),
  [`c2cc8cd`](https://github.com/eschnitzler/EmpireCore/commit/c2cc8cd6c4a514cfbe88ba57ee0127a1f580838e))

- **network**: Prune expired late replies on waiter registration
  ([#685](https://github.com/eschnitzler/EmpireCore/issues/685),
  [`38b0d6a`](https://github.com/eschnitzler/EmpireCore/commit/38b0d6ac3e94f79dfc53a50d2729ce28e5424722))

- **network**: Stop dispatching the batch when its session ends
  ([#678](https://github.com/eschnitzler/EmpireCore/issues/678),
  [`65ec052`](https://github.com/eschnitzler/EmpireCore/commit/65ec0521e724116ebbddb0c924d3fd5044116f50))

- **pool**: Release only the lease that claimed cleanup
  ([#676](https://github.com/eschnitzler/EmpireCore/issues/676),
  [`e8ae45a`](https://github.com/eschnitzler/EmpireCore/commit/e8ae45a97aac2b1a17488e103dbb0969a2f3fef1))

- **state**: Replace the garrison on each valid castle detail row
  ([`e5cd6c6`](https://github.com/eschnitzler/EmpireCore/commit/e5cd6c6b024ec797b93e35a97cc17420c2314034))

- **state**: Stamp special currencies only when balances were applied
  ([`f237464`](https://github.com/eschnitzler/EmpireCore/commit/f23746484d6837871689cf605a7dd96c38540ec9))

- **state**: Take your alliance rank from your own entry in an ain
  ([`21fecca`](https://github.com/eschnitzler/EmpireCore/commit/21feccaf70a270cc6ba65af13c2924e8e56aa733))

- **state**: Wake the movement clock after its next deadline is removed
  ([`460df3f`](https://github.com/eschnitzler/EmpireCore/commit/460df3f2b5f87d2dee757c8fe2cdfd48f0debc0a))

### Code Style

- **alliance**: Fit the member check's docstring on one line
  ([`91b3827`](https://github.com/eschnitzler/EmpireCore/commit/91b3827a0b34ae08345ad9242e4981431705c2cb))

- **gamedata**: Format the default commander, package cost and slot test lines
  ([`db153c5`](https://github.com/eschnitzler/EmpireCore/commit/db153c5e7b7519deac10f5cc54e4f51b43003eac))

### Documentation

- Describe the alliance rights check and the daily message limit
  ([`d57c98e`](https://github.com/eschnitzler/EmpireCore/commit/d57c98ebbe8131f162d724113b86f15f6d2fc400))

- **combat**: Describe equipment set bonuses by EquipmentSetDef.reached
  ([`95bf630`](https://github.com/eschnitzler/EmpireCore/commit/95bf6304086dc9526cec68d8e187fe4471df0124))

- **gamedata**: List the typed effect cap, buff, commander and level tables
  ([`241ae50`](https://github.com/eschnitzler/EmpireCore/commit/241ae5021460dce8ca841b9f6b6bfd5f6f875a9f))

- **release**: Add the 0.68 upgrade guide and fix numbered changelog links
  ([`070a677`](https://github.com/eschnitzler/EmpireCore/commit/070a677a7079c45f62073e4cdf750b8a8b59fd69))

### Features

- **alliance**: Check alliance rights before kicking or reranking
  ([`9e3b946`](https://github.com/eschnitzler/EmpireCore/commit/9e3b946555e49f30448d2644e88a20a365540cf4))

- **attack,player**: Quote the ruby price of alien camp and training rerolls
  ([`e26c070`](https://github.com/eschnitzler/EmpireCore/commit/e26c070f734c987f52d6c36cb7c00f06a4d05452))

- **commanders**: Read bonus values by their effect type's value class
  ([`281c24a`](https://github.com/eschnitzler/EmpireCore/commit/281c24a21f2f737efc49b5a09c8a4fcafbfee40e))

- **commanders**: Type an equipment item's rarity and origin
  ([`f1ce71d`](https://github.com/eschnitzler/EmpireCore/commit/f1ce71dd4bbb7fed81e7873b3b3f7f190fb62e2e))

- **events**: Give a Wheel of Fortune its reward win classes
  ([`2f03f3b`](https://github.com/eschnitzler/EmpireCore/commit/2f03f3bd5437fa491e0cf9dd8e61373a3636a9b4))

- **events**: Look up event rows in the minigame tables
  ([`bef58b8`](https://github.com/eschnitzler/EmpireCore/commit/bef58b8668525ee0af34e3d2f93510ea7ed424b8))

- **events**: Look up the Kingdom's League end reward and medal for a rank
  ([`1eb87c0`](https://github.com/eschnitzler/EmpireCore/commit/1eb87c0b3b749bf94697e41380d7cd245598733b))

- **gamedata**: List a prebuilt castle's buildings as the client builds them
  ([`26bed31`](https://github.com/eschnitzler/EmpireCore/commit/26bed313e4fc99c26d02fc748d68929b15bbfe54))

- **gamedata**: List the ranks an alliance rank may give
  ([`edf275b`](https://github.com/eschnitzler/EmpireCore/commit/edf275b6f2bad7d12f8882389486d5e4e335d3a3))

- **gamedata**: Load the equipment and relic tables
  ([`7d19475`](https://github.com/eschnitzler/EmpireCore/commit/7d19475e89bae190edc558c94bfdcaaec03e226b))

- **gamedata**: Load the event minigame and scaling tables
  ([`2814865`](https://github.com/eschnitzler/EmpireCore/commit/2814865554361fc1a4718eb2371a6372843c5757))

- **gamedata**: Read a default commander's levels, general and id as the client does
  ([`a3b8575`](https://github.com/eschnitzler/EmpireCore/commit/a3b8575a38cdc08202310074c5c0677872a5196b))

- **gamedata**: Read every goods an attack preset slot costs
  ([`a0fc6a7`](https://github.com/eschnitzler/EmpireCore/commit/a0fc6a7a1bec704ea90ccc5890463708b3e2cdd8))

- **gamedata**: Read the plain-int GameData dicts as typed tables
  ([`332046f`](https://github.com/eschnitzler/EmpireCore/commit/332046f75d42d9c4f6b0c272f69c4f49652e8a36))

- **gamedata**: Type a Grand Tournament quest's type as an enum
  ([`3a3ef2d`](https://github.com/eschnitzler/EmpireCore/commit/3a3ef2d05aff23f040a38b5fa372b03dadbcfca2))

- **gamedata**: Type effect id lists and map keys by their effect type
  ([`ce8f693`](https://github.com/eschnitzler/EmpireCore/commit/ce8f69356f845610b072702058fdc9b63cce9f0e))

- **gamedata**: Type shop and achievement categories, item groups, mine types and landmark ids
  ([`d24f369`](https://github.com/eschnitzler/EmpireCore/commit/d24f369f82f6e4c451f2300523c1fae4af2f88e3))

- **messages**: Check the daily player message limit before sending
  ([`3ebd033`](https://github.com/eschnitzler/EmpireCore/commit/3ebd033dc1750c94c3b5c2418880d3f09847033a))

- **player**: List a held loot box's draws and key chances
  ([`6efb4b1`](https://github.com/eschnitzler/EmpireCore/commit/6efb4b15510a14921d35423d891c8e916ed2d47d))

- **protocol**: Reject unknown request fields
  ([#688](https://github.com/eschnitzler/EmpireCore/issues/688),
  [`c8761c5`](https://github.com/eschnitzler/EmpireCore/commit/c8761c5f1482c63a27ad35fc03a67cb287c75e30))

- **services**: Let callers remove a response handler
  ([#689](https://github.com/eschnitzler/EmpireCore/issues/689),
  [`9cd1c8c`](https://github.com/eschnitzler/EmpireCore/commit/9cd1c8c43042f4cc680c87cbb8571093524f9210))

### Refactoring

- **combat**: Key the equipment set counts by EquipmentSetId
  ([`9bc6558`](https://github.com/eschnitzler/EmpireCore/commit/9bc65580e080da4e94cf1586971d390ca7bcdf56))

- **gamedata**: Export MineTypeId and LandmarkId from tables, where they live
  ([`2f3ed39`](https://github.com/eschnitzler/EmpireCore/commit/2f3ed39b42db1f3873a2e2da4e9de8d6deeb5ba3))

- **gamedata**: Name the achievement tabs as the game does and rewrap the game-data guide
  ([`68d7cbd`](https://github.com/eschnitzler/EmpireCore/commit/68d7cbdb70127a28e3266fc8dcb15abc9b21993b))

- **gamedata**: Read the equipment columns with _landmark_int directly
  ([`71d11e2`](https://github.com/eschnitzler/EmpireCore/commit/71d11e29bf2c864640160740e30a1b7dbe7b4097))

- **gamedata**: Reuse the shared column helpers in the event tables
  ([`2eb06ca`](https://github.com/eschnitzler/EmpireCore/commit/2eb06caeedfa5a9d854c0ab05dc4e5594f19da8a))

- **gamedata**: Share one parseInt-or-NaN and one getIntAttribute helper
  ([`a46c200`](https://github.com/eschnitzler/EmpireCore/commit/a46c200852208d6b2f43ae6bbcdfa0752eb81768))

- **services**: Read shared state without upward service calls
  ([#690](https://github.com/eschnitzler/EmpireCore/issues/690),
  [`d0c15a0`](https://github.com/eschnitzler/EmpireCore/commit/d0c15a0b601dbdd9c9a0843f43fab00aad17a5b4))

### Testing

- Expect bonus values as tuples and pin the value class registry
  ([`ba189ff`](https://github.com/eschnitzler/EmpireCore/commit/ba189fffe796ef319cde4029f27181717322c7f2))

- **alliance**: Type the member rank helper for an unreadable rank
  ([`3a2b20f`](https://github.com/eschnitzler/EmpireCore/commit/3a2b20fd2f87a0c6223725811df508406ee0dba3))

- **alliance,attack**: Cover an unreadable own rank and a ruby price of 0
  ([`617a332`](https://github.com/eschnitzler/EmpireCore/commit/617a3320c3b40e8894e2466732e996fdc24e3d38))

- **combat**: Stack an effect whose cap reads 0, or that names none, without a ceiling
  ([`c26ca28`](https://github.com/eschnitzler/EmpireCore/commit/c26ca28eb4f97c8997165c7c13af18cb65783e08))

- **gamedata**: A building position without a castle counts for none
  ([`2a33ed5`](https://github.com/eschnitzler/EmpireCore/commit/2a33ed5a2b028d7f8b105cdba0228a106a412c95))

- **gamedata**: Say an attack slot id is a preset index
  ([`b5c3652`](https://github.com/eschnitzler/EmpireCore/commit/b5c36524ae23f706cd91a41ac476142ece9a0308))

- **player**: Price the premium training reroll by its ruby reroll count
  ([`668c324`](https://github.com/eschnitzler/EmpireCore/commit/668c324550dc5d3158aef0d11ced2663bb4eb1de))

- **protocol**: Check OptionalBlock through a typed model field
  ([#687](https://github.com/eschnitzler/EmpireCore/issues/687),
  [`3f3c549`](https://github.com/eschnitzler/EmpireCore/commit/3f3c549c23d26e6a6f22ff4c9860405b93c225f6))

- **state**: Pin the clock for the arrival change test
  ([`5b9fd53`](https://github.com/eschnitzler/EmpireCore/commit/5b9fd53acf47b3d051b89d0625175b7c805a294a))

### Breaking Changes

- **alliance**: Kick_member and set_rank read your alliance's members from state and the alliance
  rank tables from the game data, loading it when needed. They raise ValueError when your alliance's
  details have not arrived, the player is not a member or is you, or your rank may not make the
  change; nothing is sent in any case.

- **attack,player**: Without spend_rubies, reroll_alien_camp paid with rubies, and
  prolong_training_program and a premium reroll_training_programs after a gtp, read the reroll
  prices from the game data, loading it when needed; they raise GameDataNotLoadedError when it
  cannot be loaded, and reroll_alien_camp raises ValueError past the last alien price row, where the
  client throws.

- **commanders**: AlienEquipment.hero_bonuses and bonuses, and Commander.alien_hero_bonuses and
  alien_bonuses, hold AlienBonus instead of EquipmentBonus; AlienBonus.values is the value as sent,
  not wrapped in an array.

- **commanders**: CommanderEffect.values, EquipmentBonus.values and RelicBonus.values are tuples
  whose numbers are floats, not lists; an Equipment slot that is no number now fails as no
  EquipmentSlot id.

- **commanders**: RelicBonus.values is None, not (), for a row without a value.

- **gamedata**: AttackSlotDef.cost_rubies is a property over the new costs field, no longer a field
  of its own.

- **gamedata**: EffectDef.cap_id is an EffectCapId that is -1, not None, for an effect that names no
  cap.

- **gamedata**: GameData.effect_caps, alliance_buffs, attack_slots, default_commanders and
  monument_levels are read-only Tables, no longer model fields or dicts; GameData ignores them as
  constructor arguments. EffectCapDef.max_total_bonus is int | None and reads 0 as None.
  DefaultCommanderDef.wearer_id is removed. Effect cap, alliance buff, default commander and sceat
  skill tree ids are typed by EffectCapId, AllianceBuffId, DefaultCommanderId and SceatSkillTreeId.

- **gamedata**: GameData.prebuilt_castle_buildings(castle) takes a PrebuiltCastleDef instead of an
  id and returns a sorted tuple of PrebuiltCastleBuilding, with the base gate and wall the client
  adds, instead of a dict of building id to count. It no longer counts the positions of castles 37
  and 38, the landmarks' castles, which are not in prebuiltcastles: PrebuiltCastleData, the only
  reader of buildingPositions, gives them no list. GameData.building_positions still holds their
  rows. A castle whose buildings copy the main castle raises ValueError; the server sends its
  buildings.

- **gamedata**: GameData.relic_effects is a Table keyed by RelicEffectId instead of a dict.
  RelicEffectDef moved to gamedata.tables_equipment; its minimum_value and maximum_value are the
  ints the client's getIntAttribute reads (7.5 reads 7), defaults -1, and it adds value_text_type.
  GameData.equipment_sets maps EquipmentSetId to one EquipmentSetDef per set, whose bonuses are
  EquipmentSetBonus entries with needed_items, instead of a list of rows; EquipmentSetDef has no
  row_id or effects. GemDef.set_id is typed EquipmentSetId.

- **gamedata**: GameData.vip_levels is a list of VipLevelDef sorted by level, no longer a mapping by
  level.

- **gamedata**: GrandTournamentQuestDef.quest_type is a GrandTournamentQuestType. It still compares
  equal to its text, but str() and format() now give the member name; use .value for the text.

- **gamedata**: LegendarySkillDef.skill_tree_id defaults to -1, not 0.

- **gamedata**: SceatSkillDef.skill_tree_id defaults to -1, not 0.

- **gamedata**: UnitStats.group and ToolStats.group are BuildingGroup members (or text for a group
  the client does not name) instead of str; BuildingDef.shop_category is a ShopCategory and
  AchievementDef.category an AchievementCategory; AllianceTreasuryDonatableDef.resource_id is a
  ResourceId. Comparisons with the plain text still hold, but f-strings of these fields now give the
  enum's name; use .value or group_name.

- **messages**: Send_message reads the message restrictions from the game data, loading it when
  needed, and raises GameDataNotLoadedError when it cannot be loaded.

- **protocol**: Requests reject undeclared top-level keys. Use field names or wire aliases, remove
  local metadata and declare intentional extensions on a request subclass. Responses still retain
  unknown fields.

### Additional Release Information

- **release**: When the daily outgoing player-message limit is reached,
  `client.messages.send_message()` raises `ValueError` without sending.

- For an eligible member already at the requested rank, `client.alliance.set_rank()` returns `None`
  without sending.

- See the [0.68 upgrade guide](https://eschnitzler.github.io/EmpireCore/upgrading-0.68/) for request
  validation, typed game data and service changes.


## v0.67.0 (2026-11-30)

### Bug Fixes

- **gamedata**: Correct the Outer Realms reward id note and test every row
  ([`df60b58`](https://github.com/eschnitzler/EmpireCore/commit/df60b586fe37fe90a03fa958a808236a52b1fd27))

- **gamedata**: Declare CollectableItem as a type alias for mypy
  ([`235a7e5`](https://github.com/eschnitzler/EmpireCore/commit/235a7e501886b57dd32de508e653f5976819ebce))

- **gamedata**: Keep an alien reroll chance's column as read
  ([`f557ca1`](https://github.com/eschnitzler/EmpireCore/commit/f557ca1edae64e3867d94f964fd0e4db34a01e85))

- **gamedata**: Leave out a Grand Tournament quest without a questType
  ([`76f59ab`](https://github.com/eschnitzler/EmpireCore/commit/76f59ababa19c6ceab0d6b00b94becb02a29f915))

- **gamedata**: Read a missing alien reroll chance column as 0
  ([`27642e1`](https://github.com/eschnitzler/EmpireCore/commit/27642e1fb5fafa27aadb5caa5c94695a0e0d0f02))

- **gamedata**: Read a missing scoring name as the client's "0"
  ([`cf04bc0`](https://github.com/eschnitzler/EmpireCore/commit/cf04bc056bc9ebad146b77d2cfb51aaca8c07c30))

- **gamedata**: Read an unreadable general tier star level as None
  ([`bf78360`](https://github.com/eschnitzler/EmpireCore/commit/bf7836073b43578974ca08c5fa54275b53fd1c65))

- **gamedata**: Read an unreadable highscore best rank as None
  ([`88acf4a`](https://github.com/eschnitzler/EmpireCore/commit/88acf4af9a69d416359478818094825dcfa6a7b7))

- **quests**: Keep an event reward popup's R rows beside its reward ids
  ([`d8d360d`](https://github.com/eschnitzler/EmpireCore/commit/d8d360d45515d4ebd0aa8600eaa35a317ad9391f))

### Documentation

- **contributing**: Say when the library goes 1.0
  ([`d3dc76e`](https://github.com/eschnitzler/EmpireCore/commit/d3dc76ea29c7d199bbec71ad3a1b3c48c24eef88))

- **gamedata**: List the currency and price tables
  ([`647a8a6`](https://github.com/eschnitzler/EmpireCore/commit/647a8a679193916b68f7870cfc419e40dc48b19c))

- **movements**: Cite the map width and tidy the commander hold wording
  ([`924f206`](https://github.com/eschnitzler/EmpireCore/commit/924f206a11e499bde9a063970ca959643e54f27f))

- **protocol**: Cite the client parsers IdArray is checked against
  ([`0befa69`](https://github.com/eschnitzler/EmpireCore/commit/0befa6948861cf9c50bd188016f1b7a8cc157bf0))

- **state**: Cite the one-second commander hold to the client
  ([`e3acaa8`](https://github.com/eschnitzler/EmpireCore/commit/e3acaa8a061eade75be01b6d1e1c2a76c7ab65f9))

### Features

- **alliance**: Read an alliance's glory level from the game data
  ([`79f961f`](https://github.com/eschnitzler/EmpireCore/commit/79f961fbbffc801b7a1e3db56f3558fc558633b3))

- **castle**: Read the wishing well's level row
  ([`321e4b0`](https://github.com/eschnitzler/EmpireCore/commit/321e4b04163aa2547e4207213b0015e8120e5d05))

- **commanders**: Take typed general slots and xp items
  ([`e08b1da`](https://github.com/eschnitzler/EmpireCore/commit/e08b1dacf69ca30c7a9b655a75c810ac35590b2a))

- **events**: Look up season, Outer Realms and Rift Raid rows from events
  ([`267ae40`](https://github.com/eschnitzler/EmpireCore/commit/267ae403811bd3813089f2048324d1a6f7c10d95))

- **events**: Name Grand Tournament quests by GrandTournamentQuestId
  ([`772f0b1`](https://github.com/eschnitzler/EmpireCore/commit/772f0b17be29a07a86b1ef0d0152e992d5d046d9))

- **gamedata**: Count the buildings a prebuilt castle comes with
  ([`7efd558`](https://github.com/eschnitzler/EmpireCore/commit/7efd5588166dbe14e9ce2355fb0643343fe3d8eb))

- **gamedata**: Load the alliance and Beyond the Horizon tables
  ([`b46e8ed`](https://github.com/eschnitzler/EmpireCore/commit/b46e8ed43ba24834f9c4215d1a297f44f2df6642))

- **gamedata**: Load the castle and world tables
  ([`107f91f`](https://github.com/eschnitzler/EmpireCore/commit/107f91f1d6938cba325b236e4c89cc34db5cb9c4))

- **gamedata**: Load the commander and progression tables
  ([`1f33722`](https://github.com/eschnitzler/EmpireCore/commit/1f33722e9f13bd8d34413dc5db0c63e421e2db26))

- **gamedata**: Load the currency and price tables
  ([`9ada0c7`](https://github.com/eschnitzler/EmpireCore/commit/9ada0c7b160027b8d14548bc1271c509c3167682))

- **gamedata**: Load the Jade Desert's Palace Fortresses and scorings
  ([`43912ff`](https://github.com/eschnitzler/EmpireCore/commit/43912ffee16666ac44067e158ef0d2d97d0abca8))

- **gamedata**: Load the special server and season tables
  ([`8a60d25`](https://github.com/eschnitzler/EmpireCore/commit/8a60d25d9994a5c6197ae04a407e1c29d8047d39))

- **gamedata**: Read a Berimond invasion camp's size
  ([`ae09fbb`](https://github.com/eschnitzler/EmpireCore/commit/ae09fbb120424a54aa1de8e46f942b1d440969b8))

- **gamedata**: Read each collectable kind's entry as its item class does
  ([`96f0087`](https://github.com/eschnitzler/EmpireCore/commit/96f00878f87da1ad0cfb96ca432e2e5f810438f5))

- **gamedata**: Regenerate ids for items v790.09
  ([`ffca37e`](https://github.com/eschnitzler/EmpireCore/commit/ffca37eff221002e0066921b80a4de5c8e5ddf30))

- **messages**: Tell whether the messages sent today reach a daily limit
  ([`9c60715`](https://github.com/eschnitzler/EmpireCore/commit/9c6071520aec1daa684ba03058f9345a94b0af04))

- **movements**: Travel distance between map objects and the conquest speed cap
  ([`a018eca`](https://github.com/eschnitzler/EmpireCore/commit/a018eca77f932a0e2c7b8f938c86eda21fb57fc7))

- **player**: Read the level price and the next might rank
  ([`cd445e3`](https://github.com/eschnitzler/EmpireCore/commit/cd445e3636c0647d5569602743b378625280ed6b))

- **quests**: Type the event reward popups' values
  ([`1420be8`](https://github.com/eschnitzler/EmpireCore/commit/1420be8e53d8b24d359487ea69ec8cb459cc5503))

- **ranking**: Type the Kingdom's League rank and medal ids and the isle id
  ([`aba8fa5`](https://github.com/eschnitzler/EmpireCore/commit/aba8fa54911b2cbec453293ab46f24ad1f2383ae))

### Performance Improvements

- **map**: Share equal alliance crest and Berimond blocks across owner records
  ([`c1d9310`](https://github.com/eschnitzler/EmpireCore/commit/c1d93109d7d47405326227cc20396538cdb408fc))

### Refactoring

- **gamedata**: Give each event camp kind its own typed table
  ([`b35b46d`](https://github.com/eschnitzler/EmpireCore/commit/b35b46d8b846d4f58f62e79407d59d5b0320156e))

- **gamedata**: Read the tower's loot points with js_int32
  ([`e9e10c6`](https://github.com/eschnitzler/EmpireCore/commit/e9e10c60d4698180c6caadbd167024aa74df4300))

- **gamedata**: Type the alliance rank lookups and test the empty columns
  ([`cf50262`](https://github.com/eschnitzler/EmpireCore/commit/cf50262a63fe3ae86b1cc55a44fb94d8996e5952))

- **map**: Re-cite the owner block parsers and pin JSON and profile sharing
  ([`c1942b6`](https://github.com/eschnitzler/EmpireCore/commit/c1942b6bcb84dd262a53066a580229653ccc0e22))

- **models**: Declare client int() fields as ClientInt
  ([`283bd5f`](https://github.com/eschnitzler/EmpireCore/commit/283bd5f7103736b0ac04b6e3fd15fdf2fde28e18))

- **protocol**: Name the client int and optional block annotations
  ([`ae9da5b`](https://github.com/eschnitzler/EmpireCore/commit/ae9da5ba83cdec75f1821a2cdb678b03c281d8f0))

- **protocol**: Read the research and achievement id arrays as IdArray
  ([`49977d9`](https://github.com/eschnitzler/EmpireCore/commit/49977d98a05bf616aa5d1d9c6ad6e35251303627))

### Testing

- Cover the popup threshold and the reputation booster's items column
  ([`53deef4`](https://github.com/eschnitzler/EmpireCore/commit/53deef48c79ed0f57791168e2a88ab6f6d476174))

- **gamedata**: Cover the castle tables' cache and season map expansions
  ([`098c03f`](https://github.com/eschnitzler/EmpireCore/commit/098c03f0ca5252a89dda842dafa05d2121e5db3c))

- **gamedata**: Type the currency table tests for mypy
  ([`81d513d`](https://github.com/eschnitzler/EmpireCore/commit/81d513d717c7dea92e553ad57e6bf217d10a74c8))

- **map**: Give the made-up gaa replies alliance crest colours the game has
  ([`447e8e9`](https://github.com/eschnitzler/EmpireCore/commit/447e8e9db21ff6f89da68e18ca32ea6b0f295b5e))

- **protocol**: Cover the shared int, block and id array annotations
  ([`71ed8d0`](https://github.com/eschnitzler/EmpireCore/commit/71ed8d0e19813e535898c708dec5b9ed6d2c3fec))

### Breaking Changes

- **commanders**: Add_general_xp's currency_id parameter is now xp_item and it raises ValueError for
  a currency that is no general xp item; it loads the game data to check. set_general_abilities and
  SelectedAbility.slot_id take a GeneralSlotId, so type checkers reject a plain int slot.

- **events**: GrandTournamentQuestSlot.alliance_quest_id,
  StartGrandTournamentQuestRequest.alliance_quest_id and the alliance_quest_id parameter of
  start_grand_tournament_quest, reroll_grand_tournament_quest and skip_grand_tournament_cooldown are
  typed GrandTournamentQuestId; a type checker wants plain ints wrapped in it.

- **gamedata**: AllianceCrestLayout.BTHJADEBRONZE is now
  AllianceCrestLayout.BRONZE_JADE_DESERT_CONQUEROR; AllianceCrestLayout.BTHJADEGOLD is now
  AllianceCrestLayout.GOLD_JADE_DESERT_CONQUEROR; AllianceCrestLayout.BTHJADESILVER is now
  AllianceCrestLayout.SILVER_JADE_DESERT_CONQUEROR; Building.DECO_NAME_PENDING_L1_4565 is now
  Building.DECO_EXALTED_SCORPION_TEMPLE_L1_4565; Building.DECO_NAME_PENDING_L1_4566 is now
  Building.DECO_EXALTED_SCORPION_TEMPLE_L1_4566; Building.DECO_NAME_PENDING_L1_4567 is now
  Building.DECO_EXALTED_SCORPION_TEMPLE_L1_4567; Building.DECO_NAME_PENDING_L1_4568 is now
  Building.DECO_EXALTED_KINGS_CRYPT_L1_4568; Building.DECO_NAME_PENDING_L1_4569 is now
  Building.DECO_EXALTED_KINGS_CRYPT_L1_4569; Building.DECO_NAME_PENDING_L1_4570 is now
  Building.DECO_EXALTED_KINGS_CRYPT_L1_4570; Building.DECO_NAME_PENDING_L1_4571 is now
  Building.DECO_EXALTED_SAGAOFTHE_TERROR_BIRD_L1; Building.DECO_NAME_PENDING_L1_4572 is now
  Building.DECO_EXALTED_THRONEOFTHE_COMMUNITY_L1_4572; Building.DECO_NAME_PENDING_L1_4573 is now
  Building.DECO_EXALTED_THRONEOFTHE_COMMUNITY_L1_4573; Building.DECO_NAME_PENDING_L1_4574 is now
  Building.DECO_EXALTED_THRONEOFTHE_COMMUNITY_L1_4574;
  ConstructionItem.NAMEPENDING_TCI_MATERIALS_G3430_L4_1381 is now
  ConstructionItem.JADE_HARVEST_HALL_G3430_L4_1381;
  ConstructionItem.NAMEPENDING_TCI_MATERIALS_G3430_L4_1382 is now
  ConstructionItem.JADE_HARVEST_HALL_G3430_L4_1382;
  ConstructionItem.NAMEPENDING_TCI_MATERIALS_G3430_L4_1383 is now
  ConstructionItem.JADE_HARVEST_HALL_G3430_L4_1383;
  ConstructionItem.NAMEPENDING_TCI_MATERIALS_G3430_L4_1384 is now
  ConstructionItem.JADE_HARVEST_HALL_G3430_L4_1384;
  ConstructionItem.NAMEPENDING_TCI_MATERIALS_G3430_L4_1385 is now
  ConstructionItem.JADE_HARVEST_HALL_G3430_L4_1385;
  ConstructionItem.NAMEPENDING_TCI_MATERIALS_G3430_L4_1389 is now
  ConstructionItem.JADE_HARVEST_HALL_G3430_L4_1389;
  ConstructionItem.NAMEPENDING_TCI_MATERIALS_G3430_L4_1390 is now
  ConstructionItem.JADE_HARVEST_HALL_G3430_L4_1390;
  ConstructionItem.NAMEPENDING_TCI_MATERIALS_G3430_L4_1391 is now
  ConstructionItem.JADE_HARVEST_HALL_G3430_L4_1391;
  ConstructionItem.NAMEPENDING_TCI_MATERIALS_G3430_L4_1403 is now
  ConstructionItem.JADE_EMPEROR_HALL_G3430_L4; Currency.JDS is now Currency.JADE_STONES;
  CurrencyId.JDS is now CurrencyId.JADE_STONES; Gem.BRONZE_STALWART_HEARTSTONE_514 is now
  Gem.BRONZE_STALWART_HEARTSTONE; Gem.BRONZE_STALWART_HEARTSTONE_539 is now
  Gem.BRONZE_CONQUEROR_JADE; Gem.BRONZE_STALWART_HEARTSTONE_551 is now Gem.BRONZE_WARDEN_JADE;
  Gem.BRONZE_STALWART_HEARTSTONE_563 is now Gem.BRONZE_FORTRESS_BREAKER_JADE;
  Gem.BRONZE_STALWART_KNIGHTSEAL_517 is now Gem.BRONZE_STALWART_KNIGHTSEAL;
  Gem.BRONZE_STALWART_KNIGHTSEAL_542 is now Gem.BRONZE_CONQUEROR_WARSEAL;
  Gem.BRONZE_STALWART_KNIGHTSEAL_554 is now Gem.BRONZE_WARDEN_TALLYBOARD;
  Gem.BRONZE_STALWART_KNIGHTSEAL_566 is now Gem.BRONZE_FORTRESS_BREAKER_WARSEAL;
  Gem.BRONZE_STALWART_OATHSHARD_515 is now Gem.BRONZE_STALWART_OATHSHARD;
  Gem.BRONZE_STALWART_OATHSHARD_540 is now Gem.BRONZE_CONQUEROR_JADEHEART;
  Gem.BRONZE_STALWART_OATHSHARD_552 is now Gem.BRONZE_WARDEN_JADEHEART;
  Gem.BRONZE_STALWART_OATHSHARD_564 is now Gem.BRONZE_FORTRESS_BREAKER_JADEHEART;
  Gem.BRONZE_STALWART_VALORPLATE_516 is now Gem.BRONZE_STALWART_VALORPLATE;
  Gem.BRONZE_STALWART_VALORPLATE_541 is now Gem.BRONZE_CONQUEROR_SEAL;
  Gem.BRONZE_STALWART_VALORPLATE_553 is now Gem.BRONZE_WARDEN_ABACUS;
  Gem.BRONZE_STALWART_VALORPLATE_565 is now Gem.BRONZE_FORTRESS_BREAKER_SEAL;
  Gem.GOLD_STALWART_HEARTSTONE_522 is now Gem.GOLD_STALWART_HEARTSTONE;
  Gem.GOLD_STALWART_HEARTSTONE_547 is now Gem.GOLD_CONQUEROR_JADE; Gem.GOLD_STALWART_HEARTSTONE_559
  is now Gem.GOLD_WARDEN_JADE; Gem.GOLD_STALWART_HEARTSTONE_571 is now
  Gem.GOLD_FORTRESS_BREAKER_JADE; Gem.GOLD_STALWART_KNIGHTSEAL_525 is now
  Gem.GOLD_STALWART_KNIGHTSEAL; Gem.GOLD_STALWART_KNIGHTSEAL_550 is now Gem.GOLD_CONQUEROR_WARSEAL;
  Gem.GOLD_STALWART_KNIGHTSEAL_562 is now Gem.GOLD_WARDEN_TALLYBOARD;
  Gem.GOLD_STALWART_KNIGHTSEAL_574 is now Gem.GOLD_FORTRESS_BREAKER_WARSEAL;
  Gem.GOLD_STALWART_OATHSHARD_523 is now Gem.GOLD_STALWART_OATHSHARD;
  Gem.GOLD_STALWART_OATHSHARD_548 is now Gem.GOLD_CONQUEROR_JADEHEART;
  Gem.GOLD_STALWART_OATHSHARD_560 is now Gem.GOLD_WARDEN_JADEHEART; Gem.GOLD_STALWART_OATHSHARD_572
  is now Gem.GOLD_FORTRESS_BREAKER_JADEHEART; Gem.GOLD_STALWART_VALORPLATE_524 is now
  Gem.GOLD_STALWART_VALORPLATE; Gem.GOLD_STALWART_VALORPLATE_549 is now Gem.GOLD_CONQUEROR_SEAL;
  Gem.GOLD_STALWART_VALORPLATE_561 is now Gem.GOLD_WARDEN_ABACUS; Gem.GOLD_STALWART_VALORPLATE_573
  is now Gem.GOLD_FORTRESS_BREAKER_SEAL; Gem.SILVER_STALWART_HEARTSTONE_518 is now
  Gem.SILVER_STALWART_HEARTSTONE; Gem.SILVER_STALWART_HEARTSTONE_543 is now
  Gem.SILVER_CONQUEROR_JADE; Gem.SILVER_STALWART_HEARTSTONE_555 is now Gem.SILVER_WARDEN_JADE;
  Gem.SILVER_STALWART_HEARTSTONE_567 is now Gem.SILVER_FORTRESS_BREAKER_JADE;
  Gem.SILVER_STALWART_KNIGHTSEAL_521 is now Gem.SILVER_STALWART_KNIGHTSEAL;
  Gem.SILVER_STALWART_KNIGHTSEAL_546 is now Gem.SILVER_CONQUEROR_WARSEAL;
  Gem.SILVER_STALWART_KNIGHTSEAL_558 is now Gem.SILVER_WARDEN_TALLYBOARD;
  Gem.SILVER_STALWART_KNIGHTSEAL_570 is now Gem.SILVER_FORTRESS_BREAKER_WARSEAL;
  Gem.SILVER_STALWART_OATHSHARD_519 is now Gem.SILVER_STALWART_OATHSHARD;
  Gem.SILVER_STALWART_OATHSHARD_544 is now Gem.SILVER_CONQUEROR_JADEHEART;
  Gem.SILVER_STALWART_OATHSHARD_556 is now Gem.SILVER_WARDEN_JADEHEART;
  Gem.SILVER_STALWART_OATHSHARD_568 is now Gem.SILVER_FORTRESS_BREAKER_JADEHEART;
  Gem.SILVER_STALWART_VALORPLATE_520 is now Gem.SILVER_STALWART_VALORPLATE;
  Gem.SILVER_STALWART_VALORPLATE_545 is now Gem.SILVER_CONQUEROR_SEAL;
  Gem.SILVER_STALWART_VALORPLATE_557 is now Gem.SILVER_WARDEN_ABACUS;
  Gem.SILVER_STALWART_VALORPLATE_569 is now Gem.SILVER_FORTRESS_BREAKER_SEAL;
  Tool.BEYOND_THE_HORIZON_BANNER_USA_1307 is now Tool.JADE_WAR_BANNER1;
  Tool.BEYOND_THE_HORIZON_BANNER_USA_1308 is now Tool.JADE_WAR_BANNER2;
  Tool.BEYOND_THE_HORIZON_BANNER_USA_1309 is now Tool.JADE_WAR_BANNER3;
  Tool.BEYOND_THE_HORIZON_LADDER_1298 is now Tool.JADE_LADDER1; Tool.BEYOND_THE_HORIZON_LADDER_1299
  is now Tool.JADE_LADDER2; Tool.BEYOND_THE_HORIZON_LADDER_1300 is now Tool.JADE_LADDER3;
  Tool.BEYOND_THE_HORIZON_RAM_1301 is now Tool.JADE_RAM1; Tool.BEYOND_THE_HORIZON_RAM_1302 is now
  Tool.JADE_RAM2; Tool.BEYOND_THE_HORIZON_RAM_1303 is now Tool.JADE_RAM3;
  Tool.BEYOND_THE_HORIZON_SHIELDS_1304 is now Tool.JADE_SHIELD1;
  Tool.BEYOND_THE_HORIZON_SHIELDS_1305 is now Tool.JADE_SHIELD2;
  Tool.BEYOND_THE_HORIZON_SHIELDS_1306 is now Tool.JADE_SHIELD3;
  Tool.BEYOND_THE_HORIZON_WARHORN_1310 is now Tool.JADE_IDOL1; Tool.BEYOND_THE_HORIZON_WARHORN_1311
  is now Tool.JADE_IDOL2; Tool.BEYOND_THE_HORIZON_WARHORN_1312 is now Tool.JADE_IDOL3.

- **gamedata**: Collectable.value is None for boosters, skip discounts, alliance gifts, enchanted
  equipment and the kinds the client never reads. Read percent, duration_seconds, enchantment_level,
  or item (an AllianceGiftType for an alliance gift) instead. A plain booster sent as a list no
  longer yields a duration, and a bare enchanted equipment id reads as item.

- **gamedata**: GameData.camps, CAMP_TABLES, BERIMOND_INVASION_CAMP_TABLE and NpcCampDefence are
  removed. Use GameData.nomad_camps, samurai_camps, berimond_invasion_camps (or
  berimond_invasion_camp) and alliance_invasion_camps, whose rows are InvasionCampDef,
  BerimondInvasionCampDef and AllianceInvasionCampDef (all EventCampDef). event_camp_defense(table,
  victories, faction_id=...) is now event_camp_defense(camp) and never returns None. A camp row's
  defense_unit_ids is defense_units (typed Unit ids), cool_down is cooldown_seconds, and
  def_strength, defense_tool_ids, commander_id, guards, unit_wall_count and dungeon_level are gone
  from the nomad, samurai and Berimond rows. Berimond rows need a factionInvasionCampID to load.
  wall_bonus and gate_bonus on the nomad, samurai and Berimond rows are int, as the client parses
  them, no longer float, and berimond_invasion_camp returns a BerimondInvasionCampDef.

- **map**: OwnerFaction, AllianceEmblem and AllianceCrest are frozen: assigning a field raises a
  ValidationError, and equal blocks read from owner records may be the same instance; use
  model_copy(update=...) for a changed copy. AllianceCrest.color_ids is a tuple, not a list, so it
  no longer compares equal to a list.


## v0.66.0 (2026-11-25)

### Bug Fixes

- **alliance**: Build the membership and alliance replies by name
  ([`0b3f81d`](https://github.com/eschnitzler/EmpireCore/commit/0b3f81dc87aa3a83c2ab9dd515206b9e2620b04f))

- **alliance**: Keep your alliance's auto war from a set_auto_war reply
  ([`6dd42d3`](https://github.com/eschnitzler/EmpireCore/commit/6dd42d304738bcf7672fab0ba6e16a268a190955))

- **alliance**: Keep your alliance's details from a diplomacy change
  ([`b3783ce`](https://github.com/eschnitzler/EmpireCore/commit/b3783ce9582f6ca772691f369fdb766cb72e6d40))

- **alliance**: Leave the Jade Desert phase unknown until a push names it
  ([`4708bd0`](https://github.com/eschnitzler/EmpireCore/commit/4708bd0168b1759b903599a39667912f831f2243))

- **alliance**: Name the Jade Desert's alliance buff series
  ([`7578da1`](https://github.com/eschnitzler/EmpireCore/commit/7578da12b2d5483fef049cd6c8ccd84c51c359f2))

- **alliance**: Read an auto join's movements as AASCommand does
  ([`09c9141`](https://github.com/eschnitzler/EmpireCore/commit/09c91416f12419751395db5caf8d392799b79911))

- **alliance**: Read the -1 rank of no alliance as None
  ([`a1bdd06`](https://github.com/eschnitzler/EmpireCore/commit/a1bdd060b62dec5ebb721c2ea93814be04319f60))

- **alliance**: Stop the Jade Desert phase 2 timer as the client does
  ([`ed08335`](https://github.com/eschnitzler/EmpireCore/commit/ed083350b7d622eb01d296c4fa1a8b6e6da692ee))

- **attack**: Read an attack reply's dialog values as none when no number
  ([`ed678a6`](https://github.com/eschnitzler/EmpireCore/commit/ed678a64177485fbae47b5708d2669edb9e1ea8d))

- **castle**: Leave the wishing well's skip-then-collect to the server's reply
  ([`c648826`](https://github.com/eschnitzler/EmpireCore/commit/c6488267bce10aa2d392865c07d148ed2da3cc0d))

- **castle**: Read a timer an mas reply lacks as 0, as the client does
  ([`856ebd4`](https://github.com/eschnitzler/EmpireCore/commit/856ebd436bca79b5284579e8da1edb7272508543))

- **castle**: Upgrade a ruby wishing well with rww, as the client does
  ([`9f97bde`](https://github.com/eschnitzler/EmpireCore/commit/9f97bde10e74280d885414656f245f2b8878bf4c))

- **events**: A pep without an EID changes nothing, quietly
  ([`1ee5e78`](https://github.com/eschnitzler/EmpireCore/commit/1ee5e78ae44ced417ce77726c85b7958c48d5b30))

- **events**: Build and dump an alliance camp push by its one camp
  ([`110e4b8`](https://github.com/eschnitzler/EmpireCore/commit/110e4b89d447ff99cdbf772565442dc4c01edd37))

- **events**: Buy only a failed campaign quest, matched by quest and place
  ([`38e7b12`](https://github.com/eschnitzler/EmpireCore/commit/38e7b12523f5788c6e60612d394f790016af9905))

- **gamedata**: Register the Jade Desert's tables with the typed-field and ruby checks
  ([`eae347d`](https://github.com/eschnitzler/EmpireCore/commit/eae347dcbd4ffc0747f88453d42fa5b5140d34e2))

- **map**: Owner positions keep a JSON schema and take a tuple
  ([`4255483`](https://github.com/eschnitzler/EmpireCore/commit/4255483ba832a198b575a501cd34f5123b0e263a))

- **movements**: Read each movement, block and area on its own
  ([`c3f065c`](https://github.com/eschnitzler/EmpireCore/commit/c3f065cba8a7f8b448eb61d6b02c9194324b26f3))

- **movements**: Take target area types as MapItemType and correct the travel guide example
  ([`70e6ba6`](https://github.com/eschnitzler/EmpireCore/commit/70e6ba6cc4fb344bc402fd40f5cb931d38a6d674))

- **player**: Export Feast, SceatSkill and SceatSkillTab where the new calls take them
  ([`626f0eb`](https://github.com/eschnitzler/EmpireCore/commit/626f0eb10629740e3e9ce5e2b339dc0af41eb628))

- **player**: Read the -1 feast id as no feast
  ([`04edfd5`](https://github.com/eschnitzler/EmpireCore/commit/04edfd5e42e780360ded989b8f537bced6fbb523))

- **player**: Skip only a sceat skill that is being activated
  ([`5ac055d`](https://github.com/eschnitzler/EmpireCore/commit/5ac055dd90b947d86652fbb580ad4275ba8b5678))

- **protocol**: Read an infinite or NaN event id as no event
  ([`a6a3811`](https://github.com/eschnitzler/EmpireCore/commit/a6a38114064ae0bb8c763640f982c8bef78159f6))

- **scripts**: Count dropped parses as ack and gbd-only sections as handled
  ([`fe323f2`](https://github.com/eschnitzler/EmpireCore/commit/fe323f2fdbf874f38120653105af2a4473796cd5))

- **scripts**: Read handlers from their own file and resolve every direct send
  ([`5042355`](https://github.com/eschnitzler/EmpireCore/commit/50423557c28ee2c648849f465c28cec9b6bf1e45))

- **shop**: Type the refused package, check random rewards against packets
  ([`143e531`](https://github.com/eschnitzler/EmpireCore/commit/143e531c88d7dd37f5f73a19b135b1a3cae3fa21))

- **state**: A pushed gaa leaves the joined castle as it was
  ([`99b1891`](https://github.com/eschnitzler/EmpireCore/commit/99b189184eb63aa82db1b70d1e31d462c7ee21a6))

- **state**: A refused send applies no coins, owners or movement
  ([`e301f51`](https://github.com/eschnitzler/EmpireCore/commit/e301f51eafcfa1f11b72fb0a8baba7c300f2071a))

- **state**: A skill reset drops the skills held until the next skill list
  ([`edc37c7`](https://github.com/eschnitzler/EmpireCore/commit/edc37c727908d6d3548463aecded60e3db269e8b))

- **state**: An mcd push keeps the counts of the types it leaves out
  ([`0aca6cf`](https://github.com/eschnitzler/EmpireCore/commit/0aca6cff06a29919ef616a81bf6a1f53df4a8944))

- **state**: Apply a faction join's kingdoms once, before its events
  ([`516d320`](https://github.com/eschnitzler/EmpireCore/commit/516d3201011128d03ed668cdab9cc4af7fe36802))

- **state**: Apply a join's buildings with the join it starts
  ([`51c1955`](https://github.com/eschnitzler/EmpireCore/commit/51c19558a3cc064329aa8ca98873d3e8f79b8eac))

- **state**: Apply a level-up push only on success
  ([`241bf32`](https://github.com/eschnitzler/EmpireCore/commit/241bf32ea90f3b7de378142e35b5a7ec1ea3c438))

- **state**: Apply a section push only from a successful reply
  ([`eca8b0f`](https://github.com/eschnitzler/EmpireCore/commit/eca8b0fd101b3072fc29af05166df9635adde97f))

- **state**: Apply a vip or mvf only from a successful reply
  ([`b52cb0d`](https://github.com/eschnitzler/EmpireCore/commit/b52cb0d1843929c73dafcc1e1df1b7fbb245aba9))

- **state**: Apply every successful ste reply in state
  ([`33c7827`](https://github.com/eschnitzler/EmpireCore/commit/33c7827de2e4bacdf7bf6c304c68831fd5a31b0e))

- **state**: Apply gam, abr, asr and mcm only from a successful reply
  ([`f07a5c4`](https://github.com/eschnitzler/EmpireCore/commit/f07a5c4d68f9ba11f6cfa38fb2c206635c76f4a6))

- **state**: Apply the coins and rubies the action replies bring
  ([`19f8491`](https://github.com/eschnitzler/EmpireCore/commit/19f8491d5288c3dfbac434c8fa7a9a0045f5bc29))

- **state**: Apply the login data's uht between its ufa and uar
  ([`50f4197`](https://github.com/eschnitzler/EmpireCore/commit/50f4197e8e6c65cca5564008a04490786a015906))

- **state**: Leave the error code out of the login data's sent sections
  ([`308c936`](https://github.com/eschnitzler/EmpireCore/commit/308c93647adc1b901626190102b37cd9c61669cf))

- **state**: Read the dcl, gms, dql and grc sections through their models
  ([`de36f4f`](https://github.com/eschnitzler/EmpireCore/commit/de36f4f0f6a4f06c80d90dde613c8727eb3a889f))

- **state**: Skip a daimyo taunt without a movement id quietly
  ([`132cbfc`](https://github.com/eschnitzler/EmpireCore/commit/132cbfc5371ba23f3c339c3181c900a8474bf046))

### Chores

- **protocol**: Refresh the client command snapshot for release 58d319ef
  ([`0cfddd9`](https://github.com/eschnitzler/EmpireCore/commit/0cfddd92339394971f9a6b79ebad9c7cb3ea8ecc))

- **protocol**: Triage the client commands left without an owner
  ([`80ca8be`](https://github.com/eschnitzler/EmpireCore/commit/80ca8becd88a515743e0722116c88ed4e3473d15))

### Code Style

- **castle**: Format the abandon timer tests and wrap the castle state docstring
  ([`920783a`](https://github.com/eschnitzler/EmpireCore/commit/920783a152a95924b029f7c4ed4192a6c7293136))

- **castle**: Tidy the imports left by merging the two ego models
  ([`3ea2236`](https://github.com/eschnitzler/EmpireCore/commit/3ea2236c7b6cf5253035e1bfaf0b235d52e82f49))

- **gamedata**: List LaboratoryLevelDef in alphabetical order
  ([`4fb9d4a`](https://github.com/eschnitzler/EmpireCore/commit/4fb9d4ab6584c5af0ee819286377321d5cb30e00))

- **movements**: Sort the movement filter request export
  ([`100061b`](https://github.com/eschnitzler/EmpireCore/commit/100061bf749a3471a12b3d785f588638ec416bb3))

- **protocol**: Read a float id with is_integer
  ([`b904968`](https://github.com/eschnitzler/EmpireCore/commit/b904968af532d83a0ce6427716f01ad0b37a54fe))

- **tests**: Format the castle list leniency test
  ([`9f39256`](https://github.com/eschnitzler/EmpireCore/commit/9f39256e26f0657be43a8a1fa4e6d685166f1ceb))

- **tests**: Format the untyped field check
  ([`6842d2c`](https://github.com/eschnitzler/EmpireCore/commit/6842d2c301305143786b9b76e996b8da86302e20))

- **tests**: Format the wrapper flag test
  ([`befe5ff`](https://github.com/eschnitzler/EmpireCore/commit/befe5ff3c4a3d095e15a92d3fda4c31ba3e55d8f))

### Documentation

- Say the library, not the game, keeps the mines after a scan
  ([`9170b55`](https://github.com/eschnitzler/EmpireCore/commit/9170b55e32a589db21ce55d1cc80f96cefa13ea7))

- Say which commands move the session off the castle
  ([`4edbdf8`](https://github.com/eschnitzler/EmpireCore/commit/4edbdf8e87b05c19424584e748238c3a477d44d7))

- **castle**: Cite the castle state and abandon reply client code by split.js line
  ([`48b1804`](https://github.com/eschnitzler/EmpireCore/commit/48b180417b96ee64ece7140ab4a3a733bf7f4fff))

- **castle**: Note client.castle.construction_list in the castle guide
  ([`70e6d89`](https://github.com/eschnitzler/EmpireCore/commit/70e6d8931260ab5bcd237d981d142f92c9ce0443))

- **castle**: Say the client, not the server, marks a stopped abandon timer -1
  ([`68f6565`](https://github.com/eschnitzler/EmpireCore/commit/68f6565291116df5da51ff6c700a25cb55fc2065))

- **player**: Name the private offer a feast's PO carries
  ([`cbfd1fb`](https://github.com/eschnitzler/EmpireCore/commit/cbfd1fbc244336c63c06a24742abe53f9234e513))

- **state**: Cite GCUCommand.exec, where the gcu push is parsed
  ([`7eed073`](https://github.com/eschnitzler/EmpireCore/commit/7eed07393813e53757b9bfdcd856ebea73434af5))

- **state**: Cite split.js for the fki push, parse_FKI and hasNewExpiredItems
  ([`37ce26e`](https://github.com/eschnitzler/EmpireCore/commit/37ce26ef08f085a1b40cd277ad129c28689895c7))

- **state**: Cite the split.js owner lookup and every refused movement reply
  ([`a3164a9`](https://github.com/eschnitzler/EmpireCore/commit/a3164a9a59be84ec17bf7b49f7bc97ffead5d012))

- **state**: Name the skill reset among what changes the skills
  ([`03c845a`](https://github.com/eschnitzler/EmpireCore/commit/03c845af097b02fd27d73a6446980ed4e2ea6b51))

- **state**: Say plainly when the library drops the construction slots
  ([`1650e67`](https://github.com/eschnitzler/EmpireCore/commit/1650e67d1abff201b6e66899a62e5ce0ed59678c))

### Features

- **alliance**: Beyond the Horizon's Jade Desert
  ([`045c973`](https://github.com/eschnitzler/EmpireCore/commit/045c973e7748fdc6368ffe92661a18f6e259fa77))

- **army**: Read the gpa and grc of hra, dup and bup replies
  ([`f256500`](https://github.com/eschnitzler/EmpireCore/commit/f2565009f0e17ad94f71c40be517d2e10577d98e))

- **army**: Unlock a production slot with rubies
  ([`6b7b6b6`](https://github.com/eschnitzler/EmpireCore/commit/6b7b6b625fcb670d632c630a0606c90a4e9527ca))

- **castle**: Count the space left in the gii and read the nec's placed items
  ([`21c0cb1`](https://github.com/eschnitzler/EmpireCore/commit/21c0cb1269c81b8cf46e8b41478589e5b35d2a46))

- **castle**: Finish the running research with rubies
  ([`0b6e4c8`](https://github.com/eschnitzler/EmpireCore/commit/0b6e4c872c80d72e8b07a6d55613f06f1d1e932c))

- **castle**: Keep each castle's abandon timers in state
  ([`d5e4595`](https://github.com/eschnitzler/EmpireCore/commit/d5e4595527bdc929bef11a833371e4fad4a8d03e))

- **castle**: Read a building change push's building, slots and discount
  ([`b4a39bf`](https://github.com/eschnitzler/EmpireCore/commit/b4a39bf7f6a6a76277410cb5a522a989febb2c06))

- **castle**: Read a join's area, owner, hunter and crafting queues through its model
  ([`e5a59ff`](https://github.com/eschnitzler/EmpireCore/commit/e5a59ff5de5bbf8e9a84edbff4e47e25f083ca79))

- **castle**: Read the joined castle's part of an ego push
  ([`8b1383e`](https://github.com/eschnitzler/EmpireCore/commit/8b1383e8f7ed9109c4e98b0134e9f008fa538415))

- **castle**: Start, finish, collect and upgrade the ruby wishing well
  ([`93f5dac`](https://github.com/eschnitzler/EmpireCore/commit/93f5dac0c5558bf654f58575e4f4c0271a559e21))

- **events**: Buy a time-limited campaign's quest or end reward with rubies
  ([`774505e`](https://github.com/eschnitzler/EmpireCore/commit/774505ee2a886ab7bfc4a9fa7d795993d6dddd3f))

- **events**: Name the packages an event's shop sells
  ([`c45e979`](https://github.com/eschnitzler/EmpireCore/commit/c45e97969848ae622391c8749d1ba3e88a4fe8b1))

- **gamedata**: Name an event tool copy by the event it is used in
  ([`ce12e37`](https://github.com/eschnitzler/EmpireCore/commit/ce12e373bc0e708285f104d709adc59fcd4ac2dc))

- **gamedata**: Read event packages' costs, rewards, levels and stock
  ([`6162a5a`](https://github.com/eschnitzler/EmpireCore/commit/6162a5a4fb3a54a9b9059250bc28c08f6d739df2))

- **gamedata**: Read the feasts and the sceat skill trees
  ([`aec78aa`](https://github.com/eschnitzler/EmpireCore/commit/aec78aa3d90607165c836e2313f71669c8843b6d))

- **gamedata**: Read the Jade Desert's oasis settlements, trades and citadel levels
  ([`19c2dec`](https://github.com/eschnitzler/EmpireCore/commit/19c2dec2147ad8b25c0accf8041393cf20bc9e32))

- **gamedata**: Read the King's Market level boosters and the VIP attack speed bonus
  ([`9633957`](https://github.com/eschnitzler/EmpireCore/commit/9633957ea4009ba99a0bdb619a2a95c3bae46b5f))

- **gamedata**: Read the monument and laboratory level tables
  ([`2155926`](https://github.com/eschnitzler/EmpireCore/commit/2155926326038436d5fb64c963e93e55042e3a7c))

- **gamedata**: Regenerate ids for items v790.02
  ([`3999cfa`](https://github.com/eschnitzler/EmpireCore/commit/3999cfaa8dc97508754eb4d8fa3f6e54f1ddd0f7))

- **gamedata**: Regenerate ids for items v790.06
  ([`8a86f78`](https://github.com/eschnitzler/EmpireCore/commit/8a86f780345c9a38b1514f8ec178ed096198807e))

- **messages**: Read a battle log tower's alliance crest
  ([`d538472`](https://github.com/eschnitzler/EmpireCore/commit/d538472ba824294c48b410efbf0840c8d002f370))

- **movements**: Read an Oasis Settlement trade movement
  ([`5cff1ff`](https://github.com/eschnitzler/EmpireCore/commit/5cff1ff2794f4232e273177bd7b5cddcfb02de87))

- **movements**: Show or hide a kind of movement on the map
  ([`b7f5e86`](https://github.com/eschnitzler/EmpireCore/commit/b7f5e8684a718981489e2427d4fcca4cb18641b6))

- **movements**: Work out travel time and carriage capacity as the client does
  ([`1c20a7c`](https://github.com/eschnitzler/EmpireCore/commit/1c20a7c1545184d3967f42b94f740720d1b00f4d))

- **player**: Buy sceat skills, and finish their activation with rubies
  ([`e2794a0`](https://github.com/eschnitzler/EmpireCore/commit/e2794a0481821b990d4a61cc26b716582fa4cf1a))

- **player**: Buy the next level and the premium flag with rubies
  ([`de2c68c`](https://github.com/eschnitzler/EmpireCore/commit/de2c68c8ca0c1ea19bed9ba89f369a71e0ed9be5))

- **player**: Drop OpenLootBoxResponse.raw_rewards
  ([`b35db00`](https://github.com/eschnitzler/EmpireCore/commit/b35db00755db2f56c568d8d5929a0104f1f96ee0))

- **player**: Hire boosters with rubies, and ask for the boosters
  ([`ff9117e`](https://github.com/eschnitzler/EmpireCore/commit/ff9117eeb511722b5ea1a5565ea3a0911702e56d))

- **player**: Hold a feast, or extend the one you hold
  ([`5db9191`](https://github.com/eschnitzler/EmpireCore/commit/5db9191c709bd8e3d91bca7ff8f61d65a18775cf))

- **player**: Request your VIP status
  ([`ab670f3`](https://github.com/eschnitzler/EmpireCore/commit/ab670f3e0c644c93bbd527597b42386990b1e140))

- **player**: Track whether you own the premium flag
  ([`9d483d1`](https://github.com/eschnitzler/EmpireCore/commit/9d483d1be495eec98638e4e3cea10120db586a76))

- **protocol**: Add js_round and js_int32 for the client's Math.round and | 0
  ([`3719f38`](https://github.com/eschnitzler/EmpireCore/commit/3719f3865725de44f350082407359c7cf1076ec3))

- **scripts**: Classify client command coverage per release
  ([`a3b89fb`](https://github.com/eschnitzler/EmpireCore/commit/a3b89fb101ed30442a0e355729baa0947fdf90c3))

- **scripts**: Count the room list the SmartFox client handles itself
  ([`7e2c668`](https://github.com/eschnitzler/EmpireCore/commit/7e2c668ab0780a56ada9382f6feb614058244878))

- **scripts**: Record which commands the client sends and handles
  ([`5c7dd1b`](https://github.com/eschnitzler/EmpireCore/commit/5c7dd1bd1de41aa1489dbd748e750a84683a2475))

- **shop**: Buy event packages and read how often you bought each
  ([`fcbffc8`](https://github.com/eschnitzler/EmpireCore/commit/fcbffc88a14410dbb438e927b81dfb6e5fabdf7c))

- **state**: Drop Castle.raw_data
  ([`49d46c5`](https://github.com/eschnitzler/EmpireCore/commit/49d46c54d7a81c143d8f7e2d667f21567174d457))

- **state**: Keep the joined castle's buildings, current from the server
  ([`dd4c321`](https://github.com/eschnitzler/EmpireCore/commit/dd4c321753fe4a95e0afe36c27a66dec7fef346e))

- **state**: Keep the joined castle's construction slots
  ([`b6e633e`](https://github.com/eschnitzler/EmpireCore/commit/b6e633ea9771d3054dc0d02bca16a8d226dd9d90))

- **state**: Set your monument's and laboratory's level from gmp and glp
  ([`9d693f6`](https://github.com/eschnitzler/EmpireCore/commit/9d693f6f5e1bad5e1928d603b1cf807025481e6b))

### Performance Improvements

- **map**: Pack owner castle positions into one untracked tuple
  ([`ece09ce`](https://github.com/eschnitzler/EmpireCore/commit/ece09ceb9482c732d95435db8f3234ad729d4f20))

- **map**: Scans keep no raw row unless asked
  ([`313024c`](https://github.com/eschnitzler/EmpireCore/commit/313024c2f979c93187d451fc3a5e250b55a28116))

### Refactoring

- **castle**: Read a join's kingdom as a Kingdom
  ([`67f1118`](https://github.com/eschnitzler/EmpireCore/commit/67f1118afe60f6d54258aeed3db563b1a3570085))

- **events**: Read pushed event ids through the reply models, as sent
  ([`100d4d6`](https://github.com/eschnitzler/EmpireCore/commit/100d4d6d8649eaf3fd8dbebc68754f59fd6f3763))

- **movements**: Keep an unreadable movement's reason as field, message and value
  ([`3c2b729`](https://github.com/eschnitzler/EmpireCore/commit/3c2b729b83ffbdc41ed6ed334f72da5b0dba3f37))

- **state**: Apply every login section through one typed entry
  ([`ad3b92d`](https://github.com/eschnitzler/EmpireCore/commit/ad3b92d79a0311c19a55ab9d32f2b7520fe1c88f))

- **state**: Apply the account and inventory sections through LoginDataResponse
  ([`149c538`](https://github.com/eschnitzler/EmpireCore/commit/149c5381e188bff96f083d4138009ea2611f0f07))

- **state**: Apply the castle list through GetCastlesResponse
  ([`46431d7`](https://github.com/eschnitzler/EmpireCore/commit/46431d7ddacb093f94b2739749ffab0696018a0a))

- **state**: Apply the login data through LoginDataResponse
  ([`2a5757f`](https://github.com/eschnitzler/EmpireCore/commit/2a5757f1d90b6c0629e2d1e06def936e65c448bb))

- **state**: Keep your own alliance only as a typed AllianceInfo
  ([`6d2c42c`](https://github.com/eschnitzler/EmpireCore/commit/6d2c42ce34a928c2bee8fd626a039548fdfe3252))

- **state**: Name the decoration storages and Shady Lady skip as what they hold
  ([`91868a5`](https://github.com/eschnitzler/EmpireCore/commit/91868a5058b89e67d0ef3019fe79a8e5664c4e7e))

- **state**: Read movements and sent replies through their models
  ([`ffe8436`](https://github.com/eschnitzler/EmpireCore/commit/ffe8436a64332533a5291374bb0f90e801e2f219))

- **state**: Read pep, apt and sll through their models
  ([`50fa024`](https://github.com/eschnitzler/EmpireCore/commit/50fa024ac86212fa30e07e33735f2fb87ade3b60))

### Testing

- Fail on a model field with Any in its type
  ([`15c8869`](https://github.com/eschnitzler/EmpireCore/commit/15c886928bdeeba1ec39f011ac92e1b92d494470))

- **alliance**: Cover diplomacy replies without your alliance and saw without AW
  ([`86a9954`](https://github.com/eschnitzler/EmpireCore/commit/86a99544bd0ba41c73f71d1fe308d36d33fb4e58))

- **alliance**: Cover the ruby horse on an Oasis Settlement trade
  ([`c935bb5`](https://github.com/eschnitzler/EmpireCore/commit/c935bb5099b2b02a0cd2c110e728636b60b55a5d))

- **alliance**: Type the diplomacy tests' packet hook loosely for mypy
  ([`ac594de`](https://github.com/eschnitzler/EmpireCore/commit/ac594de9b77b07e637b346ab94b6d6cd242e001c))

- **castle**: An mas or mac reply that is no dict, or a raw frame, is logged and skipped
  ([`4131383`](https://github.com/eschnitzler/EmpireCore/commit/41313834698fc691c0c93dae313c835976598eda))

- **castle**: Compare the abandon end times approximately
  ([`c938d90`](https://github.com/eschnitzler/EmpireCore/commit/c938d902d021e052af5fa88fefead42d053f8e79))

- **castle**: Name the ego payload test after BuildingChanged
  ([`b8aea53`](https://github.com/eschnitzler/EmpireCore/commit/b8aea53335c13a19c4426aaf0394655189082ba6))

- **movements**: Pin how a wrapper reads ATT, SM and FC
  ([`ad87311`](https://github.com/eschnitzler/EmpireCore/commit/ad8731132146482aff4c5f922eafd1568257f739))

- **player**: Cover a feast the game data lacks, and cite the bfs handlers by split.js line
  ([`0073b6b`](https://github.com/eschnitzler/EmpireCore/commit/0073b6beb428d47a7bd5dfa1f5c234b74e2b2428))

- **player**: Drop the narrating comment from the late ste test
  ([`78c93e4`](https://github.com/eschnitzler/EmpireCore/commit/78c93e46887a31eb0f911bc7dff21fb704dd6da4))

- **player**: Read ole rewards from LTR rows when LTRR is unset
  ([`c0e271f`](https://github.com/eschnitzler/EmpireCore/commit/c0e271fd4be52c58d3bb1fccca7b83273f6a7143))

- **protocol**: Count lcb as a UI command in the coverage rules
  ([`8e9fef8`](https://github.com/eschnitzler/EmpireCore/commit/8e9fef83586ae5bebb4f210f45503a9ca6972a52))

- **protocol**: Exclude registration and account saving from coverage
  ([`5b953d9`](https://github.com/eschnitzler/EmpireCore/commit/5b953d9c562a661c19f8b64d448ca923c7f68a2e))

- **protocol**: The client command snapshot is release efded7cc
  ([`73c1fc2`](https://github.com/eschnitzler/EmpireCore/commit/73c1fc27446f756271f06ed0d4c8765de0c1aef2))

- **state**: A bgm reply leaves the gem inventory alone
  ([`e45611e`](https://github.com/eschnitzler/EmpireCore/commit/e45611e00444a350ff2dc1463a5637a597e41be8))

- **state**: Cover a map read sent without waiting and a join that beats it
  ([`a8d1c00`](https://github.com/eschnitzler/EmpireCore/commit/a8d1c007b0c561d4038267e4b84ee8ceb2d2aa6a))

- **state**: Cover a raw map read request and the placed items a pushed gaa keeps
  ([`8bb6560`](https://github.com/eschnitzler/EmpireCore/commit/8bb6560ca7d266091c5b02b95ba7b3544639eb1a))

- **state**: Drift cases for the spy screen and Shady Lady skip, current citations
  ([`cd5c4d0`](https://github.com/eschnitzler/EmpireCore/commit/cd5c4d0451df4a924df418169d4ded986b4db2e4))

- **state**: Flag subscript reads on payloads too
  ([`a01262e`](https://github.com/eschnitzler/EmpireCore/commit/a01262e0772d5e6c9eab31d50e4ddc5762ac434b))

- **state**: Follow loops, comprehensions and copies to payload reads
  ([`cb17ef6`](https://github.com/eschnitzler/EmpireCore/commit/cb17ef6c5da7f15b3a470ea5bfb7c165e5d3cac2))

- **state**: Guard all of state against payload reads
  ([`5ad23bb`](https://github.com/eschnitzler/EmpireCore/commit/5ad23bbc14e8dd797172f626254215d0359e18da))

- **state**: Guard state against reading a payload with .get
  ([`ce96188`](https://github.com/eschnitzler/EmpireCore/commit/ce96188161575cbdd2bec211aec2562db540e926))

- **state**: No login section value fails the whole login data
  ([`a0cbe77`](https://github.com/eschnitzler/EmpireCore/commit/a0cbe77f2cf1ecc4b00af8687f0901d4a6ba6ba2))

- **state**: Only the manager and movements still read payloads with get
  ([`4e61654`](https://github.com/eschnitzler/EmpireCore/commit/4e61654606e86aca5eb13023b24958227ada1aff))

- **state**: Parametrize the refused movement replies by payload
  ([`3d7cb2b`](https://github.com/eschnitzler/EmpireCore/commit/3d7cb2bcad61603755a6aab099001901122f9bf0))

### Breaking Changes

- **army**: HealAllResponse.production_area, DismissUnitsResponse.production_area and
  ProduceUnitsResponse.resources are models, not dicts; RawBlock is gone.

- **castle**: AbandonCastleResponse.abandon_seconds and cancel_seconds are 0, not -1, when the reply
  leaves the key out.

- **castle**: SelectCastleResponse reads hin and crai into its hunter and crafting_queues fields, so
  they are no longer in model_extra.

- **castle**: SelectCastleResponse.kingdom_id (int) is now SelectCastleResponse.kingdom (Kingdom |
  None).

- **events**: AllianceCampInfoResponse.camps (a tuple) is now AllianceCampInfoResponse.camp, the
  first entry or None. The EID of RagePointsResponse, AllianceCampInfo, GachaFreeChestResponse,
  GrandTournamentQuestStatus and GrandTournamentQuestUpdate is read as sent: a whole-number float is
  accepted and a numeric string now fails validation.

- **events**: These shop events no longer read KL, so their kingdoms_league_mode stays False:
  BuyPackagesEventVO.parseParamObject does not reach ASpecialEventVO.parseParamObject (split.js line
  15885), which reads it.

- **gamedata**: Gem.BRONZE_STALWART_HEARTSTONE is now Gem.BRONZE_STALWART_HEARTSTONE_514;
  Gem.BRONZE_STALWART_KNIGHTSEAL is now Gem.BRONZE_STALWART_KNIGHTSEAL_517;
  Gem.BRONZE_STALWART_OATHSHARD is now Gem.BRONZE_STALWART_OATHSHARD_515;
  Gem.BRONZE_STALWART_VALORPLATE is now Gem.BRONZE_STALWART_VALORPLATE_516;
  Gem.GOLD_STALWART_HEARTSTONE is now Gem.GOLD_STALWART_HEARTSTONE_522; Gem.GOLD_STALWART_KNIGHTSEAL
  is now Gem.GOLD_STALWART_KNIGHTSEAL_525; Gem.GOLD_STALWART_OATHSHARD is now
  Gem.GOLD_STALWART_OATHSHARD_523; Gem.GOLD_STALWART_VALORPLATE is now
  Gem.GOLD_STALWART_VALORPLATE_524; Gem.SILVER_STALWART_HEARTSTONE is now
  Gem.SILVER_STALWART_HEARTSTONE_518; Gem.SILVER_STALWART_KNIGHTSEAL is now
  Gem.SILVER_STALWART_KNIGHTSEAL_521; Gem.SILVER_STALWART_OATHSHARD is now
  Gem.SILVER_STALWART_OATHSHARD_519; Gem.SILVER_STALWART_VALORPLATE is now
  Gem.SILVER_STALWART_VALORPLATE_520; PrebuiltCastle.OUTER_REALMS_CASTLE_TRANSPORTATION is now
  PrebuiltCastle.CASTLE_TRANSPORTATION; Tool.SCEAT_SUPP_ATT_WAVES_L3 is now
  Tool.SCEAT_SUPP_ATT_WAVES_L3_403; Tool.SCEAT_SUPP_DEF_WALL_AMOUNT_L10 is now
  Tool.SCEAT_SUPP_DEF_WALL_AMOUNT_L10_450.

- **map**: MapAreaItem.raw_data is list | None, None by default and for every item a scan returns
  unless keep_raw_data=True is passed; a MapAreaItem built by field name without raw_data has None,
  not [].

- **map**: MapObject, PlayerProfileBase (so AllianceMember and the profile replies) and
  MovementOwner type castle_positions and village_positions as OwnerPositions, a read-only sequence,
  instead of list[OwnerCastlePosition]: it has no append and is not a list, but compares equal to a
  list or tuple of the same positions. owner_positions() is gone; OwnerPositions.from_rows() reads
  the rows, and OwnerPositions([...]) builds one by field name.

- **messages**: BattleLogArea.alliance_crest is an AllianceCrest, not a dict.

- **movements**: GetMovementsResponse no longer raises for an unreadable movement or owner record;
  it leaves the entry out (see unreadable_movements). MovementRecord.kingdom_id is a Kingdom (an
  unknown kingdom reads as GREEN), MovementRecord.movement_type a MovementType and
  MovementWrapper.attack_type an AttackType where the client defines one. A reply movement without
  an MID is now None.

- **player**: Festival is renamed ActiveFeast, its festival_type is feast_id (a Feast, or the int
  for an id the enum lacks), and BoosterInfoResponse.festival is BoosterInfoResponse.feast.

- **player**: OpenLootBoxResponse.raw_rewards is gone; read rewards and reward_ids.

- **state**: AutoJoinedAllianceResponse.membership and AllianceMembershipChange.membership are
  AllianceMembershipResponse, the gal section's model, instead of its base AllianceMembership;
  building either by name now takes an AllianceMembershipResponse.

- **state**: Castle.raw_data is gone.

- **state**: Client.castle.mines, construction_list, buildings and placed_construction_items now
  survive a map scan; a pushed gaa no longer sets is_on_map or session_location;
  get_last_packet_time("gaa") stays None; a relocation (rst) keeps the mines.

- **state**: DailyQuests.from_section(section, previous) is removed; use
  DailyQuests.model_validate(section).over(previous).

- **state**: GameState.select_title_systems is removed with no replacement; the state applies every
  successful ste reply on its own.

- **state**: GetCastlesResponse has an unreadable_rows count, and a gcl whose C is no list now reads
  with unreadable_rows 1 (and logs a warning) instead of silently as no castles.

- **state**: GetEventPointsResponse no longer reads an EID sent as a string (it raises), reads one
  sent as a whole float, and its own_ranks, own_points and max_points hold None for a null value.
  AssignTitleResponse raises for a truthy PN that is no string, and reads TI and PN by JavaScript
  truthiness.

- **state**: LoginDataResponse reads a falsy section as None without a warning; its protection and
  second_protection are KingdomProtection (was ProtectionResponse), commanders is CommanderRoster
  (was GetCommandersResponse) and skills is SkillList (was GetSkillsResponse).


## v0.65.0 (2026-11-13)

### Bug Fixes

- **client**: Track session location and join the main castle on login
  ([`613b223`](https://github.com/eschnitzler/EmpireCore/commit/613b223e68dc6b1bc15110ba3c590c9be259010f))

- **combat**: Include legendary and flank-specific strength bonuses
  ([`ee2d8db`](https://github.com/eschnitzler/EmpireCore/commit/ee2d8dbf4ace9d7eeb75c992595483351510ffbb))

- **network**: Log the ruby purchase challenge at debug level
  ([`4a3381a`](https://github.com/eschnitzler/EmpireCore/commit/4a3381aef4c6778e643a8023ddcdf4e304430860))

- **quests**: Find an event's starter quest the way the client does
  ([`5b7acfb`](https://github.com/eschnitzler/EmpireCore/commit/5b7acfbf0978bbfa3b93c67d20e0c3300c31adcb))

- **state**: Confirm commander availability with server movements
  ([`996aca1`](https://github.com/eschnitzler/EmpireCore/commit/996aca1b6b59db5ad92c441940fa87eb0802b72b))

- **state**: Delay returning commander reuse by two seconds
  ([`4f7b8fd`](https://github.com/eschnitzler/EmpireCore/commit/4f7b8fd4ecf5ee0e0ce47cd37a884520a93f4b26))

- **state**: Hold returning commanders after estimated arrival
  ([`a8db5cf`](https://github.com/eschnitzler/EmpireCore/commit/a8db5cfa06db086e1e0f9ae83f400d125dad3e2e))

- **state**: Match client commander availability on movement expiry
  ([`7d77cd0`](https://github.com/eschnitzler/EmpireCore/commit/7d77cd038881945684f988d7ee4e0ece1c50683e))

- **state**: Preserve newer area state and unknown outpost occupancy
  ([`4f1140e`](https://github.com/eschnitzler/EmpireCore/commit/4f1140e9212852180649920edc726ada44f54ec7))

- **state**: Use a one-second commander reuse margin
  ([`a79c2d5`](https://github.com/eschnitzler/EmpireCore/commit/a79c2d52ad9ef2f390afdbcbcbe289b67f9740ed))

### Code Style

- **tests**: Format the Open Gate tests
  ([`731859b`](https://github.com/eschnitzler/EmpireCore/commit/731859b1d3eb47393abc7b6fcad3ff016b7512aa))

### Documentation

- **state**: Describe the one-second commander reuse margin
  ([`991c012`](https://github.com/eschnitzler/EmpireCore/commit/991c012a4d0b649a3adfe9b7e128eb29d9c08bb5))

### Features

- **castle**: Open and close a castle's gate, with a price quote
  ([`657ea3d`](https://github.com/eschnitzler/EmpireCore/commit/657ea3deacd38a75ccec4b9547081399bb1d1bb6))

- **client**: Confirm authorized ruby purchases once
  ([`12df20b`](https://github.com/eschnitzler/EmpireCore/commit/12df20b03a186b8039290b4a722d1782ee3e8c7c))

- **player**: Support purchasing global effect boosts
  ([`8dea480`](https://github.com/eschnitzler/EmpireCore/commit/8dea4800af0513fe00a0a1cad16269da113e84f8))

### Refactoring

- Keep the boost models off the top-level namespace
  ([`83bbaf9`](https://github.com/eschnitzler/EmpireCore/commit/83bbaf96b5e1aeeb838eed548172346c28ff9345))


## v0.64.0 (2026-11-05)

### Bug Fixes

- **client**: Acknowledge special-server onboarding before transfer
  ([`b1b67b9`](https://github.com/eschnitzler/EmpireCore/commit/b1b67b975cbb00470c99e6d39688d00dcd778134))

- **messages**: Parse special event start teaser headers
  ([`06196c0`](https://github.com/eschnitzler/EmpireCore/commit/06196c004e3613351924ac0aa79153ae2e8c8569))

- **state**: Keep an army push's movement when its owner record is unreadable
  ([`7cf102b`](https://github.com/eschnitzler/EmpireCore/commit/7cf102b64fd51a81ca20f43dee4a789b1eb43733))

### Code Style

- **tests**: Format the event push tests
  ([`1f44f63`](https://github.com/eschnitzler/EmpireCore/commit/1f44f632cf7c8db7706f2640ac7c720621cd2bce))

- **tests**: Type and format the movement push tests
  ([`a6774d9`](https://github.com/eschnitzler/EmpireCore/commit/a6774d96fa5007e01e30d2590f9141acdc69eb03))

- **tests**: Type and format the quest push tests
  ([`4893ee4`](https://github.com/eschnitzler/EmpireCore/commit/4893ee42f23a89721cd2e61ce07d0f4cc964ee24))

### Features

- **state**: Read the event pushes through typed models
  ([`84f7a69`](https://github.com/eschnitzler/EmpireCore/commit/84f7a69db3a7ea73ba0e808b0b1c62015d6791f6))

- **state**: Read the movement pushes through typed models
  ([`210e956`](https://github.com/eschnitzler/EmpireCore/commit/210e956a199b9d3c3aea77f462d46abe730d3f5c))

- **state**: Read the player's login sections through typed models
  ([`059fa03`](https://github.com/eschnitzler/EmpireCore/commit/059fa03965f78e065176a13b13cc8b0fc1841ac5))

- **state**: Read the quest, popup and alliance pushes through typed models
  ([`c7695a2`](https://github.com/eschnitzler/EmpireCore/commit/c7695a2ea508d7673cb47bd367b6a4f0648babd5))

- **state**: Type the login data and the faction join reply
  ([`378c5ab`](https://github.com/eschnitzler/EmpireCore/commit/378c5ab4b15dc512fe160ccb53c84977c2b319c9))

### Refactoring

- File the login-section models by game area
  ([`de901bd`](https://github.com/eschnitzler/EmpireCore/commit/de901bd79e972d045c3a5c653eba9d459051994c))

- Name Berimond's objects, points and sides as the game does
  ([`fbef82a`](https://github.com/eschnitzler/EmpireCore/commit/fbef82a3947c2c05624cb28302ff465a995e7643))

- Name metropolises, royal towers, Wolfgard, glory and Legendary as the game does
  ([`e4ed46e`](https://github.com/eschnitzler/EmpireCore/commit/e4ed46ee0374986b07a666b638e747416dbb57e5))

- Name the new popups, filters and Berimond join reply as the game does
  ([`4b6ed43`](https://github.com/eschnitzler/EmpireCore/commit/4b6ed43e479bce2e5d510e126e12a4ce82fc7ba8))

- Say commander for the default commanders of the game data
  ([`9860780`](https://github.com/eschnitzler/EmpireCore/commit/9860780d9d066680edeca43934cfc824ec126b00))

- **client**: Tighten the special-server preparation
  ([`5e399cc`](https://github.com/eschnitzler/EmpireCore/commit/5e399cc38fa7a8fcfb7227d4c0ff040bb11fbf40))

- **messages**: Name the event-start subtype and keep the header off the top level
  ([`6ad6d3e`](https://github.com/eschnitzler/EmpireCore/commit/6ad6d3ef1420f64f482fbbe0a3567d03879eb495))

### Breaking Changes

- DefaultLordDef is DefaultCommanderDef, GameData.default_lords and get_default_lord are
  default_commanders and get_default_commander, and the lord_id and lord_type fields of the camp and
  default commander rows are commander_id and commander_type (the lordID and type keys are
  unchanged).

- Empire_core.player.models.login is gone; import each model from its area. Alliance is gone (also
  from empire_core and empire_core.state): Player.alliance and the login data's alliance are an
  AllianceMembership, whose is_searching is looking_for_alliance. AllianceMembership now defaults
  alliance_id to 0, reads R through int(), accepts the N name live servers send and is frozen.

- MapItemType.FACTION_CAMP/TOWER/CAPITAL/VILLAGE are
  BERIMOND_CAMP/WATCHTOWER/CAPITAL/RESOURCE_VILLAGE; FactionProtectionStatus is
  BerimondProtectionStatus; NPCOwner.BLUE/RED_FACTION_KING are URSIDAE/GERBRANDT_KING;
  MovementType.FACTION_ATTACK is BERIMOND_ATTACK; RankingType.FACTION_TOURNAMENT is
  BATTLE_FOR_BERIMOND and BERIMOND_INVASION_PLAYER_BLUE/RED are _URSIDAE/_GERBRANDT;
  TitleSystem.FACTION/ISLAND are GALLANTRY/STORM_ISLANDS; FactionPointsResponse is
  GallantryPointsResponse, faction_points is gallantry_points, get_faction_points is
  get_gallantry_points, TitleRanksResponse.faction is gallantry and player_title_ids takes
  gallantry=; IslandTitle, island_title, island_title_chain and island_title_id say storm_islands;
  FACTION_PROTECTION_RUBIES, StartFactionProtection* and start_faction_protection say berimond, as
  do faction_protection_status/end; the red/blue players, points, reputations, capitals and invasion
  sides say gerbrandt/ursidae; GetFactionCampConquerInfo* is GetBerimondCampConquerInfo*;
  PICTURE_FACTION_CASTELLAN, FACTION_BARON_ID and PICTURE_ISLAND_CASTELLAN say BERIMOND and
  STORM_ISLANDS.

- MapItemType/NPCOwner METROPOL, KINGS_TOWER, ISLE_RESOURCE, ISLE_DUNGEON and WOLF_KING are
  TRADING_METROPOLIS, ROYAL_TOWER, RESOURCE_ISLAND, STORM_FORT, WOLF_FORTRESS (map item) and
  WOLFGARD (owner); METROPOL_CONQUER is METROPOLIS_CONQUER; GetMetropolConquerInfo*,
  KingsTowerListResponse, OwnKingsTower, kings_tower*, get_kings_towers, LaunchWolfKingTaunt*,
  taunt_wolf_king and WOLFKING_TAUNT_ATTACK say metropolis, royal tower and wolfgard; the
  Abg*/abg_*/ABG_* names say horizon; aqua_points and the AquaPoints models say cargo points, as
  does RankingType.ALLIANCE_CARGO_POINTS; HighscoreIslandRow is HighscoreStormIslandsRow and
  is_stormlord is is_storm_lord; AllianceFameResponse is AllianceGloryResponse and the alliance
  fame_points, highest_fame_points, current_fame, daily_fame and HighscoreAlliance.fame say glory;
  LegendSkill, LegendSkillDef, every legend_* name, RELIC_FORGE_MIN_LEGEND_LEVEL and the
  gamedata.ids.legend_skills module say legendary.

- The renamed PopupType and MovementFilter members, BerimondFactionJoinedResponse and
  LevelUpResponse.is_legendary_level_up.

- **state**: Alliance moved to empire_core.player.models.login as the gal response and its id is
  alliance_id; Player.PF, Player.VF, premium_flag and vip_flag are gone; Player.E is empty when the
  server sends "-1"; GemInventoryResponse.changed takes a GemsChangedResponse; an sce push now
  reaches packet handlers as a SpecialCurrenciesResponse.

- **state**: CampaignEvent.with_campaign takes a CampaignQuestStatusResponse instead of the payload
  and a clock.


## v0.63.0 (2026-11-02)

### Bug Fixes

- **attack**: Type the spied castellan of aci and tai as a Castellan
  ([`a7bd447`](https://github.com/eschnitzler/EmpireCore/commit/a7bd4471291126fa04d44fd10b932275a17a7aca))

- **combat**: Count a spied castellan's effects once
  ([`cf6b0f4`](https://github.com/eschnitzler/EmpireCore/commit/cf6b0f45acf7c355023248854c935bb39ac2c2e3))

- **protocol**: Serialise the lazy model build across threads
  ([`4ee3b12`](https://github.com/eschnitzler/EmpireCore/commit/4ee3b12c262cd2337d3347947152e94ad39220f2))

### Breaking Changes

- **attack**: GetAttackInfoResponse.spied_castellan, spied_castellan_fallback and
  defending_castellan(), and GetTreasureNodeAttackInfoResponse.spied_castellan, are Castellan, not
  Commander.

- **combat**: A castellan read from aci, tai, sdi or a spy report now has without_equipment set:
  worn_items() is empty, uses_alien_equipment is False and alien_bonuses are empty, and its
  commander_bonuses are its E and AE alone.


## v0.62.0 (2026-10-29)

### Bug Fixes

- **alliance**: Read every helper name of an ahf push
  ([`0e531a0`](https://github.com/eschnitzler/EmpireCore/commit/0e531a078dc964a751a13f61e0dd5c85d4f52d80))

- **castle**: Keep a crafting queue's unlock times apart from its slots
  ([`5cd53af`](https://github.com/eschnitzler/EmpireCore/commit/5cd53af6f52b3af3ee81ef9cb1a18eb1e3950775))

- **castle**: Lay crafting queues out from their game-data definition
  ([`0e03d71`](https://github.com/eschnitzler/EmpireCore/commit/0e03d719c3045483449dad1114af392ebe6ac3ce))

### Breaking Changes

- **alliance**: AllianceHelpReceived.helper_name (str | None) is now helper_names (tuple[str, ...]);
  a single helper is a one-name tuple, none an empty one.


## v0.61.0 (2026-10-29)

### Bug Fixes

- **gamedata**: Name Berimond lanes by where they lie on the map
  ([`edfac90`](https://github.com/eschnitzler/EmpireCore/commit/edfac90faebc82110a64b16a983f9cfb9f1b7392))

- **gamedata**: Reload the asset index when the client's DLL changes
  ([`ef9e2d4`](https://github.com/eschnitzler/EmpireCore/commit/ef9e2d4e05afb6afb3a35cdefc4b6b7b1325a443))

- **release**: Keep a BREAKING CHANGE footer's bullet list in the changelog
  ([`07d0fc9`](https://github.com/eschnitzler/EmpireCore/commit/07d0fc9e271c9909af00a8c230c3697030e7808f))

### Features

- **gamedata**: Berimond lane towers and capital lanes
  ([`f592b91`](https://github.com/eschnitzler/EmpireCore/commit/f592b91e6dc7a366841d92d103feaaffd5e8bbe4))

- **gamedata**: Berimond special camp level, attacks and loot
  ([`f2b3a1f`](https://github.com/eschnitzler/EmpireCore/commit/f2b3a1f117432b50e98338cc4008e69c007b6b50))

### Testing

- **gamedata**: Reset the asset index check time to -inf, not 0
  ([`777076b`](https://github.com/eschnitzler/EmpireCore/commit/777076b9725cfc29bbdbc73ec40243376c3a8062))

### Breaking Changes

- **gamedata**: BerimondLane.GERBRANDT_TOP is now 2 and GERBRANDT_MIDDLE is 1 (URSIDAE_TOP 6,
  URSIDAE_MIDDLE 5). BerimondSpecialCamp members on those lanes swap names to match, e.g.
  GERBRANDT_TOP_WATCHTOWER_4 is now GERBRANDT_MIDDLE_WATCHTOWER_4. Code comparing by name now picks
  the other lane; code comparing by value is unaffected.


## v0.60.0 (2026-10-28)

### Bug Fixes

- **alliance**: Reject composite treasury cost values
  ([`ada160b`](https://github.com/eschnitzler/EmpireCore/commit/ada160bd91e9834610bc54413cc7c677d42ce066))

- **alliance**: Reject stale upgrade preflights and invalid costs
  ([`151ca4f`](https://github.com/eschnitzler/EmpireCore/commit/151ca4f1c269ba1c8d8b6fe2e0db30fda03436d2))

- **attack**: Reject malformed dungeon reply coordinates
  ([`cc24a3d`](https://github.com/eschnitzler/EmpireCore/commit/cc24a3d065734fc44274a498caa6107bfc5ded40))

- **attack**: Validate dungeon reply kingdom identity
  ([`a32eb70`](https://github.com/eschnitzler/EmpireCore/commit/a32eb70112c994c951d58befa121c6eda5cea79f))

- **castle**: Castle callbacks on client.castle, the server build kept
  ([`63d1feb`](https://github.com/eschnitzler/EmpireCore/commit/63d1feb66778ac43d438ffe32dd0a10378d92c27))

- **castle**: Private village upgrade and removal take the village
  ([`8023af7`](https://github.com/eschnitzler/EmpireCore/commit/8023af77bb098f8bb399df3bc0c49efe1ab7a581))

- **combat**: Level, defence and owner of Berimond invasion camps
  ([`37dd5d6`](https://github.com/eschnitzler/EmpireCore/commit/37dd5d64e740793e59ceebe8c22a6157285eae3c))

- **commanders**: Hold a landed attack's commander until its way home comes
  ([`3f6a3f6`](https://github.com/eschnitzler/EmpireCore/commit/3f6a3f6bfde3acee8c524f739048c0210c00a631))

- **commanders**: The general calls take the general in any form
  ([`500901b`](https://github.com/eschnitzler/EmpireCore/commit/500901b97c1692b2e507c8cc3b3c30bb513a335a))

- **gamedata**: Review fixes for the typed ids
  ([`96d0263`](https://github.com/eschnitzler/EmpireCore/commit/96d02630bdd307e185728bfb2ac232c4f2db3e9b))

- **models**: Type the bare game-data ids
  ([`3da6201`](https://github.com/eschnitzler/EmpireCore/commit/3da6201739e5f608c23294baa01d9f3e3b627518))

- **state**: Apply the protection inside map reads, joins and spy screens
  ([`cd8f8c6`](https://github.com/eschnitzler/EmpireCore/commit/cd8f8c605839ff131e563b6a5e1cea4b02e99998))

### Documentation

- **events**: Clarify Berimond candidates and export models
  ([`5a7f668`](https://github.com/eschnitzler/EmpireCore/commit/5a7f6689cd0bf35d34a8eb21a746b4844d1a193d))

### Features

- **alliance**: Alliance battleground entry, performance, influence, centers of power and towers
  ([`a75e66a`](https://github.com/eschnitzler/EmpireCore/commit/a75e66a514ea70c069954070fb29cab750171e57))

- **alliance**: Auto join, aqua points, donation resources, laboratories and the forge
  ([`84e01fe`](https://github.com/eschnitzler/EmpireCore/commit/84e01fef766210757bd8a1427cfc3f48cd859d52))

- **alliance**: Support treasury upgrades and temporary boosts
  ([`7e3899a`](https://github.com/eschnitzler/EmpireCore/commit/7e3899a7d5ef9a4a38d58b63d5c82fa52a96295c))

- **army**: Recruitment loops, queue copies, production skips and camp capacity
  ([`c66c7fb`](https://github.com/eschnitzler/EmpireCore/commit/c66c7fb012926044d02345aec8bb47c4f3f24b5b))

- **attack**: Add dungeon cooldown skip services
  ([`86907c5`](https://github.com/eschnitzler/EmpireCore/commit/86907c5218767b08652391a552802f4c195588bb))

- **attack**: Send attacks and movements on event and special maps
  ([`c123ce3`](https://github.com/eschnitzler/EmpireCore/commit/c123ce36d439822ec8d050ce39a53bcffe97afc9))

- **attack,player**: Protection, taunts, attack advisor, tool buys and alien camps
  ([`7646e1d`](https://github.com/eschnitzler/EmpireCore/commit/7646e1ddafe2779a91d5a01bbb2772efabc9916d))

- **castle**: Buildings, deco storage, brewery, private villages and castle reads
  ([`47cf26d`](https://github.com/eschnitzler/EmpireCore/commit/47cf26d6ed2645c2829cec3ec751bfc2148e005a))

- **castle,commanders**: Crafting queues, construction item crafting, fusion forge, equipment and
  gem crafting
  ([`5efbe34`](https://github.com/eschnitzler/EmpireCore/commit/5efbe34f2819fb92d958abcf8cc622fbdd09f798))

- **castle,map**: Villages, kingdom transfers, Storm Islands, monuments and season camps
  ([`8d448bc`](https://github.com/eschnitzler/EmpireCore/commit/8d448bc4e19d5328f404378242f6998d0ac0db54))

- **client**: Log in to the temporary server and the alliance battleground
  ([`213073b`](https://github.com/eschnitzler/EmpireCore/commit/213073bcbbe81727f08763220a1caf5422f55668))

- **events**: Add Berimond target and balance reads
  ([`e72746b`](https://github.com/eschnitzler/EmpireCore/commit/e72746bb8b6c35a9acb44423c1a67c8bf668beca))

- **events**: Finish Battle for Berimond: conquer info, points, joining, kingdom status
  ([`8659aa7`](https://github.com/eschnitzler/EmpireCore/commit/8659aa786c162f1b31cf7cd9dba1c83790a91883))

- **events**: Play the event minigames
  ([`3ed8897`](https://github.com/eschnitzler/EmpireCore/commit/3ed889730f6ff87694db6681323331c6d1779e27))

- **events,player,castle**: Training programs, hunter, judgements, hero, daimyo, invasion camps,
  unlocks and difficulties
  ([`cdc2cf5`](https://github.com/eschnitzler/EmpireCore/commit/cdc2cf5a747d8f7614128def83bc77588a624207))

- **gamedata**: Generate league type, equipment effect, daimyo and Berimond camp ids
  ([`c095bd4`](https://github.com/eschnitzler/EmpireCore/commit/c095bd489c9d7b74186c539b9b16e4dc7bfc4517))

- **gamedata**: Resolve versioned unit and tool asset paths
  ([`2b6de8b`](https://github.com/eschnitzler/EmpireCore/commit/2b6de8b6bb36c4dc57ff7aeb64c81b4d1ffe47b3))

- **map**: Treasure maps and treasure hunts
  ([`455f1a6`](https://github.com/eschnitzler/EmpireCore/commit/455f1a6eab35b056a9f1759fdd94ef223dee5e7f))

- **player**: Type the quest, achievement and title commands
  ([`dc216f5`](https://github.com/eschnitzler/EmpireCore/commit/dc216f5c4e15c0fe06bf8de8092bbb6854d35791))

- **player,rewards,messages**: Coat of arms, player name, email, password, gift packages, vouchers
  ([`de175ef`](https://github.com/eschnitzler/EmpireCore/commit/de175ef867601339ca6782852a161f8edb1f08df))

- **state**: Type the server lifecycle pushes
  ([`6c81a24`](https://github.com/eschnitzler/EmpireCore/commit/6c81a2424aaf00fcfe68372b9492182c4ebd923c))

### Refactoring

- Review fixes for the crafting, kingdom, special server and castle commands
  ([`ec63321`](https://github.com/eschnitzler/EmpireCore/commit/ec633212c696404e042c7bbfd284503f431ac5a5))

- **alliance**: The upgradable and customizable buffs are module constants of AllianceBuffType
  ([`a2a9195`](https://github.com/eschnitzler/EmpireCore/commit/a2a919588e713b10ac7f1220ac8335c483c5285a))

- **events**: Events go by their in-game names
  ([`2dee7e0`](https://github.com/eschnitzler/EmpireCore/commit/2dee7e0b246d96686c00115c1cfc64e579b5c650))

- **gamedata**: Asset paths resolve on GameData, with no import cycle
  ([`dbb3f03`](https://github.com/eschnitzler/EmpireCore/commit/dbb3f03eff4879491939599e73eedbc2b9cc06bf))

- **gamedata**: Castle ids are typed game data
  ([`55dd741`](https://github.com/eschnitzler/EmpireCore/commit/55dd741ff40ad24dc395594ea69c78d58a15f3d5))

- **gamedata**: Event ids are typed game data
  ([`34e5c3f`](https://github.com/eschnitzler/EmpireCore/commit/34e5c3ffd5a38c579bead29019e6767163e582e0))

- **services**: Split the large services into packages by section
  ([`838c3a2`](https://github.com/eschnitzler/EmpireCore/commit/838c3a2631ed67a2344b59f88768cba7c0319ead))

### Testing

- **protocol**: The client command snapshot is release 44dfdad2
  ([`abae897`](https://github.com/eschnitzler/EmpireCore/commit/abae897906c663d2d3cb96480585d47d3fda796f))

### Breaking Changes

- **castle**: Client.state.on_joined_area_moved, on_building_finished, on_building_xp,
  on_buildings_changed and on_castle_buildings are now client.castle.on_*, run on the receive thread
  instead of the callback thread (a callback must not block). get_last_packet_time no longer stamps
  fbe, cbx, gdb and gcb, which state keeps nothing of.

- **castle**: Upgrade_private_village(village_type_id, village_id) is now
  upgrade_private_village(village), and remove_private_village(village_id) is now
  remove_private_village(village), both taking a PrivateVillage from client.castle.villages or
  get_villages().

- **combat**: Event_camp_defense raises ValueError for the factioninvasioncamps table unless
  faction_id is given, since blue and red camps have separate rows.

- **commanders**: The general_id parameter of assign_general, set_general_abilities,
  reset_general_skills and add_general_xp is now general, and assign_general(commander_id,
  general=None) unassigns.

- **events**: Public names change, with no aliases:
  - Event.ALLIANCE_ALIEN_INVASION -> Event.WAR_OF_THE_REALMS
  - Event.ALLIANCE_BATTLE_GROUND -> Event.BEYOND_THE_HORIZON
  - Event.ALLIANCE_NOMAD_INVASION -> Event.NOMAD_INVASION_72
  - Event.ALLIANCE_RAIDBOSS_EVENT -> Event.RIFT_RAID
  - Event.ALLI_PAYMENT_BONUS -> Event.ALLIANCE_PRIME_DAY
  - Event.ALLI_TOURNAMENT -> Event.ALLIANCE_TOURNAMENT
  - Event.ANNIVERSARY_GACHA -> Event.KINGS_BANQUET
  - Event.ARTIFACT_19 -> Event.TRAVELING_KNIGHTS_19
  - Event.ARTIFACT_23 -> Event.TRAVELING_KNIGHTS_23
  - Event.ARTIFACT_29 -> Event.TRAVELING_KNIGHTS_29
  - Event.ARTIFACT_30 -> Event.TRAVELING_KNIGHTS_30
  - Event.ARTIFACT_67 -> Event.TRAVELING_KNIGHTS_67
  - Event.BEGGING_KNIGHTS -> Event.MARAUDERS_CONTEST
  - Event.BLACK_FRIDAY_GACHA -> Event.MIDNIGHT_MARKET
  - Event.BOUNTYHUNTER -> Event.SHADY_LADY
  - Event.CARNIVAL_GACHA -> Event.CARNIVAL_OF_MASKS
  - Event.CHRISTMAS_GACHA -> Event.ENCHANTED_SNOWGLOBE
  - Event.COLOSSUS_69 -> Event.GOLD_COLOSSUS
  - Event.CONSTRUCTION_EXPERT -> Event.ARCHITECT
  - Event.DONATION_EVENT -> Event.IMPERIAL_PATRONAGE
  - Event.E102 -> Event.STORM_ISLANDS
  - Event.EASTER_GACHA -> Event.SUMMONING_OF_THE_HOLLOW_MOON
  - Event.EQUIPMENT_ENHANCER -> Event.TECHNICUS
  - Event.EQUIPMENT_ENHANCER_PRIME_SALE -> Event.PRIME_SALE_TECHNICUS
  - Event.EQUIPMENT_MERCHANT -> Event.EQUIPMENT_TRADER
  - Event.EVENT_BOOSTER_PRIME_SALE -> Event.PRIME_SALE_FOR_BOOSTERS
  - Event.EVENT_PACKAGE_PRIME_SALE -> Event.PRIME_SALE_68
  - Event.FACTION -> Event.BATTLE_FOR_BERIMOND
  - Event.FACTION_ARMORER -> Event.BERIMOND_ARMORER_76
  - Event.FACTION_HUNTER -> Event.BERIMOND_ARMORER_86
  - Event.FACTION_INVASION -> Event.BERIMOND_INVASION
  - Event.FAMEBOOSTER -> Event.BANNER_OF_GLORY
  - Event.GGS_GIFT -> Event.GIFT_BOX
  - Event.HALLOWEEN_GACHA -> Event.HALLOWEEN_BANQUET
  - Event.LONG_TERM_POINT_EVENT -> Event.GRAND_NOBILITY_PRIZE
  - Event.LUCKY_WHEEL -> Event.WHEEL_OF_FORTUNE
  - Event.MERCHANT_22 -> Event.TRAVELING_MERCHANT
  - Event.MERCHANT_42 -> Event.TRAVELING_MERCHANT_EVENT
  - Event.NOMAD_INVASION -> Event.NOMAD_INVASION_5
  - Event.PAYMENTREWARD_6 -> Event.PRIME_DAY
  - Event.PAYMENTREWARD_79 -> Event.PRIME_DAY_SPECIAL_OFFER
  - Event.PLAGUE -> Event.PLAGUE_DOCTORS
  - Event.PLAYER_GIFT_MERCHANT -> Event.GIFT_PEDDLER
  - Event.POINT_EVENT -> Event.NOBILITY_CONTEST
  - Event.PRIME_SALE -> Event.PRIME_SALE_7
  - Event.PRIME_SALE_REVIVE_ALL -> Event.HOSPITAL_PRIME_SALE
  - Event.RANDOMDUNGEON_26 -> Event.KING_OF_THE_ROBBER_BARONS
  - Event.RANDOMDUNGEON_48 -> Event.RANDOMDUNGEON
  - Event.RED_ALLIANCE_ALIEN_INVASION -> Event.BLOODCROW_INVASION
  - Event.RENEGADE_37 -> Event.RENEGADE_SPY_EVERWINTER_GLACIER
  - Event.RENEGADE_38 -> Event.RENEGADE_SPY_BURNING_SANDS
  - Event.RENEGADE_39 -> Event.RENEGADE_SPY_FIRE_PEAKS
  - Event.RESEARCH_EXPERT -> Event.RESEARCHER
  - Event.SALE_DAYS_LUCKY_WHEEL -> Event.WHEEL_OF_UNIMAGINABLE_AFFLUENCE
  - Event.SAMURAI_HUNTER -> Event.SAMURAI_ARMORER
  - Event.SEAQUEEN -> Event.BLADE_COAST
  - Event.SEASON_LEAGUE -> Event.KINGDOMS_LEAGUE
  - Event.SHADOW_UNIT -> Event.SHADOW_MERCENARIES
  - Event.SHOPPING_CART_PRIME_SALE -> Event.SHOPPING_CART_PRIME_DAY
  - Event.SUMMER_GACHA -> Event.SANDS_OF_FORTUNE
  - Event.TEMP_SERVER -> Event.OUTER_REALMS
  - Event.THORNKING -> Event.THORN_KING
  - Event.TIERED_PAYMENTREWARD -> Event.TIERED_PRIME_DAY
  - Event.UNIT_DEALER_14 -> Event.MERCENARY_STORM_ISLANDS
  - Event.UNIT_DEALER_17 -> Event.MERCENARY_UNDERWORLD
  - Event.UNIT_DEALER_43 -> Event.MERCENARY_THORN_KING
  - Event.UNIT_DEALER_58 -> Event.MERCENARY_BLADE_COAST
  - AllianceChronicleAction.ALLIANCE_BATTLE_GROUND_MALUS_INCREASED -> AllianceChronicleAction.HORIZON_MALUS_INCREASED
  - AllianceChronicleAction.ALLIANCE_BATTLE_GROUND_MALUS_RESET -> AllianceChronicleAction.HORIZON_MALUS_RESET
  - AllianceChronicleAction.ALLIANCE_BATTLE_GROUND_OWNED_TOWER_DEFEATED -> AllianceChronicleAction.HORIZON_OWNED_TOWER_DEFEATED
  - AllianceChronicleAction.ALLIANCE_BATTLE_GROUND_POINTS_GAINED -> AllianceChronicleAction.HORIZON_POINTS_GAINED
  - BoosterId.LONG_TERM_POINT_EVENT -> BoosterId.GRAND_NOBILITY_PRIZE
  - CollectableKind.LONG_TERM_POINT_EVENT_BOOSTER -> CollectableKind.GRAND_NOBILITY_PRIZE_BOOSTER
  - LuckyWheelType.LUCKY_WHEEL -> WheelOfFortuneType.WHEEL_OF_FORTUNE
  - LuckyWheelType.SALE_DAYS -> WheelOfFortuneType.WHEEL_OF_UNIMAGINABLE_AFFLUENCE
  - MapItemType.ALLIANCE_BATTLE_GROUND_RESOURCE_TOWER -> MapItemType.HORIZON_RESOURCE_TOWER
  - MapItemType.ALLIANCE_BATTLE_GROUND_TOWER -> MapItemType.HORIZON_TOWER
  - MapItemType.FACTION_INVASION_CAMP -> MapItemType.BERIMOND_INVASION_CAMP
  - MapItemType.RED_ALIEN_CAMP -> MapItemType.BLOODCROW_CAMP
  - MovementType.ALLIANCE_BATTLE_GROUND_COLLECTOR_ATTACK -> MovementType.HORIZON_COLLECTOR_ATTACK
  - MovementType.COLLECTOR_TEMP_SERVER -> MovementType.COLLECTOR_OUTER_REALMS
  - MovementType.PLAGUEMONK -> MovementType.PLAGUE_DOCTOR
  - MovementType.RANKSWAP_TEMP_SERVER -> MovementType.RANKSWAP_OUTER_REALMS
  - MovementType.TEMPSERVER_PVE_CHARGE -> MovementType.OUTER_REALMS_PVE_CHARGE
  - MovementType.TEMPSERVER_PVP_CHARGE -> MovementType.OUTER_REALMS_PVP_CHARGE
  - NPCOwner.ALLIANCE_BATTLE_GROUND -> NPCOwner.HORIZON
  - NPCOwner.ALLIANCE_BATTLE_GROUND_RESOURCE_TOWER -> NPCOwner.HORIZON_RESOURCE_TOWER
  - NPCOwner.PLAGUE_MONK -> NPCOwner.PLAGUE_DOCTOR
  - NPCOwner.RED_ALIEN_INVASION -> NPCOwner.BLOODCROW_INVASION
  - NPCOwner.SEA_QUEEN_DUNGEON -> NPCOwner.BLADE_COAST_DUNGEON
  - NPCOwner.SEA_QUEEN_SHIPS -> NPCOwner.BLADE_COAST_SHIPS
  - NPCOwner.THORNKING_COW_DUNGEON -> NPCOwner.THORN_KING_COW_DUNGEON
  - NPCOwner.THORNKING_DUNGEON -> NPCOwner.THORN_KING_DUNGEON
  - NPCOwner.THORNKING_VILLAGE -> NPCOwner.THORN_KING_VILLAGE
  - QuestConditionType.JOIN_TEMP_SERVER -> QuestConditionType.JOIN_OUTER_REALMS
  - QuestConditionType.LOOT_RESOURCES_POINT_EVENT -> QuestConditionType.LOOT_RESOURCES_NOBILITY_CONTEST
  - RankingType.ALLIANCE_ALIEN_INVASION_ALLIANCE -> RankingType.WAR_OF_THE_REALMS_ALLIANCE
  - RankingType.ALLIANCE_ALIEN_INVASION_PLAYER -> RankingType.WAR_OF_THE_REALMS_PLAYER
  - RankingType.ALLIANCE_BATTLE_GROUND_ALLIANCE_COLLECTOR -> RankingType.HORIZON_ALLIANCE_COLLECTOR
  - RankingType.ALLIANCE_BATTLE_GROUND_ALLIANCE_TOWER -> RankingType.HORIZON_ALLIANCE_TOWER
  - RankingType.ALLIANCE_BATTLE_GROUND_PLAYER_COLLECTOR -> RankingType.HORIZON_PLAYER_COLLECTOR
  - RankingType.ALLIANCE_BATTLE_GROUND_PLAYER_TOWER -> RankingType.HORIZON_PLAYER_TOWER
  - RankingType.ALLIANCE_BATTLE_GROUND_PREVIOUS_RUN_ALLIANCE -> RankingType.HORIZON_PREVIOUS_RUN_ALLIANCE
  - RankingType.ALLIANCE_BATTLE_GROUND_PREVIOUS_RUN_PLAYER -> RankingType.HORIZON_PREVIOUS_RUN_PLAYER
  - RankingType.ALLIANCE_RED_ALIEN_INVASION_ALLIANCE -> RankingType.BLOODCROW_INVASION_ALLIANCE
  - RankingType.ALLIANCE_RED_ALIEN_INVASION_PLAYER -> RankingType.BLOODCROW_INVASION_PLAYER
  - RankingType.ANNIVERSARY_GACHA_EVENT -> RankingType.KINGS_BANQUET
  - RankingType.BEGGING_KNIGHTS -> RankingType.MARAUDERS_CONTEST
  - RankingType.BLACK_FRIDAY_GACHA_EVENT -> RankingType.MIDNIGHT_MARKET
  - RankingType.CARNIVAL_GACHA_EVENT -> RankingType.CARNIVAL_OF_MASKS
  - RankingType.CHRISTMAS_GACHA_EVENT -> RankingType.ENCHANTED_SNOWGLOBE
  - RankingType.DONATION_EVENT -> RankingType.IMPERIAL_PATRONAGE
  - RankingType.EASTER_GACHA_EVENT -> RankingType.SUMMONING_OF_THE_HOLLOW_MOON
  - RankingType.FACTION_INVASION_ALLIANCE -> RankingType.BERIMOND_INVASION_ALLIANCE
  - RankingType.FACTION_INVASION_PLAYER_BLUE -> RankingType.BERIMOND_INVASION_PLAYER_BLUE
  - RankingType.FACTION_INVASION_PLAYER_RED -> RankingType.BERIMOND_INVASION_PLAYER_RED
  - RankingType.HALLOWEEN_GACHA_EVENT -> RankingType.HALLOWEEN_BANQUET
  - RankingType.LONG_TERM_POINT_EVENT -> RankingType.GRAND_NOBILITY_PRIZE
  - RankingType.LUCKY_WHEEL -> RankingType.WHEEL_OF_FORTUNE
  - RankingType.LUCKY_WHEEL_SALE_DAYS -> RankingType.WHEEL_OF_UNIMAGINABLE_AFFLUENCE
  - RankingType.POINT_EVENT -> RankingType.NOBILITY_CONTEST
  - RankingType.SUMMER_GACHA_EVENT -> RankingType.SANDS_OF_FORTUNE
  - RankingType.TEMPSERVER_PREVIOUS_RUN_PLAYER -> RankingType.OUTER_REALMS_PREVIOUS_RUN_PLAYER
  - RankingType.TEMP_SERVER_DAILY_COLLECTOR_POINTS -> RankingType.OUTER_REALMS_DAILY_COLLECTOR_POINTS
  - RankingType.TEMP_SERVER_DAILY_MIGHT_POINTS_BUILDINGS -> RankingType.OUTER_REALMS_DAILY_MIGHT_POINTS_BUILDINGS
  - RankingType.TEMP_SERVER_DAILY_RANK_SWAP -> RankingType.OUTER_REALMS_DAILY_RANK_SWAP
  - RankingType.TEMP_SERVER_GLOBAL -> RankingType.OUTER_REALMS_GLOBAL
  - ServerType.ALLIANCE_BATTLEGROUND -> ServerType.HORIZON
  - ServerType.TEMPORARY -> ServerType.OUTER_REALMS
  - SpyLogType.PLAGUE_MONK -> SpyLogType.PLAGUE_DOCTOR
  - combat.defense.BLUE_FACTION_INVASION -> combat.defense.BLUE_BERIMOND_INVASION
  - combat.defense.RED_FACTION_INVASION -> combat.defense.RED_BERIMOND_INVASION
  - gamedata.data.FACTION_INVASION_CAMP_TABLE -> gamedata.data.BERIMOND_INVASION_CAMP_TABLE
  - spy.risk.MAX_DEPLOYABLE_PLAGUEMONKS -> spy.risk.MAX_DEPLOYABLE_PLAGUE_DOCTORS
  - spy.risk.MAX_OWNABLE_PLAGUEMONKS -> spy.risk.MAX_OWNABLE_PLAGUE_DOCTORS
  - TempServerEvent -> OuterRealmsEvent
  - TemporaryServerAttackRequest -> OuterRealmsAttackRequest
  - TemporaryServerAttackResponse -> OuterRealmsAttackResponse
  - TemporaryServerCollectorPoints -> OuterRealmsCollectorPoints
  - GetTemporaryServerCollectorPointsRequest -> GetOuterRealmsCollectorPointsRequest
  - GetTemporaryServerRanksRequest -> GetOuterRealmsRanksRequest
  - GetTemporaryServerRanksResponse -> GetOuterRealmsRanksResponse
  - EventsService.get_temporary_server_ranks -> get_outer_realms_ranks
  - EventsService.get_temporary_server_collector_points -> get_outer_realms_collector_points
  - CurrentServer.is_temporary_server -> is_outer_realms
  - CurrentServer.is_alliance_battleground -> is_horizon
  - PreviousSpecialServerRuns.temporary_server -> outer_realms
  - PreviousSpecialServerRuns.alliance_battleground -> horizon
  - AttackService.send_attack(temporary_server=) -> send_attack(outer_realms=)
  - AttackService.send_attack(alliance_battleground=) -> send_attack(horizon=)
  - SpecialServerCastles.temporary_server_castle_id -> outer_realms_castle_id
  - SpecialServerCastles.temporary_server_castle_bought -> outer_realms_castle_bought
  - SpecialServerCastles.battleground_castle_id -> horizon_castle_id
  - SpecialServerCastles.battleground_castle_bought -> horizon_castle_bought
  - unit rows' temp_server_cost_rubies -> outer_realms_cost_rubies
  - ResearchDef.temp_server_costs -> outer_realms_costs
  - ResearchDef.temp_server_research_duration -> outer_realms_research_duration
  - BuildingDef.temp_server_destructable -> outer_realms_destructable
  - BuildingDef.is_battle_ground -> horizon_only
  - BuildingDef.is_not_battle_ground -> never_on_horizon
  - DailyQuestDef.is_temp_server_quest -> is_outer_realms_quest
  - AllianceBattlegroundAttackRequest -> HorizonAttackRequest
  - AllianceBattlegroundAttackResponse -> HorizonAttackResponse
  - BattlegroundEntryResponse -> HorizonEntryResponse
  - BattlegroundMemberPerformance -> HorizonMemberPerformance
  - BattlegroundPerformanceResponse -> HorizonPerformanceResponse
  - GetBattlegroundEntryRequest -> GetHorizonEntryRequest
  - GetBattlegroundPerformanceRequest -> GetHorizonPerformanceRequest
  - GetBattlegroundRankRequest -> GetHorizonRankRequest
  - GetBattlegroundRankResponse -> GetHorizonRankResponse
  - GetBattlegroundTimersRequest -> GetHorizonTimersRequest
  - GetBattlegroundTimersResponse -> GetHorizonTimersResponse
  - AllianceService.get_battleground_alliance_influence -> get_horizon_alliance_influence
  - AllianceService.get_battleground_entry -> get_horizon_entry
  - AllianceService.get_battleground_performance -> get_horizon_performance
  - AllianceService.get_battleground_player_influence -> get_horizon_player_influence
  - AllianceService.battleground_performance -> horizon_performance
  - AllianceState.get_battleground_performance -> get_horizon_performance
  - EventsService.get_battleground_rank -> get_horizon_rank
  - EventsService.get_battleground_timers -> get_horizon_timers
  - FactionInvasionEvent -> BerimondInvasionEvent
  - FactionInvasionSide -> BerimondInvasionSide
  - GameData.faction_invasion_camp -> berimond_invasion_camp
  - faction_invasion_side / faction_invasion_score (combat.defense) -> berimond_invasion_side / berimond_invasion_score
  - BeggingKnightsEvent -> MaraudersContestEvent
  - BuyBeggingKnightsPackageRequest -> BuyMaraudersContestPackageRequest
  - BuyBeggingKnightsPackageResponse -> BuyMaraudersContestPackageResponse
  - PointEvent -> NobilityContestEvent
  - LongTermPointEvent -> GrandNobilityPrizeEvent
  - LuckyWheelType -> WheelOfFortuneType
  - LuckyWheelEvent -> WheelOfFortuneEvent
  - LuckyWheelStatus -> WheelOfFortuneStatus
  - LuckyWheelSpinRequest / Response -> WheelOfFortuneSpinRequest / Response
  - LuckyWheelChangeModeRequest / Response -> WheelOfFortuneChangeModeRequest / Response
  - LuckyWheelBuyJackpotRequest / Response -> WheelOfFortuneBuyJackpotRequest / Response
  - LuckyWheelIncreaseWinClassRequest / Response -> WheelOfFortuneIncreaseWinClassRequest / Response
  - EventsService.spin_lucky_wheel -> spin_wheel_of_fortune
  - EventsService.change_lucky_wheel_mode -> change_wheel_of_fortune_mode
  - EventsService.buy_lucky_wheel_jackpot -> buy_wheel_of_fortune_jackpot
  - EventsService.increase_lucky_wheel_win_class -> increase_wheel_of_fortune_win_class
  - RaidBossEvent -> RiftRaidEvent
  - RaidBossStatus -> RiftRaidStatus
  - RaidBossStatusBroadcast -> RiftRaidStatusBroadcast
  - GetRaidBossStatusRequest / Response -> GetRiftRaidStatusRequest / Response
  - EventsService.get_raid_boss_status -> get_rift_raid_status
  - DonationEvent -> ImperialPatronageEvent
  - GetDonationProgressRequest -> GetImperialPatronageProgressRequest
  - DonationProgressResponse -> ImperialPatronageProgressResponse
  - EventsService.get_donation_progress -> get_imperial_patronage_progress
  - FameBoosterEvent -> BannerOfGloryEvent
  - ArtifactEvent -> TravelingKnightsEvent
  - ValidateBountyTargetRequest / Response -> ValidateShadyLadyTargetRequest / Response
  - SkipBountyTargetRequest / Response -> SkipShadyLadyTargetRequest / Response
  - EventsService.validate_bounty_target -> validate_shady_lady_target
  - EventsService.skip_bounty_target -> skip_shady_lady_target
  - EventsService.donate_to_coin_colossus -> donate_to_gold_colossus
  - PlagueMonkInfoResponse -> PlagueDoctorInfoResponse
  - SendPlagueMonksRequest / Response -> SendPlagueDoctorsRequest / Response
  - SendPlagueMonksRequest.monks -> doctors
  - SpyService.send_plague_monks(monks=) -> send_plague_doctors(doctors=)
  - SpyService.plague_monks -> plague_doctors
  - SendPlagueMonksResponse.plague_monks -> plague_doctors
  - ProgressState.plague_monks / get_plague_monks -> plague_doctors / get_plague_doctors
  - available_plague_monks / total_plague_monks (PlagueMonkInfoResponse, SpyScreenInfoResponse) -> available_plague_doctors / total_plague_doctors
  - empire_core.events.faction_models -> empire_core.events.berimond_models
  - empire_core.alliance.models.battleground -> empire_core.alliance.models.horizon

- **gamedata**: Castle.unlock_kingdom(kingdom_id, prebuilt_castle_id, direction, *, ruby_castle,
  spend_rubies) is now unlock_kingdom(castle: PrebuiltCastle, direction=None, *, ruby_price,
  spend_rubies). events.unlock_season_camp(prebuilt_camp_id, space_id, *, ruby_camp, spend_rubies)
  is now unlock_season_camp(camp: PrebuiltCastle, *, ruby_price, spend_rubies).
  events.join_berimond(camp_id, *, ruby_camp, spend_rubies) is now join_berimond(camp:
  PrebuiltCastle, *, spend_rubies). events.select_special_server_castle(castle_id, server_type, *,
  ruby_castle, spend_rubies) is now select_special_server_castle(castle: PrebuiltCastle,
  server_type, *, ruby_price, spend_rubies). castle.buy_private_village and upgrade_private_village
  take a PrivateVillageType; start_crafting a CraftingRecipeId; craft_construction_item a
  ConstructionItemRecipeId; get_fusion_forges, level_up_fusion_forge, refill_fusion_forge and
  convert_catalysts a FusionForgeId (default FusionForgeId.DECORATIONS); fuse_decoration,
  sell_stored_decoration and get_upgradable_buildings a Building. DECORATION_FORGE_ID is removed
  (FusionForgeId.DECORATIONS). attack.send_attack, send_treasure_hunt_attack,
  movements.send_resources, send_support, send_troops and the spy missions take horse_booster_id:
  Horse | None = None instead of an int defaulting to -1; the request models' horse_booster_id is a
  HorseBoosterId defaulting to NO_HORSE. HeroDecisionResponse.hero_id is replaced by the field hero
  (Hero | None). JudgementStarted.judgement_id is Judgement | None (default None, was 0);
  castle.judgement_id and state.get_judgement_id return Judgement.
  SelectKingdomCastleRequest.prebuilt_castle_id, SelectSeasonCampRequest. prebuilt_camp_id,
  SelectBerimondCampRequest.camp_id and SelectSpecialServerCastleRequest.castle_id are
  PrebuiltCastle; PrivateVillage/BuyPrivateVillageRequest/UpgradePrivateVillageRequest.
  village_type_id are PrivateVillageType; CraftingSlot.recipe_id and StartCraftingRequest.recipe_id
  are CraftingRecipeId; CraftingQueue.queue_id is CraftingQueueId;
  CraftConstructionItemRequest.recipe_id and ConstructionItemRecipeDef.recipe_id are
  ConstructionItemRecipeId; the fusion forge models' forge_id(s) are FusionForgeId;
  GameData.construction_item_recipes is keyed by ConstructionItemRecipeId.

- **gamedata**: GameData.scaling_camps and scaling_camp_level take ScalingCampId;
  daimyo_castle_contracts/daimyo_township_contracts and
  DaimyoContractDef.contract_id/next_contract_id are DaimyoContractId; NpcCampDefence.faction_id,
  FactionStanding.faction_id, BerimondEvent.faction_id and BerimondInvasionSide.faction_id are
  BerimondFaction; empire_core.gamedata.data.BLUE_FACTION is removed (BerimondFaction.URSIDAE);
  QuestDef.map_id and BuildingDef.available_in_map_ids are TreasureMapId. TreasureMap.map_id (now
  required), TreasureMapNode.node_id, TreasureMap.node(),
  GetTreasureMapsRequest/TreasureHuntInfoResponse.map_id (TreasureMapOrNone; the reply defaults to
  -1, not 0), BuyTreasureMapPiecesRequest/ FinishTreasureMapRequest.map_id,
  MapService.treasure_maps/ treasure_hunt_map_id/get_treasure_maps/buy_treasure_map_pieces/
  finish_treasure_map, MapAreaItem.map_id/scaling_camp_id, TreasureHuntAttackRequest,
  GetTreasureNodeAttackInfoRequest/Response, MinuteSkipDungeonRequest and SkipDungeonCooldownRequest
  map_id/node_id, AttackService.minute_skip_dungeon/skip_dungeon_cooldown/
  send_treasure_hunt_attack/get_treasure_node_attack_info (node_id: TreasureMapNodeId),
  BuyToolsRequest.map_id/package_id and AttackService.buy_tools(package_id: PackageId), the treasure
  transfer requests and MovementsService treasure map methods, SeasonEvent.map_id/ reward_id,
  JoinSeasonCampRequest/MinuteSkipSeasonTransferRequest/ SeasonJoinEventRequest.map_id,
  BattleLogArea.treasure_map_node_id, BattleLogMeta/BattleLogHeader.treasure_map_id are typed
  treasure map and node ids. UnlockEventRequest.part_price_id and pay_toward_unlock take
  PartPayPriceId; SelectEventDifficultyRequest.difficulty_id and select_difficulty take
  EventDifficultyId; DonationItemAmount/ DonationItemPoints.donation_item_id and donate_items take
  DonationItemId; GachaSpinResponse.gacha_id is GachaId; WheelOfFortuneStatus/
  WheelOfFortuneChangeModeResponse/WheelOfFortuneEvent win_class and
  jackpot_set_id/jackpot_spin_set_id are WheelOfFortuneWinClassId and WheelOfFortuneRewardSetId;
  TrainingProgram.program_id is TrainingProgramId; DaimyoArea.scaling_camp_id,
  DaimyoContractProgress.contract_id and ChronicleDaimyoContract.contract_id are
  ScalingCampId/DaimyoContractId; AllianceCampInfo.event_id/camp_id (now required) are Event and
  AllianceInvasionCampId; AllianceTowerBuff.tower_effect_id (now required) is AllianceTowerEffect;
  RagePointsResponse.event_id (now required), GachaSpinRequest, GachaFreeChestResponse,
  BuyArtifactPieceRequest, ArtifactFoundResponse, TreasureMapTransferSkipRequest,
  GetEventPointsRequest/ Response, the Grand Tournament status models and the performance request's
  event_id are Event; _MerchantPurchase.package_id is PackageId; DecorationStorage.storage_id,
  MarkStorageSeenRequest.storage_id, CastleService.mark_storage_seen and the state's decoration
  storages use DecorationStorageKey; PreviousSpecialServerRun no longer has setting_id
  (PreviousOuterRealmsRun/PreviousHorizonRun have it).

- **gamedata**: MapAreaItem.camp_id is split into daimyo_castle_id (DaimyoCastle),
  daimyo_township_id (DaimyoTownship) and alliance_camp_id (AllianceInvasionCampId).
  SpyReportArea.daimyo_camp_id is now scaling_camp_id (ScalingCampId), as DDCID is an
  eventAutoScalingCamps id. GameData.event_camps, GameData.get_event_camp and EventCampDef are
  removed; use GameData.daimyo_castles and daimyo_townships (DaimyoCastleDef, DaimyoTownshipDef).
  GameData.equipment_effects is a Table keyed by EquipmentEffect, no longer a dict field.
  GameData.raw("specialcamps") is gone; use GameData.berimond_special_camps. League fields and
  parameters take LeagueType (LeagueTypeId where -1 means none): the league_type_id of
  RankingService.get_highscore, get_ranking_list, get_own_ranking_page and get_ranking_window,
  EventsService.get_scores(league_id: LeagueType | None), and EventsService.league_id() returns a
  LeagueTypeId. Reward set fields are RewardSetId or LeaderboardRewardSetId,
  EquipmentBonus.effect_id is EquipmentEffect | Effect, and the special_camp_id fields are
  BerimondSpecialCamp.

- **gamedata**: SpyReportArea.map_id is TreasureMapOrNone; ScoredEvent.difficulty_id is
  EventDifficultyId, OuterRealmsEvent.setting_id OuterRealmsSettingId | None and
  NomadInvasionEvent.khan_camp_id AllianceInvasionCampId | ScalingCampId | None;
  ImperialPatronageEvent.setting_id is DonationSettingId | None.

- **gamedata**: The module-level unit_asset_path and tool_asset_path are removed; call them on
  client.game_data or GameData.require().

- **models**: Service parameters take the enum: ArmyService.dismiss_units(wod_id: Unit | Tool),
  ArmyService.produce_units(wod_id: Unit | Tool), ArmyService.heal_units(wod_id: Unit),
  ArmyService.dismiss_wounded(wod_id: Unit), ArmyService.dismiss_wounded_units(units: Mapping[Unit,
  int]), CastleService.build(wod_id: Building), CommandersService.assign_general(general_id: General
  | None), None unassigning where -1 did, CommandersService.set_general_abilities(general_id:
  General, abilities: Iterable[tuple[int, GeneralAbility | None]]), None clearing a slot where -1
  did, CommandersService.unlock_general_skill(skill_id: GeneralSkill),
  CommandersService.reset_general_skills(general_id: General),
  CommandersService.add_general_xp(general_id: General, currency_id: CurrencyId),
  QuestsService.quest(quest_id: QuestId), RankingService.get_ranking_list, get_own_ranking_page,
  get_ranking_window and search_leaderboard (event_id: Event | None),
  GetGeneralsResponse.skill_ids(general_id: General). SpyService.total_spies and available_spies,
  AttackService.fill_waves and fill_attack, and the combat helpers type their skill and raid boss
  ids with the fields' EnumOrInt. SpecialEvent.event and GameEvent.event are removed; read event_id.
  CommanderEffect and CommanderEffects no longer import from empire_core.protocol.base.

- **state**: ProductionList.list_id is a ProductionListId member (or the plain int for an unknown
  list) instead of an int.


## v0.59.0 (2026-10-20)

### Features

- **gamedata**: Regenerate ids for items v788.02
  ([`eb9cdbf`](https://github.com/eschnitzler/EmpireCore/commit/eb9cdbf3ed7280bf1141e21de5c50d423f12c533))


## v0.58.1 (2026-10-20)

### Bug Fixes

- **network**: Negotiate permessage-deflate on the game socket
  ([`f96ab41`](https://github.com/eschnitzler/EmpireCore/commit/f96ab419e79416be1f18f81697bdb22120aea58d))


## v0.58.0 (2026-10-18)

### Bug Fixes

- **console**: A themed, two-column help overlay
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

- **console**: An unknown --log-level or Ctrl-C at the login prompt exits without a traceback
  ([`c0d79df`](https://github.com/eschnitzler/EmpireCore/commit/c0d79df1f42edff7f44757b8c16cd676504eb7f3))

- **console**: Show docs beside the completion menu, not under it
  ([`c7cb4e9`](https://github.com/eschnitzler/EmpireCore/commit/c7cb4e94735cce50c55b4686efc84f8e609422c8))

- **network**: Mask bearer tokens in redacted frames
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

### Code Style

- **console**: Say why each catch-all except is one
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

- **console**: Say why the completion docs catch every error
  ([`13f61e6`](https://github.com/eschnitzler/EmpireCore/commit/13f61e6d73df3c5c3a8e3feccc8389d34e8fa7f1))

- **console**: Say why the login catches every error
  ([#474](https://github.com/eschnitzler/EmpireCore/pull/474),
  [`390526c`](https://github.com/eschnitzler/EmpireCore/commit/390526c5a92e87a129ac399abd10d270f5e31318))

### Documentation

- **console**: A screenshot in the README and the console guide
  ([`ba7c67c`](https://github.com/eschnitzler/EmpireCore/commit/ba7c67cef2e57eb87fb62890b8b445b39ac1d124))

- **console**: Runs on Linux and macOS, untested on Windows
  ([`a6fb1a7`](https://github.com/eschnitzler/EmpireCore/commit/a6fb1a7d1cb39c227afd491a3deeb61ac8921dd6))

### Features

- **console**: :run a Python file in the console
  ([`887bfca`](https://github.com/eschnitzler/EmpireCore/commit/887bfcac068128ca95bb5e311f02c1a49c0a9139))

- **console**: Any world, a username prompt and a quieter toolbar
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

- **console**: Ctrl-C stops running code
  ([#476](https://github.com/eschnitzler/EmpireCore/pull/476),
  [`4806e29`](https://github.com/eschnitzler/EmpireCore/commit/4806e2935bde953dda43a469591444b2982825b0))

- **console**: Dark and light themes, dark by default
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

- **console**: Empire-console, a REPL with a live frame view
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

- **console**: Fixed pane sizes, resized by dragging their borders
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

- **console**: Focus and scroll every pane
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

- **console**: Open at once, log in inside the console
  ([#474](https://github.com/eschnitzler/EmpireCore/pull/474),
  [`390526c`](https://github.com/eschnitzler/EmpireCore/commit/390526c5a92e87a129ac399abd10d270f5e31318))

- **console**: Pair requests with their replies, parse sent frames
  ([`26e4a4b`](https://github.com/eschnitzler/EmpireCore/commit/26e4a4bd1884eec56f12f7dd74c2921e5785f6c5))

- **console**: Pane contents re-flow when a pane is resized or shown
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

- **console**: Parsed frames, panels and a richer REPL
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

- **console**: Remember the layout, theme, filter and world
  ([`3162561`](https://github.com/eschnitzler/EmpireCore/commit/3162561b1f99733a678c68c785bfc1f85836fba5))

- **console**: Search panes, complete commands, docs while completing
  ([`c39e250`](https://github.com/eschnitzler/EmpireCore/commit/c39e2505ec321df8360dc8f8c583620dd927754d))

- **console**: Select and copy text, green and red direction arrows
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

- **console**: Show a dropped session, :login reconnects
  ([`b3c3129`](https://github.com/eschnitzler/EmpireCore/commit/b3c312933a91ace76b9d3de5dd9137c214327e8b))

- **console**: Solid direction badges in the frame list
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

- **network**: Frame listeners on the connection
  ([#465](https://github.com/eschnitzler/EmpireCore/pull/465),
  [`e252243`](https://github.com/eschnitzler/EmpireCore/commit/e252243e9144cd09b927906d7c5df2f47073b88b))

### Performance Improvements

- **protocol**: Build model validators on first use
  ([`f5d6d5c`](https://github.com/eschnitzler/EmpireCore/commit/f5d6d5cdac2ee678d4638a391ab7feb5a3f0e123))


## v0.57.0 (2026-10-18)

### Bug Fixes

- **alliance**: Preserve member timers when applying alliance pushes
  ([`bc0f9cf`](https://github.com/eschnitzler/EmpireCore/commit/bc0f9cf59186b8ff22c3da0b384cefabc0de4133))

- **alliance**: Rebind member activity after partial settings updates
  ([`3d5b124`](https://github.com/eschnitzler/EmpireCore/commit/3d5b1243f0380a19a0f3a974672cd7b766318ac6))

- **castle**: Reject raw construction queue containers
  ([`db6f3d4`](https://github.com/eschnitzler/EmpireCore/commit/db6f3d4e4b804d0509e552757758faf920ba489b))

- **events**: Preserve quest context across event refreshes
  ([`3dce351`](https://github.com/eschnitzler/EmpireCore/commit/3dce351ccd528f5ec6913ea5c08c6085229edf49))

### Features

- **alliance**: Add settings and gift collection with scoped state
  ([`5f93515`](https://github.com/eschnitzler/EmpireCore/commit/5f935151843ea3b9b0052393ffa243541d8be45e))

- **alliance**: Apply fame buff and emblem pushes to kept alliance
  ([`0a56b67`](https://github.com/eschnitzler/EmpireCore/commit/0a56b67988060b5982f8d5937dbefd8370a0af46))

- **alliance**: Found alliances with explicit premium consent
  ([`ac24d45`](https://github.com/eschnitzler/EmpireCore/commit/ac24d458e909d90c255b4035cbda0c2ed41dbf2d))

- **castle**: Complete construction item controls
  ([`ecd1b50`](https://github.com/eschnitzler/EmpireCore/commit/ecd1b50215c1d13f8113034a359cc025c3e8a9a8))

- **events**: Add Grand Tournament quest controls
  ([`0c8b320`](https://github.com/eschnitzler/EmpireCore/commit/0c8b3208149206ba835c391fd3e5f56a7b22adf5))

- **events**: Add raid boss selection and abort controls
  ([`46ca4c7`](https://github.com/eschnitzler/EmpireCore/commit/46ca4c7e4882f25febb65d860ceb610d317190c2))

- **protocol**: Export alliance founding models
  ([`a90b3f3`](https://github.com/eschnitzler/EmpireCore/commit/a90b3f313648bee02f1aad7be033f40f0bb9bec1))

- **protocol**: Export alliance settings and gift models
  ([`cbe643d`](https://github.com/eschnitzler/EmpireCore/commit/cbe643db49a3d0c7bce30da6afb97e16da4cc95d))

- **protocol**: Export construction control models
  ([`9a49aa4`](https://github.com/eschnitzler/EmpireCore/commit/9a49aa49e744e2c25ec822819d6722e928860c44))

- **protocol**: Export Grand Tournament quest action models
  ([`81dad06`](https://github.com/eschnitzler/EmpireCore/commit/81dad06838e5bac49563ab9e04ebd50e2316e9e9))

- **protocol**: Export raid action models
  ([`53f0b89`](https://github.com/eschnitzler/EmpireCore/commit/53f0b8988f4280fbf9a96ba74e6692dc447560f5))

### Testing

- **alliance**: Type partial member update fixtures
  ([`eda9b42`](https://github.com/eschnitzler/EmpireCore/commit/eda9b42fafa3157484af4f969b475e33ce1d2142))


## v0.56.0 (2026-10-18)

### Bug Fixes

- Catch the errors each handler expects, and lint for broad ones
  ([#492](https://github.com/eschnitzler/EmpireCore/pull/492),
  [`b2179e1`](https://github.com/eschnitzler/EmpireCore/commit/b2179e1d7981c38219ef975152e72debb9128f26))

- **accounts**: Passwords are secrets that never print
  ([#487](https://github.com/eschnitzler/EmpireCore/pull/487),
  [`13319a8`](https://github.com/eschnitzler/EmpireCore/commit/13319a827fc09fe42597edf56b0e84528af4c715))

- **commanders**: A dumped commander reads back with its equipment
  ([#472](https://github.com/eschnitzler/EmpireCore/pull/472),
  [`5a6f391`](https://github.com/eschnitzler/EmpireCore/commit/5a6f391f4a9181c3f72e20d97ec579d3678be8f5))

- **movements**: MovementOwner names the legendary level as the other owner models do
  ([#469](https://github.com/eschnitzler/EmpireCore/pull/469),
  [`b390d1e`](https://github.com/eschnitzler/EmpireCore/commit/b390d1e5306049f014a7e82af612de16ca9331dc))

- **player**: A loot box opens with the common key's real id, and the boxes can be read on request
  ([#506](https://github.com/eschnitzler/EmpireCore/pull/506),
  [`2be89b6`](https://github.com/eschnitzler/EmpireCore/commit/2be89b629447bd3fc95ed27fd1848ff41156080a))

- **session**: A timed ban is waited out like a login cooldown
  ([#468](https://github.com/eschnitzler/EmpireCore/pull/468),
  [`996e373`](https://github.com/eschnitzler/EmpireCore/commit/996e373b368fdf30d175845ac16488ff188bf156))

### Features

- Ruin info, landmark progress, quest donations and server messages
  ([#493](https://github.com/eschnitzler/EmpireCore/pull/493),
  [`e9e6596`](https://github.com/eschnitzler/EmpireCore/commit/e9e6596e785fd4cb2d43849fe26c5012be752aeb))

- The ignore list and title selection ([#490](https://github.com/eschnitzler/EmpireCore/pull/490),
  [`3995ad6`](https://github.com/eschnitzler/EmpireCore/commit/3995ad6648700b75b32bf29fccbd79b181f2d89f))

- **alliance**: Add forum reads and posting controls
  ([#495](https://github.com/eschnitzler/EmpireCore/pull/495),
  [`6b98a79`](https://github.com/eschnitzler/EmpireCore/commit/6b98a7943ecdf97538a9f7a302d33d76cdcc386b))

- **alliance**: Add membership and recruitment workflows
  ([#496](https://github.com/eschnitzler/EmpireCore/pull/496),
  [`81a7263`](https://github.com/eschnitzler/EmpireCore/commit/81a7263f2a6832dd2026ad0cc1eb6a2dc9d0ff8b))

- **army**: A spy report's courtyard in the client's unit order
  ([#470](https://github.com/eschnitzler/EmpireCore/pull/470),
  [`580b3e6`](https://github.com/eschnitzler/EmpireCore/commit/580b3e6bb5da1692a5fd7e8492c0a47017069908))

- **army**: The stronghold, production queue order, recruitment mode and hospital flag
  ([#499](https://github.com/eschnitzler/EmpireCore/pull/499),
  [`cbd32c1`](https://github.com/eschnitzler/EmpireCore/commit/cbd32c105443ae706174e911cebd7b69156d7c07))

- **attack**: A robber baron camp's army from the game data, tools included
  ([#473](https://github.com/eschnitzler/EmpireCore/pull/473),
  [`a17e6a6`](https://github.com/eschnitzler/EmpireCore/commit/a17e6a6058b9ed0f05b642b84869e9967f8381cb))

- **castle**: Abandon a castle and cancel it
  ([#486](https://github.com/eschnitzler/EmpireCore/pull/486),
  [`f6f88f7`](https://github.com/eschnitzler/EmpireCore/commit/f6f88f74bea316021c07229ab42836603d87a822))

- **castle**: Add construction item inventory and actions
  ([#494](https://github.com/eschnitzler/EmpireCore/pull/494),
  [`9e0e468`](https://github.com/eschnitzler/EmpireCore/commit/9e0e468977c15f2f252c5543d27f03aea7954b44))

- **combat**: Fill the waves the client's per-wave checkboxes select
  ([#484](https://github.com/eschnitzler/EmpireCore/pull/484),
  [`a70bd4e`](https://github.com/eschnitzler/EmpireCore/commit/a70bd4ee2ef0479f33c93e26dd49fadfc3e21011))

- **commanders**: Sell equipment and gems, bind gems, auto-sell rules
  ([#503](https://github.com/eschnitzler/EmpireCore/pull/503),
  [`195f4cc`](https://github.com/eschnitzler/EmpireCore/commit/195f4cc157e63ef8238eee333f8c8887c688250d))

- **commanders**: Unlock and star-upgrade generals, and spin the generals hub
  ([#502](https://github.com/eschnitzler/EmpireCore/pull/502),
  [`8995c9b`](https://github.com/eschnitzler/EmpireCore/commit/8995c9b675d0abd7841ba2237a664a1a56988c71))

- **events**: Add event boards and performance reads
  ([#497](https://github.com/eschnitzler/EmpireCore/pull/497),
  [`244dce3`](https://github.com/eschnitzler/EmpireCore/commit/244dce349a18535059a41bc27d8c1f6e7ea2c90a))

- **events**: Read mobilisation and raid boss status
  ([#498](https://github.com/eschnitzler/EmpireCore/pull/498),
  [`84930b2`](https://github.com/eschnitzler/EmpireCore/commit/84930b2c2cdba05443728514886d11ee35584516))

- **gamedata**: The asset name the client draws a unit or tool by
  ([#485](https://github.com/eschnitzler/EmpireCore/pull/485),
  [`01914d8`](https://github.com/eschnitzler/EmpireCore/commit/01914d805b83158366f133ddd80c3534fdd7cabb))

- **player**: Open loot boxes ([#489](https://github.com/eschnitzler/EmpireCore/pull/489),
  [`50dc953`](https://github.com/eschnitzler/EmpireCore/commit/50dc9532c08ac52058b83573a7327445185d84e2))

- **player**: Spend and reset legend skill points
  ([#488](https://github.com/eschnitzler/EmpireCore/pull/488),
  [`b0caee8`](https://github.com/eschnitzler/EmpireCore/commit/b0caee83eaf11cc853f671edcc93407936e0fe9f))

- **spy**: A refused spy result carries the screen it read; owners say whether they are legends
  ([#469](https://github.com/eschnitzler/EmpireCore/pull/469),
  [`b390d1e`](https://github.com/eschnitzler/EmpireCore/commit/b390d1e5306049f014a7e82af612de16ca9331dc))

### Refactoring

- **api**: Resolve game data automatically
  ([#505](https://github.com/eschnitzler/EmpireCore/pull/505),
  [`492ef22`](https://github.com/eschnitzler/EmpireCore/commit/492ef22eb148ad58f36bddb6b60856648e98ae71))

- **attack**: Robber baron camp names say robber baron camp
  ([#473](https://github.com/eschnitzler/EmpireCore/pull/473),
  [`a17e6a6`](https://github.com/eschnitzler/EmpireCore/commit/a17e6a6058b9ed0f05b642b84869e9967f8381cb))

- **attack**: The fill's camp parameters say robber baron camp
  ([#491](https://github.com/eschnitzler/EmpireCore/pull/491),
  [`9488404`](https://github.com/eschnitzler/EmpireCore/commit/948840472f74c690d679a60eb0464444ef6e3c88))

### Testing

- **gamedata**: The campaign rewards test looks the event up by its typed id
  ([#506](https://github.com/eschnitzler/EmpireCore/pull/506),
  [`2be89b6`](https://github.com/eschnitzler/EmpireCore/commit/2be89b629447bd3fc95ed27fd1848ff41156080a))

- **gamedata**: Use the typed campaign event lookup
  ([#505](https://github.com/eschnitzler/EmpireCore/pull/505),
  [`492ef22`](https://github.com/eschnitzler/EmpireCore/commit/492ef22eb148ad58f36bddb6b60856648e98ae71))

### Breaking Changes

- **accounts**: Account.password and client.password are SecretStr, and EmpireConfig.password is
  SecretStr | None: read the value with get_secret_value(). Typed code builds an Account or
  EmpireConfig with password=SecretStr(...). accounts.json.template is now
  examples/accounts.json.template.

- **api**: Calculation and formatting helpers take optional game_data keyword overrides instead of
  positional dataset arguments. Reward readers accept game_data= rather than data.

- **army**: ProductionList.recruitment_mode is a RecruitmentMode instead of a plain int.

- **attack**: DungeonDefence.units_left, units_middle, units_right, units_keep, tools_left,
  tools_middle, tools_right and total_units() are gone; use SpyArmy.from_camp(row) and its total().
  DungeonDefence.lord_id is now commander, a DefaultLordDef. dungeon_defense reads the highest row
  for a victory count past it instead of None.

- **attack**: Fill_waves and fill_attack take robber_baron_camp_victories instead of camp_victories,
  and robber_baron_camp_kingdom instead of camp_kingdom_id.

- **attack**: SpyArmy.from_camp is now from_robber_baron_camp, AttackService.camp_army is
  robber_baron_camp_army, npc_camp_defense is robber_baron_camp_defense, camp_level is
  robber_baron_camp_level and camp_fortification_levels is robber_baron_camp_fortification_levels.

- **castle**: BuildingConstructionItems requires an explicit CIL/items collection instead of
  treating a missing container as an empty placement.

- **combat**: FillOptions.max_waves is gone; pass waves, a frozenset of 0-based wave indexes
  (max_waves=1 becomes waves=frozenset({0})).

- **movements**: MovementOwner.legend_level is renamed legendary_level.

- **session**: Login(retry=True) and the keep_session re-login no longer raise AccountBannedError or
  report it to on_session_lost for a ban the server named an end for; they wait until it ends, which
  can be an hour.


## v0.55.0 (2026-10-15)

### Bug Fixes

- **alliance**: Get_alliance_info raises for a reply without an alliance
  ([`ce78e58`](https://github.com/eschnitzler/EmpireCore/commit/ce78e5823ad6029de6df85898d2c57ef7a7fda85))

- **castle**: A castle id names one castle
  ([`92e1562`](https://github.com/eschnitzler/EmpireCore/commit/92e156214d0339bb401ed1c661fb92555c8aa4b9))

- **map**: A kingdom scan stops at the map's edge
  ([`8c2e2c1`](https://github.com/eschnitzler/EmpireCore/commit/8c2e2c1ca206c638b72912fbdc758de36f73e427))

- **map**: A scan's owner records are owners, as on MapArea
  ([`f9b790d`](https://github.com/eschnitzler/EmpireCore/commit/f9b790dc11e9aa90d647ff021f07e6699b8c35f3))

- **movements**: Movement.kingdom is a Kingdom, its types are enums
  ([`d0f791b`](https://github.com/eschnitzler/EmpireCore/commit/d0f791b6ccba2d24af829c67b629df4bec4410b2))

- **services**: A read that sends nothing is a noun, a get_* always sends
  ([`0a20ccc`](https://github.com/eschnitzler/EmpireCore/commit/0a20cccf4443c5f3cf280ca72eb0b2c3f6697777))

- **services**: A refused action raises CommandError
  ([`b613aba`](https://github.com/eschnitzler/EmpireCore/commit/b613abab23985fa66468247a1fb132d1a191e94c))

- **services**: A reply with one record returns the record
  ([`5849c67`](https://github.com/eschnitzler/EmpireCore/commit/5849c67f0735fdf395bd0e305c99b9cc3ae5eb55))

- **services**: The service reads of the login data are never None
  ([`1f1afae`](https://github.com/eschnitzler/EmpireCore/commit/1f1afae9f48d4103d1fb6b94e5f09235a0b196cd))

- **state**: Data every login brings is never None
  ([`f3c4cdb`](https://github.com/eschnitzler/EmpireCore/commit/f3c4cdb513dd99cb9159e484b7cd7d4f2e1b9ec1))

- **state**: The mailbox, help list and pushed rewards are stored in client.state
  ([`1784f58`](https://github.com/eschnitzler/EmpireCore/commit/1784f58a0815c7d5e625a27920cab32c6d1342ab))

### Documentation

- The ruby research is castle.start_research in the spend_rubies table
  ([`099a99d`](https://github.com/eschnitzler/EmpireCore/commit/099a99d755f49efb8a9c6ae8bc2850b3694412a3))

- **map**: The world module in the reference, MapSize from empire_core
  ([`7648ccc`](https://github.com/eschnitzler/EmpireCore/commit/7648ccc1a26d97d274148779326f7784d393d014))

### Features

- **attack**: Paced sends, a fill sent whole, a scanned target filled
  ([`db31922`](https://github.com/eschnitzler/EmpireCore/commit/db319225f4f9d3c90b422709766483ca82799902))

- **combat**: Fill with the client's tool-category filters too
  ([`82bda35`](https://github.com/eschnitzler/EmpireCore/commit/82bda35d814e4dcee9a3406058cef2da4f5f0b20))

- **commanders**: Which commanders are free to lead an attack
  ([`4359749`](https://github.com/eschnitzler/EmpireCore/commit/4359749d511e65c4f936e82e88b460b81a69fe39))

- **map**: Scan_around a position and distance_to a map item
  ([`6b0247b`](https://github.com/eschnitzler/EmpireCore/commit/6b0247b04af10df3da9c23476907801ccd268ab3))

- **services**: Every state read has a home on its game area
  ([`9327420`](https://github.com/eschnitzler/EmpireCore/commit/9327420e3178cec8426b07e836e2455711e1b24f))

### Refactoring

- **castle**: Research and the mercenary camp live on client.castle
  ([`cdd20f8`](https://github.com/eschnitzler/EmpireCore/commit/cdd20f80d3eeb08efd1866bf5a7496f05f1c3704))

- **commanders**: Generals live on client.commanders, legend skills on client.player
  ([`cdd92c4`](https://github.com/eschnitzler/EmpireCore/commit/cdd92c45407f13441d8406b417a86598ac14872b))

- **movements**: Support, troop, goods and kingdom sends live on client.movements
  ([`590d89a`](https://github.com/eschnitzler/EmpireCore/commit/590d89a0b9c7bc191ee1f3d89007ad57644be6d8))

- **services**: Timeout is the last keyword-only parameter
  ([`bd6acc0`](https://github.com/eschnitzler/EmpireCore/commit/bd6acc05208c7c65c531579f0b87ab8f79c70bfc))

### Testing

- Fakes that record and return are functions, not append-or lambdas
  ([`d842b10`](https://github.com/eschnitzler/EmpireCore/commit/d842b10ea456fcd7ffe0cbba05bf9d28612385c4))

### Breaking Changes

- **alliance**: Client.alliance.get_alliance_info returns AllianceInfo and raises PacketError for a
  reply without an alliance id, instead of returning AllianceInfo | None.

- **castle**: AmbiguousCastleError is removed; state castles, permanent_castles and Player.castles
  are keyed by castle id instead of (kingdom, id); a source position held in several kingdoms raises
  ValueError instead of AmbiguousCastleError.

- **castle**: Client.player.start_research, skip_research, list_missions, start_mission and
  collect_mission are client.castle.start_research, skip_research, list_missions, start_mission and
  collect_mission. ResearchInfoResponse, StartResearchRequest, StartResearchResponse,
  SkipResearchRequest, SkipResearchResponse, MercenaryMission, MercenaryMissionsResponse and
  MercenaryPackageRequest are imported from empire_core.castle (or empire_core.protocol.models, as
  before), no longer from empire_core.player; empire_core.player.models.research is removed, and
  empire_core.player.models.economy keeps only the loot boxes.

- **commanders**: Client.skills is removed, and SkillsService with it. client.skills.get_generals
  and assign_general are client.commanders.get_generals and assign_general;
  client.skills.set_abilities, unlock_skill, reset_skills and add_xp are
  client.commanders.set_general_abilities, unlock_general_skill, reset_general_skills and
  add_general_xp. client.skills.get_skills and on_skill_list are client.player.get_skills and
  on_skill_list.

- **map**: MapScanner.MAX_COORD is gone. scan_chunks skips chunks off the kingdom's map, and a scan
  raises StateNotLoadedError on a client whose connection has not brought the server info.

- **map**: ScanResult.objects is ScanResult.owners.

- **movements**: Client.castle.send_resources, get_market_info, send_support, send_troops,
  get_travel_info, transfer_units_to_kingdom, transfer_goods_to_kingdom and
  skip_kingdom_transfer_time are client.movements.send_resources and so on. Their models
  (CreateMarketMovementRequest, CreateMarketMovementResponse, MarketCastle, MarketInfoRequest,
  MarketInfoResponse, GetTravelInfoRequest, GetTravelInfoResponse, SendSupportRequest,
  SendSupportResponse, SendTroopsRequest, SendTroopsResponse, TravelTargetArea, TravelUnits,
  KingdomGoodsTransferRequest, KingdomGoodsTransferResponse, KingdomUnitTransferRequest,
  KingdomUnitTransferResponse, MinuteSkipKingdomTransferRequest, MinuteSkipKingdomTransferResponse)
  are imported from empire_core.movements (or empire_core.protocol.models, as before), no longer
  from empire_core.castle; empire_core.castle.models.market, support and transfers are
  empire_core.movements.models.market, support and transfers.

- **movements**: Movement.kingdom_id is renamed kingdom and typed Kingdom; Movement.target_type_enum
  and Movement.movement_type_enum are removed, as target_type and movement_type are now the enum
  members themselves.

- **services**: Client.alliance.get_alliance_info returns AllianceInfo | None (was
  GetAllianceInfoResponse; read .alliance before). client.commanders.rename and
  client.skills.assign_general return CommanderRoster (was the reply; read .commander_roster
  before). client.skills.get_generals returns list[OwnedGeneral] (was GetGeneralsResponse;
  .skill_ids(general_id) is gone, look the general up in the list). client.messages.archive returns
  None.

- **services**: Client.castle.get_horses(castle_id) is client.castle.horses(castle_id).
  client.events.get_league_id is client.events.league_id. client.events.get_running_score_events()
  is the property client.events.running_score_events. client.movements.get_incoming_attacks(),
  get_incoming_movements() and get_outgoing_movements() are the properties incoming_attacks,
  incoming_movements and outgoing_movements. client.events.get_active_event_ids() is removed; use
  list(client.state.get_events()). client.state.get_castle_horse_ids is removed; read
  client.state.get_permanent_castle(castle_id).horse_ids.

- **services**: Every service action that returned bool now returns None and raises CommandError
  when the server refuses it, instead of returning False: army (dismiss_units, produce_units,
  cancel_production, double_production_slot, heal_units, heal_all, cancel_heal, skip_heal,
  dismiss_wounded, dismiss_wounded_units), castle (select, rename, build, upgrade_building,
  move_building, sell_decoration, destroy_building, finish_construction, skip_construction_time,
  upgrade_defense, repair_building, repair_all, buy_expansion, open_treasure_chest, collect_mine,
  collect_resource_cart, send_resources, send_support, send_troops, transfer_units_to_kingdom,
  transfer_goods_to_kingdom, skip_kingdom_transfer_time), commanders (equip, unequip, set_abilities,
  unlock_skill, reset_skills, add_xp), player (start_research, skip_research, start_mission,
  collect_mission), rewards (collect_startup_bonus, collect_lost_and_found,
  collect_patch_note_rewards), alliance (invite, answer_application, leave, send_newsletter,
  request_build_help, request_repair_help, request_recruit_help, request_heal_help,
  delete_bookmark), attack (send_attack, save_preset, rename_preset) and spy.forward_report. Replace
  `if not client.castle.select(...)` with `try: ... except CommandError`. A refusal is no longer
  logged. BaseService.execute returns None and loses raise_on; CommanderService.premium_send returns
  None and its send callback is Callable[[], None]. alliance.leave empties help_requests whenever
  the server accepts.

- **services**: These properties raise StateNotLoadedError before a login, where they returned None.

- **services**: Timeout can no longer be passed positionally to any service method (120 of them,
  BaseService.send, request and execute included); pass timeout=. client.map.scan_kingdom and
  scan_chunks, and MapScanner.scan_kingdom and scan_chunks, take only kingdom (and chunks) and
  item_types positionally; request_timeout, chunk_delay, include_unowned_types and timeout are
  keyword-only.

- **state**: Client.alliance.cached_members is removed, and get_member(player_id, no_cache=False) is
  now get_member(alliance_id, player_id, timeout=5.0), which always sends ain. A gbd with a non-zero
  status no longer updates the state.

- **state**: Login() raises EmpireTimeoutError when the gbd does not arrive, where it logged a
  warning. The accessors above, spy.total_spies, spy.available_spies and alliance.local_alliance_id
  raise StateNotLoadedError before a login and while a dropped session waits for the next one, where
  they returned None.


## v0.54.0 (2026-10-12)

### Bug Fixes

- **accounts**: Empire_core.accounts names the module
  ([`e791ea2`](https://github.com/eschnitzler/EmpireCore/commit/e791ea20963c90df1f3454698259438d266baaed))

- **gamedata**: One source for the loaded game data
  ([`eda0f08`](https://github.com/eschnitzler/EmpireCore/commit/eda0f0875764e0c0e7783b07debc787e417425e3))

- **services**: One spend_rubies consent for every call that can spend rubies
  ([`d6ce8be`](https://github.com/eschnitzler/EmpireCore/commit/d6ce8be523afdb3b54beadafeaeffff4d6e76d56))

### Documentation

- Check for None and read typed fields in the examples
  ([`dc84806`](https://github.com/eschnitzler/EmpireCore/commit/dc8480659ba040be4d8a6c3982ace6c5d87c1d89))

### Features

- One import home per enum and one object per public name
  ([`124c230`](https://github.com/eschnitzler/EmpireCore/commit/124c23067f0f3ae7b5dc4cc3a1fa42a3402d5617))

- **events**: Get_event is typed per event
  ([`2bdf32f`](https://github.com/eschnitzler/EmpireCore/commit/2bdf32fc7e3e28742b0ed2164115e3aa805dc281))

- **gamedata**: Load the game data on first use
  ([`f90ae39`](https://github.com/eschnitzler/EmpireCore/commit/f90ae39443ad8da58d21719c76fa97d8e6299f52))

- **protocol**: Models take their field names under every type checker
  ([`713266c`](https://github.com/eschnitzler/EmpireCore/commit/713266c88e66fca923e2c9290586942a9f8d33de))

- **utils**: Event registration returns the callback
  ([`492aa8b`](https://github.com/eschnitzler/EmpireCore/commit/492aa8be6d19886e1de830a1587bd0ddb120768f))

### Refactoring

- **protocol**: Declare each wire key once, on one model base
  ([`e5c6b58`](https://github.com/eschnitzler/EmpireCore/commit/e5c6b58e1d66b4d303cfcba7f188e7153d5921a5))

### Breaking Changes

- Empire_core.commanders.General (the owned general model, GetGeneralsResponse.generals) is renamed
  OwnedGeneral; the name General is now only the generated id enum (empire_core.gamedata,
  empire_core.enums). empire_core.Building, empire_core.state.Building and Castle.buildings are
  removed: they were never filled; read a castle's buildings from client.castle.join. GGEError,
  VersionCheckStatus, TargetRead and EffectTemplate are defined in empire_core.enums; import them
  from a public path (empire_core.enums, or protocol, exceptions, combat and gamedata as before)
  instead of their old private modules.

- **accounts**: The shared registry is empire_core.account_registry (also
  empire_core.accounts.account_registry); empire_core.accounts is the module. Replace `from
  empire_core import accounts` with `from empire_core import account_registry`.

- **gamedata**: AllianceChronicleEntry.describe() on a daimyo contract entry without game_data no
  longer raises ValueError: it loads the game data, and raises GameDataNotLoadedError when that
  fails. Catch GameDataNotLoadedError instead of ValueError.

- **protocol**: Building a model by wire key (`AttackWave(L=...)`) is now a type error under pyright
  and Pylance too (mypy already rejected it); it still works at runtime. Build by field name
  (`AttackWave(left=...)`) or parse with `model_validate`. `FieldInfo.alias` is None for every wire
  field; read `serialization_alias` (or `validation_alias`) for the wire key.

- **services**: Pay_with_rubies is renamed spend_rubies on army.produce_units and castle.build,
  upgrade_building, upgrade_defense and repair_building; in produce_units it is now keyword-only,
  with private_offer_id and timeout. castle.upgrade_building, upgrade_defense and
  finish_construction take castle_id first, (castle_id, object_id, *, ...), and join that castle
  (jca) on every call, which makes it the session's active castle. castle.finish_construction loses
  free_skip: it sends the free finish when the time left it works out is 240 s or less, and
  otherwise, or when the castle, the object, its building or upgrade target, the player level or the
  state does not let it work the time out (a repair or tear-down), needs spend_rubies=True; it needs
  client.load_game_data(). BuildingRow.construction_seconds_left is renamed
  construction_completed_seconds, the seconds done, as the client reads it. These now raise
  ValueError before sending unless spend_rubies=True: army.double_production_slot, army.skip_heal
  and castle.repair_all always; army.heal_all for a ruby_cost above 0; army.heal_units and
  army.produce_units for a unit priced in rubies (or not in the game data); castle.build for a
  building priced in rubies; castle.upgrade_building and upgrade_defense when the next level is
  priced in rubies at your level, or the object or its next level is not known; castle.buy_expansion
  for ExpansionType.PREMIUM; castle.rename unless is_initial_name or a premium account runs;
  alliance.donate when rubies are donated; castle.send_resources, send_support, send_troops,
  attack.send_attack and spy.send_spy_mission, send_instant_spy, execute_instant_spy and
  send_sabotage for a horse priced in rubies without feathers or any slowdown. Pricing a unit,
  building or horse needs client.load_game_data() or raises GameDataNotLoadedError. timeout is
  keyword-only on double_production_slot, heal_units, heal_all, skip_heal, repair_all, buy_expansion
  and donate. Pass spend_rubies=True where spending is meant.


## v0.53.0 (2026-10-12)

### Bug Fixes

- **client**: Retry a version refusal when logging in with the live version
  ([`730a45c`](https://github.com/eschnitzler/EmpireCore/commit/730a45c423fa954eb009dafcb086806c04ae1f99))

- **config**: Log in with the live client's version
  ([`1e1c5e2`](https://github.com/eschnitzler/EmpireCore/commit/1e1c5e282ed5c1af8ba8bb844f061001a05f09b2))

- **map**: Pace map area reads under the server's tile budget
  ([`9658217`](https://github.com/eschnitzler/EmpireCore/commit/9658217e839ea198b58a4a999b3be5d6570aef9e))

- **map**: Pace map reads at 25,000 tiles a second
  ([`6346d56`](https://github.com/eschnitzler/EmpireCore/commit/6346d56efc526c376879ee2c7c778e88879cf952))

### Features

- **gamedata**: Regenerate ids for items v787.03
  ([`d920b3d`](https://github.com/eschnitzler/EmpireCore/commit/d920b3d27a7a35a52b57624a864b827cda988c4d))

### Testing

- **client**: Stub the live version fetch with a function mypy accepts
  ([`9a8b30e`](https://github.com/eschnitzler/EmpireCore/commit/9a8b30eeca9823936e6a368bbcd150128eed527f))

- **map**: Stub the pacer wait with a function mypy accepts
  ([`875309c`](https://github.com/eschnitzler/EmpireCore/commit/875309c1fbb71dc26ac8cf84f9bba6388dbb1c92))

### Breaking Changes

- **config**: EmpireConfig.client_version defaults to None instead of "1.169.11", and the
  EmpireConfig.build_number property is removed; use empire_core.config.build_number(version).


## v0.52.0 (2026-10-12)

### Bug Fixes

- **accounts**: Say why no account could be leased
  ([#438](https://github.com/eschnitzler/EmpireCore/pull/438),
  [`5d588e5`](https://github.com/eschnitzler/EmpireCore/commit/5d588e5500227b575125414abe6ad848522eaac8))

### Breaking Changes

- **accounts**: AccountRegistry.load raises FileNotFoundError for a missing explicit file_path and
  ValueError for a file that is not a JSON list, where it logged and loaded nothing; pass no
  file_path to make the file optional. The file_path default is None (meaning accounts.json in the
  current directory, if present) instead of "accounts.json".


## v0.51.2 (2026-10-11)

### Bug Fixes

- **accounts**: Log in to an account's world on that world's server
  ([#436](https://github.com/eschnitzler/EmpireCore/pull/436),
  [`c3368a1`](https://github.com/eschnitzler/EmpireCore/commit/c3368a19a727d1c4ade6db931395159fa7be7443))


## v0.51.1 (2026-10-09)

### Bug Fixes

- **accounts**: Read accounts.json as UTF-8 on every platform
  ([#398](https://github.com/eschnitzler/EmpireCore/pull/398),
  [`9921b30`](https://github.com/eschnitzler/EmpireCore/commit/9921b30994ffb825e8892cb47209aae378a37164))


## v0.51.0 (2026-10-09)

### Bug Fixes

- **castle**: Check the minute skip before skip_construction_time sends it
  ([`b54f9c3`](https://github.com/eschnitzler/EmpireCore/commit/b54f9c317fecf8f36f512f0718e94f8cd9ee1533))

### Features

- **alliance**: Type a chronicle entry's values by action and write its line
  ([`5489ed0`](https://github.com/eschnitzler/EmpireCore/commit/5489ed0b750e5979a3f5dbdb772dbed782c1e786))

- **castle**: Ask for the travel pre-calculation before sending troops
  ([`b22c550`](https://github.com/eschnitzler/EmpireCore/commit/b22c550665e8c959128fc82450bb0bd4bd12fbc4))

- **castle**: Transfer goods to another kingdom, and minute-skip a transfer
  ([`3a19228`](https://github.com/eschnitzler/EmpireCore/commit/3a19228618f04bbd6a460839536ed66f85c56046))

- **player**: List, start and collect mercenary camp missions
  ([`adfbcd7`](https://github.com/eschnitzler/EmpireCore/commit/adfbcd70c6198fb55b23388ffc90bd462d3ceea2))

- **player**: Start research and skip it with a minute skip
  ([`cfeed56`](https://github.com/eschnitzler/EmpireCore/commit/cfeed56ded05309936bfdb84730a72c6f8f4ad62))

- **state**: Apply every grc block to its castle's resources
  ([`f41f51b`](https://github.com/eschnitzler/EmpireCore/commit/f41f51bc51284e9f81ac19055b755ab52ba064fb))

### Testing

- Drop an account name from two login bonus fixtures
  ([`bea44a6`](https://github.com/eschnitzler/EmpireCore/commit/bea44a61ebfe0c4d3a64ee8ebd638e486158d127))

### Breaking Changes

- **castle**: Client.castle.skip_construction_time raises ValueError for a currency that is no
  minute skip, or a minute skip you hold none of, where it sent msb before; pass a Currency.SKIP_*
  you hold.


## v0.50.0 (2026-10-08)

### Bug Fixes

- **alliance,commanders,attack**: Read the crest colours and skill ids as the client does
  ([`c2d1ac5`](https://github.com/eschnitzler/EmpireCore/commit/c2d1ac5841350ff687bea9916ffdf98cd200d973))

- **gamedata,castle**: Read short slot pairs, text tool ids and a constructed slot list as the
  client does
  ([`8a63979`](https://github.com/eschnitzler/EmpireCore/commit/8a639792c9137e581bb2bcf65dd2f450479c95fc))

- **gamedata,movements**: Name gem and crest layout collectables, merge as the client merges, guard
  the cache
  ([`b38ce85`](https://github.com/eschnitzler/EmpireCore/commit/b38ce857f1f001ac07991e8188c8cc249ddc573a))

- **map**: Collect main castles in every kingdom by default
  ([`1de62ff`](https://github.com/eschnitzler/EmpireCore/commit/1de62ff41bf6fda477e8dc9b9eb1279e249e8829))

- **protocol**: Say when an id array has entries that are not ids
  ([`4ae50e4`](https://github.com/eschnitzler/EmpireCore/commit/4ae50e482c2a98cfb429a023253b9f19322de69a))

- **scripts**: Generate a new id table from a clean package
  ([`0b96310`](https://github.com/eschnitzler/EmpireCore/commit/0b96310e4b5b0a442fe509ebbe3a7b3934981ed9))

### Features

- **army**: Build a flank and a preset from units and tools by amount
  ([`f17cb09`](https://github.com/eschnitzler/EmpireCore/commit/f17cb098091133839fb92d97a97be45db3c745e0))

- **army**: Type army slots and inventories as units and tools
  ([`c148f48`](https://github.com/eschnitzler/EmpireCore/commit/c148f48febd4095d893e1ee8b089f095912160a4))

- **castle**: Type castle inventories, movement armies and spy armies
  ([`5327342`](https://github.com/eschnitzler/EmpireCore/commit/5327342c8a58d1bbbf0d52e7b1d7801e98411f6e))

- **events,gamedata**: A campaign's and a title's rewards as collectables
  ([`cf405e4`](https://github.com/eschnitzler/EmpireCore/commit/cf405e4b37a2e4e686e5698259f715f7a8eef786))

- **gamedata**: Enums for the tables the game names by text
  ([`7cf8eca`](https://github.com/eschnitzler/EmpireCore/commit/7cf8eca23a8f143593dc613fc5dfd88f4d179194))

- **gamedata**: Key every id-enum table by its enum
  ([`5f77fbe`](https://github.com/eschnitzler/EmpireCore/commit/5f77fbec0aca0ab3c70f3a8145cd2ccf83fe0235))

- **gamedata**: Name currencies and researches from the game's texts
  ([`3568a9f`](https://github.com/eschnitzler/EmpireCore/commit/3568a9f6d6cd20005032a56df09ed118bb325526))

- **gamedata**: Parse effects columns into typed effect values
  ([`c50f619`](https://github.com/eschnitzler/EmpireCore/commit/c50f619845e99c2a167d7adc3baf91bc6ffc23fe))

- **gamedata**: Read the rewards table into collectables
  ([`5912f24`](https://github.com/eschnitzler/EmpireCore/commit/5912f2435a72ae06165ec65e0c017d47590eeef0))

- **gamedata**: Type the fixed text columns as enums
  ([`e988705`](https://github.com/eschnitzler/EmpireCore/commit/e988705d62374b0e94aa2d6b83a35b363871c773))

- **gamedata**: Type the ids game-data rows reference
  ([`09a6d4a`](https://github.com/eschnitzler/EmpireCore/commit/09a6d4ab0ed6c5b2986c64dae41d5f2de79e9bd2))

- **gamedata**: Type the tables the id enums name
  ([`6337193`](https://github.com/eschnitzler/EmpireCore/commit/6337193d656de04a51c5853a54e822787e5c8924))

- **map,ranking**: Type the battle ground connections and the highscore rows
  ([`5d6de8c`](https://github.com/eschnitzler/EmpireCore/commit/5d6de8c9d7f355a7d3c26858397c3506b2840121))

- **messages**: Type a message's type as MessageType
  ([`f83665c`](https://github.com/eschnitzler/EmpireCore/commit/f83665cc3a3b6b24227a5cd46e40d7f70a0a3c4d))

- **messages,commanders,player**: Type the advisor, premium and title codes and the small rows
  ([`5716903`](https://github.com/eschnitzler/EmpireCore/commit/5716903f823c0090144c267cfb6ce996e4064713))

- **models**: Name the title, gem, sceat skill and horse ids the enums now cover
  ([`73e88c2`](https://github.com/eschnitzler/EmpireCore/commit/73e88c22c25a994d21f2a11621cc930d83c58ff4))

- **models**: Read goods, loot and currency rows as collectables
  ([`92ddacc`](https://github.com/eschnitzler/EmpireCore/commit/92ddacc37989ecff1ecae5ab3838af11fc6c5e20))

- **models**: Type the id lists the generated enums now name
  ([`65cb9ba`](https://github.com/eschnitzler/EmpireCore/commit/65cb9baaa9ff33624d6c7575e3b06a6a8334e821))

- **movements**: Read a movement's area rows as map rows and type its advisor and auto-skip
  ([`a6401dc`](https://github.com/eschnitzler/EmpireCore/commit/a6401dc0c2e6dc2b70643d625122d65ba8546366))

- **texts**: Display names and effect descriptions from the game's texts
  ([`6da3aa1`](https://github.com/eschnitzler/EmpireCore/commit/6da3aa19ddd159b7b183639bd3b0404efeaaf3b4))

- **texts**: Fill a text's arguments as the castle client does
  ([`2cae7b9`](https://github.com/eschnitzler/EmpireCore/commit/2cae7b993f096e2412aeff8efa9a9bb839dc559d))

- **texts**: One loader for the game's language file
  ([`c25ee9d`](https://github.com/eschnitzler/EmpireCore/commit/c25ee9daebe6ba5f8b73a7a0bfc7a9dfe8f88e87))

### Performance Improvements

- **gamedata**: Read the typed tables lazily
  ([`ecb6867`](https://github.com/eschnitzler/EmpireCore/commit/ecb68676b7835fe6695d9bee87facea60a4b8fce))

### Testing

- **commanders**: Give the gie fixture real general skill ids
  ([`3d26fb2`](https://github.com/eschnitzler/EmpireCore/commit/3d26fb265ce28f67e448db49685530d022a0d0d6))

### Breaking Changes

- **alliance,commanders,attack**: CrestLayout.colors is renamed color_ids and is a tuple of
  AllianceCrestColor (or the int sent) or None, not the list as sent. protocol.base.int_entries
  takes the keyword-only warn (a logger) and what (the entries' name, for its warning) since
  83de959f, whose message had no footer for it: call int_entries(value, warn=logger, what="...").

- **army**: WaveFlank.units/tools, PresetArmy.*_units/*_tools, CreateAttackRequest.yard_wave,
  FilledAttack.yard, fill_yard_wave(), the defense slot fields (WallSection, KeepDefense,
  MoatDefense and the dfk/dfw/dfm requests) and SendSupportRequest/SendTroopsRequest/
  KingdomUnitTransferRequest.units are tuples of WodAmount, not [[wod_id, amount]] lists; build them
  with WodAmount.slots({...}) or WodAmount(item, amount), and an empty slot is EMPTY_SLOT
  (WodAmount(None, 0)), not [-1, 0]. PresetArmy.support_tools and CreateAttackRequest.support_tools
  hold None for an empty slot, not -1 (PresetArmy's default is (None, None, None)).
  CreateAttackRequest. collector_booster and send_attack(collector_booster=) are {CurrencyId:
  amount}, not [[currency_id, amount]]. send_attack( yard_wave=),
  send_support/send_troops/transfer_units_to_kingdom(units=) take a mapping such as {Unit.SWORDMAN:
  100} or WodAmount pairs, not [[wod_id, amount]] lists; wave_limit_violations(yard=) takes
  WodAmount pairs. protocol.UnitCount is removed: army.get_units() returns {Unit or Tool: amount},
  and GetUnitsResponse.get_inventory/ get_in_production/get_stronghold/get_hospital are removed,
  read .units/.in_production/.stronghold/.hospital instead. wod_amount_pairs moved from
  empire_core.army to empire_core.gamedata. The gui inventories, GetDefenseResponse.inventory(),
  Castle.units and Movement.units are keyed by Unit/Tool members (IntEnums, so an int id still looks
  them up); UnitsReceived.wod_id is a Unit/Tool member; Player.beginner_protection is keyed by
  Kingdom; GameData.fortifications is keyed by Building. LenientEnum.enum is replaced by
  LenientEnum.enums.

- **castle**: DetailedCastleInfo.raw_units, raw_stronghold_units, raw_hospital_units and
  raw_travelling_units are removed; units, stronghold_units, hospital_units and travelling_units are
  now fields, {Unit or Tool: amount}, and an id sent twice adds up. MovementArmy.left/
  middle/right/courtyard and MovementWrapper.travel_units are {Unit or Tool: amount}, not [[wod_id,
  amount]] lists. MovementWrapper. support_tools holds None for an empty slot;
  Movement.support_tool_ids is renamed Movement.support_tools, of the same type. AttackInfoResponse.
  spy_data and spy_army() are replaced by the field spy_army, and SpyReportResponse.spy_data and
  army() by the field army, each a SpyArmy or None. GetSupportDefenseResponse.defense_positions is a
  SpyArmy or None; get_total_defenders() and get_units_by_position() are removed, use
  defense_positions.total() and .sections(). SpyArmy is a pydantic model: SpyArmy.from_spy_data(S)
  is SpyArmy.model_validate(S), its positions are tuples of WodAmount, and army.UnitStack is removed
  (.wod_id/.count are WodAmount's .item/.amount). CastleUnitUnlocks.
  unlocked_unit_ids/locked_unit_ids are renamed unlocked_units/ locked_units, tuples of Unit or
  Tool. GetDefenseResponse.range_priority/ melee_priority are tuples of Unit. BuildingRow.raw_data
  is removed. ConstructionList.object_ids is replaced by slots, a tuple of ConstructionSlot
  (position, object_id, is_waiting, is_free, is_locked).

- **gamedata**: CampaignEvent.reward_ids is tuple[RewardId, ...] and TitleDef.reward_id is a
  RewardId (both still ints at runtime); look their collectables up with GameData.reward_list. The
  game data cache format changed: existing caches are re-parsed once. Table() takes a context.

- **gamedata**: EffectDef.raw_area_type_ids, raw_space_ids and raw_raid_boss_ids,
  EquipmentEffectDef.raw_item_group_ids and ToolStats.raw_slot_types are removed: read
  area_type_ids, space_ids, raid_boss_ids, item_group_ids and slot_types, now tuple fields of enum
  members (slot types of ints). EffectDef.effect_type_id, RelicEffectDef.effect_id,
  EquipmentEffectDef.effect_id and wearer_id, DefaultLordDef.wearer_id, GeneralSkillDef.general_id,
  DungeonDefence.kingdom_id, LeagueBracketDef.event_id and FortificationDef.wod_id hold enum members
  (ints) instead of plain ints.

- **gamedata**: GameData.buildings, researches, events, loot_boxes, loot_box_types,
  equipment_groups, difficulty_types, quests, daily_quests, titles and scaling_camps are read-only
  Table mappings (exported from empire_core.gamedata) instead of dicts, and are no longer GameData
  fields: GameData(buildings=...) and item assignment are gone; build a GameData with
  GameData.parse. Reading is unchanged (table[id], .get(), in, .items(), len()).

- **gamedata**: GameData.gems, GameData.sceat_skills and GameData.horses are read-only Table
  mappings keyed by Gem, SceatSkill and Horse instead of dict[int, ...] fields: GameData(gems=...)
  and item assignment are gone, build with GameData.parse. GameData.titles is keyed by Title.
  GemDef.gem_id, SceatSkillDef.skill_id, HorseStats.wod_id, TitleDef.title_id and previous_title_id
  and BuildingDef.sceat_skill_id hold the enum member (an int) instead of a plain int. The cache
  file moves these tables under "table_rows".

- **gamedata**: GameData.record(), GameData.records(), IdRecord,
  empire_core.gamedata.data.rows_by_id and ROW_TABLES are removed; index the table with the member
  instead (game_data.units[Unit.MEAD_RANGER_L6], game_data.buildings[Building.KEEP_L1]), a
  comprehension for several. GameData.buildings, researches, events, loot_boxes, loot_box_types,
  equipment_groups, difficulty_types, quests, daily_quests and titles hold BuildingDef, ResearchDef,
  EventDef, LootBoxDef, LootBoxTypeDef, EquipmentGroupDef, DifficultyTypeDef, QuestDef,
  DailyQuestDef and TitleDef instead of raw dicts: read fields (row.raw_effects,
  row.previous_title_id) instead of row.get("effects"). GameData.raw("eventAutoScalingCamps") and
  RAW_TABLES no longer have that table; use GameData.scaling_camps.

- **gamedata**: GameData.units, tools, effects, effect_types, construction_items, global_effects,
  general_skills, legend_skills, generals, general_abilities, currencies and raid_bosses are
  read-only Table mappings keyed by their id enum instead of dict[int, ...] fields:
  GameData(units=...) and item assignment are gone, build with GameData.parse. UnitStats.wod_id,
  ToolStats.wod_id, EffectDef.effect_id, EffectTypeDef.effect_type_id,
  ConstructionItemDef.construction_item_id, GlobalEffectDef.global_effect_id,
  GeneralSkillDef.skill_id, LegendSkillDef.skill_id, GeneralDef.general_id,
  GeneralAbilityDef.ability_id, CurrencyDef.currency_id and RaidBossDef.raid_boss_id hold the enum
  member (an int) instead of a plain int. The cache file moves these tables under "table_rows".

- **gamedata**: GameData.units_by_role(role) takes a UnitRole (UnitRole.MELEE, UnitRole.RANGED)
  instead of a str. UnitStats.role, ToolStats.category and tool_category, BuildingDef.group and
  building_ground_type, QuestCondition.condition_type, TitleDef.title_system and display_type,
  EffectDef.player_relation and RelicEffectDef.relic_effect_type now hold their enum's member (a str
  subclass, so == "melee" still holds), or the plain text for a value the enum lacks; compare
  against the members.

- **gamedata**: Raw_effects is removed from ToolStats, EffectSpecRow (ConstructionItemDef,
  AllianceBuffDef, GlobalEffectDef, SceatSkillDef, GeneralSkillDef, GemDef), EquipmentSetDef,
  DefaultLordDef, BuildingDef, ResearchDef and TitleDef, and BuildingDef.raw_area_specific_effects
  is now area_specific_effects: read row.effects, a tuple of EffectValue (EquipmentEffectValue for
  equipment sets and default commanders). EquipmentSetDef and DefaultLordDef now derive from
  EquipmentEffectSpecRow instead of EffectSpecRow. empire_core.combat.parse_effect_spec(spec) is
  removed; use effect_value_bonuses(row.effects).

- **gamedata**: SCEItem is removed; use the generated Currency (from empire_core.gamedata), same
  values and names, except: FEATHERS -> FAST_TRAVEL_FEATHERS, SKIP_1_MIN -> SKIP_1_MINUTE,
  SKIP_5_MIN -> SKIP_5_MINUTES, SKIP_10_MIN -> SKIP_10_MINUTES, SKIP_30_MIN -> SKIP_30_MINUTES,
  SKIP_1_HR -> SKIP_1_HOUR, SKIP_5_HRS -> SKIP_5_HOURS, SKIP_24_HRS -> SKIP_24_HOURS, SCEATS ->
  SCEAT, CONSTRUCTION_TOKENS -> CONSTRUCTION_TOKEN, UPGRADE_TOKENS -> UPGRADE_TOKEN, RELIC_SHARDS ->
  RELIC_SPLINTERS, ALLIANCE_COINS -> ALLIANCE_COIN, RIFT_COINS -> RIFT_COIN, PASSAGE_TOKENS ->
  CASTLE_PASSAGE_TOKEN, BUILD_BOOSTER_RARE -> RARE_BUILD_ITEM_BOOSTER, BUILD_BOOSTER_EPIC ->
  EPIC_BUILD_ITEM_BOOSTER, BUILD_BOOSTER_LEGENDARY -> LEGENDARY_BUILD_ITEM_BOOSTER,
  GENERAL_SKILL_RESET -> GENERALS_SKILL_RESET_TOKEN, GENERAL_XP_5K -> GENERALS_XP_5000,
  GENERAL_XP_10K -> GENERALS_XP_10000, GENERAL_XP_15K -> GENERALS_XP_15000, OFFERING_LUDWIG ->
  OFFERING_TO_LUDWIG, OFFERING_ULRICH -> OFFERING_TO_ULRICH, OFFERING_BEATRICE ->
  OFFERING_TO_BEATRICE, OFFERING_SASAKI -> SASAKIS_OFFERING_TO_BEATRICE, OFFERING_TIZI ->
  TIZIS_OFFERING_TO_ULRICH, OFFERING_HASAN -> HASANS_OFFERING_TO_LUDWIG, OFFERING_DIANA ->
  DIANAS_OFFERING_TO_ULRICH, OFFERING_ASHIRA -> ASHIRAS_OFFERING_TO_ULRICH, OFFERING_KAELRITH ->
  KAELRITHS_OFFERING_TO_BEATRICE, OFFERING_BARIN -> BARINS_OFFERING_TO_ULRICH, OFFERING_EDRIC ->
  EDRICS_OFFERING_TO_LUDWIG, SHARD_TORIL -> TORILS_GENERAL_SHARD, SHARD_LEO -> LEOS_GENERAL_SHARD,
  SHARD_ALYSSA -> ALYSSAS_GENERAL_SHARD, SHARD_HORATIO -> HORATIOS_GENERAL_SHARD, SHARD_SASAKI ->
  SASAKIS_GENERAL_SHARD, SHARD_DIANA -> DIANAS_GENERAL_SHARD, SHARD_TOM -> TOMS_GENERAL_SHARD,
  SHARD_TIZI -> TIZIS_GENERAL_SHARD, SHARD_HASAN -> HASANS_GENERAL_SHARD, SHARD_GARRIK ->
  GARRIKS_GENERAL_SHARD, SHARD_KAELRITH -> KAELRITHS_GENERAL_SHARD. BREAKING CHANGE:
  TimeSkipBuildingRequest.minute_skip, MinuteSkipDungeonRequest.minute_skip and
  castle.skip_construction_time(minute_skip) take a Currency (a key str still works);
  Player.special_currencies and state.get_special_currencies() are keyed by Currency, a key the enum
  lacks kept as its str. BREAKING CHANGE: Currency and CurrencyId members are renamed from the
  server key to the game's English name (values unchanged): AC -> ALLIANCE_COIN, ACO ->
  ANNIVERSARY_TABLETS, AFT -> ADVISOR_CONTRACT, AIN -> ALLIANCE_INFLUENCE, APT -> APPRENTICE_TOKENS,
  AS -> ALLIANCE_STATUETTES, AST -> ASHIRAS_OFFERING_TO_ULRICH, BA -> PARTY_BALLOONS, BAB ->
  BALLOON_BOOSTER, BAT -> BARON_ADVISOR_TOKEN, BC1 -> RARE_BUILD_ITEM_BOOSTER, BC2 ->
  EPIC_BUILD_ITEM_BOOSTER, BC3 -> LEGENDARY_BUILD_ITEM_BOOSTER, BD -> BASTION_DOUBLOON, BE -> BEADS,
  BEB -> BEAD_BOOSTER, BEE -> BEES, BERAT -> CHRONICLERS_TOKEN, BRN -> BARINS_OFFERING_TO_ULRICH,
  BTO -> COPPER_PIECES, BUB -> BUSY_BEES, CC -> FROZEN_CARROT, CMBK -> COMMON_MYSTERY_KEY, CMK ->
  CARNIVAL_MASK, CO1 -> SCREWS, CO2 -> BLACK_POWDER, CO3 -> SAW, CO4 -> DRILL, CO5 -> CROWBAR, CO6
  -> LEATHER_STRIPS, CO7 -> CHAINS, CO8 -> METAL_PLATES, CPT -> CASTLE_PASSAGE_TOKEN, DAT ->
  DIANAS_OFFERING_TO_ULRICH, DC -> DRAGON_CHARMS, DD -> DECORATION_DUST, DDP -> DUTY_POINTS, DG ->
  DRAGON_GLASS, DGA -> DRAGON_GLASS_ARROWS, DRPT -> FIRE_WYRM_TOKENS, DSAM -> DRAGON_SCALE_ARMOR,
  DSAW -> DRAGON_SCALE_ARROWS, DSS -> DRAGON_SCALE_SPLINTERS, DST -> DRAGON_SCALE_TILES, EDR ->
  EDRICS_OFFERING_TO_LUDWIG, EMBK -> EPIC_MYSTERY_KEY, ES -> ESSENCES, ESB -> ESSENCE_BOOSTER, FC ->
  FUSION_COINS, FD -> FURY_DOUBLOON, FKT -> OFFERING_TO_LUDWIG, FT -> FLORA_TOKENS, FU -> PELTS, FUB
  -> HUNTING_BOOSTER, GAT -> GARRIKS_OFFERING_TO_LUDWIG, GRT -> GENERALS_SKILL_RESET_TOKEN, GTO ->
  GOLD_PIECES, GTS -> THORN_TALISMANS, GXP1 -> GENERALS_XP_250, GXP2 -> GENERALS_XP_500, GXP3 ->
  GENERALS_XP_1000, GXP4 -> GENERALS_XP_2500, GXP5 -> GENERALS_XP_5000, GXP6 -> GENERALS_XP_7500,
  GXP7 -> GENERALS_XP_10000, GXP8 -> GENERALS_XP_12500, GXP9 -> GENERALS_XP_15000, HAT ->
  HASANS_OFFERING_TO_LUDWIG, HE -> HERITAGE, HEB -> HERITAGE_BOOSTER, HME -> HOLLOW_MOON_EGG, HWT ->
  SPOOKY_TOKEN, IAP -> CARGO_POINTS, IDCT -> IMPERIAL_DUCATS, IN -> INFLUENCE, INB ->
  INFLUENCE_BOOSTER, IPC -> IMPERIAL_PATRONAGE_CHARTER, IT -> GLACIER_TOKEN, KLT ->
  KAELRITHS_OFFERING_TO_BEATRICE, KM -> KHAN_MEDALS, KT -> KHAN_TABLETS, KTK -> OFFERING_TO_ULRICH,
  LCS -> LUCKY_SLICE, LFT -> LOTUS_TOKEN, LM -> UPGRADE_TOKEN, LMBK -> LEGENDARY_MYSTERY_KEY, LRC ->
  LEGENDARY_RIFT_COIN, LT -> CONSTRUCTION_TOKEN, LWT -> TICKETS, MCB -> BRICKS, MCC -> CLAY, MCF ->
  FINE_SAND, MCP -> PURIFIED_WATER, MCS -> STRAW, MCT -> TIMBER, MEG -> COBBLESTONE, MEP ->
  PRECIOUS_METALS, MER -> RESIN, MFT -> FARMING_TOOLS, MK -> MERCHANTS_KEY, MLF -> FABRIC, MLM ->
  MAGMA_STONE, MLS -> SOUL_STONE, MPT -> SUNRISE_TOKENS, MRF -> FLINT, MRG -> GLUE, MRN -> NAILS,
  MRP -> PAINT, MRR -> ROPE, MS1 -> SKIP_1_MINUTE, MS2 -> SKIP_5_MINUTES, MS3 -> SKIP_10_MINUTES,
  MS4 -> SKIP_30_MINUTES, MS5 -> SKIP_1_HOUR, MS6 -> SKIP_5_HOURS, MS7 -> SKIP_24_HOURS, NAT ->
  PATHFINDERS_SEAL, NKT -> MAJESTIC_TOKEN, OFS -> OFFERING_SHARD, OFT -> OKTOBERFEST_TOKEN, ORG ->
  WISHING_ORANGE, PL -> PLASTER, PPT -> JOLLY_ROGER_TOKENS, PR -> PEARLS, PTK ->
  OFFERING_TO_BEATRICE, PTT -> FAST_TRAVEL_FEATHERS, QT -> QUEST_TICKET, RC -> RIFT_COIN, RD ->
  RAMPART_DOUBLOON, RF -> RELIC_SPLINTERS, RL -> REFINED_WOOD, RMBK -> RARE_MYSTERY_KEY, RP ->
  RIFT_POINT, RS -> REFINED_STONE, RSH -> RIFT_SHARD, RVT -> VILLAGE_TOKENS, SAI ->
  ALICES_GENERAL_SHARD, SAL -> ALYSSAS_GENERAL_SHARD, SAS -> ASHIRAS_GENERAL_SHARD, SAT ->
  DAICHIS_SEAL, SB -> SOLDIER_BISCUIT, SBR -> BARINS_GENERAL_SHARD, SD -> SPIRIT_DOUBLOON, SDN ->
  DIANAS_GENERAL_SHARD, SDR -> EDRICS_GENERAL_SHARD, SGA -> GARRIKS_GENERAL_SHARD, SHS ->
  HASANS_GENERAL_SHARD, SHT -> HORATIOS_GENERAL_SHARD, SKL -> KAELRITHS_GENERAL_SHARD, SLE ->
  LEOS_GENERAL_SHARD, SLWT -> AFFLUENCE_TICKETS, SM -> SAMURAI_MEDALS, SMA -> STATUETTE_PENALTY, SMB
  -> SAMURAI_MEDAL_BOOSTER, SOB -> SOUL_SNATCHER, SOM -> TOMS_GENERAL_SHARD, SOUL -> SOULS, SP ->
  SHOGUN_POINTS, SPB -> SHOGUN_POINTS_BOOSTER, SPT -> SPRING_BLOSSOMS, SSK -> SASAKIS_GENERAL_SHARD,
  ST -> SAMURAI_TOKENS, STA -> STATUETTE, STAB -> STATUETTE_BOOSTER, STK ->
  SASAKIS_OFFERING_TO_BEATRICE, STL -> TORILS_GENERAL_SHARD, STO -> SILVER_PIECES, STP -> SCEAT,
  STPT -> LUCKY_GOLD_POT, STT -> TIZIS_GENERAL_SHARD, SUN -> UNIVERSAL_GENERAL_SHARD, SVA ->
  VALENTAS_GENERAL_SHARD, SWT -> SWEET_TREAT, TAT -> TOMS_AND_ALICES_OFFERING_TO_LUDWIG, TD ->
  TIME_DOUBLOON, TEA -> TEAPOTS, TEAT -> TEA_TIME_BOOSTER, TFA -> TWIN_FLAME_AXES, TO -> TONIC, TOB
  -> TONIC_BOOSTER, TS -> TALISMANS, TTK -> TIZIS_OFFERING_TO_ULRICH, UGR -> RUNE_GOLD, USR ->
  RUNESTONE, VAT -> VALENTAS_OFFERING_TO_LUDWIG, VD -> VIGOR_DOUBLOON, WWC -> LUCKY_PENNIES, XST ->
  WINTERTIDE_CHARMS. BREAKING CHANGE: Research members are renamed from the comment2 note and group
  to the game's title (values unchanged; _L<n> as before): ADD_PLUNDER_CAPACITY_G48_L* ->
  HEAVY_DUTY_PACK_L*, AGENTENANZAHL_G21_L* -> GUTTER_RUNNERS_L*, AMOUNT_BOOST_PEASANTS_G32_L* ->
  CONSCRIPTION_L*, DECREASE_FORGING_COSTS_G34_L* -> ARTISAN_BLACKSMITH_L*,
  DECREASE_FORGING_COSTS_G44_L* -> FURNACE_L*, ELITEBOWMAN_G6_L* -> VETERAN_BOWMAN_L*,
  ELITECROSSBOW_G8_L* -> VETERAN_CROSSBOWMAN_L*, ELITEHALBERD_G37_L* -> VETERAN_HALBERDIER_L*,
  ELITEHEAVYCROSSBOWMAN_G40_L* -> VETERAN_HEAVY_CROSSBOWMAN_L*, ELITELONGBOWMAN_G38_L* ->
  VETERAN_LONGBOWMAN_L*, ELITEMACE_G7_L* -> VETERAN_MACEMAN_L*, ELITESPEER_G5_L* ->
  VETERAN_SPEARMAN_L*, ELITESWORDMAN_G29_L* -> VETERAN_SWORDSMAN_L*, ELITETWOHANDEDSWORD_G39_L* ->
  VETERAN_TWO_HANDED_SWORDSMAN_L*, ELITE_SCHNELLER_G17_L* -> ELITE_TRAINING_L*, FAME_BOOST_G24_L* ->
  MINSTREL_L*, FAME_BOOST_G53_L* -> PAMPHLETS_L*, FIREBRIGADE_BOOST_G36_L* -> FIRE_PUMP_L*,
  FOODBOOST_G14_L* -> THREE_FIELD_CROP_ROTATION_L*, GEB_UDEXP_G16_L* -> WHEELBARROW_L*,
  HOLZBOOST_G12_L* -> PITSAW_L*, HONEYBOOST_G139_L* -> HONEY_POTS_L*, HONOR_BOOST_G25_L* ->
  BIOGRAPHER_L*, INCREASE_POPULATION_G43_L* -> BUNK_BEDS_L*, KAMPFXP_G3_L* -> CHIVALRY_L*,
  KARRENGESCHW_G11_L* -> STEEL_TIRES_L*, KARRENKAPAZIT_T_G19_L* -> REINFORCED_AXLE_L*,
  MAGIC_FIND_BOOST_G28_L* -> TREASURE_SEEKER_L*, MAGIC_FIND_BOOST_G54_L* -> APPRAISER_L*,
  MEADBOOST_G140_L* -> NORTHMAN_TANKARDS_L*, MILITIA_ELITE_PEASANT_G30_L* -> MILITIA_L*,
  PERCEPTION_BOOST_SIGHTRANGE_G26_L* -> SCOUT_L*, PL_NDERBONUS_G4_L* -> LOOT_LOG_L*,
  POPULATION_BOOST_G35_L* -> MEDICINE_L*, PRODUCTION_SPEED_TOOLS_G42_L* -> CRAFTSMANSHIP_L*,
  PRODUCTIVITY_FOOD_G47_L* -> PLOW_L*, PRODUCTIVITY_STONE_G46_L* -> PICKAXE_L*,
  PRODUCTIVITY_WOOD_G45_L* -> TREE_NURSERY_L*, RECRUITMENT_SPEED_G41_L* -> STRENGTH_TRAINING_L*,
  REISEZEIT_KINGDOMS_RESSOURCEN_G23_L* -> CARAVAN_L*, REISEZEIT_KINGDOMS_SOLDATEN_G22_L* ->
  MARCHING_FORMATION_L*, REKRUTIERUNGSGESCHW_G1_L* -> MANEUVER_L*, RELICAXE_G201_L* ->
  RELIC_AXEMAN_UPGRADE_L*, RELIC_HAMMER_G202_L* -> RELIC_HAMMERMAN_UPGRADE_L*, RELIC_LONGBOW_G204_L*
  -> RELIC_LONGBOWMAN_UPGRADE_L*, RELIC_SHORTBOW_G203_L* -> RELIC_SHORTBOWMAN_UPGRADE_L*,
  RESEARCH_SPEED_BOOST_G33_L* -> GENIUS_L*, RESEARCH_SPEED_BOOST_G49_L* -> THIRST_FOR_KNOWLEDGE_L*,
  R_12H_STEUEREINTREIBER_G18_L* -> CASH_TRANSPORT_L*, SPIONGESCHW_G10_L* -> SHADY_BUSINESS_L*,
  STATIONIERUNGSGESCHW_G9_L* -> FORCED_MARCH_L*, STEALTH_BOOST_SIGHTRANGE_G27_L* -> RANGER_L*,
  STEINBOOST_G13_L* -> WEDGING_L*, STEUERBONUS_G15_L* -> LEVIES_L*, SURVIVOR_RATE_BOOST_G31_L* ->
  AMBULANCE_COACH_L*, TAX_COLLECTOR_BOOST_G52_L* -> INTEREST_RATES_L*, TOOLGESCHW_G2_L* ->
  WORKBENCH_L*, TRAVELING_SPEED_TRADING_BARROWS_G51_L* -> POWER_FOOD_L*, WACHENANZAHL_G20_L* ->
  WORKING_SHIFTS_L*, XP_BOOST_G50_L* -> SHIELD_BEARERS_L*. Refs #320 Refs #328

- **gamedata,castle**: WodAmount.slots() returns WodAmount pairs for [wod_id, amount] lists too
  (read through int(), -1 an empty slot), where it kept them as given. Corrections to the footers of
  5c9060cf and db39367a, whose behavior is unchanged here: SpyArmy.from_spy_data is removed, not
  renamed; use SpyArmy.model_validate(S), which raises on an S that is not a list or object
  (from_spy_data returned None) and reads an object by field name, so {} is an empty army.
  Movement.units drops amounts of 0 or less within each flank before the flanks are added up, where
  it added the raw pairs.

- **gamedata,movements**: Collectable.item is a Gem for GEM and an AllianceCrestLayout for
  ALLIANCE_CREST_LAYOUT (or the int sent), not the plain int. Collectable.merged (and
  GameData.reward_list(combine=True)) adds up every kind the client adds up: loot boxes by kind into
  the first box, resource and achievement points and the like by kind, crest layouts by layout with
  their durations added, VIP time and dungeon protection by their durations. It no longer adds up
  any kind the client does not. Behavior changes from cd78a04b without a footer there:
  MovementArea.name of a village is the name at row index 8 (it was always empty), and
  Movement.target_area_id/target_name (and the source ones) of an area type the old table did not
  list, such as a faction camp, now carry the row's object id, owner and name instead of -1 and "".
  Movement.resources (since 11a09458) counts the goods of an old-style goods list, which it dropped
  before. Game data caches written before this commit are re-parsed once.

- **map,ranking**: MapAreaItem.abg_tower_connection is an AbgCastleConnection or None (an empty
  index 18 reads as None), abg_connections a tuple of AbgTowerConnection or None.
  AllianceCrest.layout_id is an AllianceCrestLayout (or the int sent) or None instead of 0.
  GetHighscoreResponse.raw_list is renamed rows and holds HighscorePlayerRow, HighscoreAllianceRow,
  HighscoreIslandRow or HighscoreTournamentRow. RankingEntry is removed, from empire_core,
  empire_core.ranking and empire_core.protocol.models, with GetHighscoreResponse.entries and
  GetRankingListResponse.entries: read rows, and GetRankingListResponse.scores (LeaderboardScore).
  RankingService.get_highscore returns list[HighscoreRow]; get_ranking_list, get_own_ranking_page
  and get_ranking_window return list[LeaderboardScore] (player_name, not name).
  EventScore.from_player_row and from_alliance_row are replaced by from_highscore_row, which takes a
  typed row.

- **messages**: MessageInfo.message_type_enum and the battle log's message_type_enum are removed;
  message_type is now the MessageType member (a plain int for an unknown type, kept and warned
  once).

- **messages,commanders,player**: AbilityWaveValue.wave_id is an int (0 when missing), value a
  number (0 when missing) and flank_name a BattleLogFlank (or the str sent) or None.
  BattleLogShortResponse.advisor_type is AttackAdvisorType (NONE when absent),
  advisor_movement_count/number are ints, auto_skip_type is AutoSkipCooldownType or None,
  found_equipment is Equipment or None, found_gem is a Gem or None, supporters_wounded is a tuple of
  SupporterWounded (read row.player_id/row.wounded_units). MovementUnitInfo.advisor_type is
  AttackAdvisorType. ReadMessageResponse.extra is renamed bookmark and is a Bookmark or None.
  LeaderBase.alien_equipment and temporary_equipment are AlienEquipment or None (read
  .hero_bonuses/.bonuses); LeaderBase.active_alien_equipment is new. Equipment.alien_string is a str
  or None (a number arrives as its text). BoosterInfoResponse.premium_type is PremiumAccountType or
  None (None replaces -1) and premium_account_type() returns None, not
  -1, when no account runs. RelocationInfoResponse.relocation_mode is an int or None. TitleRanksResponse.prefix_system/suffix_system are TitleSystem (or the str sent) or None; the prefix_title_system and suffix_title_system properties are removed, read the fields. AllianceCityTitle.player_id and TopTitleRanking.top_player_id are int or None.

- **models**: CreateMarketMovementRequest.goods is a dict[Resource, int] (pass {Resource.WOOD: 100}
  instead of [["W", 100]]). MovementMarket.goods, MovementWrapper.travel_goods, Movement.goods,
  BattleParticipant.loot and SpyReportResponse.resources are tuples of Collectable (read c.kind,
  c.item, c.amount instead of [key, amount] rows); they default to (). The MovementGoods alias is
  removed. BattleLogShortResponse.auto_skip_costs is a tuple of currency Collectables;
  found_minute_skip is a Collectable or None.

- **models**: OwnerFaction.title_id is a Title (or the int sent) or None, not 0, when TID is not a
  number. MovementOwner.title_prefix_id and title_suffix_id are Title or None (None for -1 or a
  value that is not an int). MovementRecord.horse_booster_id and Movement.horse_booster_id are
  renamed horse_booster and are a Horse (or the int sent) or None, not -1. Equipment.gem_id is a Gem
  (or the int sent) or None, not -1; has_gem reads it. GemStack.gem_id is a Gem (or the int sent).
  ActivatingSceatSkill.skill_id is a SceatSkill (or the int sent) or None, not 0, when the entry has
  no ID.

- **models**: These fields hold tuples of enum members (an int each) instead of lists of ints:
  AttackInfoResponse.defender_legend_skill_ids, BattleLogMiddleResponse.attacker_legend_skill_ids
  and defender_legend_skill_ids, SpyReportResponse.legend_skill_ids, SkillList.legend_skill_ids and
  sceat_skill_ids, General.skill_ids (and GetGeneralsResponse.skill_ids() returns a tuple),
  LeaderBase.alien_gem_ids and general_skill_ids. BattleLogMiddleResponse.attacker_triggered_gems
  and defender_triggered_gems are tuples of Gem members, () instead of None when absent.
  LeaderBase.general_ability_ids is renamed general_selected_abilities and holds SelectedAbility
  entries instead of raw pairs. SelectedAbility.ability_id is None for an empty slot instead of -1,
  and a SelectedAbility dumps as its [slot_id, ability_id] pair; it now lives in
  empire_core.commanders.models.roster (still exported from empire_core.commanders).
  SetGeneralAbilitiesRequest.abilities takes SelectedAbility entries instead of [slot_id,
  ability_id] lists. BattleLogAbility.ability_id is a GeneralAbility member or None.
  IslandTitle.title_id is a Title member, None instead of -1 for none (held_title_id still gives
  -1); AllianceCityTitle.title_id is a Title member, None for an id that is not an int.
  CrestLayout.layout_id is an AllianceCrestLayout member, None for one that is not an int.
  CastleBuildings.construction_items is a tuple of BuildingConstructionItems instead of the raw CI
  value. bought_research_ids, finished_achievement_ids, upcoming_event_ids, raid_boss_ids, the
  QuestBook lists, PermanentCastle.horse_ids (and GameState.get_castle_horse_ids) and
  AllianceCrest.color_ids hold Research, Achievement, Event, RaidBoss, MainQuest, Horse and
  AllianceCrestColor members.

- **movements**: MovementArea.row is removed; read MovementArea.item, a MapAreaItem or None
  (item.raw_data holds the row as sent). MovementArea.model_validate takes the bare row or {"row":
  [...], "kingdom": KID}. MovementWrapper.auto_skip_cooldown_type and
  Movement.auto_skip_cooldown_type are AutoSkipCooldownType (or the int sent); Movement.advisor_type
  is AttackAdvisorType (or the int sent).

- **texts**: Text() and cached_text() now format number arguments for the language (1,234.5; 250k)
  and read a string argument that is a text id as its text; for the old plain filling use
  fill(get_texts(lang)[key.lower()], *args).


## v0.49.0 (2026-10-07)

### Bug Fixes

- **combat**: Add the global effect booster to boosted effects' unit attack bonus
  ([`0f71214`](https://github.com/eschnitzler/EmpireCore/commit/0f71214d39491c79a780ee771ab59ed28368925f))

- **pool**: Keep a kept client that is logging back in
  ([`dc4fade`](https://github.com/eschnitzler/EmpireCore/commit/dc4fade3162b83c710bbdf69edbab836802a645f))

- **state**: Fire on_movement_arrived at the arrival time
  ([`bf767d0`](https://github.com/eschnitzler/EmpireCore/commit/bf767d04f731eee5cc5c8e3f7ebee40cf266b9f6))

### Chores

- **logging**: Log a session dropped mid-scan once, as a warning
  ([`321f369`](https://github.com/eschnitzler/EmpireCore/commit/321f36943efe36ad86387a14f8835295cfedb6d9))

### Documentation

- A general landing page and README, with an alpha warning
  ([`1beb28b`](https://github.com/eschnitzler/EmpireCore/commit/1beb28bd9e8562042e1d9792083322c4006d1dce))

### Features

- **army**: Name the spy-army sections with SpyArmySection
  ([`6cd9762`](https://github.com/eschnitzler/EmpireCore/commit/6cd97628ad5e32a4af06251df3cb02f296481d5d))

- **client**: Configurable keep_session timing, a restoring state, and first-login retries
  ([`3cb11c4`](https://github.com/eschnitzler/EmpireCore/commit/3cb11c47cef84aa29009ddac3f132ed72121623d))

- **map**: Scan one kingdom with several clients
  ([`00be8c7`](https://github.com/eschnitzler/EmpireCore/commit/00be8c70c11604e54e0052e989596fc581a400d7))

- **rewards**: Collect the patch note rewards and read the pending rewards
  ([`6bd73bd`](https://github.com/eschnitzler/EmpireCore/commit/6bd73bd454f4e0b14cfd2c51d246969e5a0ab8b7))

- **state**: Reannounce a movement the post-reconnect movement list has not listed yet
  ([`4410e36`](https://github.com/eschnitzler/EmpireCore/commit/4410e36a3c3bbfd96abb56945c5266783f137a96))

### Breaking Changes

- **army**: SECTION_NAMES is removed from empire_core.army.spy_army; iterate SpyArmySection (from
  empire_core.army) instead. WALL_SECTIONS is removed; use SpyArmySection.is_wall.
  SpyArmy.sections() yields SpyArmySection members as its first element. A member still compares
  equal to the old name, but str() and, on Python 3.12+, f-strings show the member
  (SpyArmySection.LEFT), so format a section name with .value.

- **client**: Empire_core.client.session.RELOGIN_FIRST_DELAY and RELOGIN_MAX_DELAY are removed; set
  EmpireConfig.relogin_first_delay and EmpireConfig.relogin_max_delay instead. Assigning a value an
  EmpireConfig field does not take now raises pydantic's ValidationError where it was stored as
  given; assign values of the field's type, and raise relogin_max_delay before relogin_first_delay
  when raising both.

- **combat**: AttackService.fill_waves and fill_attack replace global_effect_ids (ids or [id,
  seconds_left, strength] rows) with global_effects, an iterable of GlobalEffectTimer, read from the
  Event.GLOBAL_EFFECT event in state when not given. Drop the argument to use the state's running
  effects, or pass GlobalEffectEvent.effects (or your own GlobalEffectTimer objects) instead of the
  ids or rows.

- **pool**: A keep_alive pool no longer closes and replaces a kept client that is logging back in
  (is_restoring_session); its account is skipped until the restore ends, so a lease by that username
  returns None (leased() raises PoolExhaustedError) instead of logging in a fresh client. release()
  (and the end of a leased() block) now keeps such a client instead of closing it. Retry later, or
  close it yourself with pool.get_client(username).close() to force a fresh login on the next lease.


## v0.48.0 (2026-10-06)

### Documentation

- **combat**: Point global effect strengths at the GLOBAL_EFFECT event
  ([#384](https://github.com/eschnitzler/EmpireCore/pull/384),
  [`b3d54c5`](https://github.com/eschnitzler/EmpireCore/commit/b3d54c513b790b0e360e16e7d8690fef40276847))

### Features

- **alliance**: Add, change and delete map bookmarks
  ([#383](https://github.com/eschnitzler/EmpireCore/pull/383),
  [`9f47a0c`](https://github.com/eschnitzler/EmpireCore/commit/9f47a0c632f20d809cdd469c948e3b9df8d594cc))

- **events**: Read your own rank and points in an event
  ([#378](https://github.com/eschnitzler/EmpireCore/pull/378),
  [`6a2169f`](https://github.com/eschnitzler/EmpireCore/commit/6a2169f912106f23f647bb76bf11c6d7d7fe7330))

- **rewards**: Read and collect the free daily rewards
  ([#382](https://github.com/eschnitzler/EmpireCore/pull/382),
  [`4e05cc7`](https://github.com/eschnitzler/EmpireCore/commit/4e05cc73e2110b9efc6c1db0a4c166ca58a558c5))

- **state**: Read quests, daily quests and more event types into state
  ([#379](https://github.com/eschnitzler/EmpireCore/pull/379),
  [`dc39fe2`](https://github.com/eschnitzler/EmpireCore/commit/dc39fe24b34a0c3a9d78c99e94449f39b1e9391e))

- **state**: Read the daily reset, attack counter, officers' school, gifts and wishing well
  ([#380](https://github.com/eschnitzler/EmpireCore/pull/380),
  [`58ae363`](https://github.com/eschnitzler/EmpireCore/commit/58ae363b2eb146f628545e674a4427df22ba6ec1))

- **state**: Read the gems, loot boxes, inventory space, kingdoms, mercenaries and tax
  ([#381](https://github.com/eschnitzler/EmpireCore/pull/381),
  [`754a63b`](https://github.com/eschnitzler/EmpireCore/commit/754a63b7154ada1a843efd8fbc2121da2c9a1b37))

### Breaking Changes

- **state**: The events listed above are now their own SpecialEvent subclasses instead of a plain
  SpecialEvent, so code checking type(event) is SpecialEvent sees them differently; use isinstance.
  For those whose client class does not read KL (all of them but the fortune teller and the score
  events 36 and 129), kingdoms_league_mode is now always False, as the client keeps it.
  LuckyWheelEvent subclasses PointEvent, so isinstance(event, PointEvent) is now true for the lucky
  wheels (15, 89) too; check the event id to tell the nobility contest. The alliance tournament (36)
  and mobilisation (129) now match ScoredEvent. An entry their client class fails to read is no
  longer stored: 36 without A, 129 without A or SP and 96 without CQS leave get_event() returning
  None (or the event as it was) and fire no on_event_added. A pep for 36, which changed nothing
  before, now updates the alliance score in parts["A"].


## v0.47.0 (2026-10-05)

### Bug Fixes

- **network**: Keep a late reply from the next request for its command
  ([#360](https://github.com/eschnitzler/EmpireCore/pull/360),
  [`9866cc0`](https://github.com/eschnitzler/EmpireCore/commit/9866cc0571eedf913649804a485ae9bb047c2feb))

- **services**: Report failure by one rule, and match server errors by name
  ([#363](https://github.com/eschnitzler/EmpireCore/pull/363),
  [`8225114`](https://github.com/eschnitzler/EmpireCore/commit/82251148f32da511c33cd9233712dfa4f4a9b127))

### Features

- **client**: Log a dropped session in again with keep_session
  ([#370](https://github.com/eschnitzler/EmpireCore/pull/370),
  [`6e59912`](https://github.com/eschnitzler/EmpireCore/commit/6e5991260aa89c4011b1d2c5850a2e4662437498))

- **state**: Occupation events after a capture attack
  ([#367](https://github.com/eschnitzler/EmpireCore/pull/367),
  [`54134e2`](https://github.com/eschnitzler/EmpireCore/commit/54134e29d855838bfff45bffdaaf237d91560a58))

- **state**: Re-announce tracked attacks, wall-clock protection end, listen() by name
  ([#368](https://github.com/eschnitzler/EmpireCore/pull/368),
  [`8385303`](https://github.com/eschnitzler/EmpireCore/commit/838530331468d390285ec9f6c15d89c775df08e1))

### Performance Improvements

- **map**: Hand each scanned chunk to on_chunk instead of keeping the kingdom
  ([#369](https://github.com/eschnitzler/EmpireCore/pull/369),
  [`fe487ea`](https://github.com/eschnitzler/EmpireCore/commit/fe487ea5a972402823d1e2d0e710fcf590c5b53e))

### Refactoring

- Declare each callback once as an Event, and remove it with .remove()
  ([#374](https://github.com/eschnitzler/EmpireCore/pull/374),
  [`c98f2fe`](https://github.com/eschnitzler/EmpireCore/commit/c98f2fe7c53f4236ce90bcbf90fef5f31f47912e))

- Login() returns None, and the last field comments become descriptions
  ([#364](https://github.com/eschnitzler/EmpireCore/pull/364),
  [`10ebd7a`](https://github.com/eschnitzler/EmpireCore/commit/10ebd7a93324a67037c3db01bbf2d32e0b447e5b))

- Make the root and the first-level packages the public import paths
  ([#365](https://github.com/eschnitzler/EmpireCore/pull/365),
  [`959d761`](https://github.com/eschnitzler/EmpireCore/commit/959d7615fa3789397cfff7dbc20dbbdc6cb0ae4e))

- **attack**: Split service.py into sending, target reading and wave filling
  ([#362](https://github.com/eschnitzler/EmpireCore/pull/362),
  [`385e465`](https://github.com/eschnitzler/EmpireCore/commit/385e4655a9d6e8b131be9ff347c50b936cd47e84))

- **client**: Move the login and session upkeep out of EmpireClient
  ([#372](https://github.com/eschnitzler/EmpireCore/pull/372),
  [`2163f0f`](https://github.com/eschnitzler/EmpireCore/commit/2163f0fc85efab1ce30b1890535805a74e107a64))

- **gamedata**: One items download and cache for game data and troop counts
  ([#361](https://github.com/eschnitzler/EmpireCore/pull/361),
  [`faee81d`](https://github.com/eschnitzler/EmpireCore/commit/faee81d4ad2f252b8593232b76f7230d728aa966))

- **state**: One event registry for every callback
  ([#371](https://github.com/eschnitzler/EmpireCore/pull/371),
  [`778e7b8`](https://github.com/eschnitzler/EmpireCore/commit/778e7b8e1094350a5e7ea9a7606b437e15abef7d))

- **state**: Split movement storage from announcing
  ([#373](https://github.com/eschnitzler/EmpireCore/pull/373),
  [`a2711e3`](https://github.com/eschnitzler/EmpireCore/commit/a2711e39459f829e912af705d0bd10667a5d8c9f))

### Breaking Changes

- EmpireClient.login() returns None instead of True. Drop any check on its return value; catch
  EmpireError (or a subclass) for failures.

- Every remove_<name>_callback(cb) is gone; call on_<name>.remove(cb) instead. Released in v0.46.0:
  on client.state remove_incoming_attack_callback, remove_incoming_attack_updated_callback,
  remove_incoming_attack_withdrawn_callback, remove_movement_arrived_callback,
  remove_movement_recalled_callback, remove_movement_removed_callback,
  remove_building_finished_callback, remove_building_xp_callback, remove_buildings_changed_callback,
  remove_event_added_callback, remove_event_removed_callback, remove_events_updated_callback; on
  client.alliance remove_chat_message_callback and remove_help_update_callback; on client.skills
  remove_skill_list_callback; on client.messages remove_new_messages_callback; on the client
  remove_disconnect_callback. The unreleased remove_occupation_{started,updated,ended}_callback and
  remove_session_{lost,restored}_callback go too.

- Module paths below the first level are no longer public, among them empire_core.protocol.models,
  empire_core.protocol.errors, empire_core.protocol.base, empire_core.protocol.auth,
  empire_core.gamedata.ids, empire_core.<area>.models.*, empire_core.<area>.service,
  empire_core.map.scanner and the whole of empire_core.utils. Import each name from the root or its
  first-level package instead: a model from its area (empire_core.castle.GetCastlesRequest), a
  service from its area (empire_core.map.MapService), the scanner and its results from
  empire_core.map, an id enum from empire_core.gamedata (empire_core.gamedata.Event), the protocol
  bases, codecs, login models and GGEError from empire_core.protocol (GGEError, Packet and the
  codecs also from the root), get_event_titles from empire_core.events, and the troop and CDN
  helpers from empire_core.gamedata. These have no public path any more and may change or go without
  notice: empire_core.utils.cancel.sleep_unless_cancelled; empire_core.network (Connection,
  ResponseWaiter, FrameBuffer); empire_core.client.stream.callback_sources and CallbackSource; the
  protocol helpers build_command, build_version_check, json_text, smartfox_text, is_smartfox_valid,
  enum_or_none, list_or_empty, object_or_none, read_or_none, readable_list and the
  empire_core.protocol.js readers; and the internal helpers building_or_none, building_rows,
  unlocked_slots, rows_by_id, EffectSpecRow, owner_positions, island_title_chain, legend_spy_bonus,
  research_spy_bonus, title_spy_percent, max_damaged_buildings, max_sabotage_damage,
  risk_target_flags and row_risk_flags.

- **gamedata**: Empire_core.utils.troops and empire_core.utils.events are gone. Import
  get_troop_ids, troop_data_available, count_troops, get_items_version and fetch_items_data from
  empire_core.gamedata (the first two also stay on empire_core), and get_event_titles from
  empire_core.events. GameData.load returns the same shared instance for every call while the items
  version holds (treat it as read-only). When the CDN fails it returns the data already loaded; with
  nothing loaded it raises NetworkError, and within five minutes of a failed fetch it does so
  without a request unless refresh=True.

- **network**: After a request times out, the next request for a command without a reply check first
  waits for the owed reply, up to the timed-out request's timeout (or send_and_drop_reply's window),
  and then has its own whole timeout, so the call can take that much longer than its timeout.
  Connection gains send_and_drop_reply(data, cmd_id, window), which get_movements(wait=False) and
  the mvf handler call: a stand-in Connection must provide it. get_movements(wait=False) can now
  raise EmpireTimeoutError when a gam request holds the command for all of its timeout. An arc reply
  without CID (or with another castle's CID or KID) is not taken by a RenameCastleRequest
  (castle.rename), whose request then raises EmpireTimeoutError instead of PacketError.

- **services**: Client.spy.forward_report(message_id, []) raises ValueError instead of returning
  False; pass at least one player id. client.alliance.get_local_members() and
  get_local_online_members() raise NotInAllianceError outside an alliance instead of returning [],
  and get_member(player_id, no_cache=True) raises it when no alliance is cached and you are in none;
  check client.alliance.local_alliance_id first or catch the error.
  client.alliance.local_alliance_id is None when the player data's AID is negative, where it
  returned the negative id. client.alliance.get_chronicle(), get_applications(),
  answer_application(), invite(), kick_member(), set_rank(), leave(), change_diplomacy(),
  refuse_diplomacy(), set_auto_war(), send_newsletter() and donate() raise NotInAllianceError
  outside an alliance without sending, and for the server's ALLI_NOT_FOUND, where they sent and
  raised CommandError or returned False; get_subscriber_count() raises it for ALLI_NOT_FOUND.
  client.alliance.kick_member() and refuse_diplomacy() return AllianceInfo, not AllianceInfo | None,
  and with set_rank() raise PacketError for a reply without the alliance; set_rank() returns None
  only for NO_CHANGE. client.castle.get_details() raises UnknownCastleError instead of returning
  None for an id the reply does not list, and client.castle.get_horses() raises it for a castle not
  in your castle list. client.events.get_league_id() returns int and raises EventNotRunningError
  instead of returning None for an event that is not running. client.alliance.search_alliances()
  raises PacketError when the hgh payload is not an object, where it returned [].
  client.attack.fill_attack() raises timeouts, dropped connections and unreadable replies of its
  target reads (the map scan, the pre-calculation, gie and skl), where it filled without them, and
  raises ValueError for an area type with no pre-calculation modelled; read FilledAttack.unread, a
  dict of TargetRead to CommandError, for the reads the server refused, which it logs at warning
  level (info for the pre-calculation's INVALID_AREA) instead of debug. ClientVersionError.status is
  a VersionCheckStatus (still equal to 1 or 2).

- **state**: Movement.is_siege and MovementType.is_siege are renamed to is_occupation; use
  movement.is_occupation. An occupation no longer counts as incoming: Movement.is_incoming is False
  for one and get_incoming_movements() leaves it out; use get_occupations() or on_occupation_started
  for occupations of your areas.


## v0.46.0 (2026-10-05)

### Features

- **client**: Stream every callback to an asyncio loop with client.listen
  ([#350](https://github.com/eschnitzler/EmpireCore/pull/350),
  [`5cd99e0`](https://github.com/eschnitzler/EmpireCore/commit/5cd99e02e3027b9ff5bebdf862dd326ff69aac9e))

- **combat**: Resolve commander bonuses from a Movement, with set bonuses
  ([#346](https://github.com/eschnitzler/EmpireCore/pull/346),
  [`733502d`](https://github.com/eschnitzler/EmpireCore/commit/733502dc01fbac9c7132e15a0dad2afadf656d28))

- **commanders**: Expose free premium commanders and never charge rubies silently
  ([#347](https://github.com/eschnitzler/EmpireCore/pull/347),
  [`dbbcd56`](https://github.com/eschnitzler/EmpireCore/commit/dbbcd5666bad4be7f623beec27be2b20d10f33c7))

- **map**: Cancellable scans ([#352](https://github.com/eschnitzler/EmpireCore/pull/352),
  [`5559c0d`](https://github.com/eschnitzler/EmpireCore/commit/5559c0d466eb8e85282314024253d186e36096a4))

- **player**: Fix peace and beginner protection end times at parse time
  ([#348](https://github.com/eschnitzler/EmpireCore/pull/348),
  [`3dab27c`](https://github.com/eschnitzler/EmpireCore/commit/3dab27c22d169123c0e6ae27735ba6291130f09c))

- **pool**: Keep leased clients logged in between leases
  ([#349](https://github.com/eschnitzler/EmpireCore/pull/349),
  [`dd60b81`](https://github.com/eschnitzler/EmpireCore/commit/dd60b81a7d725124c964b98d778ff3ac978a894f))

- **spy**: Make a spy mission cancellable and its report awaitable separately
  ([#351](https://github.com/eschnitzler/EmpireCore/pull/351),
  [`64aa311`](https://github.com/eschnitzler/EmpireCore/commit/64aa311ce40f1177641e74430ab931f1d3b5ff34))

- **state**: Add an incoming_attack_updated callback
  ([#345](https://github.com/eschnitzler/EmpireCore/pull/345),
  [`6fa5348`](https://github.com/eschnitzler/EmpireCore/commit/6fa53488f75cf10b0a231751060d7606eadb6a1a))

- **state**: Report when an announced attack is withdrawn before it arrives
  ([#344](https://github.com/eschnitzler/EmpireCore/pull/344),
  [`6edd3a7`](https://github.com/eschnitzler/EmpireCore/commit/6edd3a7c7ff682c255e619ae8ecc096b0f9b07ad))

### Performance Improvements

- **map**: Build only the map rows a scan keeps, and owner positions without pydantic
  ([#354](https://github.com/eschnitzler/EmpireCore/pull/354),
  [`1718ebd`](https://github.com/eschnitzler/EmpireCore/commit/1718ebd7d6ccf5e0874e7d82386504f88662a02c))

### Testing

- **state**: Check a booster's end on either side of the boundary
  ([#355](https://github.com/eschnitzler/EmpireCore/pull/355),
  [`23d66b2`](https://github.com/eschnitzler/EmpireCore/commit/23d66b2743f7f97923c15801bed1a01f73c4e3b3))

### Breaking Changes

- **combat**: Commander_bonuses, attack_dialog_bonuses, the wave fills built on them and
  defender_flank_effects (through the castellan) now include equipment set bonuses, so a commander
  or castellan wearing set items resolves higher than before. Nothing to change in calling code;
  expect the larger totals. A default commander (commander_id below 0) now resolves to its lords
  row's effects, then E and AE, and any equipment it is sent with no longer counts. An area_type or
  space_id below 0 passed to the effect resolver (and the functions built on it, such as
  attacker_flank_effects) now keeps every effect, where it used to drop the effects scoped to an
  area or space.

- Movement.commander_equipment and Movement.commander_effects are removed. Read
  movement.commander.equipment and movement.commander.area_effects instead; movement.commander is
  None when the movement carries no commander.

- **commanders**: Send_support, send_troops and send_attack led by the premium commander
  (use_premium_commander=True or commander_id=-14) now raise PremiumCommanderCostError, sending
  nothing, unless a free premium commander is left or a premium account runs; pass spend_rubies=True
  to send anyway and pay rubies as before. While VIP time runs the check needs
  client.load_game_data() and raises GameDataNotLoadedError without it.

- **player**: PlayerProfileBase.bird_end_time and GetPlayerInfoResponse.bird_end_time (a UTC
  datetime counted from the moment of reading) are removed. Use revenge_protection_end
  (time.monotonic() seconds, fixed at parse) or remaining_revenge_protection_seconds(). has_bird on
  PlayerProfileBase (AllianceMember, PlayerOwnerInfo) and GetPlayerInfoResponse now turns False once
  the peace protection has run out, instead of staying True for as long as the record is kept; read
  revenge_protection_seconds for the value as sent.


## v0.45.0 (2026-10-05)

### Build System

- Check pydantic constructors with mypy's plugin
  ([#342](https://github.com/eschnitzler/EmpireCore/pull/342),
  [`772c1b9`](https://github.com/eschnitzler/EmpireCore/commit/772c1b980ed1a1bfc8daf893eb502d507b38835d))

### Features

- **attack**: List, save and rename attack presets
  ([#337](https://github.com/eschnitzler/EmpireCore/pull/337),
  [`91a14f0`](https://github.com/eschnitzler/EmpireCore/commit/91a14f0184e2fbc8ae42ca108eedee6b5a1366cc))

- **castle**: Read, start and collect tax
  ([#335](https://github.com/eschnitzler/EmpireCore/pull/335),
  [`49bd3e7`](https://github.com/eschnitzler/EmpireCore/commit/49bd3e79b2ca201f4b98c0cdc0844a6ae287dc36))

- **commanders**: Read the general data a commander entry carries
  ([#334](https://github.com/eschnitzler/EmpireCore/pull/334),
  [`ed9e70b`](https://github.com/eschnitzler/EmpireCore/commit/ed9e70b667285687a89dc0ecef88a4d5879579b5))

- **defense**: Set the keep, wall and moat defense
  ([#336](https://github.com/eschnitzler/EmpireCore/pull/336),
  [`a7bb9fb`](https://github.com/eschnitzler/EmpireCore/commit/a7bb9fbaccad0b6efacc5a9d689fc90b603abc96))

- **map**: Find the next enemy castle and Berimond tower
  ([#338](https://github.com/eschnitzler/EmpireCore/pull/338),
  [`99312ee`](https://github.com/eschnitzler/EmpireCore/commit/99312eedc5f6644b46d11abdc771de318f79846a))

- **messages**: Read battle reports and forward them
  ([#334](https://github.com/eschnitzler/EmpireCore/pull/334),
  [`ed9e70b`](https://github.com/eschnitzler/EmpireCore/commit/ed9e70b667285687a89dc0ecef88a4d5879579b5))

- **state**: Apply castle pushes to state
  ([#333](https://github.com/eschnitzler/EmpireCore/pull/333),
  [`63e5709`](https://github.com/eschnitzler/EmpireCore/commit/63e57099049e19808b8c404c82ea769ebc4f5dd1))

- **state**: Keep the commanders, legend skills, alliance details and chat from login
  ([#331](https://github.com/eschnitzler/EmpireCore/pull/331),
  [`db643ba`](https://github.com/eschnitzler/EmpireCore/commit/db643ba7229266ed2161d78da41fb3f59ad9f3cd))

- **state**: Read the player's progress into state
  ([#332](https://github.com/eschnitzler/EmpireCore/pull/332),
  [`476c243`](https://github.com/eschnitzler/EmpireCore/commit/476c243a1446b463e9025e398100c41957767723))

### Refactoring

- **combat**: Type-check cleanly without ignores
  ([#342](https://github.com/eschnitzler/EmpireCore/pull/342),
  [`772c1b9`](https://github.com/eschnitzler/EmpireCore/commit/772c1b980ed1a1bfc8daf893eb502d507b38835d))

- **enums**: Rename SpyLogResult to LogResult
  ([#334](https://github.com/eschnitzler/EmpireCore/pull/334),
  [`ed9e70b`](https://github.com/eschnitzler/EmpireCore/commit/ed9e70b667285687a89dc0ecef88a4d5879579b5))

- **messages**: Make messages.models a package
  ([#334](https://github.com/eschnitzler/EmpireCore/pull/334),
  [`ed9e70b`](https://github.com/eschnitzler/EmpireCore/commit/ed9e70b667285687a89dc0ecef88a4d5879579b5))

### Testing

- Scrub real names from fixtures and examples
  ([#339](https://github.com/eschnitzler/EmpireCore/pull/339),
  [`649ba3b`](https://github.com/eschnitzler/EmpireCore/commit/649ba3bbab39004bd8779b96dcc6d799fa6f2cd4))

### Breaking Changes

- **commanders**: A commander or castellan entry's XP, OXP, IN, LU, SIDS and GASAIDS are typed
  fields (general_xp, general_old_xp, general_is_new, general_has_level_up, general_skill_ids,
  general_ability_ids) and are no longer in model_extra.

- **enums**: SpyLogResult -> LogResult (same members and values), imported from empire_core.enums,
  empire_core.spy or empire_core.protocol.models.

- **state**: CommanderRoster (gli, and every reply carrying one) now lists commanders sorted by
  commander_id and castellans by portrait order instead of in the server's order. ChatMessageData is
  frozen: assigning to its fields raises.

- **state**: SelectCastleResponse reads the jaa reply's gsm, rci, csl and gab blocks as typed fields
  (mines, resource_carts, slum_level, area_booster); they are no longer in model_extra.
  MineStatusList and ResourceCartInfo are now the registered gsm and rci response models. MineStatus
  and ResourceCart are frozen: assigning to their fields raises.

- **state**: Total_spies() and available_spies() default research_ids, legend_skill_ids, title_ids
  and island_title_id to None (read from state) instead of () and -1. A call without arguments after
  login now counts the boosts and raises GameDataNotLoadedError unless client.load_game_data() was
  called; pass () / -1 for the old count.


## v0.44.0 (2026-10-02)

### Features

- **alliance**: Read the alliance chronicle (all) and subscriber count (asc)
  ([#321](https://github.com/eschnitzler/EmpireCore/pull/321),
  [`ed9dc6e`](https://github.com/eschnitzler/EmpireCore/commit/ed9dc6e49d4d3cbe1ae6f96066a833b257a1ef2f))


## v0.43.0 (2026-10-01)

### Bug Fixes

- **state**: Decide alliance attack alerts as the client does, and correct command descriptions
  ([#316](https://github.com/eschnitzler/EmpireCore/pull/316),
  [`5f2345f`](https://github.com/eschnitzler/EmpireCore/commit/5f2345f7c37aba9100b9cd5c8cc8a8affef9c858))

- **state**: Decide alliance attack alerts as the client does, and correct four command comments
  ([#316](https://github.com/eschnitzler/EmpireCore/pull/316),
  [`5f2345f`](https://github.com/eschnitzler/EmpireCore/commit/5f2345f7c37aba9100b9cd5c8cc8a8affef9c858))

- **state**: Read trigger events and every sei the client applies
  ([#313](https://github.com/eschnitzler/EmpireCore/pull/313),
  [`6ffd29e`](https://github.com/eschnitzler/EmpireCore/commit/6ffd29ec45e2d610c9be4d6389bc7ebca6db7032))

- **state**: Stop reading lli as login data, and correct two descriptions
  ([#316](https://github.com/eschnitzler/EmpireCore/pull/316),
  [`5f2345f`](https://github.com/eschnitzler/EmpireCore/commit/5f2345f7c37aba9100b9cd5c8cc8a8affef9c858))

### Documentation

- **design**: Bring the design notes in line with client a4a25ae6
  ([#269](https://github.com/eschnitzler/EmpireCore/pull/269),
  [`0dd3fe9`](https://github.com/eschnitzler/EmpireCore/commit/0dd3fe993649b4679b1832491092f4e25ea5c70c))

### Features

- **events**: Get an event's scores by its name
  ([#276](https://github.com/eschnitzler/EmpireCore/pull/276),
  [`44f5904`](https://github.com/eschnitzler/EmpireCore/commit/44f59045f76ed166f3679b42923f4c333669a836))

- **events**: Read client.events from state and add refresh()
  ([#315](https://github.com/eschnitzler/EmpireCore/pull/315),
  [`e36fc60`](https://github.com/eschnitzler/EmpireCore/commit/e36fc60aef6d35fa9afb243e817a21b0165d43a1))

- **ranking**: Refuse leaderboard replies for another list
  ([#266](https://github.com/eschnitzler/EmpireCore/pull/266),
  [`9d04aa6`](https://github.com/eschnitzler/EmpireCore/commit/9d04aa67b6a3a68e623bdf8325c77ccf607065ad))

- **spy**: Read the spy count into state and count available spies as the client does
  ([#267](https://github.com/eschnitzler/EmpireCore/pull/267),
  [`8513c20`](https://github.com/eschnitzler/EmpireCore/commit/8513c20b36eea120d505274104bdffc16e3a24b3))

- **state**: Keep events as typed models in GameState
  ([#314](https://github.com/eschnitzler/EmpireCore/pull/314),
  [`b6c94cc`](https://github.com/eschnitzler/EmpireCore/commit/b6c94cc1f8d4178b8bcd4d63cb80be7547c88600))

### Refactoring

- **enums**: Name NPC owner ids in one NPCOwner enum
  ([#316](https://github.com/eschnitzler/EmpireCore/pull/316),
  [`5f2345f`](https://github.com/eschnitzler/EmpireCore/commit/5f2345f7c37aba9100b9cd5c8cc8a8affef9c858))

- **gamedata**: Load each id enum module on first use
  ([#276](https://github.com/eschnitzler/EmpireCore/pull/276),
  [`44f5904`](https://github.com/eschnitzler/EmpireCore/commit/44f59045f76ed166f3679b42923f4c333669a836))

### Testing

- **protocol**: Read SmartFox system messages and sent server constants from the client
  ([#268](https://github.com/eschnitzler/EmpireCore/pull/268),
  [`13fc335`](https://github.com/eschnitzler/EmpireCore/commit/13fc335d5cd485a877d998a3851592264b2427f5))

### Breaking Changes

- **enums**: Empire_core.movements.tracked.DAIMYO_TOWNSHIP_PLAYER_ID is removed; use
  NPCOwner.DAIMYO_TOWNSHIP.

- **events**: A sei packet no longer ends the events it does not name, and an event now ends when
  its RS runs out (one never given RS is not running): client.events.get_active_event_ids() and
  GameState.active_event_ids (now a read-only copy) follow that, and a see push ends an event.
  get_league_id(event_id, part=None) gains an optional part (additive).

- **events**: GameEvent is a pydantic model from empire_core.events (empire_core.GameEvent still
  names it); empire_core.utils.events.GameEvent is gone. id -> event_id; internal_name (the CDN
  eventType) and description (its developer comment) are gone, use event (an Event member, or None)
  and display_name; details is new and dumps with its model's own fields. get_active_events() now
  returns every running event, the trigger events and ids the CDN does not know included (it skipped
  ids missing from the CDN items), and no longer raises NetworkError when the CDN is down.
  empire_core.utils.events.get_active_events() is gone (use client.events.get_active_events(), or
  get_event_titles()).

- **ranking**: Send()/request() for llsp and llsw no longer return a successful reply for another
  list in the league asked for, and slse no longer returns one for another list; they wait for the
  matching reply and raise EmpireTimeoutError if none comes.

- **spy**: SpyService.spies_in_use() counts only your movements of MovementType.SPY, not every
  movement of yours that carries an S block.

- **state**: Active_event_ids (and client.events.get_active_event_ids()) now include the running
  trigger events (601, 610, 612); a sce amount the client reads as 0 is stored as 0 rather than
  skipped, and "12.7" is stored as 12.

- **state**: An lli payload is no longer applied to state or stamped: it no longer updates the local
  player, and GameState.get_last_packet_time("lli") always returns None.

- **state**: GameState.active_event_ids, event_end_times, event_league_ids, event_part_league_ids
  and event_unlocked, and get_event_league_id() and is_event_unlocked(), are gone: use get_events(),
  get_event(event) and the models' fields (league_id, parts[...].league_id, BerimondEvent.unlocked,
  end_time). client.events.get_league_id() returns 1, not None, for a running event or part without
  a league.

- **state**: On_incoming_attack now also fires for attacks on alliance members by alien attacks, the
  alliance nomad camp and NPCs that are not dungeon owners (outpost, capital and metropolis owners,
  the plague monk, unknown NPC ids), fires for an attack whose owner record arrives after the
  movement, and no longer fires for an alien attack on the daimyo township or a movement without an
  owner id. Movement.is_incoming is False for an alien attack on the daimyo township.


## v0.42.1 (2026-10-01)

### Build System

- List the supported Python versions and project classifiers
  ([#262](https://github.com/eschnitzler/EmpireCore/pull/262),
  [`2a8424e`](https://github.com/eschnitzler/EmpireCore/commit/2a8424e7a89096eae2cfb0fc00233b45d853cc56))

### Documentation

- A calmer README and site, with a logo ([#262](https://github.com/eschnitzler/EmpireCore/pull/262),
  [`2a8424e`](https://github.com/eschnitzler/EmpireCore/commit/2a8424e7a89096eae2cfb0fc00233b45d853cc56))

- A calmer theme, a new logo and social preview, and a split home page
  ([#262](https://github.com/eschnitzler/EmpireCore/pull/262),
  [`2a8424e`](https://github.com/eschnitzler/EmpireCore/commit/2a8424e7a89096eae2cfb0fc00233b45d853cc56))

- **api**: Render the reference's docstrings as Markdown and give each module a real summary
  ([#262](https://github.com/eschnitzler/EmpireCore/pull/262),
  [`2a8424e`](https://github.com/eschnitzler/EmpireCore/commit/2a8424e7a89096eae2cfb0fc00233b45d853cc56))

- **readme**: A calmer showcase with the logo, a recorded run and a service table
  ([#262](https://github.com/eschnitzler/EmpireCore/pull/262),
  [`2a8424e`](https://github.com/eschnitzler/EmpireCore/commit/2a8424e7a89096eae2cfb0fc00233b45d853cc56))

### Refactoring

- **castle**: Annotate model fields with ClientInt instead of duplicate _int validators (#282)
  ([#317](https://github.com/eschnitzler/EmpireCore/pull/317),
  [`d8fee77`](https://github.com/eschnitzler/EmpireCore/commit/d8fee77df0b454ee5a1d508c2e19e75c5fdc3a50))


## v0.42.0 (2026-09-30)

### Bug Fixes

- Mailbox and help list from the login data, join_area on the castle service, event leaderboard
  leagues ([#242](https://github.com/eschnitzler/EmpireCore/pull/242),
  [`4cb3c19`](https://github.com/eschnitzler/EmpireCore/commit/4cb3c1947e70a6f9b2064a628f01f0bcba7b370a))

- **alliance**: Fill the help list from the login data and stop sending ahl
  ([#242](https://github.com/eschnitzler/EmpireCore/pull/242),
  [`4cb3c19`](https://github.com/eschnitzler/EmpireCore/commit/4cb3c1947e70a6f9b2064a628f01f0bcba7b370a))

- **alliance**: Rank 0 is the alliance leader, not rank 8
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **alliance**: Read bookmarks flat, and read your own bookmarks too
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **alliance,player,messages**: Follow up the alliance review
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **attack**: Take every camp's wall, gate and moat protection from its row, and its level where the
  row gives it ([#246](https://github.com/eschnitzler/EmpireCore/pull/246),
  [`b9baf27`](https://github.com/eschnitzler/EmpireCore/commit/b9baf275a21b5da7688ca92a7b429dc6f5863ff6))

- **auth**: Keep login secrets out of reprs and logs, and log login refusals at debug
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **auth**: Model the auth requests and replies on the client's VOs
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **auth**: Send lpp as the client does, with the email under MAIL
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **castle**: Move join_area to the castle service and return the joined area's state
  ([#242](https://github.com/eschnitzler/EmpireCore/pull/242),
  [`4cb3c19`](https://github.com/eschnitzler/EmpireCore/commit/4cb3c1947e70a6f9b2064a628f01f0bcba7b370a))

- **castle**: Name PlayerCastle's occupier as the client and the map rows do
  ([#246](https://github.com/eschnitzler/EmpireCore/pull/246),
  [`b9baf27`](https://github.com/eschnitzler/EmpireCore/commit/b9baf275a21b5da7688ca92a7b429dc6f5863ff6))

- **castle**: Read and send castle, building and resource commands as the client does
  ([#245](https://github.com/eschnitzler/EmpireCore/pull/245),
  [`81404fc`](https://github.com/eschnitzler/EmpireCore/commit/81404fccfabe88c6d98ff464a543c1af33c7b612))

- **castle**: Read reply blocks as leniently as the client
  ([#245](https://github.com/eschnitzler/EmpireCore/pull/245),
  [`81404fc`](https://github.com/eschnitzler/EmpireCore/commit/81404fccfabe88c6d98ff464a543c1af33c7b612))

- **castle**: Send dcl's CD as the client does
  ([#245](https://github.com/eschnitzler/EmpireCore/pull/245),
  [`81404fc`](https://github.com/eschnitzler/EmpireCore/commit/81404fccfabe88c6d98ff464a543c1af33c7b612))

- **client**: Ask for movements only after an mvf push, as the client does
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **client**: Hand only successful replies to on_response handlers
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **client,state**: Re-list movements after a login, announce each attack once, ignore late drop
  reports ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **gamedata**: Read horse rows as the travel booster does
  ([#259](https://github.com/eschnitzler/EmpireCore/pull/259),
  [`bd6fb65`](https://github.com/eschnitzler/EmpireCore/commit/bd6fb65c15b14bcb283185d3bff344e0903d023f))

- **login**: Keep an slt login token whatever JSON type it arrives as
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **login**: Name a refused login's GGEError and keep its code on LoginError
  ([#252](https://github.com/eschnitzler/EmpireCore/pull/252),
  [`fdd7577`](https://github.com/eschnitzler/EmpireCore/commit/fdd7577f5c006fbf787af21038b26a6b687534c3))

- **login**: Name a refused login's GGEError, and frame requests with the session's zone and room in
  one place ([#252](https://github.com/eschnitzler/EmpireCore/pull/252),
  [`fdd7577`](https://github.com/eschnitzler/EmpireCore/commit/fdd7577f5c006fbf787af21038b26a6b687534c3))

- **login**: Require joinOK into the lobby before the version check
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **login**: Run the client's handshake and build every frame as the client does
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **map**: Read a uap block's peace mode and faction protection too
  ([#246](https://github.com/eschnitzler/EmpireCore/pull/246),
  [`b9baf27`](https://github.com/eschnitzler/EmpireCore/commit/b9baf275a21b5da7688ca92a7b429dc6f5863ff6))

- **map**: Read map rows and owner records as the client does
  ([#246](https://github.com/eschnitzler/EmpireCore/pull/246),
  [`b9baf27`](https://github.com/eschnitzler/EmpireCore/commit/b9baf275a21b5da7688ca92a7b429dc6f5863ff6))

- **map**: Read map rows per area type, and add fnm, uap and kingdom on every item
  ([#246](https://github.com/eschnitzler/EmpireCore/pull/246),
  [`b9baf27`](https://github.com/eschnitzler/EmpireCore/commit/b9baf275a21b5da7688ca92a7b429dc6f5863ff6))

- **map,player**: Read dummy owner records and wsp's gaa block as the client does
  ([#246](https://github.com/eschnitzler/EmpireCore/pull/246),
  [`b9baf27`](https://github.com/eschnitzler/EmpireCore/commit/b9baf275a21b5da7688ca92a7b429dc6f5863ff6))

- **messages**: Empty the mailbox only when the current session drops
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **messages**: Fill the mailbox from the login data's sne section
  ([#242](https://github.com/eschnitzler/EmpireCore/pull/242),
  [`4cb3c19`](https://github.com/eschnitzler/EmpireCore/commit/4cb3c1947e70a6f9b2064a628f01f0bcba7b370a))

- **messages**: Tell spy logs by MessageType and read their header decoded
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **network**: End the receive loop cleanly whatever stops it
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **network**: Keep the session when splitting a message into packets fails
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **network**: Run one request per command at a time and check gdi replies
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **network**: Send nothing once the lock wait used up the timeout, refuse the lock on the receive
  thread ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **network**: Split the message stream into packets as the client does
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **network,state**: Split frames, serialise requests and reset state on a drop as the client does
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **player**: Encode a player search's name as chat text, as the client does
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **player**: Read the owner record as WorldMapOwnerInfoVO does
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **player**: Say which players a bulk lookup found, which failed and which timed out
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **pool**: Free the account when a login is interrupted
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **pool**: Make AccountPool thread-safe and take its registry explicitly
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **protocol**: Drop Packet.iter_from_bytes, which split frames unlike the client
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **protocol**: Drop the ani, gfc and sem commands the client no longer has
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **protocol**: Rename the login cooldown code as the client does and add codes 454 to 463
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **protocol**: Send commands in the joined room and escape them as the client does
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **protocol**: Write command JSON and params exactly as the client does
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **protocol**: Write outbound frames without a trailing null byte
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **ranking**: Require the league for event leaderboard pages and expose each event's league
  ([#242](https://github.com/eschnitzler/EmpireCore/pull/242),
  [`4cb3c19`](https://github.com/eschnitzler/EmpireCore/commit/4cb3c1947e70a6f9b2064a628f01f0bcba7b370a))

- **spy**: Cost NPC dungeons without the player floor and match the log to the mission
  ([#238](https://github.com/eschnitzler/EmpireCore/pull/238),
  [`3d5b5d8`](https://github.com/eschnitzler/EmpireCore/commit/3d5b5d8c7e6cd94716e4845d18454e144823f0a0))

- **spy**: Model spy reports and the spy screen fully, and add sabotage, auto-spy and reports by id
  ([#238](https://github.com/eschnitzler/EmpireCore/pull/238),
  [`3d5b5d8`](https://github.com/eschnitzler/EmpireCore/commit/3d5b5d8c7e6cd94716e4845d18454e144823f0a0))

- **spy**: Name the horse parameter horses_type, as the other senders do
  ([#238](https://github.com/eschnitzler/EmpireCore/pull/238),
  [`3d5b5d8`](https://github.com/eschnitzler/EmpireCore/commit/3d5b5d8c7e6cd94716e4845d18454e144823f0a0))

- **spy**: Read ssi's uap block as map's KingdomProtection
  ([#246](https://github.com/eschnitzler/EmpireCore/pull/246),
  [`b9baf27`](https://github.com/eschnitzler/EmpireCore/commit/b9baf275a21b5da7688ca92a7b429dc6f5863ff6))

- **spy,messages**: Model spy reports and the spy screen fully, and type spy outcomes
  ([#238](https://github.com/eschnitzler/EmpireCore/pull/238),
  [`3d5b5d8`](https://github.com/eschnitzler/EmpireCore/commit/3d5b5d8c7e6cd94716e4845d18454e144823f0a0))

- **state**: Forget the lost session's data when the connection drops
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **state**: Run state callbacks one at a time, in packet order
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

### Build System

- **ci**: Test on Python 3.13 and 3.14 and report coverage
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

### Code Style

- Format the new observability and decoding code
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

### Documentation

- A documentation site with MkDocs Material, and a showcase README
  ([#260](https://github.com/eschnitzler/EmpireCore/pull/260),
  [`575f2fa`](https://github.com/eschnitzler/EmpireCore/commit/575f2fa10f864232bcf62db9186179778ffda331))

- Build a documentation site with MkDocs Material
  ([#260](https://github.com/eschnitzler/EmpireCore/pull/260),
  [`575f2fa`](https://github.com/eschnitzler/EmpireCore/commit/575f2fa10f864232bcf62db9186179778ffda331))

- Cover the castle-list kingdom lookup, typed market goods and castle horses
  ([#260](https://github.com/eschnitzler/EmpireCore/pull/260),
  [`575f2fa`](https://github.com/eschnitzler/EmpireCore/commit/575f2fa10f864232bcf62db9186179778ffda331))

- Drop a private project's name from the changelog and pin MkDocs below 2
  ([#260](https://github.com/eschnitzler/EmpireCore/pull/260),
  [`575f2fa`](https://github.com/eschnitzler/EmpireCore/commit/575f2fa10f864232bcf62db9186179778ffda331))

- Rewrite protocol.md from the client and drop docs that describe no real API
  ([#248](https://github.com/eschnitzler/EmpireCore/pull/248),
  [`d87e6c7`](https://github.com/eschnitzler/EmpireCore/commit/d87e6c7ae9a60123e89b4b18e5c34bdd1e28f7c9))

- **login**: Say the slt login token arrives just after login() returns
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **models**: Name the client code behind every command model
  ([#240](https://github.com/eschnitzler/EmpireCore/pull/240),
  [`24768df`](https://github.com/eschnitzler/EmpireCore/commit/24768df2a731dd52af2c494f0b79791921272d03))

- **protocol**: Say outbound frames carry no null byte, and what vck and pin send
  ([#248](https://github.com/eschnitzler/EmpireCore/pull/248),
  [`d87e6c7`](https://github.com/eschnitzler/EmpireCore/commit/d87e6c7ae9a60123e89b4b18e5c34bdd1e28f7c9))

- **readme**: Turn the README into a short showcase that links to the docs
  ([#260](https://github.com/eschnitzler/EmpireCore/pull/260),
  [`575f2fa`](https://github.com/eschnitzler/EmpireCore/commit/575f2fa10f864232bcf62db9186179778ffda331))

- **state**: Say which thread state callbacks run on and what a drop does to state
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

### Features

- Send troops between your own areas, and refuse attacks below the client's minimum army
  ([#251](https://github.com/eschnitzler/EmpireCore/pull/251),
  [`3a97e6b`](https://github.com/eschnitzler/EmpireCore/commit/3a97e6b897e58a9ef5b8fd8070af93ea4fd3158c))

- **alliance**: Diplomacy, auto war, the newsletter and donations
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **alliance**: Help list, member management, diplomacy, donations and mail
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **alliance**: Kick, rerank, invite, applications and leave
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **alliance**: Read peace offers, crest layouts, crests and member stats
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **alliance**: Read the alliance help list and send help as the client does
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **attack**: Refuse attacks below the client's minimum army
  ([#251](https://github.com/eschnitzler/EmpireCore/pull/251),
  [`3a97e6b`](https://github.com/eschnitzler/EmpireCore/commit/3a97e6b897e58a9ef5b8fd8070af93ea4fd3158c))

- **castle**: Read each castle's usable horses from gpc
  ([#259](https://github.com/eschnitzler/EmpireCore/pull/259),
  [`bd6fb65`](https://github.com/eschnitzler/EmpireCore/commit/bd6fb65c15b14bcb283185d3bff344e0903d023f))

- **castle**: Send troops between your own areas with cat as the client does
  ([#251](https://github.com/eschnitzler/EmpireCore/pull/251),
  [`3a97e6b`](https://github.com/eschnitzler/EmpireCore/commit/3a97e6b897e58a9ef5b8fd8070af93ea4fd3158c))

- **castle**: Type the goods a market send carries
  ([#258](https://github.com/eschnitzler/EmpireCore/pull/258),
  [`2918734`](https://github.com/eschnitzler/EmpireCore/commit/29187340de17f557b65cc3cfb3965d98d33f6d0c))

- **client**: Add on_disconnect and remove_disconnect_callback
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **config**: Build the network.xml URL from the client's host parts
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **config**: Read the server list from network.xml
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **login**: Run the client's handshake, with its version check, timings and token
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **map**: Find map objects with fnm as the client asks, read uap and join areas with jaa
  ([#246](https://github.com/eschnitzler/EmpireCore/pull/246),
  [`b9baf27`](https://github.com/eschnitzler/EmpireCore/commit/b9baf275a21b5da7688ca92a7b429dc6f5863ff6))

- **messages**: Name the mailbox message types and decode headers as the client does
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **messages**: Read, mark, archive, delete and send mail
  ([#247](https://github.com/eschnitzler/EmpireCore/pull/247),
  [`a2848ec`](https://github.com/eschnitzler/EmpireCore/commit/a2848ec38fa530ea0e07b1f9efe7add33f77c708))

- **movements**: Keep a spy movement's S block on tracked movements
  ([#238](https://github.com/eschnitzler/EmpireCore/pull/238),
  [`3d5b5d8`](https://github.com/eschnitzler/EmpireCore/commit/3d5b5d8c7e6cd94716e4845d18454e144823f0a0))

- **movements**: Recall a movement with mcm as the client does
  ([#250](https://github.com/eschnitzler/EmpireCore/pull/250),
  [`4569440`](https://github.com/eschnitzler/EmpireCore/commit/456944047d4350536716896821df102f2c0c0d93))

- **network**: Refuse to wait for a reply on the receive thread
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **network**: Tell waiting calls what ended the connection
  ([#261](https://github.com/eschnitzler/EmpireCore/pull/261),
  [`3efb59b`](https://github.com/eschnitzler/EmpireCore/commit/3efb59bcc147b6a135553ce881a1734efb5a615b))

- **protocol**: Take only the reply that names the request for more commands
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **ranking**: Add llsw and slse, and check the library's commands against the client
  ([#248](https://github.com/eschnitzler/EmpireCore/pull/248),
  [`d87e6c7`](https://github.com/eschnitzler/EmpireCore/commit/d87e6c7ae9a60123e89b4b18e5c34bdd1e28f7c9))

- **ranking**: Add llsw and slse, and send the alliance event keys
  ([#248](https://github.com/eschnitzler/EmpireCore/pull/248),
  [`d87e6c7`](https://github.com/eschnitzler/EmpireCore/commit/d87e6c7ae9a60123e89b4b18e5c34bdd1e28f7c9))

- **spy**: Ask ssi once unless told to wait for spies
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **state**: Apply the castle list a faction join reply carries
  ([#257](https://github.com/eschnitzler/EmpireCore/pull/257),
  [`00af2ba`](https://github.com/eschnitzler/EmpireCore/commit/00af2baa7ea6855227fd728501736e10abbdba4c))

- **state,network**: Expose the callback queue depth and the degraded-frame counts
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

### Performance Improvements

- Handle high-load traffic, and drop waits the client doesn't have
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **attack**: Stop rejoining the attacking castle after fill_attack scans
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **map**: Keep owner castle positions as named tuples
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **map**: Scan without pacing and back off only when a chunk fails
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **network**: Decode messages once, as the client does, without websocket-client's UTF-8 check
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **network**: Hand whole packets straight through when nothing is pending
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **network**: Keep split packets as chunks instead of rescanning the buffer
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- **network**: Read system messages from their opening tag, not the whole buffer
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **player**: Fetch bulk player details without a delay between requests
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **state**: Scan movements only once one is due
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **state**: Validate a movement wrapper once and build the Movement in one validation
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **state**: Validate a movement's record once, not again inside its wrapper
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

### Refactoring

- Name the horse booster field horse_booster_id everywhere
  ([#256](https://github.com/eschnitzler/EmpireCore/pull/256),
  [`8b53726`](https://github.com/eschnitzler/EmpireCore/commit/8b537266da8007d67caa00cfdaaeecc743644608))

- Remove the unused async storage module
  ([#243](https://github.com/eschnitzler/EmpireCore/pull/243),
  [`bd18972`](https://github.com/eschnitzler/EmpireCore/commit/bd1897216f9995c602b82c9f7d97a9a9cf1fe24f))

- Spy enums in the enums package, one name for the horse booster
  ([#256](https://github.com/eschnitzler/EmpireCore/pull/256),
  [`8b53726`](https://github.com/eschnitzler/EmpireCore/commit/8b537266da8007d67caa00cfdaaeecc743644608))

- **castle**: Take the kingdom from the castle id
  ([#257](https://github.com/eschnitzler/EmpireCore/pull/257),
  [`00af2ba`](https://github.com/eschnitzler/EmpireCore/commit/00af2baa7ea6855227fd728501736e10abbdba4c))

- **castle**: Take the kingdom from your castle list, keyed per kingdom
  ([#257](https://github.com/eschnitzler/EmpireCore/pull/257),
  [`00af2ba`](https://github.com/eschnitzler/EmpireCore/commit/00af2baa7ea6855227fd728501736e10abbdba4c))

- **client**: Frame requests with the session's zone and room in one place
  ([#252](https://github.com/eschnitzler/EmpireCore/pull/252),
  [`fdd7577`](https://github.com/eschnitzler/EmpireCore/commit/fdd7577f5c006fbf787af21038b26a6b687534c3))

- **services**: Build the services directly instead of through a registry
  ([#239](https://github.com/eschnitzler/EmpireCore/pull/239),
  [`4e584c8`](https://github.com/eschnitzler/EmpireCore/commit/4e584c872d95c9fcf7be00c2b6fcf37deea13563))

- **spy**: Define SpyStep and SpyOutcome in the enums package
  ([#256](https://github.com/eschnitzler/EmpireCore/pull/256),
  [`8b53726`](https://github.com/eschnitzler/EmpireCore/commit/8b537266da8007d67caa00cfdaaeecc743644608))

### Testing

- Replace live-looking ids and coordinates across the tests with one made-up set
  ([#241](https://github.com/eschnitzler/EmpireCore/pull/241),
  [`cf6f711`](https://github.com/eschnitzler/EmpireCore/commit/cf6f71175a8b2e76efd4126a4edd05efc21be8c8))

- Replace live-looking ids in the shared test helpers
  ([#238](https://github.com/eschnitzler/EmpireCore/pull/238),
  [`3d5b5d8`](https://github.com/eschnitzler/EmpireCore/commit/3d5b5d8c7e6cd94716e4845d18454e144823f0a0))

- Type the new fakes and requests for mypy
  ([#255](https://github.com/eschnitzler/EmpireCore/pull/255),
  [`a1c67f9`](https://github.com/eschnitzler/EmpireCore/commit/a1c67f91e7a0301d6cb1a702a0521347290b2224))

- **castle**: Make the gcl and dcl fixtures' player and castle ids and coordinates up
  ([#245](https://github.com/eschnitzler/EmpireCore/pull/245),
  [`81404fc`](https://github.com/eschnitzler/EmpireCore/commit/81404fccfabe88c6d98ff464a543c1af33c7b612))

- **client**: Check that a command after the login carries the joined room
  ([#244](https://github.com/eschnitzler/EmpireCore/pull/244),
  [`b581bec`](https://github.com/eschnitzler/EmpireCore/commit/b581bec346942b8f40471fc5403f2c01dc44f384))

- **login**: Check the code on every typed login refusal, and cite the client for frame()
  ([#256](https://github.com/eschnitzler/EmpireCore/pull/256),
  [`8b53726`](https://github.com/eschnitzler/EmpireCore/commit/8b537266da8007d67caa00cfdaaeecc743644608))

- **movements**: Shape the recalled movement like a live mcm reply
  ([#250](https://github.com/eschnitzler/EmpireCore/pull/250),
  [`4569440`](https://github.com/eschnitzler/EmpireCore/commit/456944047d4350536716896821df102f2c0c0d93))

- **protocol**: Check the plain command ids the code uses, too
  ([#248](https://github.com/eschnitzler/EmpireCore/pull/248),
  [`d87e6c7`](https://github.com/eschnitzler/EmpireCore/commit/d87e6c7ae9a60123e89b4b18e5c34bdd1e28f7c9))

- **protocol**: Fail when a command the library uses is not in the game client
  ([#248](https://github.com/eschnitzler/EmpireCore/pull/248),
  [`d87e6c7`](https://github.com/eschnitzler/EmpireCore/commit/d87e6c7ae9a60123e89b4b18e5c34bdd1e28f7c9))

- **protocol**: Read build_command frames in the command check, and drop the aha and ahc reply
  exceptions ([#248](https://github.com/eschnitzler/EmpireCore/pull/248),
  [`d87e6c7`](https://github.com/eschnitzler/EmpireCore/commit/d87e6c7ae9a60123e89b4b18e5c34bdd1e28f7c9))

### Breaking Changes

- Empire_core.storage (GameDatabase and its write queue) and the empire-core[storage] extra are
  removed.

- Horses_type is renamed horse_booster_id on CreateAttackRequest, SendSupportRequest,
  SendTroopsRequest, CreateMarketMovementRequest and SendSpyRequest and on the send_attack,
  send_support, send_troops, send_resources, send_spy_mission, execute_instant_spy and send_sabotage
  parameters; SendSpyRequest.pay_to_travel is renamed feathers.

- **alliance**: AllianceBookmark -> Bookmark, GetAllianceBookmarksRequest -> GetBookmarksRequest,
  GetAllianceBookmarksResponse -> GetBookmarksResponse (bookmarks -> alliance_bookmarks, plus
  own_bookmarks). Bookmark.owner is a PlayerProfileBase instead of a MapObject, and None for a
  record without an OID. AllianceService.get_bookmarks() returns the GetBookmarksResponse instead of
  the ABL list.

- **alliance**: AllianceInfo.members is sorted by alliance_rank; a member entry without an OID is
  skipped instead of failing validation or reading as player 0; application_count defaults to 12
  instead of 0; GetAllianceInfoResponse.alliance is None for an A block without an AID.

- **alliance**: AllianceService.get_help_requests() and AllianceHelpListRequest are removed; read
  client.alliance.help_requests, which the login data now fills.

- **alliance**: HelpType.HEAL -> HelpType.HEAL_UNIT and HelpType.RECRUIT ->
  HelpType.RECRUITMENT_LIST, and RECRUITMENT, BUILD and LOOP_RECRUIT are new. HelpMemberRequest is
  {LID, KID} (list_id, kingdom_id) and its heal/repair/ recruit constructors are replaced by
  for_request(entry). AskHelpRequest is {ID, T} (target_id, type_id) with build/repair/recruit/heal
  constructors taking the ids the client sends. HelpAllRequest sends KID 15 and has no help_type.
  HelpAllResponse, HelpMemberResponse and HelpRequestNotification are removed.
  AllianceService.help_all() returns None instead of HelpAllResponse;
  help_member_heal/help_member_repair/help_member_recruit -> help_member(request);
  request_heal_help(castle_id) -> request_heal_help(hospital_entry_id, hospital_list_id);
  request_repair_help(castle_id, building_id) -> request_repair_help(building_id);
  request_recruit_help(castle_id) -> request_recruit_help(recruit_id, help_type); the request_*
  methods return bool.

- **alliance**: PlayerProfileBase.is_leader (and so AllianceMember and PlayerOwnerInfo) is True for
  alliance_rank 0 instead of 8, and is_leader and is_officer are False for a player outside an
  alliance.

- **alliance,player,messages**: PlayerProfileBase (AllianceMember, PlayerOwnerInfo) loses
  glory_points (CF), highest_glory_points (HF) and title_index (TI); they stay in model_extra.
  alliance_rank is int | None, None for a missing or unreadable AR, where it was 0.
  AllianceInfo.members puts members without a rank last. MessageInfo.seconds_since_sent may be None.
  Also missing from the bookmark commit's footer: Bookmark.name is str | None defaulting to None,
  where AllianceBookmark.name was str defaulting to "".

- **attack**: After a fill_attack that scanned the target's tile the session is left on the map;
  castle-scoped reads other than client.army methods need client.castle.select() first.

- **attack**: Fill_attack raises AttackBelowMinimumError when the waves carry fewer units than the
  target's minimum, where it used to return them; send_attack(capacity=...) raises it before sending
  where it used to send and return False.

- **auth**: LoginRequest fields are the client's (NOM, PW, LT, LANG, CONM, RTM, ...):
  username/password/language/app_id aliases NM/PW/ L/AID become NOM/PW/LANG/AID with the other
  C2SLoginVO keys added. PlayerData is removed, as are LoginResponse.player and session_id.
  RegisterRequest sends PN/PW/... instead of NM/PW/EM/L and has no email;
  RegisterResponse.error_message is replaced by player_id and suggested_names.
  CheckUsernameAvailableRequest and CheckUsernameExistsRequest send PN and NOM instead of NM;
  CheckUsernameAvailableResponse.available and CheckUsernameExistsResponse.exists are removed.

- **auth**: PasswordRecoveryRequest has one required field, email, sent as MAIL; the EM and NM
  fields (email, username) are removed.

- **castle**: Building requests take object_id (OID) instead of castle_id/building_id (CID/BID):
  BuildRequest.building_type (BT) -> wod_id (WID) plus rotation, pay_with_rubies, private_offer_id
  and district_object_id; TimeSkipBuildingRequest.item_id (IID) -> minute_skip (MST);
  UpgradeWallRequest.wall_type (WT) -> object_id; BuyExtensionRequest.extension_type (ET) -> x, y,
  rotation, expansion_type (CT); CollectExtensionGiftRequest.extension_id (EID) -> object_id;
  RepairAllRequest has no fields. Every building reply's old fields (building_id, completion_time,
  new_level, resources_gained, rubies_spent, new_completion_time, buildings_repaired) are replaced
  by the blocks the client reads. GetResourcesRequest sends AID and KID; GetResourcesResponse is the
  flat grc block (castle_id, kingdom_id and the 11 resources) instead of resources/storage_capacity;
  client.castle.get_resources(castle_id, kingdom_id) returns it instead of ResourceAmount | None.
  GetProductionRequest has no castle_id; client.castle.get_production() takes no castle id and
  returns CastleProductionArea instead of a (production, consumption) pair. ProductionRates and
  protocol.base.ResourceAmount are removed. GetResourcesRequest/Response and
  GetProductionRequest/Response moved from castle.models.actions to castle.models.resources.
  CastleInfo fields have no AI[n] aliases; CastleInfo.abandon_outpost_seconds,
  cancel_abandon_seconds and no_abandon_seconds default to 0 instead of -1.

- **castle**: CastleService.send_resources annotates goods as dict[Resource, int] (a valid wire key
  such as "W" still converts); unknown keys, zero, negative or non-int amounts, an empty dict and
  goods from more than one tab now raise UnsendableGoodsError instead of being sent.

- **castle**: Client.map.join_area(x, y, kingdom) -> bool is now client.castle.join_area(x, y,
  kingdom_id) -> SelectCastleResponse, which raises CommandError on a refusal instead of returning
  False. JoinAreaRequest moves from empire_core.map (and empire_core.map.models) to
  empire_core.castle (and empire_core.castle.models), and its field kingdom is now kingdom_id;
  empire_core.protocol.models still exports it.

- **castle**: PlayerCastle.capturer_id -> occupier_id, PlayerCastle.is_being_captured ->
  is_occupied.

- **castle**: Signatures changed (old -> new):
  - CastleService.select(castle_id, kingdom_id=GREEN, timeout) -> select(castle_id, timeout)
  - CastleService.join(castle_id, kingdom_id=GREEN, timeout) -> join(castle_id, timeout)
  - CastleService.get_resources(castle_id, kingdom_id=GREEN, timeout) -> get_resources(castle_id, timeout)
  - CastleService.send_resources(..., *, kingdom_id=GREEN, ...) -> kingdom_id removed
  - CastleService.transfer_units_to_kingdom(..., *, source_kingdom_id=GREEN, ...) -> source_kingdom_id removed
  - AllianceService.donate(castle_id, kingdom, donation, timeout) -> donate(castle_id, donation, timeout)
  - AttackService.send_attack(kingdom_id=GREEN) -> send_attack(kingdom_id=None), read from the source position New raises: UnknownCastleError when the castle is not in client.state.get_castles(), from the five castle methods above, donate, every ArmyService method (which joined in GREEN before), AttackService.read_inventory, fill_waves without an inventory, fill_attack when it reads the castle's kingdom, position or inventory (it assumed GREEN and 0:0 before), and send_attack without kingdom_id when no area of yours is at the source position; CastleService.rename raises it instead of a bare ValueError. AmbiguousCastleError from all of those, and from CastleService.get_details, GameState.get_castle_last_updated / get_castle_age and GetDetailedCastleResponse.castle, when an id (or send_attack's source position) matches your castles in several kingdoms. GameState.castles and Player.castles are keyed by (Kingdom, castle id) instead of castle id. CastleInfo.kingdom_id and state Castle.kingdom_id take the row's own kingdom over the block KID.

- **castle**: StorageCapacity fields and Resources.wood_cap, stone_cap and food_cap are int | float
  instead of int, and ConstructionList.slot_count is int | float. Also missing from the footer of
  1610ee9: TimeSkipBuildingRequest.item_id (IID, an int) became minute_skip (MST, a str).

- **client**: On_response handlers (and client._register_handler callbacks) no longer receive
  replies with a non-zero error code.

- **client,state**: Connection.on_disconnect is now called with the generation of the session that
  dropped (Callable[[int], None]); listeners added with add_disconnect_listener are still called
  with no arguments. The client sends gam on mvf only; the server pushes gam after login.

- **gamedata**: HorseStats.unit_boost, market_boost and spy_boost are int, not float.

- **login**: A refused login's LoginError message is now "Auth failed: <NAME> (<code>)" instead of
  "Auth failed with code <code>", and the token refusal message carries the code too.

- **login**: Login() fails with EmpireTimeoutError ("Room join (joinOK) timed out") when joinOK does
  not arrive, and with LoginError when the joined room is not the lobby, instead of logging in with
  room
  -1.

- **login**: LOGIN_DEFAULTS no longer has CONM, RTM or LT; CONM and RTM are measured. The zone login
  sends the configured client build number. login() sends vck and fails with ClientVersionError when
  the server refuses the version, and EmpireTimeoutError when vck is not answered; the verChk
  timeout message is now "API version check (verChk) timed out". The lli name and password are
  encoded with encode_json_text. A banned account raises AccountBannedError and an account on
  another server WrongServerError (both LoginError subclasses) instead of a plain LoginError. The
  missing-credentials message is "Username and a password or login token are required". Generated
  AIDs are no longer padded to 19 digits.

- **map**: FindNPCRequest (NT, L, KID) -> FindNextMapObjectRequest (area_type/T, kingdom/KID,
  min_level/LMIN, max_level/LMAX, owner_id/NID). FindNPCResponse (npcs) -> FindNextMapObjectResponse
  (x, y, area). NPCLocation is removed.

- **map**: MapAreaItem.item_type is MapItemType, and from_list(row, kingdom=Kingdom.GREEN) raises
  ValueError for an empty row or an area type the client reads no row of. owner_id is int | None
  (None where the type names no owner; NPC owners stay negative, e.g. -300, instead of -1).
  location_id is int | None as sent (-300 stays -300). keep/wall/gate/tower/moat_level are None for
  a type without levels (was 0). is_relocating means a four-field castle row naming a player (was
  field 19 of a type-1 row); get_moving_flags keys on that player (occupier_id). Removed:
  MapAreaItem.player_id (use owner_id), has_owner_field (owner_id is not None), capturer_id and
  is_being_captured (occupier_id, is_occupied), camp_kingdom_id (kingdom), invasion_camp_field
  (victory_count, or camp_id for daimyo camps), type_name (item_type.name), is_moving_flag,
  OWNED_AREA_TYPES and FACTION_LANDMARK_TYPES. INVASION_AREA_TYPES includes NOMAD_CAMP.
  parse_area_rows keeps rows shorter than four fields and counts unreadable ones. ScanResult has a
  kingdom field after objects. MapObject.area_positions
  -> castle_positions (list[OwnerCastlePosition]), village_positions -> list[OwnerCastlePosition]; glory_points (CF), highest_glory_points (HF) and storm_title_id (TI) removed; alliance_name is "" when unset; prefix_title and suffix_title are None unless sent; via_refer_a_friend (IRF) added. AllianceCrest and AllianceEmblem moved to empire_core.map.models.owners. OwnerFaction.protection_status defaults to 0 (was -1). OwnerCastlePosition.area_type is None when missing (was 0).

- **map**: MapScanner.scan_kingdom / scan_chunks and MapService.scan_kingdom / scan_chunks default
  chunk_delay 0.2 -> 0.0.

- **map**: NoobProtection -> KingdomProtection, and GetMapAreaResponse.noob_protection ->
  protection. kingdom_id is int | None.

- **map**: OwnerCastlePosition (MapObject, MovementOwner and PlayerProfile castle_positions /
  village_positions) is a NamedTuple, not a BasePayload: model_dump() / model_validate() /
  to_payload() and extra keys are gone (use _asdict(), or OwnerCastlePosition(*row)); it compares
  equal to a plain tuple, and dumping its owner record gives tuples for AP and VP instead of dicts.

- **map,player**: An owner record with a truthy DUM keeps only OID (name "", every other field at
  its default). SearchPlayerResponse.area is a MapArea (items, owners), not a GetMapAreaResponse.
  MapAreaItem has a new is_plot_row field that is_relocating reads.

- **messages**: Messages.MESSAGE_TYPE_SPY_PLAYER and MESSAGE_TYPE_SPY_NPC are removed; use
  MessageType.SPY_PLAYER and MessageType.SPY_NPC. SpyLogHeader.area_name is decoded.

- **network**: Concurrent request()/send(wait=True) callers of the same command are served one at a
  time, and time queued behind an earlier one counts against their timeout, so a caller can now time
  out without having sent anything. Test doubles of Connection.request must accept the new accepts
  keyword.

- **player**: PlayerProfileBase fields renamed or retyped: special_ability -> is_searching_alliance
  (bool); resource_request_date -> relocation_remaining_seconds; vip_flag (int) -> has_vip_flag
  (bool); premium_flag (int) -> has_premium_flag (bool); AllianceMember.is_in_ruins -> is_ruin;
  alliance_id defaults to -1 instead of 0 (GetPlayerInfoResponse.alliance_id too); title_prefix and
  title_suffix default to None instead of 0 and -1; AllianceMember.name defaults to "" instead of
  "Unknown".

- **player**: PlayerService.get_player_details_bulk returns a PlayerDetailsBulkResult instead of a
  dict (the old dict is its found); timeout is now the wait for each reply instead of for all of
  them (default 5.0 instead of 10.0), and the requests go out one at a time.

- **player**: PlayerService.get_player_details_bulk send_delay default 0.05 -> 0.0.

- **player**: SearchPlayerRequest (and search_player_by_name) sends PN encoded as chat text: ' as
  &145;, " as &quot;, % as &percnt;, a backslash as %5C. A caller who encoded the name themselves
  must stop doing so.

- **pool**: AccountPool(registry=None) -> AccountPool(registry); pass an AccountRegistry (load it
  with registry.load(file_path=...)). The pool no longer falls back to
  empire_core.accounts.accounts, and AccountPool.registry is a plain attribute.

- **protocol**: GGECommand.ANI, GGECommand.GFC and GGECommand.SEM are removed.

- **protocol**: GGEError.LOGIN_COOLDOWN is renamed to LOGIN_COOLDOWN_ACTIVE.
  empire_core.config.ServerError is removed; use GGEError.LOGIN_COOLDOWN_ACTIVE instead of
  ServerError.LOGIN_COOLDOWN.

- **protocol**: Json_text raises ValueError for NaN and infinities, and TypeError for values JSON
  has no form for; floats are written as JavaScript writes them. build_command sends False as
  <RoundHouseKick> and True as "true".

- **protocol**: Packet.build_xt(request_id=...) is renamed to room_id= and now defaults to -1
  instead of 1, as does the new BaseRequest.to_packet(room_id=...). Frames built without a room id
  now carry -1; pass client.connection.room_id. Request JSON is compact and keeps non-ASCII
  characters, '%' in any string param is sent as '&percnt;' and "'" is removed.

- **protocol**: Packet.iter_from_bytes is removed.

- **protocol**: Packet.to_bytes() no longer appends "\0".

- **protocol**: Send()/request_packet() for gaa, ssi, ain, grc, dfc, mcm, jaa (by position), csm,
  cra, cds and cat no longer return a successful reply that names another request; they wait for the
  matching one and raise EmpireTimeoutError if none comes. A gaa reply without KID that has rows is
  refused.

- **ranking**: League_type_id no longer defaults to -1 on RankingService.get_ranking_list,
  get_own_ranking_page and get_ranking_window, nor on GetRankingListRequest (llsp) and
  GetRankingWindowRequest (llsw); pass client.events.get_league_id(event_id) for the event's league,
  or -1 for the donation ranking.

- **services**: Empire_core.services.register_service, get_registered_services, the registry behind
  them, BaseService._service_name and EmpireClient._services are removed. A service is added by
  building it in EmpireClient._attach_services().

- **spy**: SpyProtection is removed; SpyTargetArea.protection is a KingdomProtection.
  beginner_protection_seconds -> noob_protection_seconds, is_beginner_protected ->
  is_noob_protected, faction_protection_status -> protection_status, faction_protection_seconds (int
  | None) -> protection_seconds (int, 0 when absent).

- **spy**: SpyService.execute_instant_spy no longer waits for spies by default; pass
  wait_for_spies=8 for the previous behaviour.

- **spy,messages**: Renamed messages models: BattleSpyDataRequest -> GetSpyReportRequest,
  BattleSpyDataResponse -> SpyReportResponse, SpyCastleInfo -> SpyReportArea (castle_name -> name;
  KL/WL/GL/TL/ML default 0 instead of -1, as int(undefined) in the client; area_type, x and y are
  required instead of defaulting to -1, area_type a MapItemType; kingdom is a Kingdom defaulting to
  Kingdom.GREEN instead of -1). BattleSpyDataResponse.target -> SpyReportResponse.area.
  SpyReportResponse.message_id defaults to None instead of 0. empire_core.SpyCastleInfo is gone;
  empire_core exports SpyReportArea, SpyReportResponse, SpyOutcome and SpyStep.
  SendSpyRequest.precision -> accuracy_or_damage; pay_to_travel 1 now sends horses_type -1.
  SpyResult fields success, reason, spy_data, defending_castellan, target and army -> outcome, step,
  error, message_id, report, mission (success and army are properties; the report's fields are on
  report): reason "sne_timeout" -> SpyOutcome.TIMEOUT, "ssi_failed_*"/"csm_failed_*"/"bsd_failed_*"
  -> COMMAND_FAILED with step and error, bsd error 130 or 66 -> NO_SPY_DATA, the others -> the
  SpyOutcome member of the same name. NPC targets are costed without the 5% floor, so
  execute_instant_spy can send a different number of spies. SpyScreenInfoResponse counts are read
  through int(). ForwardSpyLogRequest's payload is {"MID", "PID"} in that order. forward_report
  returns True for error 167.

- **state**: After an unexpected disconnect or close(), client.state holds no player, castles or
  movements until the next login refills it; previously the old session's data stayed readable.

- **state**: State callbacks no longer run concurrently; a callback that blocks (waiting for a
  reply, for example) now delays every callback queued behind it. Hand long work to another thread.


## v0.41.0 (2026-09-30)

### Bug Fixes

- **alliance**: Read the alliance chat log from CM as the client does
  ([#235](https://github.com/eschnitzler/EmpireCore/pull/235),
  [`c28e42e`](https://github.com/eschnitzler/EmpireCore/commit/c28e42ef087ce772cf8e3b9ef864ba6562acd0c9))

- **army**: Read RUT arrays and odd gcu values as the client does, and keep bup off the hospital
  ([#218](https://github.com/eschnitzler/EmpireCore/pull/218),
  [`c665907`](https://github.com/eschnitzler/EmpireCore/commit/c665907d0fda08acbb30cfee3a70a403dd7957c3))

- **army**: Send army and hospital commands as the client's command objects do
  ([#218](https://github.com/eschnitzler/EmpireCore/pull/218),
  [`c665907`](https://github.com/eschnitzler/EmpireCore/commit/c665907d0fda08acbb30cfee3a70a403dd7957c3))

- **attack**: Keep cra owner records by the client's truthiness of OID
  ([#226](https://github.com/eschnitzler/EmpireCore/pull/226),
  [`7db5537`](https://github.com/eschnitzler/EmpireCore/commit/7db5537e3bf3881c370474bd072e034704d593ad))

- **attack**: Require the commander on CreateAttackRequest
  ([#220](https://github.com/eschnitzler/EmpireCore/pull/220),
  [`c4d5791`](https://github.com/eschnitzler/EmpireCore/commit/c4d5791e3ad94336d467962f28381e79bafbcca5))

- **castle**: Keep a listed castle without a name, and leave out quietly the rows that name no
  castle ([#230](https://github.com/eschnitzler/EmpireCore/pull/230),
  [`fbc8b75`](https://github.com/eschnitzler/EmpireCore/commit/fbc8b75e51547062730cc75bfb2db76c90f3de2a))

- **castle,movements**: Send arc in the client's order and encoding, and gam with no castle
  ([#215](https://github.com/eschnitzler/EmpireCore/pull/215),
  [`aae83e4`](https://github.com/eschnitzler/EmpireCore/commit/aae83e414e44efca3f1d2c2ee2a6a9185ebef6c6))

- **enums**: Drop enum members the client does not define
  ([#223](https://github.com/eschnitzler/EmpireCore/pull/223),
  [`37bb461`](https://github.com/eschnitzler/EmpireCore/commit/37bb4618266ca770b93e97c682353a1eb1ff2fd0))

- **enums**: Make the enums match the client's constants
  ([#223](https://github.com/eschnitzler/EmpireCore/pull/223),
  [`37bb461`](https://github.com/eschnitzler/EmpireCore/commit/37bb4618266ca770b93e97c682353a1eb1ff2fd0))

- **gamedata**: A league row without an event id matches no event
  ([#228](https://github.com/eschnitzler/EmpireCore/pull/228),
  [`a755b53`](https://github.com/eschnitzler/EmpireCore/commit/a755b53df62f48ce50ccd6acc9fe8ed827df4497))

- **gamedata**: Give falsy values the client's default, and read the new tables with parseInt
  ([#219](https://github.com/eschnitzler/EmpireCore/pull/219),
  [`79957ed`](https://github.com/eschnitzler/EmpireCore/commit/79957ed0ad310f9b15dc6daeec5817ac4dad9490))

- **gamedata**: Keep a cached level of 0 instead of reading it as missing
  ([#224](https://github.com/eschnitzler/EmpireCore/pull/224),
  [`825b77f`](https://github.com/eschnitzler/EmpireCore/commit/825b77fb57d5b0904447560b1d5a079193c8bc77))

- **gamedata**: Load the default game data once, and back off after a failed load
  ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- **gamedata**: Load the id enums lazily, and guard the generator against the cache file
  ([#224](https://github.com/eschnitzler/EmpireCore/pull/224),
  [`825b77f`](https://github.com/eschnitzler/EmpireCore/commit/825b77fb57d5b0904447560b1d5a079193c8bc77))

- **gamedata**: Name researches and construction items by group and level, and report name changes
  ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- **gamedata**: Quote generated strings the way ruff format does
  ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- **gamedata**: Raise a remembered load failure without its old traceback, and open the ids PR when
  the branch is already pushed ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- **gamedata**: Read unit and tool rows with the client's keys, types and defaults
  ([#219](https://github.com/eschnitzler/EmpireCore/pull/219),
  [`79957ed`](https://github.com/eschnitzler/EmpireCore/commit/79957ed0ad310f9b15dc6daeec5817ac4dad9490))

- **models**: Build rst and csm as the client does
  ([#230](https://github.com/eschnitzler/EmpireCore/pull/230),
  [`fbc8b75`](https://github.com/eschnitzler/EmpireCore/commit/fbc8b75e51547062730cc75bfb2db76c90f3de2a))

- **models**: Read each castle list row by its area type's layout
  ([#230](https://github.com/eschnitzler/EmpireCore/pull/230),
  [`fbc8b75`](https://github.com/eschnitzler/EmpireCore/commit/fbc8b75e51547062730cc75bfb2db76c90f3de2a))

- **protocol**: Read an int too large for a JS number as none, and say where the row readers are
  more lenient than the client ([#235](https://github.com/eschnitzler/EmpireCore/pull/235),
  [`c28e42e`](https://github.com/eschnitzler/EmpireCore/commit/c28e42ef087ce772cf8e3b9ef864ba6562acd0c9))

- **protocol**: Read the refer-a-friend flag through parseInt, and warn only on unreadable rows
  ([#226](https://github.com/eschnitzler/EmpireCore/pull/226),
  [`7db5537`](https://github.com/eschnitzler/EmpireCore/commit/7db5537e3bf3881c370474bd072e034704d593ad))

- **ranking**: Take the highscore list types from the client, and call LID the league type id
  ([#228](https://github.com/eschnitzler/EmpireCore/pull/228),
  [`a755b53`](https://github.com/eschnitzler/EmpireCore/commit/a755b53df62f48ce50ccd6acc9fe8ed827df4497))

- **spy**: Check a caught report's position too, and take the payment options by keyword
  ([#236](https://github.com/eschnitzler/EmpireCore/pull/236),
  [`a76006b`](https://github.com/eschnitzler/EmpireCore/commit/a76006bf12e0b2d78b70ce986a871e9f9ec73bdc))

- **spy**: Pay for a spy mission only when asked
  ([#236](https://github.com/eschnitzler/EmpireCore/pull/236),
  [`a76006b`](https://github.com/eschnitzler/EmpireCore/commit/a76006bf12e0b2d78b70ce986a871e9f9ec73bdc))

- **spy**: Read the csm reply's movement from A as the client does
  ([#236](https://github.com/eschnitzler/EmpireCore/pull/236),
  [`a76006b`](https://github.com/eschnitzler/EmpireCore/commit/a76006bf12e0b2d78b70ce986a871e9f9ec73bdc))

- **spy**: Wait for this mission's own report, and name the paid options as the other senders do
  ([#236](https://github.com/eschnitzler/EmpireCore/pull/236),
  [`a76006b`](https://github.com/eschnitzler/EmpireCore/commit/a76006bf12e0b2d78b70ce986a871e9f9ec73bdc))

- **spy,defense**: Fix what a live run of the stack found
  ([#236](https://github.com/eschnitzler/EmpireCore/pull/236),
  [`a76006b`](https://github.com/eschnitzler/EmpireCore/commit/a76006bf12e0b2d78b70ce986a871e9f9ec73bdc))

- **types**: Key the camp offset and landmark level tables by their enums
  ([#225](https://github.com/eschnitzler/EmpireCore/pull/225),
  [`47deee9`](https://github.com/eschnitzler/EmpireCore/commit/47deee9d5d89056303159825041639de8737d3ef))

### Build System

- **release**: List every breaking change in the changelog and release notes
  ([#232](https://github.com/eschnitzler/EmpireCore/pull/232),
  [`510c220`](https://github.com/eschnitzler/EmpireCore/commit/510c2200a92584660a75b8415aaf21a69865be98))

### Documentation

- Describe the research names and the name-change list
  ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- Keep client references out of Flank's summary and spy_type's description
  ([#223](https://github.com/eschnitzler/EmpireCore/pull/223),
  [`37bb461`](https://github.com/eschnitzler/EmpireCore/commit/37bb4618266ca770b93e97c682353a1eb1ff2fd0))

- Name where every runtime id input comes from, and require the attack commander
  ([#220](https://github.com/eschnitzler/EmpireCore/pull/220),
  [`c4d5791`](https://github.com/eschnitzler/EmpireCore/commit/c4d5791e3ad94336d467962f28381e79bafbcca5))

- **gamedata**: Say which columns the id enum members keep, and that GameData keeps the raw rows of
  the id tables ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- **gamedata**: Show GameData.record in the GameData docstring and the README imports
  ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- **models**: Describe where each request's runtime ids come from
  ([#220](https://github.com/eschnitzler/EmpireCore/pull/220),
  [`c4d5791`](https://github.com/eschnitzler/EmpireCore/commit/c4d5791e3ad94336d467962f28381e79bafbcca5))

- **models**: Keep field descriptions to what each field is
  ([#225](https://github.com/eschnitzler/EmpireCore/pull/225),
  [`47deee9`](https://github.com/eschnitzler/EmpireCore/commit/47deee9d5d89056303159825041639de8737d3ef))

- **models**: Say where castle resources come from, and point building ids at BuildResponse
  ([#225](https://github.com/eschnitzler/EmpireCore/pull/225),
  [`47deee9`](https://github.com/eschnitzler/EmpireCore/commit/47deee9d5d89056303159825041639de8737d3ef))

- **ranking**: Say llsp's LID is the event's league, or -1
  ([#236](https://github.com/eschnitzler/EmpireCore/pull/236),
  [`a76006b`](https://github.com/eschnitzler/EmpireCore/commit/a76006bf12e0b2d78b70ce986a871e9f9ec73bdc))

- **ranking,alliance**: Say llsp pages event leaderboards and that the server answers acl
  ([#236](https://github.com/eschnitzler/EmpireCore/pull/236),
  [`a76006b`](https://github.com/eschnitzler/EmpireCore/commit/a76006bf12e0b2d78b70ce986a871e9f9ec73bdc))

- **services**: Name the call that returns each runtime id a method takes
  ([#220](https://github.com/eschnitzler/EmpireCore/pull/220),
  [`c4d5791`](https://github.com/eschnitzler/EmpireCore/commit/c4d5791e3ad94336d467962f28381e79bafbcca5))

### Features

- **defense**: Read your own castle's defense with dfc, and name sdi for support
  ([#236](https://github.com/eschnitzler/EmpireCore/pull/236),
  [`a76006b`](https://github.com/eschnitzler/EmpireCore/commit/a76006bf12e0b2d78b70ce986a871e9f9ec73bdc))

- **enums**: Add Flank.REINFORCEMENT_SUMMARY and cite the client's constants
  ([#223](https://github.com/eschnitzler/EmpireCore/pull/223),
  [`37bb461`](https://github.com/eschnitzler/EmpireCore/commit/37bb4618266ca770b93e97c682353a1eb1ff2fd0))

- **enums**: Type attack, spy, castle and map inputs with the client's constants
  ([#216](https://github.com/eschnitzler/EmpireCore/pull/216),
  [`675b87f`](https://github.com/eschnitzler/EmpireCore/commit/675b87ffa5c274a1945339094ddc2713892658da))

- **enums**: Type finite inputs with the client's constants
  ([#216](https://github.com/eschnitzler/EmpireCore/pull/216),
  [`675b87f`](https://github.com/eschnitzler/EmpireCore/commit/675b87ffa5c274a1945339094ddc2713892658da))

- **gamedata**: Carry each id's fixed data and link it to the loaded game data
  ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- **gamedata**: Generate enums for buildings, researches, construction items, events and more
  ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- **gamedata**: Generate id enums from the items data
  ([#224](https://github.com/eschnitzler/EmpireCore/pull/224),
  [`825b77f`](https://github.com/eschnitzler/EmpireCore/commit/825b77fb57d5b0904447560b1d5a079193c8bc77))

- **gamedata**: Give the id enums their rows' fixed data, and look full records up on GameData
  ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- **gamedata**: Look up game-data rows by their unique keys
  ([#217](https://github.com/eschnitzler/EmpireCore/pull/217),
  [`90fe2d3`](https://github.com/eschnitzler/EmpireCore/commit/90fe2d37bf0341566cb812412c735a8c5c748419))

### Refactoring

- Consolidate duplicated helpers ([#226](https://github.com/eschnitzler/EmpireCore/pull/226),
  [`7db5537`](https://github.com/eschnitzler/EmpireCore/commit/7db5537e3bf3881c370474bd072e034704d593ad))

- Import models from their area packages and move the enums up
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Merge the commander services into commanders.service
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Move models and services into per-area packages (renames only)
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Move the owner records from movements to map.models.owners
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Name currency 1 and 2 coins and rubies
  ([#227](https://github.com/eschnitzler/EmpireCore/pull/227),
  [`e1a20f3`](https://github.com/eschnitzler/EmpireCore/commit/e1a20f386c2648537f3e65507bae44799a3c3c32))

- Organise the library by game area ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Split the alliance models into info, help and search
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Split the army models into units, production and hospital
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Split the attack models by command group, waves to army, spy commands to spy
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Split the castle models into castles, details and actions
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Split the equipment models out of the commander roster
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Split the map models into items and areas
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Take Kingdom, not Kingdom | int, and build the touched models to spec
  ([#230](https://github.com/eschnitzler/EmpireCore/pull/230),
  [`fbc8b75`](https://github.com/eschnitzler/EmpireCore/commit/fbc8b75e51547062730cc75bfb2db76c90f3de2a))

- **alliance**: Drop the chat helpers that duplicate AllianceService
  ([#234](https://github.com/eschnitzler/EmpireCore/pull/234),
  [`8f0bd0a`](https://github.com/eschnitzler/EmpireCore/commit/8f0bd0ac51a4901cd9a6923742a5115c7f7a2ee4))

- **castle**: Type the jca and arc kingdom and area type inputs, and describe jca
  ([#216](https://github.com/eschnitzler/EmpireCore/pull/216),
  [`675b87f`](https://github.com/eschnitzler/EmpireCore/commit/675b87ffa5c274a1945339094ddc2713892658da))

- **client**: Reach the area helpers through their services
  ([#234](https://github.com/eschnitzler/EmpireCore/pull/234),
  [`8f0bd0a`](https://github.com/eschnitzler/EmpireCore/commit/8f0bd0ac51a4901cd9a6923742a5115c7f7a2ee4))

- **combat**: Name effect types with CombatEffectType
  ([#223](https://github.com/eschnitzler/EmpireCore/pull/223),
  [`37bb461`](https://github.com/eschnitzler/EmpireCore/commit/37bb4618266ca770b93e97c682353a1eb1ff2fd0))

- **enums**: Keep every enum in the utils.enums package
  ([#222](https://github.com/eschnitzler/EmpireCore/pull/222),
  [`af04c1d`](https://github.com/eschnitzler/EmpireCore/commit/af04c1d3ed9a6de4636fb7b66eca84b3605d062d))

- **enums**: One enum per id space, with WearerType as the client has it
  ([#216](https://github.com/eschnitzler/EmpireCore/pull/216),
  [`675b87f`](https://github.com/eschnitzler/EmpireCore/commit/675b87ffa5c274a1945339094ddc2713892658da))

- **enums**: Spell members as the client does where only the spelling differed
  ([#223](https://github.com/eschnitzler/EmpireCore/pull/223),
  [`37bb461`](https://github.com/eschnitzler/EmpireCore/commit/37bb4618266ca770b93e97c682353a1eb1ff2fd0))

- **gamedata**: Drop the implicit game data behind the id enums, and look records up on GameData
  ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- **map**: Type the client the map scanner uses
  ([#234](https://github.com/eschnitzler/EmpireCore/pull/234),
  [`8f0bd0a`](https://github.com/eschnitzler/EmpireCore/commit/8f0bd0ac51a4901cd9a6923742a5115c7f7a2ee4))

- **models**: Compare with enums instead of raw ids and labels
  ([#223](https://github.com/eschnitzler/EmpireCore/pull/223),
  [`37bb461`](https://github.com/eschnitzler/EmpireCore/commit/37bb4618266ca770b93e97c682353a1eb1ff2fd0))

- **models**: Drop the hand-written location type names
  ([#230](https://github.com/eschnitzler/EmpireCore/pull/230),
  [`fbc8b75`](https://github.com/eschnitzler/EmpireCore/commit/fbc8b75e51547062730cc75bfb2db76c90f3de2a))

- **models**: Share the gcu model, type the army replies with it, and drop ProductionListType
  ([#218](https://github.com/eschnitzler/EmpireCore/pull/218),
  [`c665907`](https://github.com/eschnitzler/EmpireCore/commit/c665907d0fda08acbb30cfee3a70a403dd7957c3))

- **models**: Skip unreadable rows and blocks with one set of helpers
  ([#226](https://github.com/eschnitzler/EmpireCore/pull/226),
  [`7db5537`](https://github.com/eschnitzler/EmpireCore/commit/7db5537e3bf3881c370474bd072e034704d593ad))

- **movements**: Move the tracked Movement into the movements area
  ([#234](https://github.com/eschnitzler/EmpireCore/pull/234),
  [`8f0bd0a`](https://github.com/eschnitzler/EmpireCore/commit/8f0bd0ac51a4901cd9a6923742a5115c7f7a2ee4))

- **protocol**: Encode and decode text only as the client does
  ([#226](https://github.com/eschnitzler/EmpireCore/pull/226),
  [`7db5537`](https://github.com/eschnitzler/EmpireCore/commit/7db5537e3bf3881c370474bd072e034704d593ad))

- **protocol**: Keep the client's JavaScript conversions in one module
  ([#226](https://github.com/eschnitzler/EmpireCore/pull/226),
  [`7db5537`](https://github.com/eschnitzler/EmpireCore/commit/7db5537e3bf3881c370474bd072e034704d593ad))

- **services**: Look an own castle up in the state in one place
  ([#226](https://github.com/eschnitzler/EmpireCore/pull/226),
  [`7db5537`](https://github.com/eschnitzler/EmpireCore/commit/7db5537e3bf3881c370474bd072e034704d593ad))

- **types**: Take Kingdom, not Kingdom | int
  ([#230](https://github.com/eschnitzler/EmpireCore/pull/230),
  [`fbc8b75`](https://github.com/eschnitzler/EmpireCore/commit/fbc8b75e51547062730cc75bfb2db76c90f3de2a))

### Testing

- Enforce the area layering, and point the docs at the new layout
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- Forget the default game data after every test
  ([#231](https://github.com/eschnitzler/EmpireCore/pull/231),
  [`266e006`](https://github.com/eschnitzler/EmpireCore/commit/266e00655f28518eec18741a70032aa855854755))

- Mirror the area packages in the test tree
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- **attack**: Give the cra enum test its commander so it can fail
  ([#220](https://github.com/eschnitzler/EmpireCore/pull/220),
  [`c4d5791`](https://github.com/eschnitzler/EmpireCore/commit/c4d5791e3ad94336d467962f28381e79bafbcca5))

- **gamedata**: Keep CombatEffectType's ids within the generated EffectType
  ([#224](https://github.com/eschnitzler/EmpireCore/pull/224),
  [`825b77f`](https://github.com/eschnitzler/EmpireCore/commit/825b77fb57d5b0904447560b1d5a079193c8bc77))

- **gamedata**: Read row models out of generic annotations on Python 3.10
  ([#217](https://github.com/eschnitzler/EmpireCore/pull/217),
  [`90fe2d3`](https://github.com/eschnitzler/EmpireCore/commit/90fe2d37bf0341566cb812412c735a8c5c748419))

- **map**: Watch the map areas logger that reports skipped area rows
  ([#233](https://github.com/eschnitzler/EmpireCore/pull/233),
  [`0c4ad8f`](https://github.com/eschnitzler/EmpireCore/commit/0c4ad8f0451131e033015055b7d8f050fb4e1d9f))

- **spy**: Make the owner record's level, might, achievement points and crest colours up
  ([#236](https://github.com/eschnitzler/EmpireCore/pull/236),
  [`a76006b`](https://github.com/eschnitzler/EmpireCore/commit/a76006bf12e0b2d78b70ce986a871e9f9ec73bdc))

- **state**: Name the no-gcu test after coins and rubies
  ([#227](https://github.com/eschnitzler/EmpireCore/pull/227),
  [`e1a20f3`](https://github.com/eschnitzler/EmpireCore/commit/e1a20f386c2648537f3e65507bae44799a3c3c32))

### Breaking Changes

- Deep module paths moved. Import from empire_core, empire_core.protocol.models or the area packages
  instead. Removed paths, with where their contents live after this series:
  - empire_core.protocol.models.<x> (protocol.models is now a module, not a
  package):
  - base -> protocol.base
  - auth -> protocol.auth
  - map -> map.models.items, map.models.areas
  - movement -> movements.models; its owner records OwnerCrest,
  OwnerFaction and OwnerCastlePosition -> map.models.owners
  - commanders -> commanders.models.roster, commanders.models.equipment
  - equipment -> commanders.models.equipment
  - skills -> commanders.models.skills
  - army -> army.models.units, army.models.production,
  army.models.hospital; SendSupportRequest/Response -> castle.models.support
  - defense -> defense.models
  - castle -> castle.models.castles, castle.models.details,
  castle.models.actions
  - building -> castle.models.buildings
  - attack -> attack.models.send, attack.models.info,
  attack.models.target_info, attack.models.presets,
  attack.models.dungeon_skips; WaveFlank/AttackWave -> army.models.units;
  SendSpy*/SpyScreenInfo* -> spy.models
  - messages -> messages.models
  - alliance -> alliance.models.info, alliance.models.help,
  alliance.models.search
  - chat -> alliance.models.chat
  - player -> player.models.info
  - profile -> player.models.profile
  - ranking -> ranking.models
  - empire_core.services.<x>:
  - alliance, army, attack, castle, ranking, spy -> <area>.service
  - commanders, equipment, skills -> commanders.service
  - spy_army -> army.spy_army (SpyArmy, UnitStack, SECTION_NAMES,
  WALL_SECTIONS)
  - spy_risk -> spy.risk
  - empire_core.services no longer exports AllianceService, ArmyService,
  AttackService, CastleService, CommandersService, EquipmentService,
  RankingService, SkillsService or SpyService. Import them from
  empire_core.<area>.service. SpyService stays exported from empire_core.
  - empire_core.utils.enums.* -> empire_core.enums.*, with movement -> movements
  and equipment + inventory -> commanders.
  - Logger names follow the modules, e.g. empire_core.protocol.models.map ->
  empire_core.map.models.areas. Everything is still under the empire_core
  logger.

- Renamed public names: AutoSkipCooldownType.C2 -> AutoSkipCooldownType.RUBIES;
  UnitStats.healing_cost_c1 -> healing_cost_coins; UnitStats.healing_cost_c2 -> healing_cost_rubies;
  AttackSlotDef.cost_c2 -> cost_rubies; FillOptions.allow_c1_cost -> allow_coin_cost;
  FillOptions.allow_c2_cost -> allow_ruby_cost; CurrencyTotals.gold -> coins; Player.gold -> coins;
  PlayerSnapshot.gold -> coins (sqlite column player_snapshots.gold -> coins);
  AllianceMemberInfo.given_c1 -> given_coins; AllianceMemberInfo.given_c2 -> given_rubies;
  AllianceStorage.coins1 -> coins, coins2 -> rubies, food -> oil, gold -> glass, coins -> coal;
  GGEError.NOT_ENOUGH_CURRENCY1 -> NOT_ENOUGH_COINS; GGEError.NOT_ENOUGH_CURRENCY2 ->
  NOT_ENOUGH_RUBIES; GGEError.ALLI_NOT_ENOUGH_C1 -> ALLI_NOT_ENOUGH_COINS;
  GGEError.ALLI_NOT_ENOUGH_C2 -> ALLI_NOT_ENOUGH_RUBIES; GGEError.WRONG_AMOUNT_OF_BOUGHT_C2 ->
  WRONG_AMOUNT_OF_BOUGHT_RUBIES; GGEError.C2_CONFIRMATION_REQUIRED -> RUBY_CONFIRMATION_REQUIRED

- **alliance**: ChatLogEntry is removed; AllianceChatLogResponse.chat_log and
  AllianceService.get_chat_log now hold ChatMessageData, which has no timestamp field (use
  age_seconds). chat_log reads the "CM" key, not "CL". ChatMessageData's PID, PN and MT are no
  longer required: missing ones read as 0 and "".

- **army**: Army request fields and service signatures follow the client. Renamed:
  DeleteUnitsRequest/Response -> DismissUnitsRequest/Response, DeleteWoundedRequest/Response ->
  DismissWoundedRequest/Response, GetProductionQueueRequest/Response ->
  GetProductionListRequest/Response, ProductionQueueItem -> ProductionSlot (plus
  CurrentProductionSlot and HospitalSlot), DoubleProductionRequest/Response ->
  DoubleProductionSlotRequest/Response, ArmyService.delete_units -> dismiss_units,
  get_production_queue -> get_production_list, skip_heal_time -> skip_heal. New: ProductionListId,
  SlotType, DismissManyWoundedRequest, WoundedUnits, AddedUnit, ProductionList, BUY_UNIT_PACKAGE_SK,
  ArmyService.dismiss_wounded_units. produce_units, get_production_list, cancel_production and
  double_production_slot take a ProductionListId (and slot type and position) instead of building
  and queue ids; unit methods take wod_id/amount; cancel_heal and skip_heal take a slot position;
  heal_all takes ruby_cost and returns bool instead of an invented healed count. The old reply
  fields (QID, CT, RS, UH, Q) are gone.

- **attack**: CreateAttackRequest.commander_id (LID) has no default.

- **castle**: RenameCastleRequest.kingdom_id takes Kingdom | int and castle_type MapItemType | int.

- **castle,movements**: GetMovementsRequest has no castle_id. RenameCastleRequest sends its keys in
  the client's order and encodes the name.

- **client**: The game-area helpers are no longer EmpireClient methods. Old -> new:
  - client.get_movements() -> client.movements.get_movements()
  - client.get_incoming_attacks() -> client.movements.get_incoming_attacks()
  - client.get_incoming_movements() -> client.movements.get_incoming_movements()
  - client.get_outgoing_movements() -> client.movements.get_outgoing_movements()
  - client.send_alliance_chat(msg) -> client.alliance.send_chat(msg)
  - client.get_alliance_chat() -> client.alliance.get_chat_log(), which
  returns the list that was response.chat_log
  - client.subscribe_alliance_chat(cb) -> client.alliance.on_chat_message(cb),
  whose callback gets an AllianceChatMessageResponse instead of a raw Packet
  - client.unsubscribe_alliance_chat(cb) ->
  client.alliance.remove_chat_message_callback(cb)
  - client.get_alliance_info() -> client.alliance.get_alliance_info()
  - client.get_player_info() -> client.player.get_player_info()
  - client.get_player_details() -> client.player.get_player_details()
  - client.get_player_details_bulk() -> client.player.get_player_details_bulk()
  - client.search_player_by_name() -> client.player.search_player_by_name()
  - client.get_active_event_ids() -> client.events.get_active_event_ids()
  - client.get_active_events() -> client.events.get_active_events()
  - client.get_castle_defense() -> client.defense.get_castle_defense()
  - client.scan_map_area() -> client.map.scan_map_area()
  - client.scan_kingdom() -> client.map.scan_kingdom()
  - client.scan_chunks() -> client.map.scan_chunks() empire_core.client.map_scanner is now empire_core.map.scanner (MapScanner, ScanResult), and its logger is empire_core.map.scanner; empire_core.ScanResult is unchanged.

- **combat**: The effect type constants ATTACK_BONUS_UNIT_TYPE, UNLOCK_ABILITY_EFFECT_TYPE
  (combat.bonuses), TOOL_DEFENSE_BONUS_TYPE, DEFENDER_WALL_BONUS_TYPE, DEFENDER_GATE_BONUS_TYPE,
  DEFENDER_MOAT_BONUS_TYPE, DEFENSE_BONUS_TYPE, DEFENSE_BOOST_YARD_TYPE, DEFENSE_BOOST_FRONT_TYPE,
  DEFENSE_BOOST_FLANK_TYPE (combat.defense), MELEE_DEFENSE_MALUS_TYPE and RANGE_DEFENSE_MALUS_TYPE
  (combat.tools, also exported from empire_core.combat) are gone; use the CombatEffectType members
  of the same ids.

- **defense**: DefenseService.get_castle_defense is renamed get_support_defense_info.

- **enums**: MapItemType.METRO, ABG_RESOURCE_TOWER and ABG_TOWER, AttackType.KINGS_TOWER_CONQUER and
  CombatEffectType.REINFORCEMENT_BONUS and REINFORCEMENT_BOOST are renamed as above.

- **enums**: MapItemType.ROBBER_BARON, EXTERNAL_KINGDOM, KHAN_CAMP and KHAN_TENT are gone; use
  DUNGEON, KINGDOM_CASTLE and ALLIANCE_NOMAD_CAMP. MovementType.UNKNOWN is gone, and
  Movement.movement_type_enum returns MovementType | None.

- **enums**: MapObjectType and KingdomType are removed (use MapItemType and Kingdom), as are the
  MapObjectType is_player/is_npc/is_event/is_resource groupings and its UNKNOWN member;
  Movement.target_type_enum returns MapItemType | None. ISLAND_KINGDOM_ID is removed (use
  Kingdom.STORM). WearerType.ALL is removed in favour of WearerType.UNDEFINED (-1), and
  Equipment.wearer_type defaults to -1 instead of 0.

- **enums**: Send_attack's attack_type and loot_priority, and get_attack_info's area_type, are now
  enums; CreateAttackRequest's ATT, LP and ASCT and SendSpyRequest's ST reject values the client
  does not define, and kingdom inputs are typed Kingdom | int.

- **enums**: The enums are no longer importable from their old modules:
  - empire_core.protocol.models.base: Kingdom, MapItemType, HelpType
  - empire_core.protocol.models.map: Kingdom, MapItemType
  - empire_core.protocol.models.attack: AttackType, LootPriority,
  AutoSkipCooldownType, SpyType
  - empire_core.protocol.models.army: ProductionListId, SlotType
  - empire_core.protocol.models.alliance: DiplomacyStatus, OnlineState
  - empire_core.protocol.models.ranking: RankingType, RankingCategory
  - empire_core.protocol.models.commanders: EquipmentSlot, WearerType,
  EquipmentType, Rareness
  - empire_core.protocol.models.inventory: SCEItem (the module is gone)
  - empire_core.combat.effects: Flank
  - empire_core.combat.bonuses: CombatEffectType They remain available from empire_core.utils.enums, from empire_core.protocol.models (Flank, CombatEffectType and MovementType from empire_core.combat and empire_core.utils.enums instead, as before), and from empire_core where they were exported before.

- **gamedata**: UnitStats.level defaults to -1 instead of 0, so a row without a level no longer
  matches unit(type, 0) or tool(type, 0); pass level=-1 for those. ToolStats.category defaults to
  "0" instead of "". ToolStats.tool_category is lowercased ("basic", not "Basic").
  UnitStats.loot_value and the ToolStats raw_*_bonus fields are int, not float.
  UnitStats.might_value, ToolStats.delete_after_battle and ToolStats.is_consumed_in_battle are
  removed. ToolStats.allowed_targets is typed tuple[tuple[int | None, int | None], ...].

- **models**: CurrencyTotals is imported from protocol.models.base (still re-exported from
  protocol.models); the army replies' currencies are CurrencyTotals instead of dicts;
  ProductionListType is removed, use ProductionListId.

- **models**: Gcl entries in a block whose KID is not a Kingdom are dropped from GetCastlesResponse
  and state.castles. PlayerCastle.from_list raises ValueError (ValidationError for a field of the
  wrong type) on a short row, an area type a castle list does not hold or bad field types, where it
  used to return an object; its location_id and name are None for a faction capital, which has no
  CastleInfo. PlayerCastle.capturer_id, CastleInfo.occupier_id and get_location_captures now include
  main and kingdom castles, and count occupier 0. CastleInfo and PlayerCastle level fields are int |
  None (None for landmarks) and castle rows' levels are floored as the client does.
  RenameCastleRequest.castle_type no longer takes an int outside MapItemType.

- **models**: LOCATION_TYPES, get_location_type_name, PlayerCastle.castle_type_name and
  LocationCapture.location_type_name are removed; use MapItemType(...).name. castle_type and
  location_type are MapItemType, and CastleInfo.occupier_id of a castle or kingdom castle is read
  from its row instead of always being -1.

- **models**: RelocateCastleRequest takes PX and PY only (castle_id, kingdom_id and the X/Y aliases
  are gone), SendSpyRequest.sd is renamed slowdown, and csm is sent in the client's key order.

- **models**: RelocateCastleRequest.kingdom_id is typed Kingdom | int and defaults to Kingdom.GREEN.

- **movements**: Empire_core.state.world_models is now empire_core.movements.tracked, and its logger
  is empire_core.movements.tracked. empire_core.Movement and empire_core.MovementResources are
  unchanged.

- **protocol**: Client_int, ClientInt, parse_int and ParseInt are no longer in
  empire_core.protocol.models.base. Import them from empire_core.protocol.js; client_int is now
  js_int and parse_int is js_parse_int_or_zero.

- **protocol**: Encode_chat_text and decode_chat_text are removed from empire_core,
  empire_core.protocol.models and its base and chat modules. Use encode_json_text and
  decode_json_text from empire_core (or empire_core.protocol.text). smartfox_json_text and
  parse_chat_json_message are no longer in empire_core.protocol.models.base.

- **ranking**: RankingType members renamed: ACHIEVEMENTS -> PLAYER_ACHIEVEMENT_POINTS, PLAYER_MIGHT
  -> PLAYER_MIGHT_POINTS, LEGEND_LEVEL -> PLAYER_LEGEND, ALLIANCE_MIGHT -> ALLIANCE_MIGHT_POINTS,
  DOMINION_POINTS -> ALLIANCE_LANDMARKS, CARGO_POINTS -> ALLIANCE_AQUA_POINTS. Removed, as the
  client has no such list at those values: FOREIGN_INVASION=71 (use ALIEN_INVASION,
  ALLIANCE_ALIEN_INVASION_PLAYER or ALLIANCE_ALIEN_INVASION_ALLIANCE), BLOODCROWS=72 (use
  ALLIANCE_RED_ALIEN_INVASION_PLAYER or ALLIANCE_RED_ALIEN_INVASION_ALLIANCE), SAMURAI=80 (use
  SAMURAI_PLAYER or SAMURAI_ALLIANCE), NOMAD=85 (use NOMADINVASION, ALLIANCE_NOMADINVASION_PLAYER or
  ALLIANCE_NOMADINVASION_ALLIANCE), OUTER_REALMS=63 (63 is KINGDOMS_LEAGUE_SEASON), BERIMOND=113,
  SHAPESHIFTER=60 and HORIZON=134. RankingCategory is removed. list_id -> league_type_id on
  GetHighscoreRequest, GetHighscoreResponse, GetRankingListRequest, GetRankingListResponse and
  SearchAllianceRequest, and on RankingService.get_highscore/get_ranking_list. GetHighscoreRequest
  and GetRankingListRequest default it to -1 and always send it; GetHighscoreResponse.league_type_id
  is -1 rather than None when missing. GetRankingListRequest requires max_results (M) and defaults
  rank to 1; get_ranking_list takes max_results as its third argument. LeagueBracketDef.league_id ->
  league_type_id. The list type (LT) of GetHighscoreRequest, GetRankingListRequest,
  SearchAllianceRequest and RankingService.get_highscore/get_ranking_list takes a RankingType
  instead of an int.

- **spy**: Execute_instant_spy no longer pays with feathers by default; pass feathers=True for the
  old behaviour.

- **spy**: SendSpyResponse no longer has the arrival_time field; movement_id is a property that is
  None when the reply has no movement, and the movement is spy_movement.

- **spy**: The invalid_sne_format and sne_timeout_or_error_* reasons are gone: unreadable or
  unrelated sne messages are skipped, and a wait that ends without the report gives sne_timeout (or
  report_target_mismatch when only reports for another position came, disconnected when the
  connection dropped).

- **types**: Kingdom parameters and fields are typed Kingdom. An int naming one of the six kingdoms
  still validates, but any other id is now a ValidationError (ValueError from fill_attack),
  GetMapAreaResponse with an unknown KID fails validation, camp_kingdom_id returns Kingdom | None,
  and GetDefenseRequest.kingdom_id defaults to None instead of -1.


## v0.40.0 (2026-09-29)

### Bug Fixes

- **alliance**: Decode ain text exactly as parseChatJSONMessage does
  ([#204](https://github.com/eschnitzler/EmpireCore/pull/204),
  [`b08d0a7`](https://github.com/eschnitzler/EmpireCore/commit/b08d0a7afe31078119ec3fe8ecaebe1056c366de))

- **alliance**: Drop the duplicate SRFU/HRFU fields and read ain text as the client does
  ([#204](https://github.com/eschnitzler/EmpireCore/pull/204),
  [`b08d0a7`](https://github.com/eschnitzler/EmpireCore/commit/b08d0a7afe31078119ec3fe8ecaebe1056c366de))

- **alliance**: Read the parseInt fields of ain as parseInt does
  ([#204](https://github.com/eschnitzler/EmpireCore/pull/204),
  [`b08d0a7`](https://github.com/eschnitzler/EmpireCore/commit/b08d0a7afe31078119ec3fe8ecaebe1056c366de))

- **attack**: Fill from the pre-calculation's army, and join the castle before gui
  ([#211](https://github.com/eschnitzler/EmpireCore/pull/211),
  [`c990e47`](https://github.com/eschnitzler/EmpireCore/commit/c990e47cfddd11f9f101cad7d5af925c2605a3cc))

- **attack**: Fill from the stronghold units too, and refuse to read an unjoined castle
  ([#211](https://github.com/eschnitzler/EmpireCore/pull/211),
  [`c990e47`](https://github.com/eschnitzler/EmpireCore/commit/c990e47cfddd11f9f101cad7d5af925c2605a3cc))

- **combat**: Add the bonuses of the gems slotted in a commander's equipment
  ([#205](https://github.com/eschnitzler/EmpireCore/pull/205),
  [`64d43fe`](https://github.com/eschnitzler/EmpireCore/commit/64d43fe9346b2a649a26f60d3a1035484610179a))

- **combat**: Count a commander's alien equipment bonuses
  ([#206](https://github.com/eschnitzler/EmpireCore/pull/206),
  [`6d3742e`](https://github.com/eschnitzler/EmpireCore/commit/6d3742e6c7bf6fae17cf95a5fe57ffeb17df7909))

- **combat**: Count alien equipment gems and add bonuses in the client's order
  ([#206](https://github.com/eschnitzler/EmpireCore/pull/206),
  [`6d3742e`](https://github.com/eschnitzler/EmpireCore/commit/6d3742e6c7bf6fae17cf95a5fe57ffeb17df7909))

- **combat**: Count worn items in the client's slot order, one per slot
  ([#206](https://github.com/eschnitzler/EmpireCore/pull/206),
  [`6d3742e`](https://github.com/eschnitzler/EmpireCore/commit/6d3742e6c7bf6fae17cf95a5fe57ffeb17df7909))

- **combat**: Read the value, not the wod id, of effect types 47, 51, 168 and 214
  ([#205](https://github.com/eschnitzler/EmpireCore/pull/205),
  [`64d43fe`](https://github.com/eschnitzler/EmpireCore/commit/64d43fe9346b2a649a26f60d3a1035484610179a))

- **combat**: Resolve commander equipment bonuses and gems as the client does
  ([#205](https://github.com/eschnitzler/EmpireCore/pull/205),
  [`64d43fe`](https://github.com/eschnitzler/EmpireCore/commit/64d43fe9346b2a649a26f60d3a1035484610179a))

- **combat**: Resolve equipment bonus ids through the equipment effect table
  ([#205](https://github.com/eschnitzler/EmpireCore/pull/205),
  [`64d43fe`](https://github.com/eschnitzler/EmpireCore/commit/64d43fe9346b2a649a26f60d3a1035484610179a))

- **commanders**: Keep an item whose set id or rarity is odd
  ([#206](https://github.com/eschnitzler/EmpireCore/pull/206),
  [`6d3742e`](https://github.com/eschnitzler/EmpireCore/commit/6d3742e6c7bf6fae17cf95a5fe57ffeb17df7909))

- **gamedata**: Read equipment effect rows with the client's defaults, and describe them
  ([#205](https://github.com/eschnitzler/EmpireCore/pull/205),
  [`64d43fe`](https://github.com/eschnitzler/EmpireCore/commit/64d43fe9346b2a649a26f60d3a1035484610179a))

- **skills**: Keep RS fractions as parse_SKL does, and describe the id list rule
  ([#207](https://github.com/eschnitzler/EmpireCore/pull/207),
  [`398eec2`](https://github.com/eschnitzler/EmpireCore/commit/398eec279abc198ae28aeca64da6b852ef7d4305))

- **skills**: Read generals and skills as the client does, and add the general commands
  ([#207](https://github.com/eschnitzler/EmpireCore/pull/207),
  [`398eec2`](https://github.com/eschnitzler/EmpireCore/commit/398eec279abc198ae28aeca64da6b852ef7d4305))

- **skills**: Read null skill lists as no skills, and document the general commands
  ([#207](https://github.com/eschnitzler/EmpireCore/pull/207),
  [`398eec2`](https://github.com/eschnitzler/EmpireCore/commit/398eec279abc198ae28aeca64da6b852ef7d4305))

- **skills**: Read the general's flags, old xp and fixed level as the client does
  ([#207](https://github.com/eschnitzler/EmpireCore/pull/207),
  [`398eec2`](https://github.com/eschnitzler/EmpireCore/commit/398eec279abc198ae28aeca64da6b852ef7d4305))

### Documentation

- **alliance**: Describe every AllianceInfo field and read AID as parseInt does
  ([#204](https://github.com/eschnitzler/EmpireCore/pull/204),
  [`b08d0a7`](https://github.com/eschnitzler/EmpireCore/commit/b08d0a7afe31078119ec3fe8ecaebe1056c366de))

- **commanders**: Describe every equipment and commander field and cite the gli classes
  ([#206](https://github.com/eschnitzler/EmpireCore/pull/206),
  [`6d3742e`](https://github.com/eschnitzler/EmpireCore/commit/6d3742e6c7bf6fae17cf95a5fe57ffeb17df7909))

- **skills**: Describe every general and skill field and cite the gie and skl classes
  ([#207](https://github.com/eschnitzler/EmpireCore/pull/207),
  [`398eec2`](https://github.com/eschnitzler/EmpireCore/commit/398eec279abc198ae28aeca64da6b852ef7d4305))

### Features

- **commanders**: Add the arl command to rename a commander or castellan
  ([#206](https://github.com/eschnitzler/EmpireCore/pull/206),
  [`6d3742e`](https://github.com/eschnitzler/EmpireCore/commit/6d3742e6c7bf6fae17cf95a5fe57ffeb17df7909))

- **commanders**: Keep the hero alien string, add UNIQUE_TEMPORARY and has_set
  ([#206](https://github.com/eschnitzler/EmpireCore/pull/206),
  [`6d3742e`](https://github.com/eschnitzler/EmpireCore/commit/6d3742e6c7bf6fae17cf95a5fe57ffeb17df7909))

- **commanders**: Read LICID, AIE/TAE/GEM and a castellan's movement availability
  ([#206](https://github.com/eschnitzler/EmpireCore/pull/206),
  [`6d3742e`](https://github.com/eschnitzler/EmpireCore/commit/6d3742e6c7bf6fae17cf95a5fe57ffeb17df7909))

- **commanders**: Read LICID, alien equipment and hero fields, and rename commanders
  ([#206](https://github.com/eschnitzler/EmpireCore/pull/206),
  [`6d3742e`](https://github.com/eschnitzler/EmpireCore/commit/6d3742e6c7bf6fae17cf95a5fe57ffeb17df7909))

- **equipment**: Read the equipment inventory and equip or unequip items
  ([#208](https://github.com/eschnitzler/EmpireCore/pull/208),
  [`4de96af`](https://github.com/eschnitzler/EmpireCore/commit/4de96af7b76ae576907e9d76a1240a5d81f070ee))

- **skills**: Add the commands that change generals
  ([#207](https://github.com/eschnitzler/EmpireCore/pull/207),
  [`398eec2`](https://github.com/eschnitzler/EmpireCore/commit/398eec279abc198ae28aeca64da6b852ef7d4305))

- **skills**: Read the reset counter and the sceat skills being activated
  ([#207](https://github.com/eschnitzler/EmpireCore/pull/207),
  [`398eec2`](https://github.com/eschnitzler/EmpireCore/commit/398eec279abc198ae28aeca64da6b852ef7d4305))

### Refactoring

- **army**: Read gui as parse_GUI does ([#211](https://github.com/eschnitzler/EmpireCore/pull/211),
  [`c990e47`](https://github.com/eschnitzler/EmpireCore/commit/c990e47cfddd11f9f101cad7d5af925c2605a3cc))

### Breaking Changes

- **alliance**: AllianceInfo.spend_resources_food_upgrade and help_resources_food_upgrade are
  removed; use soft_relic_forge_uses and hard_relic_forge_uses. description and announcement are
  decoded, and an empty announcement reads as " ".

- **army**: GetUnitsResponse.inventory is renamed units and, with in_production, stronghold and
  hospital, holds {wod_id: amount} instead of [wod_id, amount] lists; the units (U) and tools (T)
  fields are removed.

- **attack**: GetUnitsRequest has no castle_id and sends {}; army.get_units and get_units_response
  join the given castle before reading it.

- **combat**: Commander_bonuses takes the GameData as its first argument:
  commander_bonuses(game_data, commander, area_effects=...).

- **skills**: General.fixed_level is -1 for L: 0 (was 0), and General.star_level is derived from L
  when ST is missing or 0 and L is a multiple of 10 (was 0).


## v0.39.0 (2026-09-25)

### Bug Fixes

- **alliance**: Name the ain settings and owner record points as the client reads them
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **army**: Send_support no longer uses the premium commander or feathers by default
  ([#195](https://github.com/eschnitzler/EmpireCore/pull/195),
  [`d4f6890`](https://github.com/eschnitzler/EmpireCore/commit/d4f6890fa988ce7bdf73508cead07e3549d5d08a))

- **attack**: BPC is the premium commander on attacks too, and supports need a commander
  ([#195](https://github.com/eschnitzler/EmpireCore/pull/195),
  [`d4f6890`](https://github.com/eschnitzler/EmpireCore/commit/d4f6890fa988ce7bdf73508cead07e3549d5d08a))

- **attack**: Keep the currency, owner and attack-in-progress data of a cra reply
  ([#192](https://github.com/eschnitzler/EmpireCore/pull/192),
  [`b8e7f20`](https://github.com/eschnitzler/EmpireCore/commit/b8e7f20ad086fa47e20c439ea54d06df11ec6390))

- **attack**: Keep the pre-calculation when the tile scan fails, drop treasure dungeons
  ([#191](https://github.com/eschnitzler/EmpireCore/pull/191),
  [`5bc2157`](https://github.com/eschnitzler/EmpireCore/commit/5bc2157f74570833fb0cf2a8fdc410363289727b))

- **attack**: Leave spied amounts of 0 or less out, as the client does
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **attack**: Model msd and sdc as the dungeon cooldown skips they are
  ([#193](https://github.com/eschnitzler/EmpireCore/pull/193),
  [`ea54062`](https://github.com/eschnitzler/EmpireCore/commit/ea540625abb4faa7f3a23cdf437be80af017a279))

- **attack**: No defender legend skills without a spy report
  ([#190](https://github.com/eschnitzler/EmpireCore/pull/190),
  [`9eed1b5`](https://github.com/eschnitzler/EmpireCore/commit/9eed1b5f7f16d5920535abf56cd7c51070e6b242))

- **attack**: Parse a dungeon skip's reply row as a map area
  ([#193](https://github.com/eschnitzler/EmpireCore/pull/193),
  [`ea54062`](https://github.com/eschnitzler/EmpireCore/commit/ea540625abb4faa7f3a23cdf437be80af017a279))

- **attack**: Raise ATTACK_IN_PROGRESS with its details, and name FC send_anyway
  ([#192](https://github.com/eschnitzler/EmpireCore/pull/192),
  [`b8e7f20`](https://github.com/eschnitzler/EmpireCore/commit/b8e7f20ad086fa47e20c439ea54d06df11ec6390))

- **attack**: Read attack presets in the client's shape and allow saving them
  ([#194](https://github.com/eschnitzler/EmpireCore/pull/194),
  [`99d0cca`](https://github.com/eschnitzler/EmpireCore/commit/99d0cca9a1a3c9dcd4710e7820a85b3411e1b5de))

- **attack**: Read the spy report age and the castellan from aci like the client
  ([#190](https://github.com/eschnitzler/EmpireCore/pull/190),
  [`9eed1b5`](https://github.com/eschnitzler/EmpireCore/commit/9eed1b5f7f16d5920535abf56cd7c51070e6b242))

- **attack**: Send adi's keys in the client's order
  ([#191](https://github.com/eschnitzler/EmpireCore/pull/191),
  [`5bc2157`](https://github.com/eschnitzler/EmpireCore/commit/5bc2157f74570833fb0cf2a8fdc410363289727b))

- **attack**: Send attack waves and support in the client's shape
  ([#195](https://github.com/eschnitzler/EmpireCore/pull/195),
  [`d4f6890`](https://github.com/eschnitzler/EmpireCore/commit/d4f6890fa988ce7bdf73508cead07e3549d5d08a))

- **attack**: Take the defender's legend skills from the pre-calculation
  ([#201](https://github.com/eschnitzler/EmpireCore/pull/201),
  [`26a10a1`](https://github.com/eschnitzler/EmpireCore/commit/26a10a1527e7bb2552d2217db67a330977e620a1))

- **castle**: Log gcl kingdom entries that cannot be read
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **combat**: Add legend skills, support tools and extra waves to the attacker
  ([#199](https://github.com/eschnitzler/EmpireCore/pull/199),
  [`0fc7649`](https://github.com/eschnitzler/EmpireCore/commit/0fc7649c755f3a3c13b1b0afd0418181883d81a5))

- **combat**: Apply the client's three legendary-fight rules
  ([#197](https://github.com/eschnitzler/EmpireCore/pull/197),
  [`de689d8`](https://github.com/eschnitzler/EmpireCore/commit/de689d85e2b38996f6db7cf3f6c62ce1a94add64))

- **combat**: Count defense tools and defender legend skills in a spied defense
  ([#201](https://github.com/eschnitzler/EmpireCore/pull/201),
  [`26a10a1`](https://github.com/eschnitzler/EmpireCore/commit/26a10a1527e7bb2552d2217db67a330977e620a1))

- **combat**: Faction camp owners, conquer control, and the owner's legend level from aci
  ([#197](https://github.com/eschnitzler/EmpireCore/pull/197),
  [`de689d8`](https://github.com/eschnitzler/EmpireCore/commit/de689d85e2b38996f6db7cf3f6c62ce1a94add64))

- **combat**: Merge the flank bonus sources before truncating
  ([#198](https://github.com/eschnitzler/EmpireCore/pull/198),
  [`68aa0b4`](https://github.com/eschnitzler/EmpireCore/commit/68aa0b406fe9a2355c1db019189ff1cac868b3b2))

- **combat**: Refuse raid-boss tools when their boss is not active
  ([#200](https://github.com/eschnitzler/EmpireCore/pull/200),
  [`17dd902`](https://github.com/eschnitzler/EmpireCore/commit/17dd902e8b09027f4ce74b4f1ae2030f1a38d7e3))

- **defense**: Import Any for the dfc castellan validators
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **defense**: Keep a dfc reply whose castellan cannot be read
  ([#196](https://github.com/eschnitzler/EmpireCore/pull/196),
  [`43b768c`](https://github.com/eschnitzler/EmpireCore/commit/43b768c203f9a57ee56fd89099b45071370a31d2))

- **defense**: Send the castle defense commands in the client's shape
  ([#196](https://github.com/eschnitzler/EmpireCore/pull/196),
  [`43b768c`](https://github.com/eschnitzler/EmpireCore/commit/43b768c203f9a57ee56fd89099b45071370a31d2))

- **defense**: Type the dfc castellan and unit inventory
  ([#196](https://github.com/eschnitzler/EmpireCore/pull/196),
  [`43b768c`](https://github.com/eschnitzler/EmpireCore/commit/43b768c203f9a57ee56fd89099b45071370a31d2))

- **map**: Read structure levels only from rows that carry them
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **models**: Keep owner records, map rows and leaderboards as lenient as the client
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **models**: Read commanders, owner records, cra and sne as leniently as the client
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **player**: Fold gdi's landmark lists into its castles, and find a wsp player at X/Y
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **ranking**: Read llsp rows as leniently as the client
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

### Documentation

- **messages**: Describe bsd as the spy report it is
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

### Features

- **attack**: Pre-calculate each kind of target with the command the client uses
  ([#191](https://github.com/eschnitzler/EmpireCore/pull/191),
  [`5bc2157`](https://github.com/eschnitzler/EmpireCore/commit/5bc2157f74570833fb0cf2a8fdc410363289727b))

- **commanders**: Model a relic item's type, might and gem
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

### Refactoring

- **alliance**: Type the member info, diplomacy, landmark, bookmark and search lists
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **attack**: Type the gaa, gui and gli blocks of a pre-calculation reply
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **attack**: Type the movement, owners and currencies of a cra reply
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **attack**: Type the spied castellan of a pre-calculation reply
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **attack**: Type the spy positions and area effects of a pre-calculation reply
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **commanders**: Type the effects, equipment and item bonuses of a commander
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **defense**: Type the spy positions, castellan, gui and gli of an sdi reply
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **gamedata**: Keep a tool's effects as the string the client splits
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **map**: Parse a map area's rows into items at parse time
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **messages**: Type the sne messages and the bsd spy report
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **models**: Type the crest, faction and castle lists of owner records
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **models**: Type the wire data models hold as raw dicts and lists
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **movements**: Type the area rows and the commander of a movement
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **player**: Type the gcl block of gdi and the gaa block of wsp
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **ranking**: Type the llsp leaderboard entries
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

- **skills**: Type a general's selected abilities
  ([#203](https://github.com/eschnitzler/EmpireCore/pull/203),
  [`cceab23`](https://github.com/eschnitzler/EmpireCore/commit/cceab230500fb68a81ad76566d8ef69d5ddaa59d))

### Testing

- **attack**: Give the stubbed pre-calculation its owner records
  ([#201](https://github.com/eschnitzler/EmpireCore/pull/201),
  [`26a10a1`](https://github.com/eschnitzler/EmpireCore/commit/26a10a1527e7bb2552d2217db67a330977e620a1))

### Breaking Changes

- **alliance**: AllianceInfo.castle_count, total_castles, homepage, invite_only,
  ignore_applications, kick_applications, abbreviation, friendly_raids, support_priority,
  auto_accept, alliance_war, member_limit, attack_protection, message_filter and invite_friends are
  renamed to fame_points, highest_fame_points, can_be_invited_to_hard_pact, is_searching_members,
  is_accepting_members, is_king_alliance, announcement, free_renames, can_be_invited_to_soft_pact,
  application_count, auto_war, external_member_level, aqua_points, is_able_to_forge and
  is_forge_inventory_full; required_trust is removed. PlayerProfileBase h_field, castle_count,
  total_castles and avatar_points are renamed to honor, glory_points, highest_glory_points and
  achievement_points.

- **alliance**: AllianceInfo.member_info is list[AllianceMemberInfo]; alliance_diplomacy is
  list[AllianceDiplomacyStatus]; alliance_contracts, alliance_truces, alliance_kingdoms,
  alliance_monuments and alliance_landmarks are renamed to capitals, metropolises, kings_towers,
  monuments and laboratories (list[MapAreaItem]). AllianceBookmark.object_info and positions are
  replaced by owner, a MapObject. SearchAllianceResponse.raw_results is replaced by results;
  AllianceSearchResult.from_list and might are removed, and it gains rank, score and fame_points. A
  non-list AMI or L now reads as empty instead of failing validation, and a missing search name is
  "" instead of "Unknown".

- **army**: Send_support's boost_with_coins is use_premium_commander (default False), feathers is a
  bool (default False) and commander_id defaults to 0. SendSupportRequest.boost_with_coins is
  use_premium_commander, and LID, BPC and PTT default to 0.

- **attack**: AttackInfoResponse.raw_defending_castellan and raw_defending_castellan_fallback are
  replaced by spied_castellan and spied_castellan_fallback, which hold Commander models.

- **attack**: AttackInfoResponse.raw_map_area, raw_inventory and raw_commanders are replaced by
  target_area, unit_inventory and commander_roster, and owner_records() returns MapObject records
  instead of dicts.

- **attack**: AttackInfoResponse.raw_spy_army is renamed spy_data, and raw_attacker_effects is
  replaced by attacker_effects, a list of CommanderEffect models.

- **attack**: CreateAttackResponse.attack_movement is a MovementWrapper instead of a dict,
  currencies a CurrencyTotals or None instead of a dict, and owners a list of MovementOwner models.
  CreateAttackRequest's and send_attack's collector_booster take a list of [currency_id, amount]
  pairs.

- **attack**: Fill_wave and fill_waves return waves whose containers are padded with [-1, 0] for
  every empty or locked slot. SendSupportRequest no longer has kingdom_id and
  CastleService.send_support no longer takes it.

- **attack**: GetAttackInfoResponse.defending_castellan_id is now spy_age_seconds.
  raw_defending_castellan now holds abe and the B entry moved to raw_defending_castellan_fallback.
  spy_army() and defending_castellan() return None when S is empty. target_row() no longer unwraps a
  nested row list.

- **attack**: GetPresetsRequest takes no castle_id. AttackPreset now has index, name and raw_army
  with an army() decoder instead of preset_id, name, units and tools. GetPresetsResponse.presets
  reads the S key.

- **attack**: GetTargetInfoRequest, GetTargetInfoResponse and TargetInfo are removed; use
  GetDungeonAttackInfoRequest and GetDungeonAttackInfoResponse. get_attack_info returns an
  AttackInfoResponse and takes timeout as a keyword after area_type and conquer. fill_attack on a
  target of unknown area type now scans the tile before the pre-calculation.

- **attack**: Send_attack raises AttackInProgressError on ATTACK_IN_PROGRESS instead of returning
  False. CreateAttackRequest.fast_cast is send_anyway.

- **attack**: Send_attack's boost_with_coins and CreateAttackRequest.boost_with_coins are
  use_premium_commander. send_support takes commander_id right after units, with no default, and
  SendSupportRequest.commander_id is required.

- **attack**: SkipAttackCooldownRequest/Response are now MinuteSkipDungeonRequest/Response and
  SkipDefenseCooldownRequest/Response are now SkipDungeonCooldownRequest/Response. The requests take
  the dungeon's coordinates, kingdom and treasure-map ids instead of castle_id, and the replies
  expose area_row instead of rubies_spent.

- **combat**: EffectDef.raid_boss_id is replaced by raw_raid_boss_ids and the raid_boss_ids
  property. can_use_tool_on_target now takes the game data as a third argument.

- **combat**: Fill_waves and fill_attack no longer take sceat_skill_ids.

- **combat**: Is_legendary_fight is removed; use LegendaryFight.evaluate. Without owner_id,
  fill_waves grants no legend skills except an alien camp's, whose owner id follows from its area
  type.

- **commanders**: LeaderBase.raw_equipment and the equipment() method are replaced by the equipment
  field, a list of Equipment. LeaderBase.effects and area_effects hold CommanderEffect models
  instead of raw rows. Equipment.bonuses holds EquipmentBonus models, and a relic item's bonuses
  move to Equipment.relic_bonuses as RelicBonus models.

- **defense**: GetDefenseRequest and the ChangeKeep/Wall/MoatDefenseRequest models take the castle's
  coordinates and area id instead of castle_id, and the change requests take slot lists instead of
  units and tools, with ChangeWallDefenseRequest taking one WallSectionSetup per section.
  GetDefenseResponse has the dfc fields instead of keep/wall/moat/courtyard. DefenseConfiguration is
  removed, and ChangeKeep/Wall/MoatDefenseResponse are replaced by KeepDefense, WallDefense and
  MoatDefense.

- **defense**: GetSupportDefenseResponse.castellan_info (dict) is replaced by castellan (Castellan),
  unit_inventory is a UnitInventory instead of a dict, and commanders_info (dict) is replaced by
  commander_roster (CommanderRoster). defense_positions holds pairs already read through int().

- **gamedata**: ToolStats.effects is renamed to raw_effects and is a str instead of Any.

- **map**: GetMapAreaResponse.raw_items is removed; items is now a field holding the parsed rows,
  and unparseable rows are logged when the reply is parsed rather than when items is read.

- **map**: MapAreaItem's structure levels are 0 for kings towers, monuments, laboratories, villages
  and isles, and a capital's or metropolis's keep, wall and gate levels are no longer floored at 1.

- **messages**: SystemNotificationEvent.messages is list[MessageInfo] instead of raw lists.
  BattleSpyDataResponse.battle_data and SpyResult.battle_data are renamed to defending_castellan and
  are Castellan | None instead of a dict. BattleSpyDataResponse.spy_data and SpyResult.spy_data are
  list[list[list[int]]].

- **models**: MemberEmblem and MemberCastle are removed. AllianceMember.emblem,
  PlayerOwnerInfo.emblem and MapObject.emblem are OwnerCrest (icon_style is now is_set,
  symbol_color1/2 are symbol1_color/symbol2_color). PlayerProfileBase.castle_positions and
  village_positions are list[OwnerCastlePosition] and the castles property is removed.
  MapObject.faction is OwnerFaction and MapObject.alliance_emblem is AllianceEmblem instead of
  dicts.

- **movements**: Movement.target_area and Movement.source_area are MovementArea | None instead of
  the raw list (the row is at .row). Movement.commander_equipment is list[Equipment] and
  Movement.commander_effects is list[CommanderEffect] instead of raw lists.
  MovementUnitInfo.commander is Commander | None instead of a dict.

- **player**: A gcl row wrapped in an extra list is no longer unwrapped and is skipped, as the
  client would not read it. SearchPlayerResponse gains x and y, and get_player picks the owner of
  the area at X/Y rather than the first owner record.

- **player**: GetPlayerInfoResponse.raw_castle_list is replaced by castle_list (GetCastlesResponse)
  and get_castles returns list[CastleInfo] instead of list[PlayerCastle] (castle_name, kingdom_id,
  castle_id and occupier_id instead of name, kingdom, location_id and capturer_id). Like the gcl
  command it drops rows of ten fields or fewer, and a capture's kingdom is the list's KID.
  SearchPlayerResponse.raw_gaa is replaced by area, SearchPlayerResult is removed and get_player
  returns MapObject | None. PlayerCastle, LOCATION_TYPES and get_location_type_name are no longer
  importable from models.player; import them from models.castle or models.

- **ranking**: GetRankingListResponse.raw_list is replaced by scores, a list[LeaderboardScore].

- **skills**: General.raw_abilities is replaced by selected_abilities, a list[SelectedAbility];
  ability_ids no longer includes -1 or bare ids.


## v0.38.0 (2026-09-25)

### Bug Fixes

- **state**: Alliance alerts only for players, and the township counts as yours
  ([#184](https://github.com/eschnitzler/EmpireCore/pull/184),
  [`ec52eb7`](https://github.com/eschnitzler/EmpireCore/commit/ec52eb72f0790f20888a074d6dd0ea29e3235755))

- **state**: An unreadable LVL or XP keeps the previous value
  ([#188](https://github.com/eschnitzler/EmpireCore/pull/188),
  [`6a0a193`](https://github.com/eschnitzler/EmpireCore/commit/6a0a193d1e788ea7fa8792d111857f75852b5574))

- **state**: Apply player pushes after login, plus honor and protection
  ([#187](https://github.com/eschnitzler/EmpireCore/pull/187),
  [`3ff527f`](https://github.com/eschnitzler/EmpireCore/commit/3ff527f5b7b58bae52951320943ddfeb018ba6b0))

- **state**: Call the sce entries special currencies, not inventory
  ([#189](https://github.com/eschnitzler/EmpireCore/pull/189),
  [`c391575`](https://github.com/eschnitzler/EmpireCore/commit/c391575c9fa624f07d3d50e2fda489bdb5e5c835))

- **state**: Compute legend level and level XP bounds like the client
  ([#188](https://github.com/eschnitzler/EmpireCore/pull/188),
  [`6a0a193`](https://github.com/eschnitzler/EmpireCore/commit/6a0a193d1e788ea7fa8792d111857f75852b5574))

- **state**: Copy beginner_protection in snapshots, skip unreadable pushes
  ([#187](https://github.com/eschnitzler/EmpireCore/pull/187),
  [`3ff527f`](https://github.com/eschnitzler/EmpireCore/commit/3ff527f5b7b58bae52951320943ddfeb018ba6b0))

- **state**: Drop the deprecated inventory names
  ([#189](https://github.com/eschnitzler/EmpireCore/pull/189),
  [`c391575`](https://github.com/eschnitzler/EmpireCore/commit/c391575c9fa624f07d3d50e2fda489bdb5e5c835))

- **state**: Keep movement owner records and alert like the client
  ([#184](https://github.com/eschnitzler/EmpireCore/pull/184),
  [`ec52eb7`](https://github.com/eschnitzler/EmpireCore/commit/ec52eb72f0790f20888a074d6dd0ea29e3235755))

- **state**: Read area ids and names at the area type's own positions
  ([#183](https://github.com/eschnitzler/EmpireCore/pull/183),
  [`470da9a`](https://github.com/eschnitzler/EmpireCore/commit/470da9a26c9967e7766828578e9165b824441e7f))

- **state**: Read every movement wrapper block the client reads
  ([#182](https://github.com/eschnitzler/EmpireCore/pull/182),
  [`c007a99`](https://github.com/eschnitzler/EmpireCore/commit/c007a991f117f5202e57cbd58c312470750d36ef))

- **state**: Store the movements you send from the send replies
  ([#186](https://github.com/eschnitzler/EmpireCore/pull/186),
  [`794e132`](https://github.com/eschnitzler/EmpireCore/commit/794e13299fc61d74080f21b8c460132c20a44e42))

- **state**: The deprecated Player.inventory can be assigned again
  ([#189](https://github.com/eschnitzler/EmpireCore/pull/189),
  [`c391575`](https://github.com/eschnitzler/EmpireCore/commit/c391575c9fa624f07d3d50e2fda489bdb5e5c835))

### Breaking Changes

- **state**: MovementResources.ash is aquamarine. Movement.resources is filled from market goods or
  travel loot, never from GS.

- **state**: On_incoming_attack no longer fires before the local player is known, nor for attacks
  whose target is outside your alliance.

- **state**: Player.inventory, Player(inventory=...) and GameState.get_inventory() are gone. Use
  Player.special_currencies and GameState.get_special_currencies().

- **state**: Player.LVL, XP, LL, XPFCL and XPTNL are replaced by level, xp, legendary_level,
  xp_for_current_level and xp_to_next_level, which are now fields (they were read-only properties).

- **state**: Player.model_dump() now uses the key special_currencies; there is no inventory key any
  more. Player(inventory=...) and the inventory property still work, with a DeprecationWarning.


## v0.37.0 (2026-09-25)

### Bug Fixes

- **protocol**: Model gam as wrappers around a movement record
  ([#177](https://github.com/eschnitzler/EmpireCore/pull/177),
  [`14deeb9`](https://github.com/eschnitzler/EmpireCore/commit/14deeb9d3c7ab74d0e46e44a81bcfa469163cd4e))

- **protocol**: Type every gam block from the client's parsers
  ([#177](https://github.com/eschnitzler/EmpireCore/pull/177),
  [`14deeb9`](https://github.com/eschnitzler/EmpireCore/commit/14deeb9d3c7ab74d0e46e44a81bcfa469163cd4e))

- **state**: Fill castles from the whole dcl entry, with the client's names
  ([#179](https://github.com/eschnitzler/EmpireCore/pull/179),
  [`65ae161`](https://github.com/eschnitzler/EmpireCore/commit/65ae1618388d63a7815ed2dec3e42272bf50eab1))

- **state**: Read the alliance search flag and fame from gal
  ([#178](https://github.com/eschnitzler/EmpireCore/pull/178),
  [`8fd8861`](https://github.com/eschnitzler/EmpireCore/commit/8fd886172ba16ad3223b1566666da236fc10b85e))

### Code Style

- **protocol**: Drop comments that restate the field descriptions
  ([#177](https://github.com/eschnitzler/EmpireCore/pull/177),
  [`14deeb9`](https://github.com/eschnitzler/EmpireCore/commit/14deeb9d3c7ab74d0e46e44a81bcfa469163cd4e))

- **state**: Drop a comment that restates the validator
  ([#178](https://github.com/eschnitzler/EmpireCore/pull/178),
  [`8fd8861`](https://github.com/eschnitzler/EmpireCore/commit/8fd886172ba16ad3223b1566666da236fc10b85e))

- **state**: Shorten a fixture comment ([#179](https://github.com/eschnitzler/EmpireCore/pull/179),
  [`65ae161`](https://github.com/eschnitzler/EmpireCore/commit/65ae1618388d63a7815ed2dec3e42272bf50eab1))

### Refactoring

- Point docs, comments and time patches at the modules that moved
  ([#181](https://github.com/eschnitzler/EmpireCore/pull/181),
  [`f4a2f53`](https://github.com/eschnitzler/EmpireCore/commit/f4a2f5385fb2f4f994dd40ef72b0db55a97fd43e))

- Split GameState and the gam models by area
  ([#181](https://github.com/eschnitzler/EmpireCore/pull/181),
  [`f4a2f53`](https://github.com/eschnitzler/EmpireCore/commit/f4a2f5385fb2f4f994dd40ef72b0db55a97fd43e))

- **protocol**: Call the UM lord a commander
  ([#177](https://github.com/eschnitzler/EmpireCore/pull/177),
  [`14deeb9`](https://github.com/eschnitzler/EmpireCore/commit/14deeb9d3c7ab74d0e46e44a81bcfa469163cd4e))

- **protocol**: Move the gam models out of map.py
  ([#181](https://github.com/eschnitzler/EmpireCore/pull/181),
  [`f4a2f53`](https://github.com/eschnitzler/EmpireCore/commit/f4a2f5385fb2f4f994dd40ef72b0db55a97fd43e))

- **state**: Split GameState into per-area mixins
  ([#181](https://github.com/eschnitzler/EmpireCore/pull/181),
  [`f4a2f53`](https://github.com/eschnitzler/EmpireCore/commit/f4a2f5385fb2f4f994dd40ef72b0db55a97fd43e))

### Testing

- Split the state and gam model tests by area
  ([#181](https://github.com/eschnitzler/EmpireCore/pull/181),
  [`f4a2f53`](https://github.com/eschnitzler/EmpireCore/commit/f4a2f5385fb2f4f994dd40ef72b0db55a97fd43e))

- **protocol**: Type the gam fixture for mypy
  ([#177](https://github.com/eschnitzler/EmpireCore/pull/177),
  [`14deeb9`](https://github.com/eschnitzler/EmpireCore/commit/14deeb9d3c7ab74d0e46e44a81bcfa469163cd4e))

### Breaking Changes

- **protocol**: Protocol.models.map.Movement is removed. GetMovementsResponse.movements holds
  MovementWrapper entries; the record is .movement, with the fields of the state Movement.

- **state**: Alliance.abbreviation is removed; is_searching is the flag SA really holds. The AID, N,
  SA and R attributes are replaced by id, name, is_searching and rank.

- **state**: Castle.max_castellans, has_workshop, has_dwelling, has_harbour and next_day_population
  are replaced by market_carriages, has_siege_workshop, has_defense_workshop, has_hospital and
  neutral_deco_points; defence and stronghold_units are new. Resources.ash is aquamarine. The OID,
  N, KID, X, Y, P, NDP, MC, B, WS, DW and H attributes are gone: use id, name, kingdom_id, x, y and
  the properties above.


## v0.36.0 (2026-09-24)

### Bug Fixes

- **state**: Arrive by time, route abr/asr/mcm/mfc, mrm is a removal
  ([#161](https://github.com/eschnitzler/EmpireCore/pull/161),
  [`8673d4c`](https://github.com/eschnitzler/EmpireCore/commit/8673d4cbd0d923082cb447244e82e0d2b7a08945))

- **state**: Movement types and direction from the game client
  ([#160](https://github.com/eschnitzler/EmpireCore/pull/160),
  [`424a5ea`](https://github.com/eschnitzler/EmpireCore/commit/424a5eac351b748a3b03fb32788e05a2f339185c))

- **state**: Number movement types the way the game client does
  ([#160](https://github.com/eschnitzler/EmpireCore/pull/160),
  [`424a5ea`](https://github.com/eschnitzler/EmpireCore/commit/424a5eac351b748a3b03fb32788e05a2f339185c))

- **state**: Tell incoming from outgoing by owner, returns by D
  ([#160](https://github.com/eschnitzler/EmpireCore/pull/160),
  [`424a5ea`](https://github.com/eschnitzler/EmpireCore/commit/424a5eac351b748a3b03fb32788e05a2f339185c))

- **state**: Time-based arrival, abr/asr/mcm/mfc, mrm as removal
  ([#161](https://github.com/eschnitzler/EmpireCore/pull/161),
  [`8673d4c`](https://github.com/eschnitzler/EmpireCore/commit/8673d4cbd0d923082cb447244e82e0d2b7a08945))

### Documentation

- **state**: A return home arrives as a new TRAVEL movement
  ([#160](https://github.com/eschnitzler/EmpireCore/pull/160),
  [`424a5ea`](https://github.com/eschnitzler/EmpireCore/commit/424a5eac351b748a3b03fb32788e05a2f339185c))

- **state**: Say which movements alert and that returns arrive too
  ([#161](https://github.com/eschnitzler/EmpireCore/pull/161),
  [`8673d4c`](https://github.com/eschnitzler/EmpireCore/commit/8673d4cbd0d923082cb447244e82e0d2b7a08945))

### Refactoring

- **state**: Snake_case Movement fields aliased to their wire keys
  ([#161](https://github.com/eschnitzler/EmpireCore/pull/161),
  [`8673d4c`](https://github.com/eschnitzler/EmpireCore/commit/8673d4cbd0d923082cb447244e82e0d2b7a08945))

### Breaking Changes

- **state**: Every MovementType member except SPY changed number or name. SUPPORT is DEFENCE,
  TRANSPORT is MARKET, and RAID, SETTLE, CAMP, TRADE, ATTACK_CAMP, RAID_CAMP and RETURN are removed.

- **state**: Is_incoming and is_outgoing need the local player id and no longer read D. is_returning
  is D == 1. get_outgoing_movements() lists your armies heading out, not armies on their way home.
  is_transport is a market transport only; troops moved between your own castles are is_travel.

- **state**: Movement no longer has the MID, T, PT, TT, D, TID, KID, SID, OID and HBW attributes.
  Use movement_id, movement_type, progress_time, total_time, direction, target_id, kingdom_id,
  source_id, owner_id and horse_booster_id, which keep their names and meanings.

- **state**: On_movement_arrived is time-based and can fire from a query; STALE_MOVEMENT_GRACE is
  gone. on_movement_recalled no longer fires on mrm: use on_movement_removed for removals.


## v0.35.3 (2026-09-24)

### Bug Fixes

- **map**: Tidy owner records and cover them with a live-shaped test
  ([`64e2095`](https://github.com/eschnitzler/EmpireCore/commit/64e20954de217d06af7ccce75368c006f6e10e8a))


## v0.35.2 (2026-09-24)

### Bug Fixes

- **castle**: Look up a castle's type and kingdom when renaming it
  ([`04fd1f3`](https://github.com/eschnitzler/EmpireCore/commit/04fd1f330615d2ff562aafdd24d5928f247af45b))


## v0.35.1 (2026-09-23)

### Bug Fixes

- **ranking**: Retain response and entry metadata
  ([`d2338e9`](https://github.com/eschnitzler/EmpireCore/commit/d2338e91c3be787d3d09d406bb40acc2aac72dc4))

### Documentation

- Add contact details to the README
  ([`58abfb8`](https://github.com/eschnitzler/EmpireCore/commit/58abfb88d292d83bf34aa0eb81884e21b8e6be1e))


## v0.35.0 (2026-09-22)

### Bug Fixes

- **castle**: Read gcl and dcl in the shape the server sends
  ([`3210f47`](https://github.com/eschnitzler/EmpireCore/commit/3210f476a1ea764ebc709abc2ce9bce25618bf12))

- **map**: A row's owner is its player id for every owned type
  ([`4033349`](https://github.com/eschnitzler/EmpireCore/commit/403334901f4b8857c483fdc2981d3e1559d32fba))

- **map**: An unclaimed outpost has no owner
  ([`4010955`](https://github.com/eschnitzler/EmpireCore/commit/4010955c67eea797bb7c7dec1c58fa9d8f3fd8dd))

- **map**: Only rows that carry an owner report one
  ([`e35edee`](https://github.com/eschnitzler/EmpireCore/commit/e35edee2c62472be09fe30967b156cd0c5434930))

### Features

- **castle**: Model every gcl and dcl field the game client reads
  ([`ace984b`](https://github.com/eschnitzler/EmpireCore/commit/ace984bd7d6e3aa7b53450b9a34ecdd7ac2c69fb))

- **castle**: Typed storage and production from dcl, kingdom from the list
  ([`df2d0fb`](https://github.com/eschnitzler/EmpireCore/commit/df2d0fbb4959665ec7398d410d157d4592fdd175))

### Refactoring

- **castle**: Alias each positional gcl row field to its index
  ([`a4d20b8`](https://github.com/eschnitzler/EmpireCore/commit/a4d20b8fea03901e06f7768e59138bf9bdef51ac))

- **castle**: Alias every gpa per-resource key
  ([`bddfea7`](https://github.com/eschnitzler/EmpireCore/commit/bddfea7cb7782e7df7126ff08c591cbe0b2a0bc2))

- **castle**: One aliased field per dcl wire key, derived rates as properties
  ([`ea7a8b5`](https://github.com/eschnitzler/EmpireCore/commit/ea7a8b52f57c3ba0ce2ef1eafd6bd83fedeb6b6c))

### Testing

- **castle**: Narrow the optional castle before reading its units
  ([`8d79e0c`](https://github.com/eschnitzler/EmpireCore/commit/8d79e0c9950289f81017d2df5c3d1afcee59114b))

### Breaking Changes

- **castle**: CastleInfo lost level and gained owner_id. DetailedCastleInfo lost buildings,
  population and max_population; items is now units. BuildingInfo is gone. GetDetailedCastleRequest
  no longer takes a castle id. GetCastlesResponse and GetDetailedCastleResponse carry player_id and
  a castles list.

- **map**: MapAreaItem.owner_id is the player id for type-1 and type-12 rows too. Use the new
  location_id for the castle id.


## v0.34.0 (2026-09-09)

### Bug Fixes

- **attack**: Buff the courtyard's units too
  ([`3219224`](https://github.com/eschnitzler/EmpireCore/commit/3219224a423a8c5d3c45c90b8d66ed08e218acf0))

- **attack**: Fall back to the map when the pre-calculation is refused
  ([`f6f1f01`](https://github.com/eschnitzler/EmpireCore/commit/f6f1f01ac0017ce131b5edd3c1c12c783d90f1b3))

- **attack**: Return to the attacking castle after scanning
  ([`cff2d70`](https://github.com/eschnitzler/EmpireCore/commit/cff2d7015510f1686394b31912d24d13d1a7412f))

- **attack**: Say which of three things left a target with no level
  ([`9399a4b`](https://github.com/eschnitzler/EmpireCore/commit/9399a4ba58f069fdc39672a8cef1b5ad2c69b9a0))

- **attack**: The commander's own equipment widens the flanks
  ([`16b8e70`](https://github.com/eschnitzler/EmpireCore/commit/16b8e7002a43932df90797eb2931da3cad8703ca))

- **combat**: A daimyo township is not a camp
  ([`a8a27e8`](https://github.com/eschnitzler/EmpireCore/commit/a8a27e8ab2f298a8ac59d5d5e131b63c72dd77bc))

- **combat**: A row too short to name its camp is not a camp
  ([`678986f`](https://github.com/eschnitzler/EmpireCore/commit/678986f192bea2afae5a2ba89a870e9d662b661c))

- **combat**: A unit with an empty attack column stays at zero
  ([`d749e95`](https://github.com/eschnitzler/EmpireCore/commit/d749e95d1dff0ff3361304378313838acf4f21c4))

- **combat**: Act on the review's confirmed findings
  ([`bc5bbf2`](https://github.com/eschnitzler/EmpireCore/commit/bc5bbf29de66a0aa2b40644f43e87414b62938c2))

- **combat**: Apply every condition an effect carries
  ([`4af43b3`](https://github.com/eschnitzler/EmpireCore/commit/4af43b3548831ac13a38fffc173e8bd576084e31))

- **combat**: Budget a tool per wave, not per flank
  ([`8d811a5`](https://github.com/eschnitzler/EmpireCore/commit/8d811a5e751c85d0358442e9740cbcd1a5459b30))

- **combat**: Feed a tool's effect malus back into the reductions
  ([`2e11329`](https://github.com/eschnitzler/EmpireCore/commit/2e11329d1c7776e435f75eb050a8ed53b9b3689f))

- **combat**: Gate legend skills on a legendary fight, and drop the invented cap
  ([`4fd20f5`](https://github.com/eschnitzler/EmpireCore/commit/4fd20f51a36b5dee60e55af6ae10ee8b7b248559))

- **combat**: Only the middle flank meets the gate
  ([`11215d4`](https://github.com/eschnitzler/EmpireCore/commit/11215d4fa2c39412efff57d07941231130ea702f))

- **combat**: Read a keyed effect's value, not its key
  ([`b8667d9`](https://github.com/eschnitzler/EmpireCore/commit/b8667d925e0f56bb8b24f2e123e6c292aaf757b1))

- **combat**: Scale the flanks and the middle by their own bonuses
  ([`9161e9b`](https://github.com/eschnitzler/EmpireCore/commit/9161e9b7271a300e16f2775c3a4054f367fa5364))

- **combat**: Size a wave by the level its target defends at
  ([`bdf48b6`](https://github.com/eschnitzler/EmpireCore/commit/bdf48b6c3cb0c5c0ddfa481b90599b2b45c37552))

- **combat**: Size a wave from the general's unit limits
  ([`9eba05c`](https://github.com/eschnitzler/EmpireCore/commit/9eba05cba9ebd949bc07a19f58f45d0852f580ba))

- **combat**: Size a wave from the target owner's level
  ([`2cb8674`](https://github.com/eschnitzler/EmpireCore/commit/2cb8674bb614dee1de4902e343bf12859421b5fe))

- **combat**: Tool bonuses are fractions, and each placed tool feeds back
  ([`ccd7023`](https://github.com/eschnitzler/EmpireCore/commit/ccd7023100b481266237a3f4706dede871d95ac2))

- **gamedata**: Do not reuse a cache written against older tables
  ([`5046412`](https://github.com/eschnitzler/EmpireCore/commit/504641241db7ad63afe63e6f05091be5e3a01e6f))

- **map**: Read an NPC camp's own fields instead of guessing them
  ([`2e786a8`](https://github.com/eschnitzler/EmpireCore/commit/2e786a8c2bbde25c88bf904d03c264ff089ad1ec))

- **protocol**: Stop treating any payload key E as an error code
  ([`b5ada61`](https://github.com/eschnitzler/EmpireCore/commit/b5ada61965ad4db09be872dd046056726f06f691))

### Chores

- Keep local review notes out of the repo
  ([`63b75a2`](https://github.com/eschnitzler/EmpireCore/commit/63b75a223965c5ec75ad1c9b4d8045d2c4f7c03a))

### Code Style

- Use American spelling throughout
  ([`70112db`](https://github.com/eschnitzler/EmpireCore/commit/70112dbc3e42b6a4f107a3a0ccb7e1f08126ad52))

### Documentation

- Add a fill-waves example
  ([`99deb7b`](https://github.com/eschnitzler/EmpireCore/commit/99deb7bd36d58549c501b39c063ccf30e0cb0112))

- The example and README only need a target now
  ([`649ea60`](https://github.com/eschnitzler/EmpireCore/commit/649ea604a027675227837126ca06e4ed2694ae48))

- **combat**: Catalogue every effect that can change a wave
  ([`5dcf736`](https://github.com/eschnitzler/EmpireCore/commit/5dcf736766f306b1614d5a30aa7d598100db10a7))

- **combat**: Close the relic map encoding question
  ([`0b41e99`](https://github.com/eschnitzler/EmpireCore/commit/0b41e99ee005829312d5db527a3a181dc1d6fff4))

- **combat**: Record which level drives which quantity
  ([`ea42a90`](https://github.com/eschnitzler/EmpireCore/commit/ea42a90a83a97efc44f323eaa93fb4e9b2f94699))

- **combat**: Say why the unit buff checks no conditions
  ([`8d52109`](https://github.com/eschnitzler/EmpireCore/commit/8d521098305516f2a00f202b9b7b081477c3bf90))

- **combat**: State which way the tool discard quirk was decided
  ([`8dfa4e4`](https://github.com/eschnitzler/EmpireCore/commit/8dfa4e487d4aebc1364ce6cef053453952a7d5f0))

### Features

- **attack**: Build a complete attack in one call, and let tools into the pool
  ([`9614a0a`](https://github.com/eschnitzler/EmpireCore/commit/9614a0ab37929deed27ef375cde65c93864ab3bb))

- **attack**: Count the Hall of Legends skills in flank sizing
  ([`8ea1045`](https://github.com/eschnitzler/EmpireCore/commit/8ea1045bbd79e9ca2a67050038107dcc03bf2ee2))

- **attack**: Derive a camp's level from its victory count
  ([`5398d94`](https://github.com/eschnitzler/EmpireCore/commit/5398d9410f824370e8ac899c2bde1642172a891e))

- **attack**: Fill waves from a castle's inventory
  ([`f6995a8`](https://github.com/eschnitzler/EmpireCore/commit/f6995a8e97a97f263f0aca7d3e1cc2e61bce1652))

- **attack**: Fill waves on samurai and daimyo targets
  ([`51d1cf1`](https://github.com/eschnitzler/EmpireCore/commit/51d1cf1d4ab2823a54829cf23e8c597fa9819f6f))

- **attack**: Read a spied castle's defenders per flank
  ([`d65d5f8`](https://github.com/eschnitzler/EmpireCore/commit/d65d5f810ccb7016eb1823b0483830f5666cc157))

- **attack**: Read the area type off the target row
  ([`fbcfd5e`](https://github.com/eschnitzler/EmpireCore/commit/fbcfd5e7926884f536e7cb4ea49feb7780eda549))

- **attack**: Read the attack pre-calculation
  ([`21cbda7`](https://github.com/eschnitzler/EmpireCore/commit/21cbda700f538b130cecc9deb3626ca061e46d83))

- **attack**: Read the defending castellan's effects
  ([`69c251b`](https://github.com/eschnitzler/EmpireCore/commit/69c251b3147cf1a35a294da95cc6b0dae0c3de27))

- **attack**: Read the generals and skills that size a wave
  ([`ac3f8f9`](https://github.com/eschnitzler/EmpireCore/commit/ac3f8f91fd362c6e39303c78079d7665702eeca1))

- **combat**: Buff unit attack values from active global effects
  ([`17086b7`](https://github.com/eschnitzler/EmpireCore/commit/17086b765f1499075085621ee820b4dd0d73cc2b))

- **combat**: Count a tool's effects, not just its columns
  ([`999a182`](https://github.com/eschnitzler/EmpireCore/commit/999a1829605b75c9201038e13cfbc2eba3383cd3))

- **combat**: Fill a wave's units the way the client's auto-fill does
  ([`651a07b`](https://github.com/eschnitzler/EmpireCore/commit/651a07b61a206cc43f2de960a75615fe2ff455fd))

- **combat**: Fill tools and the courtyard wave into an attack
  ([`bb2b16e`](https://github.com/eschnitzler/EmpireCore/commit/bb2b16e428e6be6f34ac8cf7cde5a14afb642db0))

- **combat**: Gate tools by target, and send every yard slot
  ([`f6cbef3`](https://github.com/eschnitzler/EmpireCore/commit/f6cbef361fdbd596c063b1c01971bf9f2791efa8))

- **combat**: Give camps their walls, and fix a scaling round-trip
  ([`8cc4387`](https://github.com/eschnitzler/EmpireCore/commit/8cc4387682e146dab351a804c7ea27fbde79697d))

- **combat**: Pick tools with the client's five strategies
  ([`11c2efa`](https://github.com/eschnitzler/EmpireCore/commit/11c2efa2f9490eb97f856b6552f96ef36a21b621))

- **combat**: Place tools in a flank's slots
  ([`cbbb547`](https://github.com/eschnitzler/EmpireCore/commit/cbbb54741fc4eba0b41615cab87014b4388debd6))

- **combat**: Port the flank attack and defence maths
  ([`8615432`](https://github.com/eschnitzler/EmpireCore/commit/861543222bb03e711b7294eb6c4d88619a5e966e))

- **combat**: Read fortification from the event camp tables
  ([`fbf61c3`](https://github.com/eschnitzler/EmpireCore/commit/fbf61c38e2af9f055b41263f9d97a7653d61249a))

- **combat**: Resolve commander bonuses, in the right id space
  ([`15c366c`](https://github.com/eschnitzler/EmpireCore/commit/15c366c92909bc67a83b2540d30a7e690ca43f79))

- **combat**: Resolve the bonus sources that are not equipment
  ([`3ec7163`](https://github.com/eschnitzler/EmpireCore/commit/3ec71633bf0f85350ef12657154c62770439eb13))

- **combat**: Score units with the commander's attack multipliers
  ([`75c21a8`](https://github.com/eschnitzler/EmpireCore/commit/75c21a8dca64e26e99291fe903dcb7d566318698))

- **combat**: Size a wave from the level instead of asking the caller
  ([`644cf54`](https://github.com/eschnitzler/EmpireCore/commit/644cf5415735ead48eb4336c16ade17e2ea7b5ed))

- **combat**: Size the courtyard wave
  ([`8439bd4`](https://github.com/eschnitzler/EmpireCore/commit/8439bd46fcf7cd1bda82b643c572b892ca9930e5))

- **combat**: Take the live strength of a global effect, and its level bracket
  ([`d7dc1ff`](https://github.com/eschnitzler/EmpireCore/commit/d7dc1ff186793c329d4940df51e15751d333df23))

- **commanders**: Parse the general assigned to a commander
  ([`3dcafdf`](https://github.com/eschnitzler/EmpireCore/commit/3dcafdf405ca714e5eb4ed5b79ab35cc9cf133d2))

- **gamedata**: Load unit and tool stats from the items payload
  ([`fe794d6`](https://github.com/eschnitzler/EmpireCore/commit/fe794d65c87c300130e7ead4c25884635a85a5d9))

- **gamedata**: Parse the combat and camp-defence tables
  ([`cbc32d9`](https://github.com/eschnitzler/EmpireCore/commit/cbc32d932996dd506e0847f47de9d945a9475644))

- **map**: Read the structures that defend a location
  ([`6574428`](https://github.com/eschnitzler/EmpireCore/commit/6574428aea5be360225bbe2f930efe79e8abe783))

### Refactoring

- **attack**: Give fill_attack a target, not the target's data
  ([`0b4849b`](https://github.com/eschnitzler/EmpireCore/commit/0b4849b05bc8d1effd0c8228ac0f03c3abe77066))

- **attack**: Read the inventory once for both passes
  ([`1a0a23a`](https://github.com/eschnitzler/EmpireCore/commit/1a0a23ad67b79009ec69043847135993cb218b5a))

- **attack**: Simplify the fill path
  ([`275662b`](https://github.com/eschnitzler/EmpireCore/commit/275662b3e19ecdc614af4cfa3e64edb9fc6e0bfa))

### Testing

- Type-check clean under the CI configuration
  ([`7ece9a0`](https://github.com/eschnitzler/EmpireCore/commit/7ece9a03ecd944d4c136acb61cfa9a45474703ae))

- **attack**: Pin the castellan to the defence it builds
  ([`aff6982`](https://github.com/eschnitzler/EmpireCore/commit/aff6982b8cee7acc36688ab124f9d6b3125d6049))

- **attack**: Pin the courtyard wave to the RW field
  ([`37028ac`](https://github.com/eschnitzler/EmpireCore/commit/37028accaba3a67c4523954f20050c54c8ce438d))

- **attack**: Stop the courtyard assertion passing on an empty wave
  ([`b50f942`](https://github.com/eschnitzler/EmpireCore/commit/b50f9420786839fcebe4c71824a850ec91376db4))

- **combat**: Assert a roleless unit yields no stack value
  ([`1eec625`](https://github.com/eschnitzler/EmpireCore/commit/1eec6255446f7539768853b13911e2dc55430630))

- **combat**: Assert the solver's invariants over random inputs
  ([`e352008`](https://github.com/eschnitzler/EmpireCore/commit/e352008c7e99c050a997c1d95b37b2a0959108b2))

- **combat**: Pin that an out-reduced defence needs no tool
  ([`033eb9c`](https://github.com/eschnitzler/EmpireCore/commit/033eb9ca7347e4354772a9afc09fad24ad172999))


## v0.33.0 (2026-08-25)

### Bug Fixes

- **army**: Read the unit inventory the shape a live server sends
  ([`8839447`](https://github.com/eschnitzler/EmpireCore/commit/883944750f78909859adea994d07218b30e71150))

- **attack**: Require a commander instead of defaulting LID to 0
  ([`748b277`](https://github.com/eschnitzler/EmpireCore/commit/748b277ec111159057c661307ef75ca31eb9bb44))

- **commanders**: Parse the equipment graphic field as an int
  ([`116d373`](https://github.com/eschnitzler/EmpireCore/commit/116d373e2f3cc989cc2ebf2356a13c56cb8e4c7e))

- **commanders,attack**: Stop accessors raising on drifted payloads
  ([`45bc153`](https://github.com/eschnitzler/EmpireCore/commit/45bc153ecd80e199e40bfad001dc74af1ebf56e7))

- **map**: Correct the map item type table and report the ruin flag
  ([`c3993eb`](https://github.com/eschnitzler/EmpireCore/commit/c3993eb903e39f036dbbb1b53b7faff7e0856d49))

### Documentation

- **protocol**: Re-extract the client bundle and correct the cra fields
  ([`0fc26df`](https://github.com/eschnitzler/EmpireCore/commit/0fc26df7564fb0b0d771dbea73261ea0b2e6a1ab))

- **protocol**: Record the client's map object types
  ([`3ad804d`](https://github.com/eschnitzler/EmpireCore/commit/3ad804d0b02d19d06d11b5f39d0867047051db30))

- **readme**: Document the commander and attack APIs with an example
  ([`59bd5bb`](https://github.com/eschnitzler/EmpireCore/commit/59bd5bbb0d8d37b8380e4b5136ba8ecbc6d9154e))

### Features

- **attack**: Confirm cra against a live server and parse its response
  ([`86a3a57`](https://github.com/eschnitzler/EmpireCore/commit/86a3a572eb4e4b3e09cd8217d16a507dd4e35af4))

- **attack**: Send attacks with waves and a chosen commander
  ([`00bad10`](https://github.com/eschnitzler/EmpireCore/commit/00bad104d6326b97449845f97f6a1660f1cc9215))

- **commanders**: Rename lords to commanders and parse the full entry
  ([`97f41fa`](https://github.com/eschnitzler/EmpireCore/commit/97f41fade9b3b9769dc2b7d2165e151a231fc455))

### Breaking Changes

- **attack**: AttackService.send_attack now takes commander_id as a required argument, positioned
  after waves, and empire_core.services.attack.NO_COMMANDER is removed.

- **commanders**: Client.lords is now client.commanders, LordsService is CommandersService,
  get_lords() is get_commanders(), the Lord model is Commander with lord_id renamed to commander_id,
  and the lord_id keyword of CastleService.send_support is now commander_id.


## v0.32.1 (2026-08-19)

### Bug Fixes

- **spy**: Trade accuracy for risk instead of refusing the mission
  ([`ac7b892`](https://github.com/eschnitzler/EmpireCore/commit/ac7b89265352657cce68bb49af0e47a01c452a97))

### Code Style

- **tests**: Apply ruff format to the spy report fixtures
  ([`c732d1d`](https://github.com/eschnitzler/EmpireCore/commit/c732d1d7a1f95e53316d4e09b38fe2f58fecfc29))


## v0.32.0 (2026-08-18)

### Features

- **spy**: Forward a spy report to other players
  ([`d3ef597`](https://github.com/eschnitzler/EmpireCore/commit/d3ef5977b6d030ba812b431d9709c7210f28a864))

- **spy**: Parse the spied castle's fortifications
  ([`c81be4c`](https://github.com/eschnitzler/EmpireCore/commit/c81be4cec5fb24a8ee5598fd88fc3b0b4e2ffae8))

- **spy**: Split a spy report's army by the position it holds
  ([`0532dfb`](https://github.com/eschnitzler/EmpireCore/commit/0532dfbdab4fde9aee9be3746b08cec5b6ab3549))

### Testing

- **spy**: Narrow SpyPlan before reading it
  ([`7431b5e`](https://github.com/eschnitzler/EmpireCore/commit/7431b5e1529e65a482f5f32105cb35926194af6c))


## v0.31.0 (2026-08-18)

### Bug Fixes

- **network**: Drop a session the server has stopped answering
  ([`8d8cce1`](https://github.com/eschnitzler/EmpireCore/commit/8d8cce1e5724d918de898f5998ba0f00a5b49e8b))

- **protocol**: Wait for jaa when selecting a castle
  ([`3d563d3`](https://github.com/eschnitzler/EmpireCore/commit/3d563d37c226fbd5505dea47d715ba3c4b1655f3))

- **spy**: Read the mission outcome instead of assuming it succeeded
  ([`2a9df22`](https://github.com/eschnitzler/EmpireCore/commit/2a9df2209837fb797bf745a59ad30af0df32fcfd))

### Features

- **spy**: Size a mission from the game's own risk formula
  ([`26528c9`](https://github.com/eschnitzler/EmpireCore/commit/26528c9ae53af1ad89bfeb745b2c92f206ab3b95))

### Refactoring

- **spy**: Treat max risk as a send gate, not a target
  ([`e10cbd3`](https://github.com/eschnitzler/EmpireCore/commit/e10cbd384ca68ed976ad3ef3d3b98e32eb1118af))


## v0.30.3 (2026-08-12)

### Bug Fixes

- **client**: Pass include_unowned_types through the scan_chunks facade
  ([`6e73d04`](https://github.com/eschnitzler/EmpireCore/commit/6e73d040c3ba1761430833ac5f2b839957549a99))


## v0.30.2 (2026-08-12)

### Bug Fixes

- **scanner**: Pass include_unowned_types through scan_chunks
  ([`1ded741`](https://github.com/eschnitzler/EmpireCore/commit/1ded74111fc41188b6a9a2d1e2037f699c856c43))


## v0.30.1 (2026-08-11)

### Bug Fixes

- **scanner**: Stop reporting normal short map entries as schema drift
  ([`2523fae`](https://github.com/eschnitzler/EmpireCore/commit/2523fae83561e890951d7a16eddf520b2c0d7494))


## v0.30.0 (2026-08-11)

### Bug Fixes

- **accounts**: Stop logging plaintext passwords for invalid entries
  ([`7909709`](https://github.com/eschnitzler/EmpireCore/commit/79097099bac6cf6384c49fa650b6a9038582a61c))

- **accounts,pool**: Credential hygiene and honest failure reporting
  ([`4746562`](https://github.com/eschnitzler/EmpireCore/commit/47465629ea9705c6c82219b7a9e1832fd76c2973))

- **client**: Guard handler registry, type the scan API, pace bulk requests
  ([`b028fee`](https://github.com/eschnitzler/EmpireCore/commit/b028fee3ccb7e4c674893a760936f18929a017c5))

- **config,pool**: Per-install id, immutable default config, scoped leases
  ([`a6ae59f`](https://github.com/eschnitzler/EmpireCore/commit/a6ae59fef072aae1aa94cbc89824fc3690cca67c))

- **connection**: Apply state updates before waking request waiters
  ([`5e52a4e`](https://github.com/eschnitzler/EmpireCore/commit/5e52a4e687b660c828669e4259b0dbc83718e977))

- **connection**: Redact credentials from frame logs and serialize lifecycle
  ([`fdcac48`](https://github.com/eschnitzler/EmpireCore/commit/fdcac48fda36b60b2949c91251bd4c1f888e2f9f))

- **connection,client**: Survive malformed frames and report typed errors
  ([`c2d1e95`](https://github.com/eschnitzler/EmpireCore/commit/c2d1e957ff94200e63d88b80f6f80564e806014e))

- **protocol**: Correct moving-flag parsing and bound hostile frames
  ([`a6b2c19`](https://github.com/eschnitzler/EmpireCore/commit/a6b2c198e5e9cce6f9c763eccefc0edc01781a9d))

- **protocol**: Log every degradation path and stop accessors raising raw pydantic
  ([`4b93996`](https://github.com/eschnitzler/EmpireCore/commit/4b939960770e939766a25cb0a63645231ae025b1))

- **protocol**: Make packet parsing total and guard alliance arrays
  ([`bbe3ec3`](https://github.com/eschnitzler/EmpireCore/commit/bbe3ec3b5fde5189ca02ad6f2794f254e24a7cde))

- **protocol**: Stop drifted payloads crashing documented accessors
  ([`51b08ec`](https://github.com/eschnitzler/EmpireCore/commit/51b08ecfa5179ce03387ba1606b2145e6b80e38b))

- **release**: Keep uv.lock in step with the released version
  ([`80f7e2c`](https://github.com/eschnitzler/EmpireCore/commit/80f7e2cecb99c0c7c9b529857ac4834f6e20b6c7))

- **scanner**: Report server errors and abandoned chunks as failures
  ([`1f92e45`](https://github.com/eschnitzler/EmpireCore/commit/1f92e45b2ffdd3de943be6dfe129e60b900caad5))

- **scanner**: Surface dropped map entries instead of debug-logging them
  ([`005c7e0`](https://github.com/eschnitzler/EmpireCore/commit/005c7e0b5a65ebf9c6334296f236758ed1d6f4e6))

- **services**: Typed errors for drifted payloads and a chat unsubscribe
  ([`47fc2f3`](https://github.com/eschnitzler/EmpireCore/commit/47fc2f33d9c4bc4bf0742d096270bfb359edd55d))

- **state**: Atomic player and castle merges, locked callback registration
  ([`f8e4989`](https://github.com/eschnitzler/EmpireCore/commit/f8e4989f6ebad8a29126ba707e26d3f5bfe0ecff))

- **state**: Locked player snapshots and honest movement lifecycle
  ([`dded0a5`](https://github.com/eschnitzler/EmpireCore/commit/dded0a58697bfcfafe57702f8c6fa7a239e0a3ad))

- **state**: Thread-safe movement reads and atomic castle updates
  ([`f6487a0`](https://github.com/eschnitzler/EmpireCore/commit/f6487a05686a87c54de139a4901c376a3ba52e0b))

- **utils**: Stop reporting CDN failures as empty results
  ([`51f512a`](https://github.com/eschnitzler/EmpireCore/commit/51f512a574339ad31c54e85812431c27e2c69f0b))

### Chores

- Refresh uv.lock after the version bump
  ([`cb7c67c`](https://github.com/eschnitzler/EmpireCore/commit/cb7c67c9fa85d61b15bd96064196b2311e744c2a))

### Documentation

- **contributing**: Stop teaching the failure modes this review had to fix
  ([`00fad2e`](https://github.com/eschnitzler/EmpireCore/commit/00fad2ed1c4c19eaac08da3e9f698b0642e320d3))

- **readme**: Document the state, pool and error APIs, and tidy the rest
  ([`269143d`](https://github.com/eschnitzler/EmpireCore/commit/269143df3608ecbcff1f723dfe6272e3cf3b9914))

- **state**: Document the snapshot accessors and freshness rules
  ([`6826cde`](https://github.com/eschnitzler/EmpireCore/commit/6826cde48e437fb3feab67fcb872992cd9f16d23))

### Features

- **api**: Export the pool and troop helpers, fix the docs that trap users
  ([`82c8a23`](https://github.com/eschnitzler/EmpireCore/commit/82c8a2394e7297aeb66e04fbb0289ecc27dc18fa))

- **api**: Re-export the de-facto public surface from the package root
  ([`c1d76f5`](https://github.com/eschnitzler/EmpireCore/commit/c1d76f5e9a65195db96e642ebf9f4a163e23c5c5))

- **packaging**: Ship py.typed and make storage deps optional
  ([`0afae77`](https://github.com/eschnitzler/EmpireCore/commit/0afae7724ddf395f821237292e2baf18353eb7db))

- **state**: Pass movements to arrival callbacks and expose freshness
  ([`41b2c68`](https://github.com/eschnitzler/EmpireCore/commit/41b2c685dddaaf7a3072c9d314657cec1670b65c))

### Testing

- Cover the services layer, login handshake and drifted payloads
  ([`ad10342`](https://github.com/eschnitzler/EmpireCore/commit/ad103420e072b49ed52d51bbb0f4e5ed72abb756))

- Keep the type checker happy about deliberately malformed fixtures
  ([`5b7c618`](https://github.com/eschnitzler/EmpireCore/commit/5b7c618f2e9576804122b581936c7b3ece26b577))

### Breaking Changes

- **accounts,pool**: Lease() raising instead of returning None, and .env no longer being read at
  import.

- **connection,client**: Connect() raises NetworkError instead of leaking websocket-client/socket
  exceptions, and send(wait=True)/request() raise PacketError instead of pydantic ValidationError.

- **packaging**: Sqlmodel and aiosqlite moved to the optional [storage] extra; importing
  empire_core.storage without it raises an ImportError.

- **protocol**: Get_moving_flags() keys results by player id (was castle id) and only includes
  castles that are actually relocating.

- **utils**: Get_active_events() and get_troop_ids() raise NetworkError on CDN failure instead of
  returning an empty list/set.


## v0.29.0 (2026-08-11)

### Features

- Add include_unowned option to scan_kingdom
  ([`15cdb2e`](https://github.com/eschnitzler/EmpireCore/commit/15cdb2ed0feebabac39079d5f3f5cf37656b84f9))


## v0.28.0 (2026-07-07)

### Bug Fixes

- Harden protocol model registry and parsing robustness
  ([`cb5f64c`](https://github.com/eschnitzler/EmpireCore/commit/cb5f64c2b998d0f5502397d548ed9c8b6bb4a3da))

- Remove committed credentials, declare requests dep, gate releases on tests
  ([`924f8a2`](https://github.com/eschnitzler/EmpireCore/commit/924f8a234594744fdbc40e0906c7f15effe4a63f))

- Satisfy mypy in test files and Account.alias default
  ([`d22947b`](https://github.com/eschnitzler/EmpireCore/commit/d22947b57e2f9ab8cf2e251df764feb69499487e))

- State manager thread-safety and movement lifecycle
  ([`d968681`](https://github.com/eschnitzler/EmpireCore/commit/d968681d7b692fc2dd077741e76d353f0b81132d))

- Typed error propagation and race-free request/response correlation
  ([`0c1440a`](https://github.com/eschnitzler/EmpireCore/commit/0c1440a5197c1e218df86ec577b1610568710094))

### Code Style

- Apply ruff-format to map scanner tests
  ([`2aa01bb`](https://github.com/eschnitzler/EmpireCore/commit/2aa01bb04331473a5737dcaf1a26c1c5969423a5))

### Documentation

- Align README and design docs with the shipped implementation
  ([`db96fb9`](https://github.com/eschnitzler/EmpireCore/commit/db96fb9675ab0385c841e7a03765f5be78b71e18))

- Document map scanning, chunk pacing, and cheap re-scans in README
  ([`01b3b88`](https://github.com/eschnitzler/EmpireCore/commit/01b3b885bbaacd51b50b79a812374926dccf6d0a))

### Features

- Add scan_chunks + content_chunks for cheap targeted re-scans
  ([`a490634`](https://github.com/eschnitzler/EmpireCore/commit/a490634d4fd22c2002d18874623bed5f19b2a71e))

- Pace kingdom-scan requests with a configurable chunk_delay
  ([`449ed1d`](https://github.com/eschnitzler/EmpireCore/commit/449ed1da06be92367902d5219c48b04a50b12023))

### Refactoring

- Collapse service boilerplate onto typed request/execute helpers
  ([`898d193`](https://github.com/eschnitzler/EmpireCore/commit/898d193710992751d21e382482cb3abce1be9418))

- Drop unused config constants
  ([`df12625`](https://github.com/eschnitzler/EmpireCore/commit/df12625687a6e7ce05d35d26db1cf8011cebb878))

- Hoist unnecessary inline imports to module scope
  ([`e22c0e1`](https://github.com/eschnitzler/EmpireCore/commit/e22c0e1bbe1fdfc858ff42ef1526a17dbe1d9024))

- Prune dead modules, fix pool/accounts lifecycle, add test suite
  ([`843d835`](https://github.com/eschnitzler/EmpireCore/commit/843d8354915ed804423a6568ba9eb9c7984dd9ca))

### Breaking Changes

- Client.send(wait=True) and query methods now raise typed exceptions instead of returning None on
  failure.


## v0.27.0 (2026-05-29)

### Chores

- Update GitHub Actions to Node.js 24-compatible versions
  ([`daf11af`](https://github.com/eschnitzler/EmpireCore/commit/daf11af438df10cb40942a79ae7bdfadb1625dc2))

### Features

- Expand gdi model with full O fields and typed castle parsing
  ([`d8ecd75`](https://github.com/eschnitzler/EmpireCore/commit/d8ecd75553aea62ccf48e2a170badf395763052e))


## v0.26.0 (2026-05-26)

### Bug Fixes

- Apply ruff formatting and remove unused import in events integration
  ([`87b0c08`](https://github.com/eschnitzler/EmpireCore/commit/87b0c088e7f2e747cadb9fc89e62072acbb9abea))

### Features

- Add GameEvent dataclass and get_active_events CDN resolver
  ([`5fccf23`](https://github.com/eschnitzler/EmpireCore/commit/5fccf23827ed848909785b728c29e580aab80a32))

- Add get_active_events to EmpireClient and export GameEvent
  ([`bf8183f`](https://github.com/eschnitzler/EmpireCore/commit/bf8183f35433b3769b365082269f18e76c60dd2a))

### Refactoring

- Use direct import for GameEvent, drop TYPE_CHECKING guard
  ([`d80b064`](https://github.com/eschnitzler/EmpireCore/commit/d80b064bb188c723c3829dd07aeb40faca439d3e))

### Testing

- Add smoke tests to fix CI test collection failure
  ([`c439f01`](https://github.com/eschnitzler/EmpireCore/commit/c439f01d8e53afae95a274894e05e3c3982b0bcb))


## v0.25.7 (2026-05-08)

### Bug Fixes

- Remove irrelevant tests
  ([`700ad19`](https://github.com/eschnitzler/EmpireCore/commit/700ad19b0668b7674f6da1f06e42c53ad7adf0ad))


## v0.25.6 (2026-05-07)

### Bug Fixes

- Prevent socket disconnects via dual-layer sliding window rate limiter
  ([`6c4218e`](https://github.com/eschnitzler/EmpireCore/commit/6c4218e1537614c04befcb4d8314a79962404b20))

### Chores

- Remove inline imports and unused files
  ([`efebab6`](https://github.com/eschnitzler/EmpireCore/commit/efebab645b9083390b415c65969a683bcb1a2b3f))


## v0.25.5 (2026-05-07)

### Bug Fixes

- Improve map scanner resilience and fix waiter race condition
  ([`f843e77`](https://github.com/eschnitzler/EmpireCore/commit/f843e770fa8eeef7b649939c5e395a38e352a1bb))


## v0.25.4 (2026-05-07)

### Bug Fixes

- Serialize WebSocket sends with a threading.Lock
  ([`3f22a8c`](https://github.com/eschnitzler/EmpireCore/commit/3f22a8c8e4b082371b8ee563b8edaa56ffd02272))


## v0.25.3 (2026-04-26)

### Bug Fixes

- Remove duplicate Army class from world_models
  ([`6085bf7`](https://github.com/eschnitzler/EmpireCore/commit/6085bf70f9ab8ac89d9af8a7f85c265c5deea07d))

### Chores

- Delete stale TODO.md
  ([`103c2b8`](https://github.com/eschnitzler/EmpireCore/commit/103c2b8ef78dbe80a06a1341e6d679cb032e5982))

- Remove archive directories with dead code
  ([`c6416f4`](https://github.com/eschnitzler/EmpireCore/commit/c6416f4b72c917cf009b065c48610be443a21e5e))

### Documentation

- Remove outdated pygge comparison files
  ([`e9dd4dd`](https://github.com/eschnitzler/EmpireCore/commit/e9dd4dd92ecff8568952ee2b484e19b73138163b))

### Refactoring

- Improve EmpireClient type safety and fix alliance chat encoding
  ([`c88957d`](https://github.com/eschnitzler/EmpireCore/commit/c88957d42f1b1a9f2e007076fbde0bdab95843f8))

- Modernize typing imports to built-in syntax
  ([`5c8d5cc`](https://github.com/eschnitzler/EmpireCore/commit/5c8d5cc8a6703e37039529e39faf4b2e6a2f3396))

- Remove unnecessary TYPE_CHECKING guards in services
  ([`6a98545`](https://github.com/eschnitzler/EmpireCore/commit/6a98545f9b1bc0e87d9f3bfea1be4354068f0f0b))


## v0.25.2 (2026-04-26)

### Bug Fixes

- Correct GetTargetInfoRequest payload for adi command
  ([#22](https://github.com/eschnitzler/EmpireCore/pull/22),
  [`02f9b88`](https://github.com/eschnitzler/EmpireCore/commit/02f9b885ce8104709ac9a8d8f0e145017d9a5de3))


## v0.25.1 (2026-04-06)

### Bug Fixes

- Include username in disconnect and login failure logs
  ([#21](https://github.com/eschnitzler/EmpireCore/pull/21),
  [`214aa34`](https://github.com/eschnitzler/EmpireCore/commit/214aa34b6cefc0538a454ec038e3a70328794a6d))

### Performance Improvements

- Clear arrived movement IDs on each gam update to prevent unbounded growth
  ([#21](https://github.com/eschnitzler/EmpireCore/pull/21),
  [`214aa34`](https://github.com/eschnitzler/EmpireCore/commit/214aa34b6cefc0538a454ec038e3a70328794a6d))


## v0.25.0 (2026-03-23)

### Bug Fixes

- Pass XT packet error code to payload before parsing
  ([`18acccc`](https://github.com/eschnitzler/EmpireCore/commit/18acccc7a983e55d54ef431cf5c1f1b0ee1e9e7a))

- Race condition in wait_for dropping packets
  ([`297ddb8`](https://github.com/eschnitzler/EmpireCore/commit/297ddb886d374936c460342e6722d741ce2a9040))

- Rename global_rank to is_in_ruins for R flag in AllianceMember
  ([`7777116`](https://github.com/eschnitzler/EmpireCore/commit/7777116e2ae84ba6245c01a181273f845fcab5b0))

### Features

- Upgrade map scanner to return player objects and fix property indices
  ([`6a06bdf`](https://github.com/eschnitzler/EmpireCore/commit/6a06bdf986c526624efd9e4e174822db44028739))


## v0.24.2 (2026-03-22)

### Bug Fixes

- Include target info in bsd response
  ([`d6840af`](https://github.com/eschnitzler/EmpireCore/commit/d6840afc41a99a835b54f9b05b3496b06502480e))

- MapItemType.EXTERNAL_KINGDOM for other kingdoms main castles
  ([`20c165c`](https://github.com/eschnitzler/EmpireCore/commit/20c165c7f539bfdff8deeac8dfaac8cd510645e9))


## v0.24.1 (2026-03-22)

### Bug Fixes

- Exclude non-error commands from server error logging
  ([`9682453`](https://github.com/eschnitzler/EmpireCore/commit/9682453eb14f6ddb0bfde7c5c8a7110d8bc321cf))


## v0.24.0 (2026-03-20)

### Bug Fixes

- Remove TYPE_CHECKING from alliance.py
  ([`50de2aa`](https://github.com/eschnitzler/EmpireCore/commit/50de2aa6b5495ed2924a3dee594429be7c9808f3))

### Features

- Add spy protocol models and service
  ([`1d7aa19`](https://github.com/eschnitzler/EmpireCore/commit/1d7aa19dfdeb54240e69a03537037cec83a1d236))


## v0.23.1 (2026-03-15)

### Chores

- Delete _archive/ dead code directory
  ([`2e250bf`](https://github.com/eschnitzler/EmpireCore/commit/2e250bf5f910fd33939a967df57432fe4cf24c53))

### Refactoring

- Extract scan_kingdom into MapScanner class (#1, #6, #10, #12)
  ([`50c7db6`](https://github.com/eschnitzler/EmpireCore/commit/50c7db6d26cb691420bf70f6d271b4e567ce8bde))

- State/manager.py — dispatch dict, split _handle_gbd, merge atv/ata, multi-listener callbacks (#2,
  #3, #8, #9)
  ([`dd6e920`](https://github.com/eschnitzler/EmpireCore/commit/dd6e920c3bc16a31d50ed9466b066377ae996b0e))

- Typed returns, queue-based bulk fetch, remove duplicate encoding (#4, #5, #7)
  ([`7a776ab`](https://github.com/eschnitzler/EmpireCore/commit/7a776abd6e332404d6592b4faaccc867919b4a29))


## v0.23.0 (2026-03-08)

### Bug Fixes

- Handle offset=1 entry format in RankingEntry parser
  ([`3990cba`](https://github.com/eschnitzler/EmpireCore/commit/3990cba4b9b0b1381be342a2a24229646aec5b16))

- Support dict format in RankingEntry for llsp/llsw responses
  ([`d73ce87`](https://github.com/eschnitzler/EmpireCore/commit/d73ce876171dba9df4aced73f6e182aa62f62181))

### Features

- Add unranked classmethod to RankingEntry
  ([`6ac4563`](https://github.com/eschnitzler/EmpireCore/commit/6ac4563b23b15a14d8031c9b651bcd3c0c097782))

- Track active event IDs from sei packet and fix timezone-aware bird expiry
  ([`2ce9ffd`](https://github.com/eschnitzler/EmpireCore/commit/2ce9ffd4137cf93c026a4ceacb842ca52c6184fb))


## v0.22.1 (2026-02-17)

### Bug Fixes

- Return timezone-aware UTC datetime from bird_end_time property
  ([`1564b15`](https://github.com/eschnitzler/EmpireCore/commit/1564b15a8340f24ae6dc71f74dd986aff2073ffa))


## v0.22.0 (2026-02-08)

### Bug Fixes

- Handle target_type in movement parsing and update dependencies
  ([`a496836`](https://github.com/eschnitzler/EmpireCore/commit/a496836a06c13a20ca870f83c95fe510042f11d0))

- Improve network error logging and connection stability
  ([`4e2c0b4`](https://github.com/eschnitzler/EmpireCore/commit/4e2c0b44e8ebe4605e5c57c829ccd7b5ddc2f53d))

### Features

- Add player search request and response models
  ([`9f80313`](https://github.com/eschnitzler/EmpireCore/commit/9f80313c99340728caf3a8414ac210f2ea298b86))

- Add ranking and highscore protocol models
  ([`b987d11`](https://github.com/eschnitzler/EmpireCore/commit/b987d111f57a85321575dfebe11f8d4504b24a9f))

- Implement player search in EmpireClient
  ([`916e131`](https://github.com/eschnitzler/EmpireCore/commit/916e131ef3ace6b7eb100f0799d5b88da3ff1b96))

- Implement ranking service
  ([`a55eb99`](https://github.com/eschnitzler/EmpireCore/commit/a55eb992df81ef3337310e1261fdd6376269ccab))


## v0.21.0 (2026-02-01)

### Features

- Add GGEError enum with all protocol error codes
  ([`f5034cc`](https://github.com/eschnitzler/EmpireCore/commit/f5034cc9c4f71cf3ffde479299d306d93266160d))


## v0.20.0 (2026-01-30)

### Bug Fixes

- Include kingdom_id in castle selection to support outer kingdoms
  ([`3c049b7`](https://github.com/eschnitzler/EmpireCore/commit/3c049b7a27ad59fd435087cde2e12cbe63b5ae41))

- Propagate error_code from Packet to response models
  ([`82c7e1b`](https://github.com/eschnitzler/EmpireCore/commit/82c7e1bf9a75ae8e6b909a3210cfe3e72ff87e2d))

### Features

- Add inventory service and parsing logic
  ([`0d69142`](https://github.com/eschnitzler/EmpireCore/commit/0d69142f61bddbbc09f5eb5b97376eb7bf88ce2c))

- Add VIP time tracking and fix is_premium to check active VIP
  ([`ed8ee85`](https://github.com/eschnitzler/EmpireCore/commit/ed8ee854d972f1565bb7704f8681d554368c4f61))

- Complete SCEItem enum with full inventory mapping
  ([`f7b8b2f`](https://github.com/eschnitzler/EmpireCore/commit/f7b8b2fd78868192f024d300693b45abe7044bc2))

- Implement global inventory (sce) tracking and enums
  ([`f2aea73`](https://github.com/eschnitzler/EmpireCore/commit/f2aea73b3669fe56891f51515938d96c4ec5376f))

### Refactoring

- Remove dcl inventory parsing, rely on global sce state
  ([`42a6aa4`](https://github.com/eschnitzler/EmpireCore/commit/42a6aa4ccb22ac5ea9bf944ae512dfc3859fc8cd))


## v0.19.2 (2026-01-27)

### Bug Fixes

- Network stability, map scanning retries, and protocol model updates
  ([`32e7bff`](https://github.com/eschnitzler/EmpireCore/commit/32e7bff338e5a175c1255b44ca557ed5bf59a37a))

### Chores

- Remove references to other implementations
  ([`225424f`](https://github.com/eschnitzler/EmpireCore/commit/225424fe26136a81a50f4f7e9b8d9fdb73d9d2d2))

- Remove temporary documentation files
  ([`0f04a18`](https://github.com/eschnitzler/EmpireCore/commit/0f04a187359deac0271901421ad2a0250869f9a1))


## v0.19.1 (2026-01-23)

### Bug Fixes

- Reduce keepalive interval to 30s to prevent disconnects
  ([`9b99ec1`](https://github.com/eschnitzler/EmpireCore/commit/9b99ec18b23283a4d52e2b923b2623557b57be29))


## v0.19.0 (2026-01-23)

### Features

- Add get_player_details_bulk for fast player lookup
  ([`cac62dd`](https://github.com/eschnitzler/EmpireCore/commit/cac62dd0f6f628381a2551083092a7a942359029))


## v0.18.0 (2026-01-23)

### Bug Fixes

- Align send_support fields with pygge patterns (add KID, rename LID)
  ([`cc1a57f`](https://github.com/eschnitzler/EmpireCore/commit/cc1a57f6fc1e0d51483aa0d7cabb995d369e5c66))

- Export AllianceBookmark in models init
  ([`b9cdbfe`](https://github.com/eschnitzler/EmpireCore/commit/b9cdbfe69381f9f9ef5e40a0a68dcb994406bbff))

- Update login sequence to match pygge (remove vck, add roundTrip, update CONM)
  ([`be1e0af`](https://github.com/eschnitzler/EmpireCore/commit/be1e0af697299c41d36005ef75c2fbdc9a83be53))

- Use custom TimeoutError in Connection to allow catching in Client
  ([`f3c37a6`](https://github.com/eschnitzler/EmpireCore/commit/f3c37a6c975d6139f227a28ce56be240a6c7699d))

### Features

- Add AllianceBookmark models and service method
  ([`b9cdbfe`](https://github.com/eschnitzler/EmpireCore/commit/b9cdbfe69381f9f9ef5e40a0a68dcb994406bbff))

- Add Birding capabilities (Army, Lords, Alliance Search)
  ([`0cbcac9`](https://github.com/eschnitzler/EmpireCore/commit/0cbcac92c2d013741cb374afa46fde2eb6278683))

- Enhance send_support with full protocol parameters from pygge
  ([`cc1a57f`](https://github.com/eschnitzler/EmpireCore/commit/cc1a57f6fc1e0d51483aa0d7cabb995d369e5c66))


## v0.17.1 (2026-01-11)

### Bug Fixes

- Change library logging from INFO to DEBUG
  ([`b31a461`](https://github.com/eschnitzler/EmpireCore/commit/b31a461d07f782f92a278f12107560deb3a06aef))


## v0.17.0 (2026-01-11)

### Features

- Add alliance search (hgh command)
  ([`9629811`](https://github.com/eschnitzler/EmpireCore/commit/9629811bf3a334d872dfafb83f045e3b9ed5967f))


## v0.16.0 (2026-01-11)

### Bug Fixes

- Revert version for semantic-release
  ([`8e8e35f`](https://github.com/eschnitzler/EmpireCore/commit/8e8e35fa9e947d66d633c834f28b410d7fa2b70d))

- Rewrite scan_kingdom with sequential request/response
  ([`37fc924`](https://github.com/eschnitzler/EmpireCore/commit/37fc924709b48a26ab8fce7fef624d619d76c291))

- Wait for gbd packet after login to populate player state
  ([`3057b5e`](https://github.com/eschnitzler/EmpireCore/commit/3057b5ee6fa9b0315ab4d4fa76ed832691d65e25))

### Features

- Add Kingdom enum and alliance tracking support
  ([`0b6a4d4`](https://github.com/eschnitzler/EmpireCore/commit/0b6a4d49484df1f8072e7d2b1f202386ac712ac3))

- Add scan_kingdom with BFS wave expansion
  ([`d14af84`](https://github.com/eschnitzler/EmpireCore/commit/d14af846b739cd99497f7840f06ca165ceda90a6))


## v0.15.0 (2026-01-11)

### Features

- Expose raw commander data in movements
  ([`f461d49`](https://github.com/eschnitzler/EmpireCore/commit/f461d49790b9477a033c04bc89cf295c1464795a))


## v0.14.0 (2026-01-10)

### Features

- Dispatch on_incoming_attack callback for movement updates
  ([`db39eda`](https://github.com/eschnitzler/EmpireCore/commit/db39eda257edda791d94b6102b098ab9544f7765))


## v0.13.0 (2026-01-10)

### Features

- Add activity_tier property to AllianceMember for tiered offline status
  ([`cd67fae`](https://github.com/eschnitzler/EmpireCore/commit/cd67fae55bfa78bc81fc7b92a7202975b3fb071b))

### Breaking Changes

- _online property replaced with _activity_tier


## v0.12.0 (2026-01-10)

### Bug Fixes

- Use AMI array for online status instead of H field
  ([`623fc10`](https://github.com/eschnitzler/EmpireCore/commit/623fc10fa05fe4fded7824cc276e4b4c27744c9d))

### Breaking Changes

- The H field was incorrectly assumed to be 'hours since online'. It's actually 'honor' points.
  Online status now correctly comes from the AMI array (index 4), where 0 = online and non-zero =
  offline.


## v0.11.0 (2026-01-08)

### Features

- Add no_cache option to get_member() for fresh data
  ([`ba26735`](https://github.com/eschnitzler/EmpireCore/commit/ba2673566585be33bc9134e6c526d9752704c6e5))


## v0.10.1 (2026-01-08)

### Refactoring

- Rename get_my_* to get_local_* for consistency
  ([`75caebd`](https://github.com/eschnitzler/EmpireCore/commit/75caebdceeb62578ff97af013600d9959df72107))


## v0.10.0 (2026-01-08)

### Features

- Add convenience methods for local player's alliance data
  ([`0de1e9a`](https://github.com/eschnitzler/EmpireCore/commit/0de1e9a25bbeb104ce1cbd4d6290c647ea297b46))


## v0.9.0 (2026-01-08)

### Features

- Add alliance info command (ain) with member online status
  ([`fcc9977`](https://github.com/eschnitzler/EmpireCore/commit/fcc9977580d05144cd8ff8e4a818a3a8f8caf710))


## v0.8.0 (2026-01-06)

### Features

- Add on_movement_arrived callback and change recall/arrived to pass MID only
  ([`6e8084d`](https://github.com/eschnitzler/EmpireCore/commit/6e8084dc949596a3813004179476635c6e4086c2))


## v0.7.3 (2026-01-06)

### Bug Fixes

- Don't remove movements in gam handler, wait for arrival/recall packets
  ([`0b5d49f`](https://github.com/eschnitzler/EmpireCore/commit/0b5d49f5ba2cc52860544fe2e463475046dca88a))


## v0.7.2 (2026-01-06)

### Bug Fixes

- Use mrm packet for recall detection, not maa
  ([`6c8c461`](https://github.com/eschnitzler/EmpireCore/commit/6c8c46101bb65fe995725b17da1b99568087f951))


## v0.7.1 (2026-01-06)

### Bug Fixes

- Detect recalls via maa packet instead of gam comparison
  ([`82ed870`](https://github.com/eschnitzler/EmpireCore/commit/82ed8708b6aae0134e4c65ef2d62d4d1fea93e3e))


## v0.7.0 (2026-01-06)

### Features

- Add estimated_size field to Movement for non-visible armies
  ([`23fed4d`](https://github.com/eschnitzler/EmpireCore/commit/23fed4d0a10c33bcb1ab1244327dba767f3d1647))


## v0.6.6 (2026-01-06)

### Bug Fixes

- Handle GS as int and SA as int in gam/gal packets
  ([`51855ae`](https://github.com/eschnitzler/EmpireCore/commit/51855ae13f34bc8390e45f96889a73df4e9a2ca3))


## v0.6.5 (2026-01-06)

### Bug Fixes

- Coerce SA field to string in Alliance model
  ([`b6b23aa`](https://github.com/eschnitzler/EmpireCore/commit/b6b23aa459ff2e0d0fb223a3dba5e4c5eb8a5b80))

### Chores

- Add info-level logging for SDI debugging
  ([`faf9564`](https://github.com/eschnitzler/EmpireCore/commit/faf95645810ef7be1d7673439e60669da00b18e3))


## v0.6.4 (2026-01-06)

### Bug Fixes

- Handle lli packet for alliance info + add debug logging
  ([`7cdb545`](https://github.com/eschnitzler/EmpireCore/commit/7cdb545bfbf870a92c162c62ebe899481f1ef339))


## v0.6.3 (2026-01-06)

### Bug Fixes

- Dispatch callbacks in thread pool to avoid blocking receive loop
  ([`a30562f`](https://github.com/eschnitzler/EmpireCore/commit/a30562f172d409bae74ba1cd645bbfa780bfa9d7))


## v0.6.2 (2026-01-06)

### Bug Fixes

- Get_max_defense returns yard_limit only (includes support capacity)
  ([`22c9fdc`](https://github.com/eschnitzler/EmpireCore/commit/22c9fdc7788cf920b6cbab63355e43331a1ba774))


## v0.6.1 (2026-01-06)

### Bug Fixes

- Correct castle coordinate parsing from lli response
  ([`db057d1`](https://github.com/eschnitzler/EmpireCore/commit/db057d10cbfd4a5692c5731b8963945c4245bbe6))


## v0.6.0 (2026-01-05)

### Features

- Add defense capacity limits (yard_limit, wall_limit) to SDI response
  ([`ec886df`](https://github.com/eschnitzler/EmpireCore/commit/ec886dfbfd588a90dd4b9f82b653acfc38c05a47))


## v0.5.0 (2026-01-05)

### Features

- Add SDI (Support Defense Info) command for querying alliance castle defense
  ([`abcc58d`](https://github.com/eschnitzler/EmpireCore/commit/abcc58d4855849991bbb923e98d9525216be487b))


## v0.4.5 (2026-01-05)

### Bug Fixes

- Extract GA units from wrapper level, not inside UM
  ([`d645968`](https://github.com/eschnitzler/EmpireCore/commit/d6459687b1e1c43cc5c49156ec6ed06d914ca107))


## v0.4.4 (2026-01-05)

### Bug Fixes

- Parse GA (Garrison Army) units from movement wrapper
  ([`83ff404`](https://github.com/eschnitzler/EmpireCore/commit/83ff40424ad583c324d8790616cac5e81de25eb4))

### Chores

- Bump version to 0.4.4
  ([`6f14f68`](https://github.com/eschnitzler/EmpireCore/commit/6f14f6867546550751cdad4df0073df3176d253b))


## v0.4.3 (2026-01-04)

### Bug Fixes

- Route all packets through GameState for callbacks
  ([`88ada1b`](https://github.com/eschnitzler/EmpireCore/commit/88ada1bf4998e4c044657a22f08e2e24b816045e))

### Chores

- Bump version to 0.4.3
  ([`4dd9202`](https://github.com/eschnitzler/EmpireCore/commit/4dd92028d375776f3aca1975e7f04d7bee4306fd))


## v0.4.2 (2026-01-05)

### Bug Fixes

- Include T=0 as attack movement type
  ([`1b4b219`](https://github.com/eschnitzler/EmpireCore/commit/1b4b219add109c7500a6124cbf9b7c828ea2ddce))


## v0.4.1 (2026-01-05)

### Bug Fixes

- Trigger attack callback for all attacks, not just incoming
  ([`0592812`](https://github.com/eschnitzler/EmpireCore/commit/0592812aecd74fff39ddc37e152dc9fe60c39c68))


## v0.4.0 (2026-01-04)

### Bug Fixes

- Use dynamic version from package metadata
  ([`c09a706`](https://github.com/eschnitzler/EmpireCore/commit/c09a70661bc1f110a260bf599aa22b781b2bc0d6))

### Features

- Add troop filtering, alliance names, and recall detection
  ([`803ac07`](https://github.com/eschnitzler/EmpireCore/commit/803ac079a682528dc6339e0efd8d2d8cf021c26c))


## v0.3.1 (2026-01-04)

### Bug Fixes

- Use dynamic version from package metadata ([#4](https://github.com/eschnitzler/EmpireCore/pull/4),
  [`4efe3d5`](https://github.com/eschnitzler/EmpireCore/commit/4efe3d51cbc0d8fc0b2ae69190205ed3c9b3434f))


## v0.3.0 (2026-01-04)

### Bug Fixes

- **cd**: Pass built artifacts from release job to publish job
  ([#3](https://github.com/eschnitzler/EmpireCore/pull/3),
  [`615483d`](https://github.com/eschnitzler/EmpireCore/commit/615483d71c6a879f6f06b8f7036ef58fbf3542d6))

- **cd**: Trigger release on push to master instead of CI workflow_run
  ([#3](https://github.com/eschnitzler/EmpireCore/pull/3),
  [`615483d`](https://github.com/eschnitzler/EmpireCore/commit/615483d71c6a879f6f06b8f7036ef58fbf3542d6))

- **cd**: Use no-commit mode for semantic-release to work with branch protection
  ([#3](https://github.com/eschnitzler/EmpireCore/pull/3),
  [`615483d`](https://github.com/eschnitzler/EmpireCore/commit/615483d71c6a879f6f06b8f7036ef58fbf3542d6))

- **cd**: Use RELEASE_TOKEN PAT for semantic-release
  ([#3](https://github.com/eschnitzler/EmpireCore/pull/3),
  [`615483d`](https://github.com/eschnitzler/EmpireCore/commit/615483d71c6a879f6f06b8f7036ef58fbf3542d6))

- **ci**: Align job names with branch protection rules
  ([#2](https://github.com/eschnitzler/EmpireCore/pull/2),
  [`0957f15`](https://github.com/eschnitzler/EmpireCore/commit/0957f15ed3580334f88d3019504b8dfcd11d8ad6))

- **ci**: Only run CI on pull requests ([#3](https://github.com/eschnitzler/EmpireCore/pull/3),
  [`615483d`](https://github.com/eschnitzler/EmpireCore/commit/615483d71c6a879f6f06b8f7036ef58fbf3542d6))

- **ci**: Only run CI on pull requests, not on merge to master
  ([#3](https://github.com/eschnitzler/EmpireCore/pull/3),
  [`615483d`](https://github.com/eschnitzler/EmpireCore/commit/615483d71c6a879f6f06b8f7036ef58fbf3542d6))

### Chores

- Remove stale documentation and empty test ([#2](https://github.com/eschnitzler/EmpireCore/pull/2),
  [`0957f15`](https://github.com/eschnitzler/EmpireCore/commit/0957f15ed3580334f88d3019504b8dfcd11d8ad6))

### Features

- Add protocol models and service layer ([#2](https://github.com/eschnitzler/EmpireCore/pull/2),
  [`0957f15`](https://github.com/eschnitzler/EmpireCore/commit/0957f15ed3580334f88d3019504b8dfcd11d8ad6))

- Add service layer with auto-registration ([#2](https://github.com/eschnitzler/EmpireCore/pull/2),
  [`0957f15`](https://github.com/eschnitzler/EmpireCore/commit/0957f15ed3580334f88d3019504b8dfcd11d8ad6))

- **protocol**: Add Pydantic models for GGE protocol commands
  ([#2](https://github.com/eschnitzler/EmpireCore/pull/2),
  [`0957f15`](https://github.com/eschnitzler/EmpireCore/commit/0957f15ed3580334f88d3019504b8dfcd11d8ad6))

### Performance Improvements

- Optimize packet dispatch for high message volume
  ([#2](https://github.com/eschnitzler/EmpireCore/pull/2),
  [`0957f15`](https://github.com/eschnitzler/EmpireCore/commit/0957f15ed3580334f88d3019504b8dfcd11d8ad6))


## v0.2.1 (2026-01-04)

### Bug Fixes

- Ensure publish job gets latest version after semantic-release bump
  ([`272e3c3`](https://github.com/eschnitzler/EmpireCore/commit/272e3c3f38694da164af65b39d30f75a7dc582b0))

- Exclude _archive from pytest collection
  ([`2ba8b8c`](https://github.com/eschnitzler/EmpireCore/commit/2ba8b8cce5f51f8939831c2eb393c3ce56a19528))

- Require env vars for credentials in examples
  ([`cf005e3`](https://github.com/eschnitzler/EmpireCore/commit/cf005e34c179455abce766130cfcb50f5ecea8c2))

- Resolve CI failures by archiving old async code and fixing type errors
  ([`a514161`](https://github.com/eschnitzler/EmpireCore/commit/a51416187e9b59b87eead37f2a988d5b6fb369b9))

### Code Style

- Auto-fix ruff lint errors
  ([`3483e3e`](https://github.com/eschnitzler/EmpireCore/commit/3483e3e56e514ecb047ab8c1560658568c9fa7c7))

### Refactoring

- Replace async architecture with sync + threading
  ([`67315c6`](https://github.com/eschnitzler/EmpireCore/commit/67315c6699d580305cafe8cc5e165039ccb3cc4b))


## v0.2.0 (2025-12-31)

### Features

- Add send_support and get_bookmarks actions for troop birding
  ([`5a14466`](https://github.com/eschnitzler/EmpireCore/commit/5a1446660d5d112aec7c1866f15a514551907451))


## v0.1.0 (2025-12-29)

- Initial Release
