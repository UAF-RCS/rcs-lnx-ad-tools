# Kanban board: rcs-lnx-ad-tools (lat)

Next free card ID: **LAT-045**. Rules: [`../README.md`](../README.md). Card template:
[`CARD-TEMPLATE.md`](CARD-TEMPLATE.md).

## Blocked

| Card | Title | Pri | Blocked on |
| --- | --- | --- | --- |

## In Progress

| Card | Title | Pri |
| --- | --- | --- |

## Review

| Card | Title | Pri |
| --- | --- | --- |
| [LAT-044](cards/LAT-044-generic-examples.md) | No site-specific OU or group names in lat, docs or tests (v0.2.5) | P2 |
| [LAT-043](cards/LAT-043-breadcrumbs-bases-tree.md) | Readable DNs: lat bases by name and as a tree; -B breadcrumbs (v0.2.5) | P2 |
| [LAT-042](cards/LAT-042-init-force-keeps-settings.md) | lat init --force offers the current settings as defaults; resets OUTPUT (v0.2.5) | P2 |
| [LAT-041](cards/LAT-041-write-scope-note.md) | README and lat -h: write scope is group membership only; privileged workstations (v0.2.4, v0.2.5) | P2 |
| [LAT-040](cards/LAT-040-bases-numbered-list.md) | lat bases shows a numbered list by default (v0.2.3) | P2 |
| [LAT-039](cards/LAT-039-init-order-more-bases.md) | lat -h shows the version; init asks ad_base_ou first and adds more bases (v0.2.2) | P2 |
| [LAT-038](cards/LAT-038-argparse-intermixed.md) | Words after an option refused on Python < 3.12.4 (v0.2.1) | P1 |
| [LAT-031](cards/LAT-031-output-formats.md) | Output formats: JSON or text, names or DNs; lat user -g (v0.2.1) | P1 |
| [LAT-032](cards/LAT-032-group-dn-effective.md) | lat group: DNs (-d) and effective members (-e) (v0.2.1) | P1 |
| [LAT-035](cards/LAT-035-ad-base-and-base-ous.md) | Config: AD_CONFIG with ad_base_ou, user_base_ou, base_ous; lat bases; $LAT_BASE (v0.2.1) | P1 |
| [LAT-033](cards/LAT-033-tree-json-dn.md) | lat tree: JSON and DN output (v0.2.1) | P2 |
| [LAT-034](cards/LAT-034-option-consistency.md) | Consistent options and defaults across modes (v0.2.1) | P2 |
| [LAT-036](cards/LAT-036-sub-ou-queries.md) | Query a sub-OU by name: lat tree "Data Services" (v0.2.1) | P2 |
| [LAT-015](cards/LAT-015-table-output.md) | Table and CSV output: CSV done in v0.2.1; aligned table still open | P3 |
| [LAT-030](cards/LAT-030-help-epilog.md) | lat -h shows -y and -q; closing sections in columns (v0.1.11) | P2 |
| [LAT-021](cards/LAT-021-publish-github-release.md) | Publish on GitHub Releases (v0.1.10 published) | P1 |
| [LAT-029](cards/LAT-029-show-ldif.md) | Group changes show their LDIF and ask [Y/n]; init writes READ_WRITE in full (v0.1.10) | P2 |
| [LAT-028](cards/LAT-028-root-message.md) | A clear error when lat runs as root (v0.1.8) | P2 |
| [LAT-016](cards/LAT-016-deb-package.md) | Debian/Ubuntu package (v0.1.6–0.1.7) | P1 |
| [LAT-027](cards/LAT-027-rpm-check-upgrade-init.md) | rpm-check upgrade test: init the previous version with options (v0.1.6–0.1.7) | P2 |
| [LAT-026](cards/LAT-026-sanitize-history.md) | Site-neutral repository and a fresh history (v0.1.5) | P1 |
| [LAT-023](cards/LAT-023-site-neutral-init.md) | Site-neutral template; lat init asks for settings and sets up the password (v0.1.4) | P1 |
| [LAT-024](cards/LAT-024-lat-auth.md) | lat auth: keep the password for a shell session (v0.1.4) | P1 |
| [LAT-017](cards/LAT-017-app-home.md) | Application home ~/.rcs/lat with a change log (v0.1.1) | P1 |
| [LAT-018](cards/LAT-018-site-template.md) | General site config template; local site templates kept out of git (v0.1.1) | P1 |
| [LAT-020](cards/LAT-020-ro-rw-docs.md) | Document which commands are RO and which are RW (v0.1.2) | P1 |

## Ready

| Card | Title | Pri |
| --- | --- | --- |
| [LAT-009](cards/LAT-009-owner-test-real-ad.md) | Owner test against a production AD | P1 |
| [LAT-022](cards/LAT-022-publish-notes-all-versions.md) | Release notes cover every unpublished version | P2 |

## Backlog

| Card | Title | Pri |
| --- | --- | --- |
| [LAT-037](cards/LAT-037-ranged-member-retrieval.md) | Groups with more than 1500 members (ranged retrieval) | P2 |
| [LAT-025](cards/LAT-025-dnf-repo.md) | A dnf repository for the RPMs | P2 |
| [LAT-011](cards/LAT-011-retire-rcs-ua-ad-tools.md) | Retire rcs-ua-ad-tools | P2 |
| [LAT-014](cards/LAT-014-kerberos-bind.md) | Kerberos (GSSAPI) bind instead of passwords | P2 |
| [LAT-012](cards/LAT-012-shell-completion.md) | Bash completion for lat | P3 |
| [LAT-013](cards/LAT-013-man-page.md) | Man page lat(1) | P3 |
| [LAT-019](cards/LAT-019-log-viewer.md) | lat log: show the change log | P3 |

## Done (v0.1.0–v0.1.3)

| Card | Title | Pri |
| --- | --- | --- |
| [LAT-001](cards/LAT-001-project-scaffold.md) | Project scaffold, havers versioning and ai/ folder | P1 |
| [LAT-002](cards/LAT-002-single-lat-cli.md) | One lat command replacing the seven rcs-uaad scripts | P1 |
| [LAT-003](cards/LAT-003-password-off-argv.md) | Passwords never on the command line | P1 |
| [LAT-004](cards/LAT-004-filter-escaping.md) | LDAP filter escaping and unambiguous group changes | P1 |
| [LAT-005](cards/LAT-005-builtin-ldif.md) | Built-in LDIF parsing (no ldifparse, no jq) | P1 |
| [LAT-006](cards/LAT-006-init-fixes.md) | lat init sets the admin account correctly | P1 |
| [LAT-007](cards/LAT-007-build-package-pipeline.md) | Build, RPM packaging and install test | P1 |
| [LAT-008](cards/LAT-008-mock-ldap-tests.md) | Test suite with a mock LDAP server | P1 |
| [LAT-010](cards/LAT-010-release-v0-1-0.md) | Release v0.1.x: first published release is v0.1.5 | P1 |

## Done (archive)

| Card | Title | Release |
| --- | --- | --- |
