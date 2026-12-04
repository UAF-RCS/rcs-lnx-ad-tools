# LAT-029: Group changes show their LDIF and ask [Y/n]; init writes READ_WRITE in full

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.1.10 |
| **Created** | 2026-12-04 |
| **Updated** | 2026-12-04 |

## Why

Before approving a change the owner wants to review the exact LDIF that `ldapmodify` gets, not
only the summary. And `lat init` left `READ_WRITE`'s server and search bases empty (they fell
back to `READ_ONLY`), so the config didn't show what changes use.

## What

- `lat group NAME add|delete MEMBER ...` prints the summary and then the LDIF (indented, on
  stderr), then asks `Proceed with this change? [Y/n]` (Enter approves).
- `-q` / `--quiet` hides the LDIF. `-y` / `--yes` approves without asking; the LDIF is still
  shown. `-q` on a read-only `lat group` warns that it's ignored.
- `lat init` copies every `READ_ONLY` setting that `READ_WRITE` leaves empty into
  `READ_WRITE`, never `credential_file`. A different RW account, or RO only, is a hand edit.
- README: command table, config example and profile notes.

## Acceptance criteria

- [x] Tests: LDIF shown by default, before "Done:"; hidden with `-q`; shown before a refused
      confirmation; `[Y/n]` with a terminal: `n` aborts, Enter applies
- [x] Tests: init writes `READ_WRITE` equal to `READ_ONLY`; a site template's own RW
      credential file is kept
- [x] rpm-check and deb-check pass for 0.1.10; published 2026-12-04
- [ ] Owner review

## Notes

- 2026-12-04: owner: "On RW command we should have an option to show the LDIF changes before
  accepting the prompt to change." First take: opt-in `-l/--ldif`.
- 2026-12-04: owner, on scope: show the change for review, then prompt Y/n; `-q` squelches the
  LDIF; `-y` pre-approves. A bare username is acceptable for `bind_dn` (no check). `lat init`
  should save both RO and RW settings; keep init simple (RO-only is a hand edit). 0.1.9.
