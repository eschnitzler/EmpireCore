"""Castle sections share the session and leave response delivery to the parent."""

from types import MethodType

import pytest

from empire_core.castle import CastleService
from empire_core.services import BaseService
from tests.service_helpers import make_client


@pytest.mark.parametrize(
    "group,member,removed",
    [
        ("villages", "buy", "buy_private_village"),
        ("research", "start", "start_research"),
        ("missions", "collect", "collect_mission"),
        ("buildings", "upgrade", "upgrade_building"),
        ("crafting", "start", "start_crafting"),
        ("decorations", "store", "store_decoration"),
        ("fusion_forge", "fuse", "fuse_decoration"),
        ("construction_items", "equip", "equip_construction_item"),
        ("wishing_well", "collect", "collect_wishing_well"),
        ("brewery", "get_production", "get_brewery_production"),
        ("tax", "start", "start_tax"),
        ("gates", "open", "open_gate"),
        ("kingdoms", "unlock", "unlock_kingdom"),
        ("landmarks", "get_progress", "get_landmark_progress"),
        ("collections", "collect_mine", "collect_mine"),
    ],
)
def test_castle_sections(group, member, removed):
    client = make_client()
    section = getattr(client.castle, group)
    assert isinstance(section, BaseService)
    assert section is getattr(client.castle, group)
    assert section.client is client
    assert callable(getattr(section, member))
    assert not hasattr(CastleService, removed)


def test_only_the_parent_registers_building_updates():
    client = make_client()
    for command in ("ghw", "fbe", "cbx", "gdb", "gcb", "gca"):
        assert len(client._handlers[command]) == 1
        handler = client._handlers[command][0]
        assert isinstance(handler, MethodType) and handler.__self__ is client.castle
