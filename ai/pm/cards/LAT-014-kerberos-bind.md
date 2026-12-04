# LAT-014: Kerberos (GSSAPI) bind instead of passwords

| Field | Value |
| --- | --- |
| **Status** | Backlog |
| **Priority** | P2 |
| **Release** | — |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

Admins with a Kerberos ticket shouldn't need to type or store a password.

## What

A bind_method setting (simple | gssapi): with gssapi, ldapsearch -Y GSSAPI and no -D/-y; needs cyrus-sasl-gssapi.

## Acceptance criteria

- [ ] lat works with a kinit ticket and no password
- [ ] Documented, with the extra package

## Notes

- Open question: does the production AD accept GSSAPI binds from RCS hosts?
