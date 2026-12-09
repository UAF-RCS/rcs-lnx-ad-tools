# RCS Linux AD Tools — Changelog

| Attribute | Value |
| --- | --- |
| **Name** | rcs-lnx-ad-tools |
| **Author** | John Haverlack |
| **Copyright** | 2026 UAF GI Research Computing Systems |
| **License** | MIT |
| **Version** | 0.2.5 |
| **Maturity** | EXPERIMENTAL |
| **Date** | 2026-12-09 |
| **Homepage** | https://github.com/UAF-RCS/rcs-lnx-ad-tools |

## v0.2.5 — 2026-12-09 (EXPERIMENTAL)

Read-only wording; lat init --force keeps your settings; lat bases by name, as a tree; -B breadcrumbs

- `lat -h`, the README and the package description: lat queries users, groups, computers and OUs (read-only) and changes only group memberships. They used to say "query and manage".
- `lat init --force` offers the config it replaces as the defaults (server, bases, accounts, the saved-password choice), so Enter keeps each setting. Without a terminal, --force with no options keeps them all.
- `lat init --force` resets `OUTPUT` to lat's defaults and lists what it changed. This fixes `lat bases` printing JSON from a config written by 0.2.0–0.2.2.
- `lat init --base` (repeated) replaces `base_ous` instead of adding to it.
- `lat bases` lists the bases by name, so long DNs no longer wrap; `-d` puts each DN on the line below its name. A domain base is named by its domain (`example.edu`).
- `lat bases -T` draws the bases as a tree under their domain, with their IDs; the OUs between them have none.
- New `-B, --breadcrumb`: wherever `-d` shows DNs, show them as breadcrumbs, domain first (`example.edu > Site > Groups > lab-admin`). In `lat tree -j` the key is `"path"`.
- Examples in `lat -h`, the README and the tests use generic names (`lab-admin`, `Data Services`, `OU=Site`) instead of site-specific groups and OUs.
- `lat -h` lists the output options once (the closing notes repeated them); the option group says which formats `bases` and `config` have.

### Commits

- `43fcfb73721b` Handoff: v0.2.4 released locally, owner reviewing
- `23ee502300a2` Start v0.2.5
- `ea11f44b3be3` lat 0.2.5: lat -h and README say read-only queries, group membership changes
- `d5e97a42d66a` lat 0.2.5: init --force offers the current settings as defaults, resets OUTPUT (LAT-042)
- `1aeee1f4f28a` lat 0.2.5: lat bases names a domain base by its domain (LAT-040)
- `2f1dbe8a4ad2` lat 0.2.5: lat bases by name and as a tree; -B breadcrumbs (LAT-043)
- `2a043f603133` lat 0.2.5: generic example names, no site OUs or groups (LAT-044)

## v0.2.4 — 2026-12-09 (EXPERIMENTAL)

README and lat -h state lat's write scope: group membership only

- The README (Commands) and `lat -h` (access) say that lat's only change is group membership, by design; OUs, objects and other attributes are changed with the official AD tools. Run lat from a privileged workstation.

### Commits

- `263d5512bebe` Handoff: v0.2.3 released locally, owner reviewing
- `1bf5835a6092` Start v0.2.4

## v0.2.3 — 2026-12-09 (EXPERIMENTAL)

lat bases shows a numbered list of the bases by default

- `lat bases` prints `base_ous` as a bullet list with each base's ID (`- [0] name  DN`, the ID for `-b ID` or `$LAT_BASE`), marks the selected one, then `ad_base_ou` and `user_base_ou`. `-j` and `--csv` still give JSON and CSV.
- New configs get `OUTPUT.bases = "text"`. A config written by 0.2.0–0.2.2 says `"json"`: change it to `"text"` for the list.

### Commits

- `15278143500a` Handoff: v0.2.2 released locally, owner reviewing before publish
- `c0a1f871800f` Start v0.2.3

## v0.2.2 — 2026-12-09 (EXPERIMENTAL)

lat -h shows the version; lat init asks for ad_base_ou first and can add more bases

- `lat -h` shows the version on its first line.
- `lat init` asks for `ad_base_ou` before `user_base_ou`, and offers it as the default for `user_base_ou` and `base_ous[0]`.
- `lat init` then asks for more bases until you press Enter alone; without a terminal, repeat `--base`. `--ad-base` alone is enough: `--user-base` defaults to it.

### Commits

- `89d6a6eb5da3` Board and handoff: v0.2.1 released locally, awaiting publish
- `30dc8926deda` Start v0.2.2

## v0.2.1 — 2026-12-09 (EXPERIMENTAL)

Words after an option work on older Python 3 (Ubuntu 24.04); includes all of 0.2.0

- `lat user jdoe -T mail`, `lat group g -y add jdoe` and the like: words after an option were refused as "unrecognized arguments" on Python before 3.12.4 (Ubuntu 24.04 has 3.12.3). lat now puts them in place itself. lat 0.1.x had the same problem.
- 0.2.0 was built but never published (the .deb install test found this); everything in its notes is in 0.2.1.

### Commits

- `6e87fc117e03` Start v0.2.0
- `017d74a3536a` lat 0.2.0: output formats, effective members, ad_base_ou/base_ous, sub-OUs
- `0a7aea690cac` lat 0.2.0: AD_CONFIG layout, OUTPUT defaults, lat bases, $LAT_BASE
- `c02dd7f8c571` lat 0.2.0: tree is its own format; LDIF and CSV output
- `711e6aa62e94` README: install URLs for 0.2.0
- `a27c0d10f4a3` Start v0.2.1

## v0.2.0 — 2026-12-09 (EXPERIMENTAL)

Output formats (json, tree, text, LDIF, CSV), effective group members, AD_CONFIG config layout with base_ous, lat bases, sub-OU queries

- Output formats for every command that reads the directory: `-o json|tree|text|ldif|csv` (`-j`, `-T`, `-t`, `--ldif`, `--csv`), and `-d/--dn` (full DNs in place of names). Each command's default is set in the config's `OUTPUT` (lat's defaults: JSON, a tree for `lat tree`).
- `lat user NAME -T` draws memberOf as a tree of OUs and groups; `-g` shows only the group names, and `-e` adds the groups they are nested in.
- `lat group NAME -d` shows the group's DN and its members' DNs; `-e/--effective` lists every member of nested groups, once, in one flat list. Groups are also matched by sAMAccountName.
- `lat tree -j` prints the tree as nested JSON; `-d` uses DNs.
- `-b/--base` and `-w/--rw` on every reading command. `-b` takes a DN, an index into `base_ous`, or an OU name or path. `lat tree NAME` and `lat ou NAME` show a sub-OU of the base.
- Config layout: an `AD_CONFIG` section holds the server and bases once (`ad_base_ou`, `user_base_ou`, `base_ous`); `READ_ONLY` and `READ_WRITE` hold only the accounts; `OUTPUT` sets each command's default format. Older configs still work; `lat init --upgrade` rewrites one (keeping `config.json.bak`).
- `lat bases` lists the bases with their indexes and the selected one. `-b N` or `$LAT_BASE` selects a base for the group list, computer, ou and tree.

### Commits

- `6e87fc117e03` Start v0.2.0
- `017d74a3536a` lat 0.2.0: output formats, effective members, ad_base_ou/base_ous, sub-OUs
- `0a7aea690cac` lat 0.2.0: AD_CONFIG layout, OUTPUT defaults, lat bases, $LAT_BASE
- `c02dd7f8c571` lat 0.2.0: tree is its own format; LDIF and CSV output

## v0.1.11 — 2026-12-04 (EXPERIMENTAL)

lat -h shows -y and -q, and its closing notes in columns

- `lat -h` has examples for `-y` (approve without asking) and `-q` (don't show the LDIF), says that `add` and `delete` show the change and ask `[Y/n]`, and points to `lat group -h` for a command's own options.
- Its closing notes are now sections in the same two columns as the examples: `access:`, `files:` (app home, config, change log) and `passwords (the first one found):`.

### Commits

- `74e5aa8893ff` Start v0.1.11
- `93fd8688b63c` Board and handoff: v0.1.10 published
- `425d883e755b` lat 0.1.11: lat -h shows -y and -q; closing notes in columns
- `06beb69c647d` LAT-030: owner approved the help wording

## v0.1.10 — 2026-12-04 (EXPERIMENTAL)

Group changes show their LDIF and ask [Y/n]; lat init writes READ_WRITE in full

- Publishes 0.1.9's changes (0.1.9 was built once from an earlier draft and is never published).
- `lat group NAME add|delete MEMBER ...` shows the LDIF change after the summary, then asks `Proceed with this change? [Y/n]`. Enter approves; `n` cancels. `-q` (`--quiet`) hides the LDIF; `-y` approves without asking (the LDIF is still shown). The review goes to standard error.
- `lat init` writes every setting into `READ_WRITE` too (same server, search bases and account as `READ_ONLY`; never `READ_ONLY`'s credential file), instead of leaving its fields empty.

### Commits

- `b517524fb520` Start v0.1.9
- `f29797ba74a4` lat 0.1.9: lat group add|delete --ldif shows the LDIF before confirming
- `82f2e8d34cba` README: install URLs for 0.1.9
- `933d283de5bc` lat 0.1.9: group changes show their LDIF and ask [Y/n]; init fills READ_WRITE
- `92007879629d` Start v0.1.10

## v0.1.9 — 2026-12-04 (EXPERIMENTAL)

Not published: built from a draft; its changes ship in 0.1.10

- `lat group NAME add|delete MEMBER ...` shows the LDIF change after the summary, then asks `Proceed with this change? [Y/n]`. Enter approves; `n` cancels. `-q` (`--quiet`) hides the LDIF; `-y` approves without asking (the LDIF is still shown). The review goes to standard error.
- `lat init` writes every setting into `READ_WRITE` too (same server, search bases and account as `READ_ONLY`; never `READ_ONLY`'s credential file), instead of leaving its fields empty.

### Commits

- `b517524fb520` Start v0.1.9
- `f29797ba74a4` lat 0.1.9: lat group add|delete --ldif shows the LDIF before confirming
- `82f2e8d34cba` README: install URLs for 0.1.9

## v0.1.8 — 2026-12-04 (EXPERIMENTAL)

A clear error when lat runs as root

- As root (including `sudo lat ...`) without a config, lat no longer tells you to run `lat init`, which refuses root. It says to run lat as your own user, or to give root a config with `-c FILE` or `$LAT_CONFIG`.
- README: run lat as yourself, not with sudo.

### Commits

- `76bb2decaa0f` Start v0.1.8

## v0.1.7 — 2026-12-04 (EXPERIMENTAL)

First release with the .deb; deb-check works on Ubuntu's minimal images

- Publishes 0.1.6's Debian/Ubuntu package (0.1.6 itself was not published): `rcs-lnx-ad-tools_0.1.7-1_all.deb` beside the RPM.
- `tools/deb-check.sh` drops the container image's dpkg `path-exclude` for `/usr/share/doc`, so the docs and `copyright` are installed and `dpkg --verify` is clean, as on a full Ubuntu system.

### Commits

- `5800a81c8021` Start v0.1.6
- `960064597ddd` lat 0.1.6: Debian/Ubuntu package beside the RPM
- `577cf73d42a0` Start v0.1.7

## v0.1.6 — 2026-12-04 (EXPERIMENTAL)

Debian/Ubuntu package (.deb) beside the RPM

- **Debian/Ubuntu package**: `rcs-lnx-ad-tools_0.1.6-1_all.deb` (Architecture: all), attached to the GitHub Release beside the RPM. It depends on `python3` and `ldap-utils`; install with `sudo apt install ./rcs-lnx-ad-tools_0.1.6-1_all.deb`. The template `/etc/rcs/lat/config.json.template` is a conffile, so site edits survive upgrades.
- `tools/package.sh deb` builds it with `ar`, `tar` and `gzip` (no dpkg on the build host); `tools/deb-check.sh` install-tests it on Ubuntu 24.04 in rootless podman, with the full test suite against the installed `lat`.
- `tools/publish.sh` attaches both packages and lists dnf and apt install commands and both sha256 sums in the release notes.
- `tools/rpm-check.sh`: the upgrade test initializes the previous version with the settings 0.1.4 and later require.
- When `ldapsearch` is missing, lat names the package for both families (`openldap-clients` / `ldap-utils`).

### Commits

- `5800a81c8021` Start v0.1.6

## v0.1.5 — 2026-12-04 (EXPERIMENTAL)

Site-neutral repository and history

- Versions 0.1.0–0.1.4 were never published.
- The repository history starts over at 0.1.5: one commit on GitHub's initial commit. No site-specific directory settings (servers, domains, OUs, accounts) are in the repository or its history.
- Documentation, notes and package metadata are site-neutral: lat works with any Active Directory; examples use `example.edu`.

### Commits

- `74125c17e516` Initial commit
- `ca1dff8e64bb` lat 0.1.5: one command for Active Directory, packaged as an RPM

## v0.1.4 — 2026-12-04 (EXPERIMENTAL)

Site-neutral template; lat init sets up your password; lat auth

- The packaged template holds no site settings (servers, domains, OUs, accounts): `lat init` asks for the LDAP server, the user and group search bases and your account, offering a site template's values as defaults. Without a terminal they come from `--uri`, `--user-base`, `--group-base`, `--bind-dn`.
- `lat init` asks how lat gets your password: ask when needed, or save it in `~/.rcs/lat/conf/secret.pass` (0600, typed twice) and point the profiles' `credential_file` at it. `--password-file` (reads standard input without a terminal) and `--prompt-password` choose without asking.
- New `lat auth`: `eval "$(lat auth)"` asks for your password, checks it with a bind, and keeps it in `$LAT_PASSWORD` for the shell session; `lat auth --clear` forgets it. It refuses to print the password to a terminal.
- lat has no built-in site defaults: `ldap_uri` is required, and `user_base_ou` is required for `user` and group changes.
- From a checkout, `lat init` uses the checkout's template even when the RPM is installed.
- `ldap://` URIs get a clear-text warning at `lat init`.

## v0.1.3 — 2026-12-04 (EXPERIMENTAL)

Publishing on GitHub Releases, with install instructions

- Prepared for publishing the RPM as a GitHub Release asset (0.1.3 itself was never published).
- README **Install** section: `sudo dnf install` straight from the release URL (dnf pulls in `python3` and `openldap-clients`), first-time `lat init`, upgrade, uninstall and verifying a download.
- `tools/publish.sh`: pushes main and the tag (`havers release push`) and creates the GitHub Release with the RPM and notes from `changelog.json`, after checking that the RPM was built from the tagged source.
- `tools/build.sh` refuses to build when the README's install commands name another version.

## v0.1.2 — 2026-12-03 (EXPERIMENTAL)

RO and RW commands documented; Author in the README

- The README's command table has an **Access** column: **RO** (reads the directory as `READ_ONLY`), **RW** (changes it as `READ_WRITE`) or **Local** (no directory access). `group NAME add|delete` are the only RW commands.
- `lat --help` tags each command `[RO]`, `[RW]` or `[local]` and explains the tags; `lat group --help` says which profile each form uses.
- README attribute table shows the **Author**.
- `tools/rpm-check.sh`: the app-home permission check now reads all three directories correctly.

## v0.1.1 — 2026-12-03 (EXPERIMENTAL)

Application home ~/.rcs/lat with a change log; a general site config template

- **Application home** `~/.rcs/lat` (or `$LAT_HOME`), mode 0700: settings in `conf/config.json` (0600), and `logs/changes.log`.
- **Change log**: every group `add`/`delete` is appended to `logs/changes.log` as one JSON line (time, user, host, lat version, action, group, members, bind DN, server, result, error). Passwords are never logged; cancelled changes and `-s` aren't logged.
- **Upgrading from 0.1.0**: lat still reads `~/.rcs/lat/config.json` and says so. `lat init --migrate` copies it, or a config of rcs-ua-ad-tools, into `~/.rcs/lat/conf/`.
- **Site-wide template**: `/etc/rcs/lat/config.json.template` is general for one site. Base `OU=Dept,DC=example,DC=edu`; lookups and changes both bind as your admin account (`USERNAME-admin@example.edu`, filled in by `lat init`); `credential_file` empty, so lat asks for the password (once per run when both use the same account) or reads `$LAT_PASSWORD`.
- `lat init --template FILE` starts from a site template instead. A site's lookup service account is kept; only `USERNAME-admin` placeholders are replaced.
- Site templates are no longer in the repository; sites keep theirs as an untracked `conf/config.json.<site>`.
- `lat config` shows the app home and the change log path.

## v0.1.0 — 2026-12-03 (EXPERIMENTAL)

First release: the lat command, packaged as an RPM

- One command, `lat`, replaces the seven `rcs-uaad-*.sh` scripts of rcs-ua-ad-tools: `lat init`, `lat config`, `lat user`, `lat group` (list, members, `--follow`, `add`, `delete`), `lat computer`, `lat ou` and `lat tree`.
- Passwords reach ldapsearch and ldapmodify through a pipe (`-y /dev/fd/N`), never on a command line, so other local users can't read them from `ps`.
- Names are escaped in LDAP filters (RFC 4515): `*`, `(` and `)` match literally. Group changes refuse a group or member name that matches more than one entry.
- Built-in LDIF parsing: no `ldifparse` or `jq` needed. `objectSid` and `objectGUID` are shown as SID and GUID strings.
- Large searches page (`page_size`, default 500), so lists past Active Directory's 1000-entry limit are complete.
- `lat init` sets your admin account in `READ_WRITE.bind_dn` (the template's `USERNAME-admin` placeholder) and writes `~/.rcs/lat/config.json` with mode 0600. Configs of rcs-ua-ad-tools are still read, with a note to move them.
- Not-found lookups exit with status 1.
- RPM `rcs-lnx-ad-tools` (noarch, EL10): `/usr/bin/lat` and `/etc/rcs/lat/config.json.template`; needs only `python3` and `openldap-clients`.
