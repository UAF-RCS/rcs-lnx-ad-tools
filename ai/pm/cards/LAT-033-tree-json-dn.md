# LAT-033: lat tree: JSON and DN output

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P2 |
| **Release** | v0.2.1 (0.2.0 never published) |
| **Created** | 2026-12-09 |
| **Updated** | 2026-12-09 |

## Why

Owner: lat tree should be able to show its data as JSON and as DNs.

## What

`lat tree -j` prints nested nodes `{name, type, children}`, where `type` is the most specific objectClass. `-d` uses DNs: the node key becomes `dn` in JSON, and text labels become DNs. A domain base is labelled `example.edu`.

## Acceptance criteria

- [x] `-j`, `-d`, `-j -d`
- [x] Tests

## Notes


