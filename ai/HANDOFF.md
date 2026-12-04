# Handoff: rcs-lnx-ad-tools (lat)

| Attribute | Value |
| --- | --- |
| **Version** | 0.1.5 |
| **Date** | 2026-12-04 |

Where the project stands, so any session (human or agent) can resume. **Update this file at the
end of every working session** and commit it. Newest state at the top; `docs/CHANGELOG.md`, the
board ([`pm/BOARD.md`](pm/BOARD.md)) and git history hold the detail.

## State (2026-12-04): v0.1.5, site-neutral repository with a fresh history; awaiting the owner

**Owner (2026-12-04):** "sanitize git and repo contents; ok to abandon the entire git log
history", to generalize lat for other sites (LAT-026).

| Item | State |
| --- | --- |
| History | `main` = GitHub's `Initial commit` (74125c1, already upstream) → `lat 0.1.5` → `Release v0.1.5` merge, tag `v0.1.5`. Publishing is a fast-forward, no force push |
| Old history | 0.1.0–0.1.4 commits and the local `v0.1.3` tag dropped (never pushed). Kept locally only on `backup/pre-squash-main` and `backup/pre-squash-b0.1.4` until the owner says to delete them |
| Content | No real server, domain or base DN in any tracked file or reachable commit; examples use `example.edu`. Kept: publisher identity (GitHub org, copyright, author, LICENSE) and the predecessor name `rcs-ua-ad-tools` (legacy config migration) |
| Site templates | Local and gitignored: `conf/config.json.<site>`. Install one as `/etc/rcs/lat/config.json.template` so `lat init` offers its values |
| `build/` | 0.1.5 tarball + RPM; older unpublished 0.1.3/0.1.4 RPMs remain there (gitignored) |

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
