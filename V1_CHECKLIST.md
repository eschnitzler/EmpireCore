# EmpireCore 1.0 release checklist

## Open release blocker

- [ ] [#598](https://github.com/eschnitzler/EmpireCore/issues/598) needs a
  verified returning movement with the King's Market return-speed booster
  active. Keep the 1.0 switch in draft until this is resolved.

Use a test account with the booster already active and a movement that
will return during the observation window. The following check only reads
state and movements after login. It makes no purchases and sends no troops.

```bash
uv run python -m scripts.check_live --accounts accounts.json --samples 40
```

Check the active level against the corresponding items version's
`GameData.returning_speed_percent(level)`. Compare server travel times for
the same outgoing and returning movement. Record the movement type, level,
percentage and both durations in seconds. Exclude journeys with changed
troops, a recall or a speed-up. Repeat at a second distance to check rounding.
Do not include account names, credentials, coordinates, IDs or packets.

An unknown level or a missing pair leaves the check open. Once verified,
document the observed calculation and add a regression test with the
sanitized values. Until then, use the returning movement's server-reported
`total_time` for that leg.

## Before merging

- [ ] Review the [service migration table](docs/upgrading-1.0.md) and the
  generated game-data name changes. Verify the combined tip against the
  supported Python versions and run the documentation build.
- [ ] Review the open work on full-model memory use (#357), strict
  Basedpyright coverage (#312), remaining game tables (#320) and documentation
  cleanup (#460). Confirm the scope of any work deferred past 1.0.
- [ ] Preview the tag with the release configuration on a disposable local
  master branch containing the complete stack and release tags. Confirm the
  tag is `v1.0.0`. Build the wheel and source archive, check the lockfile,
  and verify a clean install includes `py.typed`.
- [ ] Merge only after the blocker and review checks are resolved. Pushing
  to master runs the existing release workflow, including PyPI publication
  when it selects a release. Keep the switch isolated until that decision.
