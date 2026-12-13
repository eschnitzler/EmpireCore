"""The release commit parser keeps a BREAKING CHANGE footer whole."""

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_parser():
    spec = importlib.util.spec_from_file_location(
        "release_commit_parser", ROOT / "scripts" / "release_commit_parser.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.ConventionalParser()


PARSER = _load_parser()


def _breaking(message: str) -> tuple[str, ...]:
    result = PARSER.parse_message(message)
    assert result is not None
    return result.breaking_descriptions


class TestBreakingFooter:
    def test_a_bulleted_footer_keeps_every_bullet(self):
        message = "feat(events)!: rename\n\nBody.\n\nBREAKING CHANGE: names change:\n- A -> B\n- C -> D\n"
        assert _breaking(message) == ("names change:\n- A -> B\n- C -> D",)

    def test_a_wrapped_prose_footer_reads_as_one_line(self):
        message = "fix(x)!: change\n\nBREAKING CHANGE: the field is now an int\nor None.\n"
        assert _breaking(message) == ("the field is now an int or None.",)

    def test_a_commit_without_one_has_none(self):
        assert _breaking("fix(x): change\n\nBody.\n") == ()


def test_number_in_commit_summary_can_refer_to_an_issue():
    from jinja2 import Environment, FileSystemLoader
    from semantic_release.hvcs.github import Github

    # The parser calls any trailing (#number) a merge request, even for an issue.
    message = PARSER.parse_message("fix(client): keep queued requests on their original session (#675)")
    assert message is not None
    repo = Github("https://github.com/eschnitzler/EmpireCore.git")
    env = Environment(loader=FileSystemLoader(ROOT / "templates" / ".components"))
    for fn in repo.get_changelog_context_filters():
        env.filters[fn.__name__] = fn
    template = env.from_string(
        "{% from 'macros.md.j2' import format_commit_summary_line %}{{ format_commit_summary_line(commit) }}"
    )
    line = template.render(commit={**message._asdict(), "hexsha": "abc1234", "short_hash": "abc1234"})
    assert "[#675](https://github.com/eschnitzler/EmpireCore/issues/675)" in line
    assert "[`abc1234`](https://github.com/eschnitzler/EmpireCore/commit/abc1234)" in line
