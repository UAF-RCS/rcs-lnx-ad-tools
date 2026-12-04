# LAT-030: lat -h shows -y and -q; the closing sections in columns

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.1.11 |
| **Created** | 2026-12-04 |
| **Updated** | 2026-12-04 |

## Why

`lat -h` didn't mention `-y` or `-q` (only `lat group -h` did), and its access, app home,
config and passwords notes were run-on paragraphs, unlike the two-column examples above them.

## What

- Examples: `add` shows the change and its LDIF and asks `[Y/n]`; `delete` gets the same
  review; one example each for `-y` and `-q`; `lat group -h` for a command's own options.
- The closing notes become sections in the examples' two columns: `access:` ([RO], [RW],
  [local]), `files:` (app home, config, change log) and `passwords (the first one found):`
  (credential_file, $LAT_PASSWORD, prompt).

## Acceptance criteria

- [x] Test: the help names `-y`/`--yes`, `-q`/`--quiet`, `[Y/n]` and `lat group -h`; every
      indented line starts its description in column 36; other lines are section headings
- [x] Owner review of the wording (2026-12-04: "Looks good")

## Notes

- 2026-12-04: owner: "The -y and -q options don't seem to be documented. Also the last part is
  hard to parse and non consistently formatted like the rest of the help page."
