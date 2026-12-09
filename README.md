# rcs-lnx-ad-tools

| Attribute | Value |
| --- | --- |
| **Name** | rcs-lnx-ad-tools |
| **Author** | John Haverlack |
| **Version** | 0.2.5 |
| **Maturity** | EXPERIMENTAL |
| **Date** | 2026-12-09 |
| **License** | MIT |
| **Homepage** | https://github.com/UAF-RCS/rcs-lnx-ad-tools |

Linux AD Tools: one command, `lat`, to query Active Directory users, groups, computers and OUs
(read-only) and change group memberships from a Linux shell. It replaces the `rcs-uaad-*.sh` scripts of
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
sudo dnf install https://github.com/UAF-RCS/rcs-lnx-ad-tools/releases/download/v0.2.5/rcs-lnx-ad-tools-0.2.5-1.el10.noarch.rpm
```

Or download the `.noarch.rpm` from the release page and install the file:

```sh
sudo dnf install ./rcs-lnx-ad-tools-0.2.5-1.el10.noarch.rpm
```

On Debian or Ubuntu, download the `.deb` and install it with apt, which pulls in `python3`
and `ldap-utils`:

```sh
curl -LO https://github.com/UAF-RCS/rcs-lnx-ad-tools/releases/download/v0.2.5/rcs-lnx-ad-tools_0.2.5-1_all.deb
sudo apt install ./rcs-lnx-ad-tools_0.2.5-1_all.deb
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
(`DC=example,DC=edu`), the AD base for groups and OUs (`ad_base_ou`, default: the user base),
your default base (`base_ous[0]`, default: the AD base), and your account (`jdoe-admin@example.edu` or a DN). It then asks how lat gets your password:

1. **Ask when needed** (the default). Each `lat` run asks once. To type it once per shell
   session instead, run `eval "$(lat auth)"` (see [Passwords](#passwords)).
2. **Save it** in `~/.rcs/lat/conf/secret.pass` (mode 0600, readable only by you). lat
   reads it from there and never asks.

Without a terminal (scripts, provisioning), give the settings as options; `--password-file`
then reads the password from standard input:

```sh
lat init --uri ldaps://dc.example.edu --ad-base DC=example,DC=edu \
         --base OU=Dept,DC=example,DC=edu --base OU=Lab,OU=Dept,DC=example,DC=edu \
         --bind-dn jdoe-admin@example.edu --prompt-password
```

**Upgrade** to a newer release the same way, with that release's package: `sudo dnf install <url>`
or `sudo apt install ./<file>.deb`.
Your `~/.rcs/lat` and any site edit to `/etc/rcs/lat/config.json.template` are kept. Users of
lat 0.1.0 or rcs-ua-ad-tools: run `lat init --migrate` to move your old config into
`~/.rcs/lat/conf/`. A config from lat 0.1.x keeps working; `lat init --upgrade` rewrites it in
the 0.2.0 layout.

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

> **Scope of changes (by design):** lat's only write access is managing group memberships
> (`lat group NAME add|delete`), to make that everyday task easy. It does not change the OU tree
> (creating, moving, renaming or deleting OUs, users, groups or computers) or any other
> attribute. Make those changes with the official AD tools. This changes only if a recurring,
> well-contained kind of change would clearly benefit from automation.
>
> **Run lat from a privileged workstation**: it binds with your admin account, and a saved
> password or `$LAT_PASSWORD` lives on the machine you run it from.

| Command | Access | What it does |
| --- | --- | --- |
| `lat init [-f] [-t FILE] [options]` | Local | Set up the app home `~/.rcs/lat`: create `conf/config.json` (0600) from the template, asking for the settings, and optionally save your password in `conf/secret.pass` (0600) |
| `lat init --migrate` | Local | Copy an older config (lat 0.1.0's `~/.rcs/lat/config.json`, or rcs-ua-ad-tools') into the app home |
| `eval "$(lat auth)"` | RO | Ask for your password, check it with a bind, and keep it in `$LAT_PASSWORD` for this shell session; `lat auth --clear` forgets it |
| `lat init --upgrade` | Local | Rewrite a config from before 0.2.0 in the current layout (`AD_CONFIG`), keeping `config.json.bak` |
| `lat config` | Local | Show the app home, config file and settings lat uses (never passwords) |
| `lat bases [-b BASE]` | Local | `base_ous` as a numbered list of names (`- [ID] name`, the ID for `-b ID` or `$LAT_BASE`), the base that is selected (by `-b`, `$LAT_BASE` or default), `ad_base_ou` and `user_base_ou`. `-d` or `-B` adds each DN or breadcrumb on the line below; `-T` draws the bases as a tree under their domain; `-j` or `--csv` for scripts |
| `lat user NAME [ATTR ...]` | RO | A user's attributes, by `sAMAccountName` or `CN`; `-T` draws `memberOf` as a tree of OUs |
| `lat user NAME -g [-e]` | RO | Only the user's groups; `-e` adds the groups those are nested in |
| `lat group` | RO | Every group under the default base (`base_ous[0]`) |
| `lat group NAME [-f\|-e]` | RO | A group's members, the group found anywhere under `ad_base_ou` by `CN` or `sAMAccountName`; `-f`/`--follow` expands nested groups, `-e`/`--effective` lists every member of the nested groups too, once, as one flat list |
| `lat group NAME add MEMBER ...` | **RW** | Add users or groups: shows the change and its LDIF, then asks `[Y/n]` (`-y` approves without asking, `-q` hides the LDIF); logged in `logs/changes.log` |
| `lat group NAME delete MEMBER ...` | **RW** | Remove users or groups (`remove` also works); same review, `-y` and `-q`; logged in `logs/changes.log` |
| `lat computer [NAME [ATTR ...]]` | RO | Every computer under the base, or one computer's attributes |
| `lat ou [OU]` | RO | Every OU, group, computer and group member under the base (or its sub-OU `OU`) as one document |
| `lat tree [OU] [--ous-only]` | RO | The base (or its sub-OU `OU`) as a tree, like `tree(1)`; `-j` gives nested JSON |
| `lat version` | Local | The version |

`group add` and `group delete` are the only commands that change Active Directory.

Options for every command, before or after it:

- `-c, --config FILE`: use another config file.
- `-s, --show-command`: print the `ldapsearch`/`ldapmodify` command instead of running it.
  Group changes still look up the DNs, then print the `ldapmodify` command and its LDIF.

Options for every command that reads the directory (`user`, `group`, `computer`, `ou`, `tree`;
the output options also for `bases` and `config`):

| Option | Meaning |
| --- | --- |
| `-o FORMAT` | Output format: `json`, `tree`, `text`, `ldif` or `csv` (below). Without it, the config's `OUTPUT` for the command, else `json` (`tree` for `lat tree`) |
| `-j`, `-T`, `-t`, `--ldif`, `--csv` | Short for `-o json`, `-o tree`, `-o text`, `-o ldif`, `-o csv` |
| `-d, --dn` | Full DNs in place of names, in any format |
| `-B, --breadcrumb` | Like `-d`, with each DN as a breadcrumb, domain first: `example.edu > RCS > Groups > rcs-admin` (in `lat tree -j`, the key is `"path"`) |
| `-b, --base BASE` | Search base: a DN; an index into `base_ous` (`-b 1`); or an OU name or path (`Lab`, `Lab/Groups`), found under the default base, then the other `base_ous`, then `ad_base_ou`. `--base-ou` is its old name |
| `-w, --rw` | Look up with the `READ_WRITE` credentials (still only reads) |

Default bases: `user` searches `user_base_ou`; a named group, `ad_base_ou`; the group list,
`computer`, `ou` and `tree`, the selected base: `-b`, else `$LAT_BASE` (same values as `-b`;
`export LAT_BASE=1` selects `base_ous[1]` for a shell session), else `base_ous[0]`. `tree`
and `ou` also take an OU name or path as an argument: `lat tree "Geo Data Cooperative"` is
`lat tree -b "Geo Data Cooperative"`, and with `-b` too it is looked for below that base. An
OU name that matches more than one OU is refused with the list: give more of its path or its DN.

Examples:

```sh
lat user jdoe mail memberOf
lat user jdoe -T                   # readable; memberOf as a tree of OUs and groups
lat user jdoe --ldif               # the entry as LDIF
lat user jdoe -g                   # just the group names
lat user jdoe -g -e -d             # every group, nested ones too, as DNs
lat group rcs-admin --follow
lat group rcs-admin -e -t          # every member, nested groups' too, one per line
lat group rcs-admin -f --csv       # every membership in the nesting, one row each
lat group rcs-admin add jdoe-admin
lat -s computer myhost dNSHostName operatingSystem
lat tree "Geo Data Cooperative"    # a sub-OU of the default base
lat tree -b 1 --ous-only -j        # the OUs of the second base_ous entry, as JSON
lat user jdoe -g -B -t             # the user's groups as breadcrumbs: example.edu > RCS > Groups > rcs-admin
lat bases -T                       # the bases as a tree, with their IDs
```

JSON output: a single attribute value is a string and several are a list (`objectClass`).
`objectSid` and `objectGUID` are shown as `S-1-5-...` and GUID strings; other binary values stay
base64. A user, group or computer that isn't found prints `{}` (nothing in the other formats) and exits
with status 1. `lat group NAME` prints `{group: [members]}`, `-f` nests `{subgroup: [...]}` in
the list, and a group that contains one of its own ancestors shows as
`{name: ["<circular>"]}`. When several groups with the same name match, they are keyed by DN.
`lat tree -j` prints nodes `{"name", "type", "children"}` (`"dn"` with `-d`); `type` is the
entry's most specific objectClass.

Formats:

| Format | What it prints |
| --- | --- |
| `json` | The data as JSON (above) |
| `tree` | Trees drawn with `├──`: `lat tree`, `group -f`, a group's members, the group and computer lists and a user's groups by OU, `memberOf` in `lat user`. Tags: groups `(G)`, OUs `(OU)`, computers `(C)`, users `(U)`, containers `(CN)` |
| `text` | Plain lines for reading and `grep`: entries as `attr: value`, lists one item per line, `lat tree` one path per line (`Groups/rcs-admin (G)`), `group -f` indented |
| `ldif` | LDIF entries, parents first: users, computers, `ou` and `tree` entries; a group with its `member` lines (`-f`: every nested group once). `-e` output is marked with a comment, since those aren't the entry's own values. `objectSid` and `objectGUID` appear in their readable forms |
| `csv` | One row per item, with name and DN columns: memberships (`user,user_dn,group,group_dn`; `group,...,member,member_dn`), lists (`name,dn`), `tree` (`depth,name,type,dn`), entries (one column per attribute; several values joined with `;`) |

`bases` has `text` (its default), `tree`, `json` and `csv`; `config` has `json` and `text`.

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

A config after `lat init` for `jdoe-admin@example.edu`, password saved, with a second base:

```json
{
  "AD_CONFIG": {
    "ldap_uri": "ldaps://dc.example.edu",
    "ad_base_ou": "OU=Campus,DC=example,DC=edu",
    "user_base_ou": "DC=example,DC=edu",
    "base_ous": ["OU=Dept,OU=Campus,DC=example,DC=edu",
                 "OU=Lab,OU=Campus,DC=example,DC=edu"],
    "nettimeout": 10,
    "page_size": 500
  },
  "READ_ONLY":  { "bind_dn": "jdoe-admin@example.edu",
                  "credential_file": "/home/jdoe/.rcs/lat/conf/secret.pass" },
  "READ_WRITE": { "bind_dn": "jdoe-admin@example.edu",
                  "credential_file": "/home/jdoe/.rcs/lat/conf/secret.pass" },
  "OUTPUT": { "user": "json", "group": "json", "computer": "json", "ou": "json",
              "tree": "tree", "bases": "text", "config": "json" }
}
```

`AD_CONFIG` holds the directory settings, once. `READ_ONLY` and `READ_WRITE` hold only the
accounts. `OUTPUT` holds each command's default format.

| Setting | Meaning |
| --- | --- |
| `AD_CONFIG.ldap_uri` | LDAP server, `ldaps://host` (required) |
| `AD_CONFIG.ad_base_ou` | The widest base for groups and OUs: where a named group, a group added as a member, and an OU name are looked for (default: `base_ous[0]`) |
| `AD_CONFIG.user_base_ou` | Search base for users and group members (required for `user` and group changes) |
| `AD_CONFIG.base_ous` | A list of bases. The selected one (`-b`, else `$LAT_BASE`, else the first) is the base for the group list, `computer`, `ou` and `tree`. `lat bases` lists them with their indexes |
| `AD_CONFIG.computer_base_ou` | Optional: a base for `computer` alone, used unless `-b` or `$LAT_BASE` is given |
| `AD_CONFIG.nettimeout` | Network timeout in seconds (default 10) |
| `AD_CONFIG.page_size` | Paged-search page size (default 500; `0` turns paging off) |
| `bind_dn` | Each profile's account: a DN or `user@domain` (required) |
| `credential_file` | File holding that account's password (one line). Empty: `$LAT_PASSWORD`, then a prompt |
| `OUTPUT.<command>` | The format `user`, `group`, `computer`, `ou`, `tree`, `bases` and `config` print without `-o`: `json`, `tree`, `text`, `ldif` or `csv`. lat's defaults: `json`, but `tree` for `tree` and `text` (a numbered list) for `bases` |

`lat init` asks for the server, then `ad_base_ou`, then `user_base_ou` (Enter keeps
`ad_base_ou`), then `base_ous[0]` (Enter keeps `ad_base_ou`) and more bases until you press Enter
alone. Without a terminal it takes `--uri`, `--ad-base`, `--user-base` (default: the AD base) and
`--base`, repeated for more bases (they replace `base_ous`). It writes lat's `OUTPUT` defaults;
change them by hand.

`lat init --force` rewrites your config, offering its current settings as the defaults: press
Enter to keep each one, and the extra `base_ous` stay. `OUTPUT` goes back to lat's defaults, and
lat lists any entry it changed.

`READ_ONLY` is used for every lookup. `READ_WRITE` is used to change groups, and by `-w` for
lookups. To change groups on another server, give `READ_WRITE` its own `ldap_uri` (or
`nettimeout`): a profile's own value overrides `AD_CONFIG`'s. `READ_WRITE` never borrows
`READ_ONLY`'s `credential_file`: give it its own, or type the password when asked. When both
bind as the same account without a credential file, the password is asked for once per run.

**Configs from before 0.2.0** repeat the settings in both profiles and use one `group_base_ou`.
lat still reads them: `group_base_ou` serves as `base_ous` and as `ad_base_ou`, and `lat config`
points out the old layout. `lat init --upgrade` rewrites the config into the layout above,
with the same settings, and keeps the old file as `config.json.bak`. `lat init --migrate` also
writes the new layout.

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
