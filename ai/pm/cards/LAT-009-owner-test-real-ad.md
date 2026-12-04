# LAT-009: Owner test against a production AD

| Field | Value |
| --- | --- |
| **Status** | Ready |
| **Priority** | P1 |
| **Release** | v0.1.0 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

Everything so far is tested against a mock server; a production AD may differ (paging, referrals, LDAPS certificates, UPN binds).

## What

The owner installs the 0.1.0 RPM on an RCS host and runs each mode against a production AD.

## Acceptance criteria

- [ ] lat init, lat config
- [ ] lat user, lat group (list, members, --follow), lat computer, lat ou, lat tree
- [ ] lat group add/delete on a test group, with confirmation
- [ ] Results reported back (no real data in the repository)

## Notes

- Needs the owner: the agent has no access to the production AD, by design.
