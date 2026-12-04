# LAT-006: lat init sets the admin account correctly

| Field | Value |
| --- | --- |
| **Status** | Done |
| **Priority** | P1 |
| **Release** | v0.1.0 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

lnx-ad-init's substitution only matched CN=... but the template used a UPN, so every user got the author's admin account.

## What

Template placeholder USERNAME-admin@example.edu; set_admin_user keeps the UPN or DN form; --admin-user for scripts; file 0600 in a 0700 directory, written atomically; refuses root.

## Acceptance criteria

- [x] UPN, DN and bare forms covered by unit tests
- [x] rpm-check: init as a user gives 0600 and the right bind_dn; root is refused

## Notes


