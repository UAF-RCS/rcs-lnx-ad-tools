# LAT-017: Application home ~/.rcs/lat with a change log

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.1.1 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

The owner wants `~/.rcs/lat` as lat's application home, laid out like RIP's `~/.rcs/rip`, with
room for more than one config file and a record of directory changes.

## What

`~/.rcs/lat` (`$LAT_HOME`), 0700: `conf/config.json` (0600), `logs/changes.log` (JSON lines, one
per group add/delete, 0600). 0.1.0's `~/.rcs/lat/config.json` and the rcs-ua-ad-tools paths are
read with a note; `lat init --migrate` copies them into place. `lat config` shows the paths.

## Acceptance criteria

- [x] `lat init` creates home, conf and logs as 0700 and the config as 0600 (unit test, rpm-check)
- [x] Add, delete and a failed add are logged with user, host, time and result; cancelled and
      `-s` changes aren't; no password in the log (integration test)
- [x] Upgrade from the 0.1.0 RPM: the old config is still found, and `--migrate` moves it into
      the app home (rpm-check)
- [ ] Owner review

## Notes

- 2026-12-03: owner chose the RIP-style app home with the audit log (over "keep" and "conf/ only").
