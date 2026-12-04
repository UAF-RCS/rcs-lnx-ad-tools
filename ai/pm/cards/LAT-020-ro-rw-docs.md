# LAT-020: Document which commands are RO and which are RW

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.1.2 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

Admins must know which commands can change Active Directory and which credentials each uses.

## What

README: an Access column (RO / RW / Local) and a note that `group add|delete` are the only
changes. `lat --help`: `[RO]`, `[RW]`, `[local]` tags with a legend; `lat group --help` explains
the profiles of each form. Also the README's Author row (owner request).

## Acceptance criteria

- [x] Every command in the README table has an access level
- [x] `lat --help` shows the tags and their meaning
- [ ] Owner review

## Notes

- 2026-12-03: owner asked for this while 0.1.1 was being tested; it went into 0.1.2 because
  0.1.1 was already packaged.
