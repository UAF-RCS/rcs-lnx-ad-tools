# LAT-039: lat -h shows the version; init asks ad_base_ou first and adds more bases

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.2.2 |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner feedback after trying 0.2.1 (2026-12-09): the usage page should show the version, and
`lat init` would be quicker if it asked for `ad_base_ou` first and offered it as the default for
`user_base_ou`. There was no way to add bases beyond `base_ous[0]` during init.

## What

- `lat -h` shows `Linux AD Tools <version> (rcs-lnx-ad-tools)` on its first line.
- `lat init` asks for the server, then `ad_base_ou`, then `user_base_ou` (default: `ad_base_ou`),
  then `base_ous[0]` (default: `ad_base_ou`), then more bases until Enter alone (a duplicate is
  refused).
- Without a terminal: `--base` repeats (first = `base_ous[0]`); `--user-base` defaults to
  `--ad-base`; a missing base is reported as `--ad-base`.

## Acceptance criteria

- [x] Version in `lat -h` (test)
- [x] Interactive order and extra bases (test_interactive)
- [x] Repeated `--base`; `--ad-base` alone fills `user_base_ou` (test_options)

## Notes

- The owner's paste also showed a bare `bind_dn` (an account name without @domain), which lat warns about.
  Left as it is: the warning says AD usually refuses it.
