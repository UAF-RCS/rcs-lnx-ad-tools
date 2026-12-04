# LAT-007: Build, RPM packaging and install test

| Field | Value |
| --- | --- |
| **Status** | Done |
| **Priority** | P1 |
| **Release** | v0.1.0 |
| **Created** | 2026-12-03 |
| **Updated** | 2026-12-03 |

## Why

The tools must be deployable as an RPM with the rcs-infosec-portal procedure: committed source, provenance records, one RPM per version.

## What

tools/build.sh (checks, tests, reproducible tarball + record), tools/package.sh rpm (noarch, byte-identical lat check), tools/rpm-check.sh (podman Rocky 10: install, init, full tests against /usr/bin/lat, upgrade), tools/lib/version-guard.sh.

## Acceptance criteria

- [x] build → package → rpm-check pass for 0.1.0
- [x] Rebuilding 0.1.0 from different source is refused

## Notes


