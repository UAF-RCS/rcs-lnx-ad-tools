# LAT-025: A dnf repository for the RPMs

| Field | Value |
| --- | --- |
| **Status** | Backlog |
| **Priority** | P2 |
| **Release** | — |
| **Created** | 2026-12-04 |
| **Updated** | 2026-12-04 |

## Why

Owner (2026-12-04) asked whether dnf can use GitHub as a repo source, so hosts get updates
with `dnf upgrade` instead of installing each release URL.

## What

GitHub Releases serve files but no `repodata/`, so dnf can't use them as a repo. Options:

1. **GitHub Pages repo** (recommended): `createrepo_c` over the RPMs, published to Pages
   (`https://uaf-rcs.github.io/rcs-lnx-ad-tools/el10/`), plus a `.repo` file (or a small
   `rcs-lnx-ad-tools-release` RPM that installs it). Needs a public repo or Pages access for
   hosts; GPG-sign the RPMs and repodata (`gpgcheck=1`, `repo_gpgcheck=1`).
2. **Fedora COPR**: builds from the spec/SRPM, hosts an EL10 repo, `dnf copr enable`. Public,
   needs a FAS account; the build happens on COPR, not from our verified build.
3. An internal repo server (Pulp, plain HTTP + createrepo_c).

## Acceptance criteria

- [ ] Owner picks the host
- [ ] `tools/publish.sh` updates the repo; signed RPMs and repodata
- [ ] README Install shows the `.repo` setup; rpm-check installs through it

## Notes
