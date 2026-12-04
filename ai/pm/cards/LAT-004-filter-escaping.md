# LAT-004: LDAP filter escaping and unambiguous group changes

| Field | Value |
| --- | --- |
| **Status** | Done |
| **Priority** | P1 |
| **Release** | v0.1.0 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

Names went into filters unescaped: `manage-group 'rcs-*' add bob` changed whichever group matched first.

## What

escape_filter (RFC 4515) for every user value; group changes require exactly one match for the group and each member, listing the matches otherwise.

## Acceptance criteria

- [x] `lat user '*'` finds nothing
- [x] Two groups with the same CN: the change stops and lists both DNs

## Notes


