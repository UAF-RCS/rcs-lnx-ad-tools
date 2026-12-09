# Project notes: rcs-lnx-ad-tools

Lasting decisions and facts; newest at the bottom of each section. The current state is in
[`HANDOFF.md`](HANDOFF.md), the work in [`pm/BOARD.md`](pm/BOARD.md).

## Origin

- Built from `~/Code/rcs-ua-ad-tools` (seven `rcs-uaad-*.sh` scripts, then an uncommitted
  rename to `bin/lnx-ad-*` with its own RPM attempt). This repository started from its review on
  2026-12-03, which found: the broken manage-group listing, `lnx-ad-init` ignoring the admin
  name, the config path typo `rcs-ua=ad-tools`, passwords on `-w`, unescaped filters, lost
  single-member groups in the ou tool, missing RPM dependencies.
- Owner, 2026-12-03: tool anchor name **`lat`**; build as **one tool with modes**; follow
  `~/Code/rcs-infosec-portal` for the RPM procedure and version management.

## Decisions

- **Python 3, standard library only**, in one file `bin/lat`. The old tree and ou tools
  already needed python3. `ldifparse` isn't packaged for EL10, and argparse, JSON and testing
  come for free. Dependencies: `python3`, `openldap-clients`. No `python3-ldap`/`ldap3`: they
  aren't in EL10 BaseOS/AppStream, and `ldapsearch -s` shows the command anyway.
- **Passwords on a pipe** (`-y /dev/fd/N`, `pass_fds`). Verified with openldap-clients 2.6.13 on
  Rocky 10. The `-s` output shows the same with process substitution.
- **Output compatible with the old tools**: `{dn: {attr: value | [values]}}`, single values as
  strings; group members by RDN value. Changes: names are unescaped (`Doe, Jane`; the old tools
  printed `Doe\`), lists are sorted, and not found exits 1.
- **Config** (0.1.0): `~/.rcs/lat/config.json`; template `/etc/rcs/lat/config.json.template`,
  `%config(noreplace)` so sites can set their defaults. Legacy paths are read with a note.
- **Application home** (owner, 2026-12-03, v0.1.1): `~/.rcs/lat` (`$LAT_HOME`), laid out like
  RIP's `~/.rcs/rip`: `conf/config.json`, `logs/changes.log`. The owner chose the RIP-style home
  with an audit log of group changes. 0.1.0's `~/.rcs/lat/config.json` is a legacy path:
  read with a note, copied by `lat init --migrate` (copy, not move: the user removes the old
  file).
- **Change log**: JSON lines, appended with O_APPEND, 0600. Written after the confirmation, for
  `ok` and `failed`. A log write failure only warns: the directory change already happened.
- **Site-wide template** (owner, 2026-12-03, v0.1.1): the tracked template was general for one site
  (base OU only; superseded by the site-neutral template in 0.1.4). Both READ_ONLY and READ_WRITE bind as
  `USERNAME-admin@example.edu`, with `credential_file` set to `""` (prompt or
  `$LAT_PASSWORD`). The owner set all three. Passwords are cached per (bind_dn,
  credential_file) for one run, so the shared account is asked for once.
- **Site templates are never committed** (owner, 2026-12-03): the department template is the local,
  gitignored `conf/config.json.<site>` (`conf/config.json.*` except `.template` is ignored). Sites
  deploy theirs over `/etc/rcs/lat/config.json.template`, or admins use
  `lat init --template FILE`. `lat init` replaces only `USERNAME-admin` placeholders, so a
  site's lookup service account is kept.
- **History restarted** (owner, 2026-12-04, v0.1.5): to generalize the tool, all local history
  (0.1.0–0.1.4, never pushed) was replaced by one commit on GitHub's `Initial commit`. No
  site-specific directory settings (servers, domains, OUs, accounts) are in the repository or
  its history. Keep it that way: site values only in gitignored `conf/config.json.<site>`.
- **READ_WRITE never inherits READ_ONLY's credential_file**: a write bind with the read
  account's password would fail confusingly, or worse.
- **Paged searches** (`-E pr=500/noprompt`) for lists, `ou` and `tree`: AD caps a page at 1000.
- **Version stamping**: `bin/lat` holds `@LAT_VERSION@`; `tools/build.sh` stamps it in the
  staged copy. A checkout reports `<metadata version>+checkout`.
- **Output options** (owner, 2026-12-09, v0.2.0): `-o json|text` with `-j`/`-t` shortcuts
  (the owner wanted both), plus `-d/--dn`. They are on every command that prints directory data,
  not on `init`, whose `-t` is `--template`. Defaults are unchanged: JSON, text for `tree`. With
  `-d`, DNs replace names in the same layout.
- **Bases** (owner, 2026-12-09, v0.2.0): `ad_base_ou` is the widest base (a named group, groups
  added as members, OU names); `base_ous[0]` is the default for the group list, tree, ou and
  computer. `group_base_ou` is kept as a fallback for both, so old configs need no edit.
- **Config layout** (owner, 2026-12-09, v0.2.0): `AD_CONFIG` holds the directory settings
  once; `READ_ONLY`/`READ_WRITE` hold only accounts (a profile may override `ldap_uri` or
  `nettimeout`); `OUTPUT` holds each command's default format, written by `lat init` with
  lat's defaults (JSON, tree for tree). Old layouts are read as before; `lat init --upgrade`
  converts them. Base selection: `-b` > `$LAT_BASE` > `base_ous[0]`; `lat bases` shows it.
- **Formats** (owner, 2026-12-09, v0.2.0): `json`, `tree` (drawings, `-T`), `text` (plain
  lines, `-t`), `ldif`, `csv`. A tree is not text. Each command lists the formats it supports;
  others are refused. LDIF: real entries, parents first; `-e` output is marked with a comment.
- **Effective members** use a recursive walk, not AD's in-chain rule (owner, 2026-12-09):
  it works on any server and with the mock.

- **Write scope (owner, 2026-12-09):** lat's only RW access is group membership (add/delete). It
  does not change the OU tree or other attributes; those changes go through the official AD
  tools. By design; revisit only for a recurring, well-contained kind of change that would
  benefit from automation. lat should run from privileged workstations. Stated in the README
  (Commands) and `lat -h` (access: scope).

- **Generic examples (owner, 2026-12-09):** lat, its docs and tests name no real site OUs or
  groups. Examples use `lab-admin`, `Data Services`, `OU=Site`/`OU=Dept`, `example.edu`. The
  project and org names stay: the package `rcs-lnx-ad-tools`, `~/.rcs/lat`, `/etc/rcs/lat`, the
  UAF-RCS GitHub org, metadata and licence, and the predecessor `rcs-ua-ad-tools` (its config path is
  read by the migration).

## Environment facts

- Build host: Rocky 10 with rpmbuild, cpio, jq, podman; no shellcheck. ldapsearch is installed
  now (2026-12-09), so the integration tests also run here.
- Rootless podman containers can't read the host checkout as a non-root container user (UID
  mapping), so copy files in as root and chown them (rpm-check does).
- Image: `docker.io/rockylinux/rockylinux:10-ubi-init` (already pulled).
- The repository has a GitHub remote, `origin` = `git@github.com:UAF-RCS/rcs-lnx-ad-tools.git`.
  Don't push without the owner.

## Conventions

- Test data: synthetic `example.edu` directory only (`tests/fixtures/directory.json`).
- Kanban: `ai/pm/` (see `ai/README.md`). Card IDs `LAT-NNN`.
- `havers newvers` with no version argument waits on stdin in a non-interactive shell: pass the
  version (`havers newvers X.Y.Z </dev/null`).
- This account (jehaverlack-ai) has no GitHub SSH key and no `gh`: publishing (`tools/publish.sh`)
  is run by the owner from an account with access.
