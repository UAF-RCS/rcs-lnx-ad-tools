# LAT-026: Site-neutral repository and a fresh history

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.1.5 |
| **Created** | 2026-12-04 |
| **Updated** | 2026-12-04 |

## Why

The owner wants lat generalized so other sites can use it. The local history (0.1.0–0.1.4,
never pushed) held one site's directory settings (LDAP server, domain, base DNs) in old
templates, and some docs and notes still quoted them.

## What

- Docs, notes, cards, changelog and metadata describe no real directory: examples use
  `example.edu`; the package description says "Active Directory".
- History restarts: one commit on GitHub's `Initial commit` (74125c1, already upstream), so
  publishing `main` is a fast-forward. The old commits and the local `v0.1.3` tag are dropped.
- Kept on purpose: the publisher's identity (GitHub org, copyright, author, LICENSE) and the
  predecessor's name `rcs-ua-ad-tools`, which lat's legacy config migration reads.

## Acceptance criteria

- [x] No server, domain or base DN of a real directory in any tracked file
- [x] No such value in any commit reachable from `main` or `b0.1.5`
- [x] Build, package and rpm-check pass for 0.1.5
- [ ] Owner reviews, then pushes `main` and tag `v0.1.5` (LAT-021)
- [ ] Owner deletes the local backup branches `backup/pre-squash-*` after the push

## Notes

- 2026-12-04: owner: "sanitize git and repo contents; ok to abandon the entire git log history".
