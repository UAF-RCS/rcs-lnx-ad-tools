# LAT-018: General site config template; local site templates kept out of git

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.1.1 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

The packaged template held one department's OU, read account and credential path. lat is for any site's admins in
general; site settings don't belong in the repository.

## What

- `conf/config.json.rcs`: the former template, local and gitignored (`conf/config.json.*`
  except `.template`).
- `conf/config.json.template`: base `OU=Dept,DC=example,DC=edu`; READ_ONLY and
  READ_WRITE both `USERNAME-admin@example.edu`, `credential_file: ""`.
- `lat init` replaces every `USERNAME-admin` placeholder with one admin account (asked once);
  `--template FILE` for site templates, whose service accounts are kept.
- One password prompt per run when both profiles use the same account.

## Acceptance criteria

- [x] Template checked by a unit test (bases, placeholders, empty credential_file)
- [x] `lat init` fills both sections; `--template` with a service account keeps it
- [x] The same account is asked for once (unit test)
- [x] `conf/config.json.rcs` is ignored by git
- [ ] Owner review; decide whether to rewrite the unpushed 0.1.0 commits that still hold the
      department template before the first push

## Notes

- 2026-12-03: owner directions, in order: move the template to conf/config.json.rcs (untracked),
  generalize it for the whole site; set the RO bind_dn to USERNAME-admin@example.edu; credential_file "".
