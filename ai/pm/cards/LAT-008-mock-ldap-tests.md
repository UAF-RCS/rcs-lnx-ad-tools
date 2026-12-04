# LAT-008: Test suite with a mock LDAP server

| Field | Value |
| --- | --- |
| **Status** | Done |
| **Priority** | P1 |
| **Release** | v0.1.0 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

The build host has no AD and no ldapsearch; the tools had no tests.

## What

tests/mock_ldap.py (BER: bind, search, modify, unbind) with a synthetic example.edu directory; integration tests drive the real OpenLDAP clients.

## Acceptance criteria

- [x] 40 tests; integration tests pass on Rocky 10 in podman

## Notes


