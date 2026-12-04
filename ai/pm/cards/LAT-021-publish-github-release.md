# LAT-021: Publish the RPM on GitHub Releases, with install instructions

| Field | Value |
| --- | --- |
| **Status** | Blocked |
| **Priority** | P1 |
| **Release** | v0.1.7 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-04 |

## Why

Admins need one place to get the RPM and one way to install it.

## What

- RPM as a GitHub Release asset (owner's choice over committing it into the repo).
- README Install section: dnf from the release URL, lat init, upgrade, uninstall, verify.
- tools/publish.sh: checks, release notes, havers release push, gh release create.
- tools/build.sh: the README's install URL must name the version being built.
- History restarted before the first push (owner's choice, LAT-026): no site settings upstream.

## Acceptance criteria

- [x] v0.1.7 built, packaged; rpm-check and deb-check passed
- [x] `havers release merge`: v0.1.5 and v0.1.7 tagged on main (local). The unpublished v0.1.3 tag was
      dropped with the old history (LAT-026).
- [ ] Owner pushes and creates the release (`tools/publish.sh`): this account has no GitHub
      SSH key and no gh CLI
- [ ] `sudo dnf install <release URL>` works from a clean EL10 host

## Notes

- Blocked on publishing from an account with GitHub access.
- If the repository is private, the release URL needs GitHub sign-in: download the RPM from
  the release page instead (README's second command).
