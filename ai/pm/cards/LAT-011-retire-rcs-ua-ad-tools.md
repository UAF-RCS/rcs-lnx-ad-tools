# LAT-011: Retire rcs-ua-ad-tools

| Field | Value |
| --- | --- |
| **Status** | Backlog |
| **Priority** | P2 |
| **Release** | — |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

Two repositories for the same tools will drift.

## What

Point rcs-ua-ad-tools' README at rcs-lnx-ad-tools and archive it; tell its users to install the RPM and move their config to ~/.rcs/lat/ (or run lat init).

## Acceptance criteria

- [ ] Old README points here
- [ ] Old repository archived

## Notes

- rcs-ua-ad-tools has uncommitted work (the lnx-ad-* rename, its own RPM attempt); the owner decides what to keep.
