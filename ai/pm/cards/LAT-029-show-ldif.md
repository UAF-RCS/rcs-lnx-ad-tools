# LAT-029: Show the LDIF of a group change before confirming

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.1.9 |
| **Created** | 2026-12-04 |
| **Updated** | 2026-12-04 |

## Why

Before answering "Proceed with this change?", the owner wants to see the exact LDIF that
`ldapmodify` will get, not only the summary. `-s` prints it but doesn't run the change.

## What

`lat group NAME add|delete MEMBER ... -l` (`--ldif`) prints the LDIF (indented, on stderr) after
the Action/Group/Member/As summary and before the prompt. With `-y` it is printed and the
change goes ahead. Without `-l` nothing changes. `-l` on a read-only `lat group` warns that it's
ignored. README's command table mentions it.

## Acceptance criteria

- [x] Unit test: LDIF shown before "Done:", stdout unchanged, not shown without `-l`, shown
      before a refused confirmation
- [ ] rpm-check and deb-check pass for 0.1.9
- [ ] Owner review

## Notes

- 2026-12-04: owner: "On RW command we should have an option to show the LDIF changes before
  accepting the prompt to change." Implemented as an opt-in flag, as asked; the change log
  is unchanged (it already records group, members and result).
