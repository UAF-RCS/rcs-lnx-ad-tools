# LAT-044: No site-specific OU or group names in lat, docs or tests

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.2.5 |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner (2026-12-09): "remove mentions of UA, UAF and RCS specific OU or group names from lat,
e.g. rcs-admin".

## What

- `lat -h` and README examples: `rcs-admin` -> `lab-admin` (same length, keeps the help's
  columns), `"Geo Data Cooperative"` -> `"Data Services"`, breadcrumbs `example.edu > Site > ...`.
- Test fixture: `OU=RCS` -> `OU=Site` (sorts after `People` and `example.edu`, like RCS did, so
  the expected tree orders hold).
- `.gitignore` and BUILD.md: the site template example is `conf/config.json.mysite`.
- ai/ notes: real group and OU names removed.
- Kept (project and org identity, or functional): package and repo name, `~/.rcs/lat`,
  `/etc/rcs/lat`, the UAF-RCS GitHub org, metadata/licence, `rcs-ua-ad-tools` and
  `UAAD_PASSWORD` (legacy migration).

## Acceptance criteria

- [x] No site OU or group names in tracked files (except the kept items)
- [x] Tests pass (70)

## Notes

- Earlier commits still contain the old examples; history is not rewritten.
