# LAT-031: Output formats: JSON or text, names or DNs; lat user -g

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.2.1 (0.2.0 never published) |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner: show a user's memberOf as full DNs (as today), as a readable nested tree of OUs and groups, and as just the group names.

## What

Every command that prints directory data takes `-o json|text` (with `-j` and `-t` as shortcuts) and `-d/--dn` (full DNs in place of names). JSON stays the default, and text for `tree`. `lat user NAME -t` prints readable attributes, with memberOf drawn as an OU → group tree below `ad_base_ou`. `-g/--groups` prints only the group names (`-d`: DNs; `-t`: the tree), and `-e` adds the groups those are nested in.

## Acceptance criteria

- [x] `-o/-j/-t/-d` on user, group, computer, ou, tree, config; `init -t` is still --template
- [x] `lat user NAME` unchanged by default; `-t` tree of memberOf; `-g` names; `-g -d` DNs; `-g -e` nested groups
- [x] Tests (unit + mock LDAP)
- [x] Each command's default format is set in the config (`OUTPUT`); `lat init` writes lat's defaults
- [ ] Owner tries it against the production AD

## Notes

- The owner chose both the `-o json|text` option and the `-j/-t/-d` switches. The output options aren't on `init`, so its `-t` stays `--template`.
- Rule: `-d` swaps names for DNs in the same layout. One exception: `user -g -d -t` lists DNs one per line, since an OU tree made of DNs says nothing new.
- Owner, 2026-12-09 (follow-up): JSON is the default unless a command's own default differs (`tree`: text). Each command's default is kept in the user's config, in `OUTPUT`, so it can be changed there; `lat init` writes lat's defaults, and `-o`/`-j`/`-t` override them.
- Owner, 2026-12-09 (second follow-up): a tree drawing is its own format, `tree`, distinct from `text`; add LDAP-native output (LDIF) and CSV where they fit. Formats are now `json`, `tree` (`-T`), `text` (`-t`, plain lines), `ldif` (`--ldif`) and `csv` (`--csv`). `bases` takes json/text/csv and `config` json/text; any other format is refused with the list. The "LDAP" view is covered by `ldif` (entries) and `-d` (DNs).
