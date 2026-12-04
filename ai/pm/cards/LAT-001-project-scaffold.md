# LAT-001: Project scaffold, havers versioning and ai/ folder

| Field | Value |
| --- | --- |
| **Status** | Done |
| **Priority** | P1 |
| **Release** | v0.1.0 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

rcs-ua-ad-tools grew as loose scripts with no versioning or packaging. The new repository must be deployable and follow the rcs-infosec-portal build and version rules.

## What

Repository layout (bin, conf, tools, tests, docs, ai), havers metadata.json/changelog.json, CLAUDE.md rules, ai/ handoff, notes and Kanban board.

## Acceptance criteria

- [x] `havers status` clean on b0.1.0
- [x] metadata.json is the version source; README and docs/BUILD.md are havers-managed
- [x] ai/HANDOFF.md, ai/NOTES.md, ai/pm/BOARD.md and cards exist

## Notes

- 2026-12-03: owner asked for an ai/ folder with handoff, notes and a Kanban backlog.
