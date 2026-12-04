# LAT-005: Built-in LDIF parsing (no ldifparse, no jq)

| Field | Value |
| --- | --- |
| **Status** | Done |
| **Priority** | P1 |
| **Release** | v0.1.0 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

ldifparse isn't in any EL10 repository, so an RPM can't depend on it.

## What

parse_ldif: base64 values, folded lines, multi-values; objectSid and objectGUID shown as strings. Single values stay strings, as ldifparse gave.

## Acceptance criteria

- [x] Unit tests for base64, folding, SID, GUID, binary
- [x] Single-member groups list their member in `lat ou` (the old ou tool lost them)

## Notes


