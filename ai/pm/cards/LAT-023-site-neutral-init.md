# LAT-023: Site-neutral template; lat init asks for settings and sets up the password

| Field | Value |
| --- | --- |
| **Status** | Review |
| **Priority** | P1 |
| **Release** | v0.1.4 |
| **Created** | 2026-12-04 |
| **Updated** | 2026-12-04 |

## Why

Owner (2026-12-04): the default template should hold no organizational information (DNS
domains, etc.). `lat init` saves `~/.rcs/lat/conf/config.json` and asks whether to prompt for
passwords or save one in `~/.rcs/lat/conf/secret.pass`, then asks for the password to save.

## What

- `conf/config.json.template`: every server, account and base empty. The site template it
  replaces is kept locally as `conf/config.json.<site>` (gitignored), usable as a site template.
- No built-in site defaults in `bin/lat` (`DEFAULT_URI`, `DEFAULT_USER_BASE` removed):
  `ldap_uri` required; `user_base_ou` required for `user` and group changes.
- `lat init` asks for server, user base, group base (default: user base) and account; template
  values are the defaults. Options `--uri --user-base --group-base --bind-dn`; without a
  terminal, missing settings are an error naming the options.
- Password choice: 1) ask when needed (default), 2) save in `conf/secret.pass` (0600, typed
  twice); the profiles binding as that account get `credential_file` = its absolute path.
  `--password-file` (stdin without a terminal) / `--prompt-password`.
- Site templates: `USERNAME-admin` placeholder and service accounts with their own
  `credential_file` still work.

## Acceptance criteria

- [x] Template has no site values (unit test + rpm-check grep)
- [x] Interactive init writes config and secret.pass (unit test with fake tty; manual pty run)
- [x] Non-interactive init with options; error without them
- [x] rpm-check covers init options and `--password-file`
- [ ] Owner tries `lat init` interactively against a production AD (with LAT-009)

## Notes

- From a checkout, `template_path()` now prefers the checkout's template: 0.1.2 is installed
  on the dev host and its site template was shadowing the checkout's in tests.
- Old (0.1.3 and earlier) configs keep working: they all set `ldap_uri` and `user_base_ou`.
