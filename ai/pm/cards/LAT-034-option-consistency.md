# LAT-034: Consistent options and defaults across modes

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.2.1 (0.2.0 never published) |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner: modes shouldn't behave arbitrarily differently; standardize the options where possible.

## What

Review every mode's options and defaults, and align them.

## Acceptance criteria

- [x] Review done (notes)
- [x] Changes below made and tested

## Notes

Changed:
- `-b/--base` (old name `--base-ou`) and `-w/--rw` on every command that reads: user, group, computer, ou, tree. Before, `-b` was missing on user and group, and `-w` existed only on group.
- Output options on all of them (LAT-031).
- A group is matched by `sAMAccountName` as well as `CN`, as users and change members already were.
- Not found: user, group and computer all print `{}` (nothing with `-t`) and exit 1.
- The tree root is labelled correctly when the base is a domain, not always `(OU)`. tree and ou give a clear "not found" for a missing base.
- Same-named groups are keyed by DN.

- The default format follows one rule: JSON, unless a command's own default differs. Only `tree` differs (text). Both can be changed in the config's `OUTPUT` (owner, follow-up).

Left as they are:
- `user` needs a name: a domain-wide user list is too big.
- `-f` is `--force` for init and `--follow` for group; the two commands share no options.
- Attribute selection is positional on user and computer; group's positionals are action and members.
- `-y`/`-q` exist only for changes.

Found: groups with more than 1500 members come back as `member;range=0-1499`, and lat shows them as empty. This bug predates 0.2.0 → LAT-037.
