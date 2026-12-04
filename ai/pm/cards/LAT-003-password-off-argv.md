# LAT-003: Passwords never on the command line

| Field | Value |
| --- | --- |
| **Status** | Done |
| **Priority** | P1 |
| **Release** | v0.1.0 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

The old tools passed bind passwords as `ldapsearch -w PASSWORD`, readable by any local user via ps or /proc while the command ran, including the admin password for group changes.

## What

Ldap.run writes the password to a pipe and passes `-y /dev/fd/N`. -s shows `-y <(tr -d '\r\n' < FILE)`, `-y <(printf %s "$LAT_PASSWORD")` or -W, never the value.

## Acceptance criteria

- [x] No argv lat builds holds a password (unit test)
- [x] The mock server receives the exact password through ldapsearch -y (integration test)
- [x] READ_WRITE never borrows READ_ONLY's credential_file

## Notes

- Verified on Rocky 10 with openldap-clients 2.6: -y reads a pipe to EOF.
