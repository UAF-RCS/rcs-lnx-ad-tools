# LAT-032: lat group: DNs (-d) and effective members (-e)

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.2.1 (0.2.0 never published) |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner: show a group's DN and its effective members (nested groups flattened) without the nesting; keep the default output.

## What

`lat group NAME -d` gives `{group DN: [member DNs]}`. `-e/--effective` gives every non-group member, nested groups' members included, once each and sorted. `-f` and `-e` can't be combined. Text: `-f -t` draws the nesting.

## Acceptance criteria

- [x] Default output unchanged
- [x] `-d`, `-e`, `-e -d`, `-f -t`; cycles handled
- [x] Tests
- [ ] Owner check on production (rcs-isec-kc-admin -e)

## Notes

- Owner chose a recursive walk (the same as `-f`, flattened) over AD's in-chain matching rule. It costs one base search per member, as `-f` does; each DN is read once per run.
- Groups with the same name are keyed by DN instead of overwriting each other (with a warning).
