# LAT-016: Debian/Ubuntu package

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P3 |
| **Release** | v0.1.7 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-04 |

## Why

Some sites run Debian or Ubuntu hosts; the owner asked for a .deb beside the RPM (2026-12-04).

## What

- `tools/package.sh deb`: `rcs-lnx-ad-tools_X.Y.Z-1_all.deb`, built with ar/tar/gzip (no dpkg on
  the EL10 build host). Depends python3, ldap-utils; template is a conffile; docs + copyright.
- `tools/deb-check.sh`: apt install in ubuntu:24.04 (rootless podman), the rpm-check checks,
  the full test suite against /usr/bin/lat, apt remove, upgrade from an older .deb.
- `tools/publish.sh` attaches it; README Install has the apt commands; build.sh checks its URL.

## Acceptance criteria

- [x] .deb built and install-tested (Ubuntu 24.04)
- [ ] Owner installs it on a real Debian/Ubuntu host

## Notes
- 2026-12-04: 0.1.6 built and checked; deb-check failed on Ubuntu's minimized image (dpkg
  path-exclude for /usr/share/doc), not on the package. Fixed in deb-check for 0.1.7.
