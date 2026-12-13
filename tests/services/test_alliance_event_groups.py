"""Grouped alliance and event entry points own no duplicate push handlers or compatibility shims."""

import pytest

from empire_core import alliance, events
from tests.service_helpers import make_client


@pytest.mark.parametrize(
    "area,group,old_name",
    [
        (alliance, "bookmarks", "get_bookmarks"),
        (alliance, "forum", "get_forum_topics"),
        (alliance, "help", "help_requests"),
        (alliance, "settings", "set_description"),
        (alliance, "diplomacy", "change_diplomacy"),
        (alliance, "treasury", "donate"),
        (alliance, "membership", "join_open"),
        (alliance, "members", "get_members"),
        (alliance, "horizon", "horizon_performance"),
        (events, "wheel", "spin_wheel_of_fortune"),
        (events, "imperial_patronage", "donated_points"),
        (events, "scores", "get_scores"),
        (events, "tournament", "get_grand_tournament_status"),
        (events, "rift_raid", "abort_raid"),
        (events, "seasons", "unlock_season_camp"),
        (events, "daimyo", "get_daimyo_contracts"),
        (events, "special_servers", "special_server_castles"),
        (events, "charge_camp", "apply_charge_camp_effect"),
        (events, "berimond", "berimond_kingdom_status"),
    ],
)
def test_groups_share_the_client_and_replace_the_flat_api(area, group, old_name):
    client = make_client()
    parent = client.alliance if area is alliance else client.events
    section = getattr(parent, group)
    assert section is getattr(parent, group)
    assert section.client is client
    assert type(section) is getattr(area, type(section).__name__)
    assert not hasattr(type(parent), old_name)


def test_chat_and_help_register_once_on_the_parent():
    client = make_client()
    for command in ("acm", "ahl", "ahh", "ahd", "ahf"):
        (handler,) = client._handlers[command]
        assert handler == (
            client.alliance._handle_chat_message if command == "acm" else client.alliance._handle_help_update
        )
