# LAT-036: Query a sub-OU by name: lat tree "Geo Data Cooperative"

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.2.1 (0.2.0 never published) |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner: query one OU below the base by its name, e.g. `lat tree "Geo Data Cooperative"`.

## What

`tree` and `ou` take an OU name or path (`Lab/Groups`) as an argument; `-b` accepts the same everywhere. The first name is found anywhere below the default base, then below the other `base_ous`, then below `ad_base_ou`. The rest of the path must be direct child OUs. An ambiguous name is refused with the candidates listed. A DN is used as it is.

## Acceptance criteria

- [x] `lat tree NAME`, `lat tree A/B`, `lat ou NAME`, `-b NAME`
- [x] Ambiguity and not-found errors
- [x] `-s` shows the resolving search
- [x] Tests

## Notes

- A `-b` value made only of digits is an index into `base_ous`. For an OU named like `2024`, use the argument or `-b 2024/`.
