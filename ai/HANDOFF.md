# Handoff: rcs-lnx-ad-tools (lat)

| Attribute | Value |
| --- | --- |
| **Version** | 0.2.5 |
| **Date** | 2026-12-09 |

Where the project stands, so any session (human or agent) can resume. **Update this file at the
end of every working session** and commit it. Newest state at the top; `docs/CHANGELOG.md`, the
board ([`pm/BOARD.md`](pm/BOARD.md)) and git history hold the detail.

## State (2026-12-09, latest): b0.2.5 open, collecting the owner's changes before a build

- `lat -h` first line read as "query and manage" everything; now "query ... (read-only); change
  group memberships" (also README intro, metadata.json). Committed on b0.2.5, not built.
- LAT-042: `lat init --force` offers the current config as defaults; resets OUTPUT (fixes the
  owner's `lat bases` printing JSON: their 0.2.2 config has OUTPUT.bases = json).
- LAT-043: `lat bases` by name (`-d` DNs below), `lat bases -T`, and `-B/--breadcrumb` everywhere.
- LAT-044: site-specific OU and group names replaced by generic ones (lab-admin, Data Services, OU=Site).
- **Owner (2026-12-09): gather all the new changes before building the next version.** Don't
  build 0.2.5 until the owner says the list is complete. 0.2.4 (built, tagged locally) stays
  unpublished meanwhile.

## State (2026-12-09): v0.2.4 released locally; owner reviewing before publish

- Owner: document that lat's only write access is group membership, by design (no OU tree or
  other changes: official AD tools), and that lat runs from privileged workstations (LAT-041).
  In the README (Commands) and `lat -h` (access: scope); decision in NOTES.
- Build, rpm-check, deb-check passed; `main` = `Release v0.2.4`, tag `v0.2.4` (local).
  0.2.1–0.2.3 will not be published; 0.2.4 includes them.
- **No publishing until the owner finishes reviewing.** Afterwards:
  `tools/publish.sh --dry-run 0.2.4`, then `tools/publish.sh 0.2.4`; then `havers newvers` here.

## State (2026-12-09): v0.2.3 released locally; owner reviewing before publish

- Owner review of 0.2.2: `lat bases` should show a numbered bullet list with each base's ID by
  default (LAT-040). Done; build, rpm-check, deb-check passed; `main` = `Release v0.2.3`, tag
  `v0.2.3` (local). 0.2.1 and 0.2.2 will not be published; 0.2.3 includes them.
- **No publishing until the owner finishes reviewing.** To publish afterwards:
  `tools/publish.sh --dry-run 0.2.3`, then `tools/publish.sh 0.2.3`; then `havers newvers` here.

## State (2026-12-09): v0.2.2 released locally; owner reviewing before publish

- Owner feedback on 0.2.1 (LAT-039): version in `lat -h`; `lat init` asks `ad_base_ou` first
  (default for `user_base_ou` and `base_ous[0]`) and adds more bases. Done.
- Build, rpm-check and deb-check passed (69 tests each, plus the upgrade from 0.2.1).
  `havers release merge` done: `main` = `Release v0.2.2`, tag `v0.2.2` (local). 0.2.1 will not
  be published; 0.2.2 includes it.
- **Owner (2026-12-09): no publishing until they finish reviewing the RPM.** Packages in `build/`.
- **To publish (owner, after review):** `tools/publish.sh --dry-run 0.2.2`, then
  `tools/publish.sh 0.2.2`. Then `havers newvers` here.

## State (2026-12-09): v0.2.1 released locally; waiting for the owner to publish

- **Owner (2026-12-09):** "release the next RPM build when ready". 0.2.0 was built, but
  deb-check (Ubuntu 24.04, Python 3.12.3) found that words after an option were refused
  (LAT-038; 0.1.x had it too). The version guard required a new version: **0.2.1** carries all
  of 0.2.0 plus the fix. 0.2.0 is never published.
- Build, rpm-check and deb-check passed (69 tests in each container, plus the upgrade from
  0.1.11). `havers release merge` done: `main` = `Release v0.2.1`, tag `v0.2.1` (local). Branches
  b0.2.0 and b0.2.1 deleted.
- **To publish (owner, from `jehaverlack` in `~/ai/Code/rcs-lnx-ad-tools`):**
  `tools/publish.sh --dry-run 0.2.1`, then `tools/publish.sh 0.2.1`. Then `havers newvers` here.
- After installing: `lat init --upgrade` converts your config to the AD_CONFIG layout (the old
  one keeps working); then set `AD_CONFIG.ad_base_ou` and add `base_ous`.

## State (2026-12-09): b0.2.0, output formats, bases, sub-OUs (LAT-031–036)

- **Owner (2026-12-09)** asked for six things: show users and groups as DNs, JSON or readable
  trees; `lat group -e` (effective members) and `-d`; JSON/DN output for `lat tree`; consistent
  options across modes; `ad_base_ou` plus a `base_ous` list replacing `group_base_ou`; sub-OU
  queries (`lat tree "Data Services"`). All are implemented on b0.2.0, with tests
  (63, all passing locally; ldapsearch is installed here now). **Not built yet**: the owner
  tries it first (from the checkout: `~/Code/rcs-lnx-ad-tools/bin/lat ...`).
- The owner's choices: `-o json|text` **and** `-j/-t/-d`; keys `ad_base_ou` + `base_ous`; named
  groups searched under `ad_base_ou`; `-e` uses a recursive walk.
- The owner's existing config keeps working (`group_base_ou` = default base = AD base). To use
  the new scope: `lat init --upgrade`, then set `AD_CONFIG.ad_base_ou` and add `base_ous`.
- **Owner follow-up (2026-12-09):** per-command default formats in the config (`OUTPUT`), an
  `AD_CONFIG` section instead of repeating settings per profile, `lat bases`, and selection by
  `-b N` or `$LAT_BASE`. Done (67 tests). The owner's config: `lat init --upgrade` converts it.
- **Second follow-up (2026-12-09):** `tree` is a format of its own, not `text`. Formats are now
  json, tree (-T), text (-t), ldif (--ldif), csv (--csv); `OUTPUT.tree` defaults to `tree`.
  LAT-015 (CSV) moved to Review. 68 tests.
- New backlog card LAT-037: groups with more than 1500 members show none (`member;range=`).
  This bug predates 0.2.0.

**Next**

1. Owner: try 0.2.0 against production (`lat user <you> -t`, `lat group <group> -e`,
   `lat tree "Data Services"`), and confirm the scope.
2. Then: `tools/build.sh` → `tools/package.sh rpm` → `tools/rpm-check.sh` (and deb) →
   `havers release merge` → the owner publishes.

## State (2026-12-04): b0.1.11, `lat -h` shows -y/-q and reads in columns (LAT-030)

- **Owner (2026-12-04):** `-y` and `-q` weren't in `lat -h`, and its closing notes were hard to
  read. Committed on b0.1.11; not built yet (owner confirms scope before builds).

## State (2026-12-04, published): v0.1.10 published

- **v0.1.10 is on GitHub Releases** (RPM + .deb), published by the owner from the
  `jehaverlack` account with `tools/publish.sh 0.1.10`. Tags v0.1.5, v0.1.7, v0.1.8, v0.1.10
  are on origin; v0.1.7 and v0.1.8 were already there. 0.1.9 is never published.
- LAT-021 → Review (left: a `dnf install <release URL>` from a clean EL10 host). LAT-029 in
  Review for the owner. b0.1.9 deleted (merged via b0.1.10).
- **To publish next time:** here, through `havers release merge`; then the owner, from
  `jehaverlack` in `~/ai/Code/rcs-lnx-ad-tools`: `tools/publish.sh --dry-run X.Y.Z`,
  `tools/publish.sh X.Y.Z`.

**Next (owner)**

1. LAT-009 (production AD test), including a real `lat group ... add` to see the LDIF review.
2. Delete `backup/pre-squash-*`, then `git reflog expire --expire=now --all && git gc --prune=now`.
3. Try the .deb on a real Ubuntu host (LAT-016); `dnf install` the release URL (LAT-021).

## State (2026-12-04, v0.1.10 work): v0.1.10 on b0.1.10, LDIF review for changes; init fills READ_WRITE

- **Owner (2026-12-04):** every RW change shows its LDIF for review, then asks `[Y/n]`; `-q`
  hides the LDIF, `-y` approves without asking (LAT-029). `lat init` writes `READ_WRITE` in
  full (same settings as `READ_ONLY`, never its credential file); a different RW account or
  RO-only setup is a hand edit. A bare account name (`jdoe-admin`) is acceptable: no check.
- A first take (opt-in `-l/--ldif`, `[y/N]`) was committed on b0.1.9, then reworked to this
  scope after the owner reviewed it. 0.1.9 had already been built from that draft, so the
  version guard required 0.1.10, which carries the changes; 0.1.9 is never published.
- `havers newvers` off `main`'s successor asks `New version [X.Y.Z]:` on the terminal; run it
  with `</dev/null` (takes the default) when there is no terminal, or it waits silently.
- This account (`jehaverlack-ai`) has no GitHub access; the owner publishes from the
  `jehaverlack` account (gh signed in), which sees this repo at `~/ai/Code/rcs-lnx-ad-tools` (sshfs).
- Publishing is unchanged: release the newest version locally, then the owner runs
  `tools/publish.sh`.

## State (2026-12-04, earlier): v0.1.8 on b0.1.8, clearer error for root; v0.1.7 not yet pushed

- **Owner (2026-12-04):** fix the message root gets (LAT-028). Root has no `~/.rcs/lat` config
  and `lat init` refuses root, yet the error told root to run `lat init`. Now, as root, it says
  to run lat as your own user, or to pass `-c FILE` / `$LAT_CONFIG`. README notes it.
- Also: 0.1.5's changelog entry no longer calls itself the first published release; stale
  handoff rows fixed.
- Publishing is unchanged: v0.1.7 is released locally and waits for the owner's push (below).
  If 0.1.8 is released first, publish 0.1.8 instead (same commands with 0.1.8).

## State (2026-12-04, later): v0.1.7 adds a .deb; ready to publish, awaiting the owner's push

- **Owner (2026-12-04):** "publish a deb package too", and approved the sanitized history:
  "push to origin when ready". This account can't push (GitHub: `Permission denied
  (publickey)`; no gh), so the owner publishes.
- **v0.1.6–0.1.7** (LAT-016, LAT-027): `tools/package.sh deb` builds `rcs-lnx-ad-tools_X.Y.Z-1_all.deb`
  with ar/tar/gzip; `tools/deb-check.sh` install-tests it on Ubuntu 24.04. `tools/publish.sh`
  attaches RPM + .deb. README has apt install commands. rpm-check's upgrade test fixed. 0.1.6
  was packaged, then deb-check needed a fix (Ubuntu image skips /usr/share/doc), so 0.1.7;
  0.1.6 is never tagged or published.
- `main`: Initial commit → lat 0.1.5 → Release v0.1.5 → (0.1.6, 0.1.7) → Release v0.1.7. Tags
  `v0.1.5`, `v0.1.7`. v0.1.7 is the first GitHub Release; v0.1.5 is pushed as a tag only.
- Run rpm-check and deb-check one after the other, not in parallel (both relabel tests/).

**Next (owner)**

1. ~~Publish v0.1.7~~: done; v0.1.10 published instead (see the latest state).
2. Delete `backup/pre-squash-*`, then `git reflog expire --expire=now --all && git gc --prune=now`.
3. LAT-009 (production AD test); try the .deb on a real Ubuntu host (LAT-016).

## State (2026-12-04): v0.1.5, site-neutral repository with a fresh history; awaiting the owner

**Owner (2026-12-04):** "sanitize git and repo contents; ok to abandon the entire git log
history", to generalize lat for other sites (LAT-026).

| Item | State |
| --- | --- |
| History | `main` = GitHub's `Initial commit` (74125c1, already upstream) → `lat 0.1.5` → `Release v0.1.5` merge, tag `v0.1.5`. Publishing is a fast-forward, no force push |
| Old history | 0.1.0–0.1.4 commits and the local `v0.1.3` tag dropped (never pushed). Kept locally only on `backup/pre-squash-main` and `backup/pre-squash-b0.1.4` until the owner says to delete them |
| Content | No real server, domain or base DN in any tracked file or reachable commit; examples use `example.edu`. Kept: publisher identity (GitHub org, copyright, author, LICENSE) and the predecessor name `rcs-ua-ad-tools` (legacy config migration) |
| Site templates | Local and gitignored: `conf/config.json.<site>`. Install one as `/etc/rcs/lat/config.json.template` so `lat init` offers its values |
| `build/` | 0.1.5 tarball + RPM (built from `b896cc3`, the tree tagged `v0.1.5`); the unpublished 0.1.4 RPM (gitignored) |
| Checks | 50 tests pass; rpm-check fresh install passed (the upgrade-test fix came in 0.1.6, LAT-027) |

**What lat is** (unchanged since 0.1.4): one command with modes init, config, auth, user, group,
computer, ou, tree. The packaged template is empty; `lat init` asks for server, bases and
account, and how to get the password; `eval "$(lat auth)"` keeps it for a shell session.
Details: `docs/CHANGELOG.md`, [`NOTES.md`](NOTES.md).

**Waiting on the owner (next steps)**

1. Review the sanitized tree and history (LAT-026), then publish `main` and tag `v0.1.5` from an
   account with GitHub access: `tools/publish.sh` (LAT-021). This account has no SSH key or gh.
2. After the push, delete `backup/pre-squash-*` and run `git reflog expire --expire=now --all &&
   git gc --prune=now` so no old object stays in this clone.
3. LAT-009: test against a production AD (interactive `lat init`, `eval "$(lat auth)"`, a group
   change).
4. Review cards LAT-017, 018, 020, 023, 024; LAT-025: pick a dnf repo host.

## Open questions

- Does the production AD accept GSSAPI binds from these hosts (LAT-014)?
