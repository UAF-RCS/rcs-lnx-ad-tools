# Building rcs-lnx-ad-tools

| Attribute | Value |
| --- | --- |
| **Version** | 0.2.5 |
| **Date** | 2026-12-09 |

From a clean checkout to an installable RPM and .deb. The procedure and version rules follow
`rcs-infosec-portal` (`tools/build.sh`, `tools/package.sh`, `tools/rpm-check.sh`,
`tools/lib/version-guard.sh`, `conf/build.json`); havers manages versions.

## Prerequisites

EL10 (Rocky 10) build host with `git`, `jq`, `python3`, `rpm-build` (`rpmbuild`), `cpio`, `binutils` (`ar`), and
`podman` for install tests. `shellcheck` is used when installed. `openldap-clients` is optional
on the build host: without it the integration tests are skipped there, and the install tests
run them in containers.

## Layout

| Path | Purpose |
| --- | --- |
| `bin/lat` | The whole tool: one Python 3 script, standard library only |
| `conf/config.json.template` | The template (no site settings), installed as `/etc/rcs/lat/config.json.template`; `lat init` copies it |
| `conf/config.json.*` (others) | Site templates such as `conf/config.json.mysite`: local only, gitignored, never packaged |
| `conf/build.json` | Package name, dependencies, enabled formats |
| `tests/test_lat.py` | Unit tests, and integration tests through the real OpenLDAP clients |
| `tests/mock_ldap.py`, `tests/fixtures/` | A small in-memory LDAP server and a synthetic directory (`example.edu`) |
| `tools/` | Build, package and install-test scripts |
| `ai/` | Handoff, project notes and the Kanban board (`ai/pm/`) |

## Develop

```sh
bin/lat --help
python3 -m unittest discover -s tests     # integration tests need ldapsearch/ldapmodify
```

## Build

```sh
tools/build.sh
```

Requires a committed tree, so the build records its source revision. It validates the JSON
files, checks Python and shell syntax (and runs shellcheck if present), and runs the tests. It
then stages `build/rcs-lnx-ad-tools-<version>.tar.gz` from the commit (`git archive`, not the
working tree), with the version stamped into `bin/lat`. The tarball is reproducible, and
`build/rcs-lnx-ad-tools-<version>.tar.gz.json` records the source revision and the sha256 of
the tarball and of `lat`.

## Package (RPM)

```sh
tools/package.sh rpm
```

This builds `build/rcs-lnx-ad-tools-<version>-<release>.<dist>.noarch.rpm` from that tarball and
checks that the packaged `/usr/bin/lat` is byte-identical to the staged one. The generated spec
is kept as `build/rcs-lnx-ad-tools.spec` for review.

| Path | Purpose |
| --- | --- |
| `/usr/bin/lat` | The command |
| `/etc/rcs/lat/config.json.template` | Template, `%config(noreplace)`: a site that replaces it keeps its version on upgrades |
| `/usr/share/doc/rcs-lnx-ad-tools/` | README, CHANGELOG, BUILD, build record |
| `/usr/share/licenses/rcs-lnx-ad-tools/LICENSE` | Licence |

Requires: `python3`, `openldap-clients`. Inspect before installing:

```sh
rpm -qpi build/rcs-lnx-ad-tools-*.rpm
rpm -qpl build/rcs-lnx-ad-tools-*.rpm
rpm -qpR build/rcs-lnx-ad-tools-*.rpm
```

## Install test

```sh
tools/rpm-check.sh
```

Installs the RPM as root in a throwaway Rocky Linux 10 container (rootless podman, no sudo).
It checks `rpm -V`, the version, the dependencies and the template, and that `lat init` works
as a user and is refused as root. It then runs the whole test suite as a regular user against
`/usr/bin/lat`, with the real `ldapsearch`/`ldapmodify` talking to `tests/mock_ldap.py`. When
`build/` holds an older RPM, it also upgrades from it and checks that an edited site template
is kept.

## Package and install test (.deb)

```sh
tools/package.sh deb
tools/deb-check.sh
```

`tools/package.sh deb` builds `build/rcs-lnx-ad-tools_<version>-<release>_all.deb` from the same
staged tarball, with `ar`, `tar` and `gzip` only (no `dpkg` on the build host). It installs
`/usr/bin/lat`, the template `/etc/rcs/lat/config.json.template` as a **conffile** (site edits
survive upgrades), and the docs and `copyright` in `/usr/share/doc/rcs-lnx-ad-tools/`. It
depends on `python3` and `ldap-utils`, and checks that the packaged `lat` is the staged one.

`tools/deb-check.sh` installs it with apt in a throwaway Ubuntu 24.04 container
(`LAT_DEB_IMAGE` picks another, e.g. `docker.io/library/ubuntu:22.04`) and runs the same checks
as `rpm-check`: `dpkg --verify`, version, dependencies, conffile, `lat init`, the whole test
suite against `/usr/bin/lat`, `apt remove`, and the upgrade from an older .deb in `build/`.

## Versions (havers)

**Every new package gets a new version.** A version is bound to the source tree it was first
packaged or released from. `tools/build.sh` and `tools/package.sh` refuse to build that version
again from any other source, including a docs-only change. Rebuilding the identical tree, for
example from its release tag, is allowed. The check reads release tags and the build records
in `build/` (`tools/lib/version-guard.sh`).

`build/` holds the current version only, plus the newest older RPM and .deb for the upgrade tests. Older
versions are rebuilt from their git tags.

Development happens on `bX.Y.Z` branches; `main` holds releases. The cycle:

```sh
havers status
# edit changelog.json (summary, notes) for this version, then:
havers metadata update                      # sync metadata.json → README.md, docs, docs/CHANGELOG.md
git commit -am "..."
tools/build.sh && tools/package.sh rpm      # build/rcs-lnx-ad-tools-X.Y.Z-1.el10.noarch.rpm
tools/package.sh deb                        # build/rcs-lnx-ad-tools_X.Y.Z-1_all.deb
tools/rpm-check.sh && tools/deb-check.sh
havers release merge                        # merge bX.Y.Z into main, tag vX.Y.Z (local)
tools/publish.sh                            # push main + tag, GitHub Release with both packages
havers newvers                              # start bX.Y.(Z+1)
```

Publishing is the owner's call: see **Publish** below. Edit release notes in `changelog.json`; `docs/CHANGELOG.md` is generated.

## Publish (GitHub Release)

Packages are published as assets of GitHub Releases on `UAF-RCS/rcs-lnx-ad-tools`, never committed
to git. The README's install commands point at
`releases/download/vX.Y.Z/rcs-lnx-ad-tools-X.Y.Z-1.el10.noarch.rpm` and
`releases/download/vX.Y.Z/rcs-lnx-ad-tools_X.Y.Z-1_all.deb`.
`tools/build.sh` refuses to build when they name another version, so update the package names
in the README's Install section when you start a version.

```sh
havers release merge          # merge bX.Y.Z into main, tag vX.Y.Z (annotated, local)
tools/publish.sh --dry-run    # checks; writes build/release-notes-vX.Y.Z.md
tools/publish.sh              # havers release push (main + tag), then gh release create
havers newvers                # start the next version
```

`tools/publish.sh` checks that the tag is main's tip, and that each package was built from the tag's
source tree and matches its build record. It needs push access to `origin` and the GitHub CLI
signed in (`gh auth login`). Without `gh`, it stops after the push; then create the release in
the web UI (**Releases ▸ Draft a new release**, tag `vX.Y.Z`), paste
`build/release-notes-vX.Y.Z.md` and attach the RPM and the .deb.

Don't commit between `tools/package.sh` and `havers release merge`: the tag must hold the
packaged source tree.

## Adding formats

`conf/build.json` lists the formats (`tarball`, `rpm`, `deb`). A new one needs its branch in
`tools/package.sh`, an install test in a container, and its asset in `tools/publish.sh`.
