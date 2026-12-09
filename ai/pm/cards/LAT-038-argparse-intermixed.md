# LAT-038: Words after an option refused on Python < 3.12.4

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.2.1 |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

On Ubuntu 24.04 (Python 3.12.3), `lat user jdoe -T mail` fails with "unrecognized arguments: mail". Older argparse fills every positional the first time it meets one, so attribute or member names after an option are left over. lat 0.1.11 has the same bug (`lat user x -c FILE mail`). EL10's Python (3.12.16 here) is fixed. Found by `tools/deb-check.sh` while releasing 0.2.0.

## What

`main` parses with `parse_known_args`. `trailing_positionals` puts leftover words into the command's last positionals: user/computer attributes, and group action and members. Anything else is still an error.

## Acceptance criteria

- [x] deb-check (Ubuntu 24.04) and rpm-check pass
- [x] Unit test for the leftover handling

## Notes

- 0.2.0 was already built, so the version guard required 0.2.1. 0.2.0 is never published.
