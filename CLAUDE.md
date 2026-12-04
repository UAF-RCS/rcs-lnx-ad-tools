# Working on rcs-lnx-ad-tools (lat)

Startup: read [`ai/HANDOFF.md`](ai/HANDOFF.md) and the board [`ai/pm/BOARD.md`](ai/pm/BOARD.md),
then run `havers status`. Project notes and decisions: [`ai/NOTES.md`](ai/NOTES.md). At the end of
every session update `ai/HANDOFF.md` and the board and its cards, and commit them.

## Rules

- **One command, `lat`.** New features are modes (subcommands) of `bin/lat`. It stays one Python 3
  script with the standard library only; LDAP goes through `ldapsearch`/`ldapmodify`.
- **Passwords never go on a command line.** Use `Ldap.run` (password on a pipe, `-y /dev/fd/N`).
  Escape every user-supplied value in a filter with `escape_filter`. A change refuses ambiguous
  matches (`unique`).
- **Every new RPM gets a new version.** Cycle: commit → `tools/build.sh` → `tools/package.sh rpm` →
  `tools/rpm-check.sh` → `havers release merge` → `tools/publish.sh` (owner's go-ahead) →
  `havers newvers`. A new version also updates the README's install URLs (build.sh checks). Never bypass
  `tools/lib/version-guard.sh`. `metadata.json` is the source of truth; run
  `havers metadata update` after editing `changelog.json` or the managed docs.
- **Work on `bX.Y.Z` branches; `main` holds releases.** Commit regularly. The repo has a GitHub
  remote (`origin`, UAF-RCS): **never push or publish without the owner's go-ahead.**
- **Kanban:** every piece of work has a card in `ai/pm/cards/` (`LAT-NNN-slug.md`, from
  `ai/pm/CARD-TEMPLATE.md`), listed in its column on `ai/pm/BOARD.md`. Move the card when its
  status changes.
- **Site templates stay local.** Only `conf/config.json.template` (no site settings) is tracked;
  `conf/config.json.<site>` (e.g. `.mysite`) is gitignored and never packaged.
- **No real directory data in the repository.** Tests use the synthetic `example.edu` directory in
  `tests/fixtures/`. Never commit a real `config.json`, credential file or `lat` output from a real directory.
- **No sudo.** Install tests run in rootless podman (`tools/rpm-check.sh`). If a system package
  is missing, tell the owner which one.
