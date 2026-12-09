# LAT-037: Groups with more than 1500 members (ranged retrieval)

| Field | Value |
| --- | --- |
| **Status** | Backlog |
| **Priority** | P2 |
| **Release** | — |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

AD returns at most MaxValRange (1500) values of `member` per read, as `member;range=0-1499`. lat reads only `member`, so a large group shows no members (plain, -f, -e) and `lat ou` misses them.

## What

Follow the `member;range=N-*` chain until it ends with `*`, and merge the values.

## Acceptance criteria

- [ ] Large groups list every member
- [ ] Mock LDAP test with a ranged attribute

## Notes

Found in the LAT-034 review. This bug predates 0.2.0.
