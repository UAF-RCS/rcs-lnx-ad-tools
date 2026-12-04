# LAT-002: One lat command replacing the seven rcs-uaad scripts

| Field | Value |
| --- | --- |
| **Status** | Done |
| **Priority** | P1 |
| **Release** | v0.1.0 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

Seven scripts repeated ~40 lines each (config, passwords), so one fix had to be made seven times; the rename to lnx-ad-* broke the manage-group listing. The owner asked for a single tool with modes, anchored on the name lat.

## What

`bin/lat`: Python 3, standard library only. Modes init, config, user, group (list, members, --follow, add, delete), computer, ou, tree, version. Global -c and -s before or after the mode.

## Acceptance criteria

- [x] Every old script's function is a lat mode with the same JSON output shape
- [x] `lat --help` and `lat <mode> --help` for every mode
- [x] Old configs (~/.rcs/rcs-ua-ad-tools) still read, with a note

## Notes

- Python instead of bash: the tree and ou tools already needed python3, ldifparse isn't packaged for EL10, and one script is easier to test.
- Not found now exits 1 (printed {} before, exit 0).
