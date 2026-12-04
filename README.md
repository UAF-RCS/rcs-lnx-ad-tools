# rcs-lnx-ad-tools

| Attribute | Value |
| --- | --- |
| **Name** | rcs-lnx-ad-tools |
| **Author** | John Haverlack |
| **Version** | 0.1.10 |
| **Maturity** | EXPERIMENTAL |
| **Date** | 2026-12-04 |
| **License** | MIT |
| **Homepage** | https://github.com/UAF-RCS/rcs-lnx-ad-tools |

Linux AD Tools: one command, `lat`, to query and manage Active Directory users, groups,
computers and OUs from a Linux shell. It replaces the `rcs-uaad-*.sh` scripts of
`rcs-ua-ad-tools`.

> **AI Attestation (Cypher AI Marking: AI-Assisted):**
> This project was developed with AI assistance: the original scripts with **AGY (Google
> Antigravity)**, the `lat` command and its packaging with **Claude Code**. All generated code and
> documentation are reviewed and verified by the project maintainer.
> Reference: [URI Cypher AI Marking](https://web.uri.edu/cypher/ai-marking/)

## Install

Requirements: an EL10 host (RHEL 10, Rocky Linux 10, AlmaLinux 10) or a Debian/Ubuntu host
(tested on Ubuntu 24.04) that can reach your domain controllers over LDAPS, an AD account
allowed to read (and, for group changes, write) the directory, and sudo to install the package.

**1. Install the package.** On EL10, install the RPM from the project's
[GitHub releases](https://github.com/UAF-RCS/rcs-lnx-ad-tools/releases/latest). dnf installs
straight from the release URL and pulls in `python3` and `openldap-clients`:

```sh
sudo dnf install https://github.com/UAF-RCS/rcs-lnx-ad-tools/releases/download/v0.1.10/rcs-lnx-ad-tools-0.1.10-1.el10.noarch.rpm
```

Or download the `.noarch.rpm` from the release page and install the file:

```sh
sudo dnf install ./rcs-lnx-ad-tools-0.1.10-1.el10.noarch.rpm
```

On Debian or Ubuntu, download the `.deb` and install it with apt, which pulls in `python3`
and `ldap-utils`:

```sh
curl -LO https://github.com/UAF-RCS/rcs-lnx-ad-tools/releases/download/v0.1.10/rcs-lnx-ad-tools_0.1.10-1_all.deb
sudo apt install ./rcs-lnx-ad-tools_0.1.10-1_all.deb
```

**2. Set up your account**, once per user, as yourself (not root):

```sh
lat init          # creates ~/.rcs/lat and asks for your settings and how to handle your password
lat config        # check the settings lat will use
lat user $USER    # first lookup
```

Run lat as yourself, not with `sudo`: it reads its settings from your `~/.rcs/lat`. `lat init`
refuses root. Root has no config of its own, so other commands fail as root unless they are
given one with `-c FILE` or `$LAT_CONFIG`.

`lat init` asks for the LDAP server (`ldaps://dc.example.edu`), the search base for users
(`DC=example,DC=edu`), the search base for groups and computers (default: the user base),
and your account (`jdoe-admin@example.edu` or a DN). It then asks how lat gets your password:

1. **Ask when needed** (the default). Each `lat` run asks once. To type it once per shell
   session instead, run `eval "$(lat auth)"` (see [Passwords](#passwords)).
2. **Save it** in `~/.rcs/lat/conf/secret.pass` (mode 0600, readable only by you). lat
   reads it from there and never asks.

Without a terminal (scripts, provisioning), give the settings as options; `--password-file`
then reads the password from standard input:

```sh
lat init --uri ldaps://dc.example.edu --user-base DC=example,DC=edu \
         --group-base OU=Dept,DC=example,DC=edu --bind-dn jdoe-admin@example.edu --prompt-password
```

**Upgrade** to a newer release the same way, with that release's package: `sudo dnf install <url>`
or `sudo apt install ./<file>.deb`.
Your `~/.rcs/lat` and any site edit to `/etc/rcs/lat/config.json.template` are kept. Users of
lat 0.1.0 or rcs-ua-ad-tools: run `lat init --migrate` to move your old config into
`~/.rcs/lat/conf/`.

**Uninstall:** `sudo dnf remove rcs-lnx-ad-tools` or `sudo apt remove rcs-lnx-ad-tools`. Each user's `~/.rcs/lat` stays until they
remove it.

**Verify** a download: each release lists each package's sha256 (`sha256sum <file>`), and
`rpm -qpi <file>` or `dpkg-deb -I <file>` shows the package details before you install.

Both packages install `/usr/bin/lat` and the template `/etc/rcs/lat/config.json.template`, and
need only `python3` and the OpenLDAP clients (`ldapsearch`, `ldapmodify`: `openldap-clients`
on EL, `ldap-utils` on Debian/Ubuntu). To build the packages, see
[docs/BUILD.md](docs/BUILD.md).

### Site templates

The packaged template holds no site settings: every server, base and account is empty, and
`lat init` asks for them. A site can fill them in so its users only press Enter:

- replace `/etc/rcs/lat/config.json.template` on its hosts (upgrades keep the edit), or
- have each user run `lat init --template FILE`.

In a site template, `USERNAME-admin` in a `bind_dn` (`USERNAME-admin@example.edu`, or
`CN=USERNAME-admin,...`) becomes the user's `$USER-admin` (or `--admin-user NAME`). A
profile with its own `credential_file`, such as a lookup service account, keeps it; `lat init`
only sets up the password of the user's own account.

Site templates are kept out of this repository: `conf/config.json.*` other than the packaged
template is gitignored.

From a checkout, without installing: `bin/lat ...` (it uses `conf/config.json.template`).

## Commands

Each command uses one of the config's two profiles. **RO** commands only read the directory,
binding with `READ_ONLY`. **RW** commands change it, binding with `READ_WRITE` for the change
(after looking up the DNs with `READ_ONLY`). **Local** commands don't contact the directory.

| Command | Access | What it does |
| --- | --- | --- |
| `lat init [-f] [-t FILE] [options]` | Local | Set up the app home `~/.rcs/lat`: create `conf/config.json` (0600) from the template, asking for the settings, and optionally save your password in `conf/secret.pass` (0600) |
| `lat init --migrate` | Local | Copy an older config (lat 0.1.0's `~/.rcs/lat/config.json`, or rcs-ua-ad-tools') into the app home |
| `eval "$(lat auth)"` | RO | Ask for your password, check it with a bind, and keep it in `$LAT_PASSWORD` for this shell session; `lat auth --clear` forgets it |
| `lat config` | Local | Show the app home, config file and settings lat uses (never passwords) |
| `lat user NAME [ATTR ...]` | RO | A user's attributes as JSON, by `sAMAccountName` or `CN` |
| `lat group` | RO | Every group under `group_base_ou`, as a JSON array |
| `lat group NAME [-f]` | RO | A group's members; `-f`/`--follow` expands nested groups |
| `lat group NAME add MEMBER ...` | **RW** | Add users or groups: shows the change and its LDIF, then asks `[Y/n]` (`-y` approves without asking, `-q` hides the LDIF); logged in `logs/changes.log` |
| `lat group NAME delete MEMBER ...` | **RW** | Remove users or groups (`remove` also works); same review, `-y` and `-q`; logged in `logs/changes.log` |
| `lat computer [NAME [ATTR ...]] [-b DN]` | RO | Every computer under the base, or one computer's attributes |
| `lat ou [-b DN]` | RO | Every OU, group, computer and group member under the base as one JSON document |
| `lat tree [-b DN] [--ous-only]` | RO | The OU as a tree, like `tree(1)` |
| `lat version` | Local | The version |

`group add` and `group delete` are the only commands that change Active Directory. `lat group -w`
runs a group lookup with the `READ_WRITE` credentials, but still only reads.

Options for every command, before or after it:

- `-c, --config FILE`: use another config file.
- `-s, --show-command`: print the `ldapsearch`/`ldapmodify` command instead of running it.
  Group changes still look up the DNs, then print the `ldapmodify` command and its LDIF.

Examples:

```sh
lat user jdoe mail memberOf
lat group rcs-admin --follow
lat group rcs-admin add jdoe-admin
lat -s computer myhost dNSHostName operatingSystem
lat tree --ous-only
```

Lookups print JSON. A single attribute value is a string and several are a list (`objectClass`).
`objectSid` and `objectGUID` are shown as `S-1-5-...` and GUID strings; other binary values stay
base64. A user, group or computer that isn't found prints `{}` and exits with status 1.

Names are matched literally: `*`, `(` and `)` are escaped, so `lat user 'j*'` looks for a user
named `j*`. A group change stops if the group or a member name matches more than one entry.

## Application home

Each user's lat files live in the app home, `~/.rcs/lat` (or `$LAT_HOME`), created by
`lat init` with mode 0700:

```
~/.rcs/lat/
├── conf/
│   └── config.json      settings (0600)
└── logs/
    └── changes.log      every group add/delete: who, what, when, result (0600)
```

`changes.log` has one JSON object per line: `time` (UTC), `user`, `host`, `lat` version,
`action`, `group`, `members`, `bind_dn`, `ldap_uri`, `result` (`ok` or `failed`) and, for a
failure, `error`. Passwords are never logged. Changes you cancel, or print with `-s`, aren't
logged.

## Configuration

`lat` reads, in order: `-c FILE`, then `$LAT_CONFIG`, then `~/.rcs/lat/conf/config.json`. If none
exists it falls back to an older config: lat 0.1.0's `~/.rcs/lat/config.json`, then the old
tools' `~/.rcs/lnx-ad-tools/config.json` or `~/.rcs/rcs-ua-ad-tools/config.json`. It says so;
`lat init --migrate` copies the file into the app home.

A config after `lat init` for `jdoe-admin@example.edu`, password saved:

```json
{
  "READ_ONLY":  { "ldap_uri": "ldaps://dc.example.edu", "bind_dn": "jdoe-admin@example.edu",
                  "credential_file": "/home/jdoe/.rcs/lat/conf/secret.pass",
                  "group_base_ou": "OU=Dept,DC=example,DC=edu",
                  "user_base_ou": "DC=example,DC=edu", "computer_base_ou": "",
                  "nettimeout": 10, "page_size": 500 },
  "READ_WRITE": { "ldap_uri": "ldaps://dc.example.edu", "bind_dn": "jdoe-admin@example.edu",
                  "credential_file": "/home/jdoe/.rcs/lat/conf/secret.pass",
                  "group_base_ou": "OU=Dept,DC=example,DC=edu",
                  "user_base_ou": "DC=example,DC=edu", "computer_base_ou": "",
                  "nettimeout": 10, "page_size": 500 }
}
```

| Setting | Meaning |
| --- | --- |
| `ldap_uri` | LDAP server, `ldaps://host` (required) |
| `bind_dn` | Account to bind as: a DN or `user@domain` (required) |
| `credential_file` | File holding that account's password (one line). Empty: `$LAT_PASSWORD`, then a prompt |
| `group_base_ou` | Search base for groups; also the default for `ou`, `tree` and `computer` |
| `computer_base_ou` | Search base for computers (default: `group_base_ou`) |
| `user_base_ou` | Search base for users and group members (required for `user` and group changes) |
| `nettimeout` | Network timeout in seconds (default 10) |
| `page_size` | Paged-search page size (default 500; `0` turns paging off) |

`READ_ONLY` is used for every lookup. `READ_WRITE` is used to change groups, and by
`lat group -w` for lookups. `lat init` writes both in full, with the same settings. To use a
different account or server for changes, edit `READ_WRITE` by hand. An empty setting in
`READ_WRITE` takes `READ_ONLY`'s value, except `credential_file`: give `READ_WRITE` its own, or
type the password when asked. When both
bind as the same account without a credential file, the password is asked for once per run.

## Passwords

For each profile, lat takes the password from, in order:

1. the profile's `credential_file` (`lat init` can create `~/.rcs/lat/conf/secret.pass`);
2. `$LAT_PASSWORD`, which `lat auth` sets for a shell session;
3. a prompt.

`lat auth` can't change your shell's environment itself, so it prints the command for your
shell to run: `eval "$(lat auth)"`. It asks for your password, checks it with a bind
(`--no-verify` skips that), and prints `export LAT_PASSWORD=...`; it refuses to print it to a
terminal. The variable lasts until the shell exits, or `eval "$(lat auth --clear)"`. Every
program you start from that shell inherits it, and your own processes can read it, but other
users can't. A shortcut for `~/.bashrc`: `lat-auth() { eval "$(lat auth "$@")"; }`.

Passwords are passed to `ldapsearch`/`ldapmodify` through a pipe (`-y /dev/fd/N`), never as a
command-line argument, so other users on the host can't see them in `ps`.
