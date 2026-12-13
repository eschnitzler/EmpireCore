"""The package layering, checked on the source with ast (nothing is imported).

Every import counts: module level, inside functions and under TYPE_CHECKING.
Direct calls between services through self.client follow the same rank order.

- An area may import only areas of a strictly lower rank (RANK), plus the plumbing. An area's
  ``service`` module or package may also name the client under TYPE_CHECKING, to type its constructor, and
  the state's snapshot models (``state.models``), to type the reads it hands out.
- The plumbing imports no area, no combat and nothing above the areas. The one exception
  is ``services.base``, which may name the client and the state under TYPE_CHECKING.
- ``protocol.base`` imports nothing from empire_core.
- Only the client and the tests import the ``protocol.models`` aggregator. Nothing in the
  library imports the ``empire_core`` root.
- Every area has an ``__init__``, and the enums import only ``enum``. The package ``__init__``
  also names the generated id enums, which it imports on first use.

A second test checks that ``import empire_core`` fills the whole response registry.
"""

import ast
import json
import subprocess
import sys
from pathlib import Path

import empire_core

PACKAGE = Path(empire_core.__file__).parent

# An area may import only areas of strictly lower rank. combat is not an area package,
# but it sits in the chain: attack uses it, and it uses map, commanders and army.
RANK = {
    "map": 0,
    "ranking": 1,
    "quests": 0,
    "events": 2,
    "commanders": 1,
    "castle": 1,
    "army": 2,
    "movements": 3,
    "rewards": 3,
    "defense": 4,
    "combat": 5,
    "player": 5,
    "attack": 6,
    "alliance": 6,
    "messages": 7,
    "spy": 8,
    "shop": 9,
}
PLUMBING = {"protocol", "enums", "gamedata", "exceptions", "config", "utils", "services", "texts"}
ABOVE = {"client", "state", "network", "accounts", "pool", "console"}
AGGREGATOR = "empire_core.protocol.models"


def _module_name(path: Path) -> str:
    parts = list(path.relative_to(PACKAGE.parent).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _imports() -> list[tuple[str, str, bool, int]]:
    """(importer, imported module, under TYPE_CHECKING, line) for every empire_core import."""
    out = []
    for path in sorted(PACKAGE.rglob("*.py")):
        importer = _module_name(path)
        tree = ast.parse(path.read_text(encoding="utf-8"))
        type_only = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.If) and "TYPE_CHECKING" in ast.unparse(node.test):
                type_only |= {id(n) for n in ast.walk(node)}
        base = importer.split(".") if path.name == "__init__.py" else importer.split(".")[:-1]
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.level:
                    parent = base[: len(base) - (node.level - 1)]
                    module = ".".join(parent + ([node.module] if node.module else []))
                else:
                    module = node.module or ""
                targets = [module]
                for alias in node.names:
                    if (PACKAGE.parent / (module + "." + alias.name).replace(".", "/")).with_suffix(".py").exists():
                        targets.append(module + "." + alias.name)
                for t in targets:
                    out.append((importer, t, id(node) in type_only, node.lineno))
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    out.append((importer, alias.name, id(node) in type_only, node.lineno))
    return [i for i in out if i[1] == "empire_core" or i[1].startswith("empire_core.")]


IMPORTS = _imports()


def _top(module: str) -> str:
    parts = module.split(".")
    return parts[1] if len(parts) > 1 else ""


def _unlayered_packages() -> list[str]:
    tops = {_top(_module_name(p)) for p in PACKAGE.rglob("*.py")} - {""}
    return [f"{t}: no layer" for t in sorted(tops - set(RANK) - PLUMBING - ABOVE)]


def _area_violations() -> list[str]:
    bad = []
    for importer, module, type_only, line in IMPORTS:
        src, dst = _top(importer), _top(module)
        if src not in RANK or src == dst:
            continue
        if (
            importer.split(".")[:3] == ["empire_core", src, "service"]
            and type_only
            and module
            in (
                "empire_core.client.client",
                "empire_core.state.models",
            )
        ):
            continue
        if dst in RANK and RANK[dst] >= RANK[src]:
            bad.append(f"{importer}:{line} -> {module} (rank {RANK[src]} -> {RANK[dst]})")
        elif dst in ABOVE or module == "empire_core":
            bad.append(f"{importer}:{line} -> {module} (above the areas)")
        elif src == "combat" and dst in RANK and dst not in ("map", "commanders", "army"):
            bad.append(f"{importer}:{line} -> {module} (combat uses only map, commanders and army)")
    return bad


def _service_violations() -> list[str]:
    """Catch upward references through the client that need no runtime import."""
    bad = []
    for path in sorted(PACKAGE.rglob("*.py")):
        parts = path.relative_to(PACKAGE).parts
        area = parts[0]
        if area not in RANK or parts[1] not in {"service", "service.py"}:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            match node:
                case ast.Attribute(value=ast.Attribute(value=ast.Name(id="self"), attr="client"), attr=name):
                    target = "commanders" if name == "equipment" else name
                    if target in RANK and area != target and RANK[target] >= RANK[area]:
                        bad.append(f"{_module_name(path)}:{node.lineno} -> self.client.{name}")
    return bad


def _plumbing_violations() -> list[str]:
    bad = []
    for importer, module, type_only, line in IMPORTS:
        if _top(importer) not in PLUMBING or importer == AGGREGATOR:
            continue
        dst = _top(module)
        if importer == "empire_core.services.base" and type_only and dst in ("client", "state"):
            continue
        if dst in RANK or dst in ABOVE or module == "empire_core":
            bad.append(f"{importer}:{line} -> {module} (plumbing imports an area or above)")
    bad += [f"empire_core.protocol.base:{line} -> {m}" for i, m, _, line in IMPORTS if i == "empire_core.protocol.base"]
    return bad


def _aggregator_and_root_violations() -> list[str]:
    bad = [
        f"{i}:{line} -> {m} (only the client imports the aggregator)"
        for i, m, _, line in IMPORTS
        if m == AGGREGATOR and not i.startswith("empire_core.client") and i != AGGREGATOR
    ]
    bad += [
        f"{i}:{line} -> empire_core (the root)"
        for i, m, _, line in IMPORTS
        if m == "empire_core" and i != "empire_core"
    ]
    return bad


def _init_and_enum_violations() -> list[str]:
    bad = []
    for area in sorted(a for a in RANK if a != "combat"):
        if not (PACKAGE / area / "__init__.py").exists():
            bad.append(f"empire_core.{area}: no __init__")
    for path in sorted((PACKAGE / "enums").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        type_only = {
            id(n)
            for node in ast.walk(tree)
            if isinstance(node, ast.If) and "TYPE_CHECKING" in ast.unparse(node.test)
            for n in ast.walk(node)
        }
        for node in ast.walk(tree):
            if isinstance(node, ast.Import) and [a.name for a in node.names] != ["enum"]:
                bad.append(f"enums/{path.name}:{node.lineno} (enums import only enum)")
            elif isinstance(node, ast.ImportFrom):
                if path.name == "__init__.py":
                    ok = (
                        node.level == 1
                        or node.module in ("typing", "empire_core.utils.lazy")
                        or (node.module == "empire_core.gamedata.ids" and id(node) in type_only)
                    )
                else:
                    ok = node.module in ("enum", "__future__")
                if not ok:
                    bad.append(f"enums/{path.name}:{node.lineno} (enums import only enum)")
    return bad


def test_package_layering() -> None:
    problems = (
        _unlayered_packages()
        + _area_violations()
        + _service_violations()
        + _plumbing_violations()
        + _aggregator_and_root_violations()
        + _init_and_enum_violations()
    )
    assert not problems, "\n".join(problems)


_REGISTRY_SCRIPT = """
import importlib, json, pkgutil
import empire_core
from empire_core.protocol import base
first = dict(base._response_registry)
for info in pkgutil.walk_packages(empire_core.__path__, "empire_core."):
    importlib.import_module(info.name)
print(json.dumps({"first": sorted(first), "all": sorted(base._response_registry)}))
"""


def test_import_empire_core_fills_the_whole_response_registry() -> None:
    """No response model may register only when some module happens to be imported later."""
    result = subprocess.run([sys.executable, "-c", _REGISTRY_SCRIPT], capture_output=True, text=True, check=True)
    seen = json.loads(result.stdout)
    assert seen["first"] == seen["all"]
    assert len(seen["all"]) >= 80
