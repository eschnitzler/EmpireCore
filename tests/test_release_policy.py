"""Check version selection in local git history. The preview never pushes or builds."""

import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_stable_release_sequence(tmp_path: Path) -> None:
    for name in ["pyproject.toml", "scripts/release_commit_parser.py"]:
        (tmp_path / name).parent.mkdir(exist_ok=True)
        shutil.copy(ROOT / name, tmp_path / name)

    def run(*args: str) -> str:
        # A local hook can export GIT_DIR, GIT_INDEX_FILE and other paths into
        # this process. Never let the temporary history use the caller's index.
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GH_", "GITHUB_"))}
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        return subprocess.check_output(args, cwd=tmp_path, text=True, env=env).strip()

    run("git", "init", "--quiet", "-b", "master")
    run("git", "config", "user.name", "Release test")
    run("git", "config", "user.email", "release@example.invalid")
    run("git", "remote", "add", "origin", "https://github.com/example/fixture.git")
    run("git", "add", ".")
    run("git", "commit", "--quiet", "-m", "chore: initial state")
    run("git", "tag", "v0.68.0")
    for message, expected in [
        ("feat(release): adopt the stable API", "v1.0.0"),
        ("fix(client): keep the session", "v1.0.1"),
        ("feat(map): add a scan mode", "v1.1.0"),
        ("refactor(api): remove a method\n\nBREAKING CHANGE: remove the method", "v2.0.0"),
    ]:
        run("git", "commit", "--quiet", "--allow-empty", "-m", message)
        assert run("semantic-release", "--strict", "version", "--print-tag").splitlines()[-1] == expected
        run("git", "tag", expected)
