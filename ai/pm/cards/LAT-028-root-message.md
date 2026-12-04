# LAT-028: A clear error when lat runs as root

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.1.8 |
| **Created** | 2026-12-04 |
| **Updated** | 2026-12-04 |

## Why

As root (or under sudo) lat looks for `/root/.rcs/lat/conf/config.json`, finds none, and told
the user to run `lat init`, which refuses root: a dead end.

## What

`resolve_config()`: as root, the "no config" error says to run lat as your own user, or to
give root a config with `-c FILE` or `$LAT_CONFIG`. Other users get the `lat init` hint as
before. Root with a config still works (no new refusal). README notes it.

## Acceptance criteria

- [x] Unit tests for both messages (geteuid mocked)
- [x] rpm-check and deb-check pass for 0.1.8
- [ ] Owner review

## Notes

- 2026-12-04: owner: "fix the warning for root". Refusing root for every command was offered
  as an alternative; not chosen.
