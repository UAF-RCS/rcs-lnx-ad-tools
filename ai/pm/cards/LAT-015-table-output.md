# LAT-015: Table and CSV output

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P3 |
| **Release** | v0.2.1 (0.2.0 never published) |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

JSON is good for scripts; people at a terminal want a table.

## What

--format json|table|csv for user, group, computer.

## Acceptance criteria

- [x] CSV for user, group, computer, ou, tree, bases (v0.2.0, LAT-031)
- [ ] An aligned table format, if still wanted (`text` and `tree` cover the terminal for now)

## Notes

- 2026-12-09: lat 0.2.0 has `-o json|tree|text|ldif|csv` (LAT-031). CSV is done; an aligned table could still be added as another format.


