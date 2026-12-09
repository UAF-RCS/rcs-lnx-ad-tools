# LAT-035: Config: ad_base_ou and a list of base_ous

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.2.0 |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner: group_base_ou ties lat to one OU. Generalize to the whole AD (e.g. ad_base_ou = OU=UAF,...) with a list of bases, the first being the default for group and tree queries.

## What

New settings: `ad_base_ou` (named group lookups, groups added as members, OU names) and `base_ous` (a list; `[0]` is the default for the group list, tree, ou and computer). `group_base_ou` is still read: it serves as `base_ous` when that is empty, and as the AD base when `ad_base_ou` is unset. `lat init` asks for both (`--ad-base`, `--base`; `--group-base` is the old name) and converts a template's `group_base_ou`. `-b N` picks `base_ous[N]`.

## Acceptance criteria

- [x] Old configs work unchanged
- [x] init writes the new keys; template updated
- [x] `lat config` shows them
- [x] Tests
- [ ] Owner updates ~/.rcs/lat/conf/config.json

## Notes

- Owner chose the names `ad_base_ou` + `base_ous`, and chose `ad_base_ou` for named group lookups.
