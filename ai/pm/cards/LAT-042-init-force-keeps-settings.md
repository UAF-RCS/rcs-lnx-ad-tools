# LAT-042: lat init --force offers the current settings as defaults

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.2.5 |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner (2026-12-09): "If we rerun lat init --force it should prepopulate existing values as
defaults." Also `lat bases` still printed JSON for them: their config (written by 0.2.2) had
`OUTPUT.bases = "json"`, which lat honours as a choice.

## What

- `init --force` (not with --template or --migrate) reads the config it replaces: AD_CONFIG
  values, bind_dn and a service account's credential_file become the defaults. A saved own
  password (conf/secret.pass) makes "save" the default choice; it is asked for again.
- `OUTPUT` is reset to lat's defaults; each changed entry is printed.
- `--base` given as options replaces base_ous (it used to add in front of the template's).

## Acceptance criteria

- [x] test_force_keeps_previous_settings (non-interactive and terminal)
- [x] README, changelog, init help
