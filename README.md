<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/eschnitzler/EmpireCore/master/docs/assets/logo-lockup-dark.svg">
    <img alt="EmpireCore" src="https://raw.githubusercontent.com/eschnitzler/EmpireCore/master/docs/assets/logo-lockup-light.svg" height="64">
  </picture>
</p>

<p align="center">A fully typed Python client for Goodgame Empire.</p>

<p align="center">
  <a href="https://pypi.org/project/empire-core/"><img src="https://img.shields.io/pypi/v/empire-core?color=1f6f78" alt="PyPI"></a>
  <a href="https://pypi.org/project/empire-core/"><img src="https://img.shields.io/pypi/pyversions/empire-core?color=1f6f78" alt="Python versions"></a>
  <a href="https://github.com/eschnitzler/EmpireCore/actions/workflows/ci.yml"><img src="https://github.com/eschnitzler/EmpireCore/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://eschnitzler.github.io/EmpireCore/"><img src="https://github.com/eschnitzler/EmpireCore/actions/workflows/docs.yml/badge.svg" alt="Docs"></a>
</p>

> [!WARNING]
> EmpireCore is in alpha. The API is not stable yet, and a minor release may
> break it; the [changelog](https://github.com/eschnitzler/EmpireCore/blob/master/CHANGELOG.md)
> lists every change that does. It talks to the live game servers, so use it
> at your own risk and with the game's terms of service in mind.

Read your castles, follow incoming movements, and react to game events
from Python. The client keeps local state up to date while connected.
Set `keep_session=True` to reconnect after a drop.

Start with the [service guides](https://eschnitzler.github.io/EmpireCore/guides/).
For large maps, [scan positions](https://eschnitzler.github.io/EmpireCore/guides/map-scanning/#keeping-only-what-you-need)
to keep just coordinates, owner IDs and item types. For several accounts,
use [AccountPool or AsyncAccountPool](https://eschnitzler.github.io/EmpireCore/guides/multiple-accounts/).

## Install

```bash
uv add empire-core        # or: pip install empire-core
```

Python 3.10 or newer.

The optional console shows socket frames alongside a Python prompt. It runs
on Linux and macOS. Windows is untested.

```bash
pip install 'empire-core[console]'
empire-console                    # asks for the username and password; --zone for another world
```

<img alt="empire-console: Python output and input on the left; the socket frames, with the selected reply parsed into its model, on the right" src="https://raw.githubusercontent.com/eschnitzler/EmpireCore/master/docs/assets/console.png">

## Quick start

```python
import time

from empire_core import EmpireClient, Movement


def warn(attack: Movement) -> None:
    print(f"Attack from {attack.source_player_name}, "
          f"landing in {attack.time_remaining}s")


with EmpireClient(
    username="you", password="...", keep_session=True
) as client:
    client.login()

    for castle in client.castle.get_all():
        res = client.castle.get_resources(castle.castle_id)
        print(f"{castle.castle_name}: {res.wood:,} wood, "
              f"{res.stone:,} stone, {res.food:,} food")

    client.state.on_incoming_attack(warn)
    time.sleep(3600)
```

In an asyncio application, call services through `run` so requests leave
the event loop free to handle [events](https://eschnitzler.github.io/EmpireCore/guides/game-state/).

```python
from empire_core import AsyncEmpireClient


async def castle_names(username: str, password: str) -> list[str]:
    async with AsyncEmpireClient(username, password) as client:
        await client.login()
        castles = await client.run(lambda c: c.castle.get_all())
        return [castle.castle_name for castle in castles]
```

## Contributing

Contributions are welcome; see
[CONTRIBUTING.md](https://github.com/eschnitzler/EmpireCore/blob/master/CONTRIBUTING.md).
Bugs and feature requests are best filed as
[issues](https://github.com/eschnitzler/EmpireCore/issues).

## Contact

- Email: [colossusdynamis@gmail.com](mailto:colossusdynamis@gmail.com)
- Discord: `colossus1`

<sub>MIT licensed. Not affiliated with Goodgame Studios. For educational purposes only; use responsibly.</sub>
