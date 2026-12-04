# LAT-019: lat log: show the change log

| Field | Value |
| --- | --- |
| **Status** | Backlog |
| **Priority** | P3 |
| **Release** | — |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

`~/.rcs/lat/logs/changes.log` is JSON lines; reading it by hand is clumsy.

## What

`lat log [-n N] [--group NAME]`: recent changes, newest first, as a table or JSON.

## Acceptance criteria

- [ ] Shows the last N changes; filters by group

## Notes

