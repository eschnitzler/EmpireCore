"""Player and general commands are grouped on the client that receives their replies."""

from empire_core.commanders import EquipmentService, GeneralsService, SkillList
from empire_core.player import (
    PlayerAccountService,
    PlayerBoostersService,
    PlayerLootBoxesService,
    PlayerProtectionService,
    PlayerSkillsService,
    PlayerStandingService,
    PlayerTitlesService,
    PlayerTrainingService,
)
from tests.service_helpers import conn, logged_in_state, make_client, xt_packet


def test_services_are_attached_to_their_game_area_and_share_the_client() -> None:
    client = make_client()
    player = client.player
    groups = (
        (player.account, PlayerAccountService),
        (player.boosters, PlayerBoostersService),
        (player.loot_boxes, PlayerLootBoxesService),
        (player.protection, PlayerProtectionService),
        (player.skills, PlayerSkillsService),
        (player.standing, PlayerStandingService),
        (player.titles, PlayerTitlesService),
        (player.training, PlayerTrainingService),
        (client.commanders.generals, GeneralsService),
        (client.equipment, EquipmentService),
    )
    for group, service in groups:
        assert isinstance(group, service)
        assert group.client is client
    assert not hasattr(player, "get_boosts")
    assert not hasattr(player, "get_skills")
    assert not hasattr(client.commanders, "assign_general")


def test_skill_read_updates_the_snapshot_and_notifies_the_parent_once() -> None:
    client = make_client({"skl": xt_packet("skl", {"SID": [3], "SP": 10})}, state=logged_in_state())
    conn(client).on_packet = client._on_packet
    received: list[SkillList] = []
    client.player.on_skill_list(received.append)

    reply = client.player.skills.get()
    current = client.player.skills.current

    assert received == [reply]
    assert current is not None
    assert current.legendary_skill_ids == reply.legendary_skill_ids == (3,)
    assert conn(client).requested == ["skl"]
