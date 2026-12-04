# LAT-024: lat auth: keep the password for a shell session

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.1.4 |
| **Created** | 2026-12-04 |
| **Updated** | 2026-12-04 |

## Why

Owner (2026-12-04): users who choose to be prompted need a way to type the password once per
session: an "auth" mode that sets an environment variable for the current session.

## What

A program can't set its parent shell's environment, so `lat auth` prints
`export LAT_PASSWORD=<quoted>` for `eval "$(lat auth)"`. It reads the password with getpass
(/dev/tty), checks it with a bind (base search on the user base; 49 = refused, 32 is fine),
and refuses when stdout is a terminal. `--clear` prints `unset LAT_PASSWORD UAAD_PASSWORD`;
`--no-verify` skips the bind. Targets READ_WRITE's account when it has no credential_file,
else READ_ONLY's.

## Acceptance criteria

- [x] `eval "$(lat auth)"` exports the password exactly (spaces, `$`, `&`): integration test
- [x] Wrong password: exit 1, nothing printed on stdout
- [x] Documented in README (Passwords) and `lat --help`
- [ ] Owner tries it against a production AD

## Notes

- The variable is inherited by every child of the shell and readable by the user's own
  processes (/proc/PID/environ), not by other users. Documented.
- Possible follow-up: a `lat-auth` shell function shipped in /etc/profile.d (README shows one
  for ~/.bashrc).
