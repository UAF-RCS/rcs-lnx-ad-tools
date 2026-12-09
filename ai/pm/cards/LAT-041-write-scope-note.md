# LAT-041: README and lat -h state the write scope

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.2.4, v0.2.5 |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner (2026-12-09): document that lat does not modify the OU tree; its only RW access is group
membership, to make that easy. Other changes use the official AD tools. By design; it would change
only for frequent, contained kinds of change that benefit from automation. lat should run from
privileged workstations.

## What

- README, Commands: a "Scope of changes (by design)" note and the privileged-workstation note.
- `lat -h`, access section: a `scope` entry saying the same.

## Acceptance criteria

- [x] README note
- [x] `lat -h` entry (column layout test passes)
- [x] Decision recorded in ai/NOTES.md

## Notes

- v0.2.5 (owner, 2026-12-09): the first line of `lat -h` said "query and manage ... users,
  groups, computers and OUs", which misreads. Now: "query ... (read-only); change group
  memberships". Same in the README intro and metadata.json's description.
