# LAT-043: Readable DNs: lat bases by name and as a tree; -B breadcrumbs

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.2.5 |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner (2026-12-09): long base DNs wrap in `lat bases`. Chosen: names only by default, `-d` for
DNs; and `lat bases -T` as a tree. Then: "Breadcrumb formatting for DN > DN > DN... in a more
human readable form."

## What

- `lat bases`: `  - [ID] name  (selected)`; `-d`/`-B` put the DN/breadcrumb on the next line.
- `lat bases -T`: bases under their domain, `[ID]` on bases, plain names for the OUs between.
- `-B, --breadcrumb` (an output option of every command): like `-d`, but `domain > OU > ... >
  name`. `Out.show()` is the one place a DN is turned into what -d/-B display.
  `lat tree -j -B` uses the key `"path"`.

## Acceptance criteria

- [x] Unit tests: breadcrumb, bases_tree
- [x] Integration: group -B (JSON), user -g -B -t, tree -t -B, bases -T, bases -d
- [x] README, help, changelog

## Notes

- Owner (2026-12-09): the output options appeared twice in `lat -h` (option group and the
  epilog). The epilog section is gone; its format notes moved into the group's description.
