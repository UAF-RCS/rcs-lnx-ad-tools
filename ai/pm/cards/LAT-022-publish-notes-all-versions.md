# LAT-022: Release notes cover every version since the last published one

| Field | Value |
| --- | --- |
| **Status** | Ready |
| **Priority** | P2 |
| **Release** | v0.1.4 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

`tools/publish.sh` writes only the published version's changelog entry. v0.1.3 is the first
published release and also brings 0.1.0–0.1.2, so its generated notes left those out. For v0.1.3
the full notes were written by hand to `build/release-notes-v0.1.3-full.md`.

## What

publish.sh includes every changelog entry newer than the previous tag already on origin (all of
them for the first), newest first.

## Acceptance criteria

- [ ] Notes for vX.Y.Z list each unpublished version's summary and notes
- [ ] `--dry-run` shows the notes file

## Notes

- `havers newvers` without a version waits for input when stdin isn't a terminal. In scripts or
  agent shells, give the version: `havers newvers 0.1.5 </dev/null`.
