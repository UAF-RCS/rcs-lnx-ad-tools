# LAT-040: lat bases shows a numbered list by default

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.2.3, v0.2.5 |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner review of 0.2.2 (2026-12-09): "lat bases should show a bullet list numbered list with the
base ID for each base by default". It printed JSON by default.

## What

- `OUTPUT_DEFAULTS["bases"]` and the template: `text`.
- The text view leads with `base_ous`: `  - [ID] name  DN`, `(selected)` on the selected one, then
  `selected: [ID] name, from <source>`, then `ad_base_ou` and `user_base_ou`.
- `-j` and `--csv` unchanged.

## Acceptance criteria

- [x] Default output is the list, with or without OUTPUT.bases = text (test_output_defaults_from_config)
- [x] Help, README and changelog updated

## Notes

- Configs written by 0.2.0–0.2.2 hold `"bases": "json"` and keep JSON until edited; lat doesn't
  override a configured default.
- v0.2.5: a domain base is named by its domain (example.edu), not its first DC label.
