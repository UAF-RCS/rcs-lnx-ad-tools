# LAT-027: rpm-check upgrade test: init the previous version with options

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.1.6 |
| **Created** | 2026-12-04 |
| **Updated** | 2026-12-04 |

## Why

`tools/rpm-check.sh`'s upgrade scenario runs `lat init --admin-user tester-admin` under the
previous RPM. From 0.1.4 on the template is empty, so that init fails and "previous version's
config still found" fails with it. Seen when checking 0.1.5 against the unpublished 0.1.4.

## What

Init the previous version with `$INIT_OPTS` first and fall back to `--admin-user` for
versions before 0.1.4.

## Acceptance criteria

- [x] rpm-check for 0.1.6 passes, upgrade from 0.1.5 included
