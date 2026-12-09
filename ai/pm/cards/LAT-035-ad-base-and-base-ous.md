# LAT-035: Config: AD_CONFIG with ad_base_ou, user_base_ou, base_ous; lat bases; $LAT_BASE

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.2.1 (0.2.0 never published) |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner: group_base_ou ties lat to one OU. Generalize to the whole AD (ad_base_ou: the site's top OU) with a list of bases, the first being the default for group and tree queries.

## What

New settings: `ad_base_ou` (named group lookups, groups added as members, OU names) and `base_ous` (a list; `[0]` is the default for the group list, tree, ou and computer). `group_base_ou` is still read: it serves as `base_ous` when that is empty, and as the AD base when `ad_base_ou` is unset. `lat init` asks for both (`--ad-base`, `--base`; `--group-base` is the old name) and converts a template's `group_base_ou`. `-b N` picks `base_ous[N]`.

## Acceptance criteria

- [x] Old configs work unchanged
- [x] init writes the new keys; template updated
- [x] `lat config` shows them
- [x] Tests
- [x] `AD_CONFIG` section: the directory settings once; READ_ONLY/READ_WRITE hold only the accounts
- [x] `lat init --upgrade` rewrites an old config (keeps `config.json.bak`); `--migrate` writes the new layout
- [x] `lat bases`: the bases with their indexes and the selected one; selection by `-b N` or `$LAT_BASE`
- [ ] Owner runs `lat init --upgrade`, adds `ad_base_ou` and more `base_ous`

## Notes

- Owner chose the names `ad_base_ou` + `base_ous`, and chose `ad_base_ou` for named group lookups.
- Owner, 2026-12-09 (follow-up): consolidate the OU settings in an `AD_CONFIG` section instead of repeating them in both credential sections; add a mode that shows the bases; select one by index from the CLI or an environment variable.
- Layout: `AD_CONFIG` {ldap_uri, ad_base_ou, user_base_ou, base_ous, nettimeout, page_size, optional computer_base_ou}, `READ_ONLY`/`READ_WRITE` {bind_dn, credential_file}, `OUTPUT` {command: json|text}. A profile may override `ldap_uri`/`nettimeout` (READ_WRITE on another server). Old layouts are still read; `lat config` points them out.
- Selection: `-b` > `$LAT_BASE` > `base_ous[0]`, for the group list, computer, ou and tree. A named group still searches `ad_base_ou`, and `user` still searches `user_base_ou`. `computer_base_ou`, if set, is used for computer unless `-b`/`$LAT_BASE` is given.
