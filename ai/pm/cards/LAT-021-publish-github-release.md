# LAT-021: Publish the RPM on GitHub Releases, with install instructions

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.1.7–v0.1.10 |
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
- [x] Owner pushes and creates the release (`tools/publish.sh`): done 2026-12-04 from the
      `jehaverlack` account for v0.1.10; tags v0.1.5, v0.1.7, v0.1.8 are on GitHub too
- [ ] `sudo dnf install <release URL>` works from a clean EL10 host

## Notes

- Blocked on publishing from an account with GitHub access.
- 2026-12-04: published v0.1.10 (https://github.com/UAF-RCS/rcs-lnx-ad-tools/releases/tag/v0.1.10)
  with the RPM and .deb, from the owner's `jehaverlack` account (gh signed in; repo reached over
  sshfs at `~/ai/Code/rcs-lnx-ad-tools`). This account still has no GitHub access.
- If the repository is private, the release URL needs GitHub sign-in: download the RPM from
  the release page instead (README's second command).
