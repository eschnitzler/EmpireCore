"""Exercise every path in the 1.0 service migration guide without connecting."""

import inspect
import re
from pathlib import Path

from empire_core.services import BaseService
from tests.service_helpers import make_client

GUIDE = Path(__file__).resolve().parents[2] / "docs" / "upgrading-1.0.md"


def test_migration_guide_points_to_live_service_members() -> None:
    client = make_client()
    rows = re.findall(r"^\| `([\w.]+)` \| `([\w.]+)` \|", GUIDE.read_text(), re.MULTILINE)
    assert rows and len(rows) == len(dict(rows))
    for before, after in rows:
        area, old_name = before.split(".")
        parent = getattr(client, area)
        assert inspect.getattr_static(type(parent), old_name, None) is None, before
        target_area, group, member = after.split(".")
        assert target_area == area
        service = getattr(parent, group)
        assert isinstance(service, BaseService) and service.client is client
        destination = inspect.getattr_static(service, member)
        assert callable(destination) or isinstance(destination, property), after
