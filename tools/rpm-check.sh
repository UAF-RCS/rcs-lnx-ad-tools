#!/usr/bin/env bash
# Install-test the RPM as root inside throwaway Rocky Linux 10 containers (rootless podman; no
# sudo on the host). Usage: tools/rpm-check.sh [VERSION]   (default: metadata.json's)
#
# Scenarios:
#   fresh    install (dnf pulls python3 and openldap-clients); rpm -V; lat --version; the
#            template (no site settings); 'lat init' as a regular user (0600 file, account
#            set, conf/secret.pass with --password-file) and refused
#            for root; then the whole test suite, as a regular user, against /usr/bin/lat and
#            the real ldapsearch/ldapmodify (tests/mock_ldap.py serves a synthetic directory).
#   upgrade  PREVIOUS (default: the newest older RPM in build/, if any), with an edited site
#            template and a user's 'lat init' under it, then this version: the edit is kept,
#            lat reports the new version, still finds the user's config (from 0.1.0's
#            ~/.rcs/lat/config.json, with a note), and 'lat init --migrate' moves it into
#            ~/.rcs/lat/conf/.
set -euo pipefail
cd "$(dirname "$0")/.."

IMAGE=${LAT_CHECK_IMAGE:-docker.io/rockylinux/rockylinux:10-ubi-init}
VERSION=${1:-$(jq -er '.METADATA.version' metadata.json)}
PKG=$(jq -er '.package' conf/build.json)
RELEASE=$(jq -er '.formats.rpm.release' conf/build.json)
RPM=$(find build -maxdepth 1 -name "$PKG-$VERSION-$RELEASE.*.noarch.rpm" -print -quit)
[[ -n "$RPM" ]] || { echo "✘ no $PKG-$VERSION-$RELEASE RPM in build/; run tools/package.sh rpm" >&2; exit 1; }
PREVIOUS=${PREVIOUS:-$(find build -maxdepth 1 -name "$PKG-*.noarch.rpm" ! -name "$PKG-$VERSION-*" -printf '%f\n' | sort -V | tail -n1)}

FAILED=0
pass() { echo "  ✔ $*"; }
fail() { echo "  ✘ $*"; FAILED=1; }
check() { local what=$1; shift; if "$@"; then pass "$what"; else fail "$what"; fi; }

NAME=""
cleanup() { [[ -n "$NAME" ]] && podman rm -f "$NAME" >/dev/null 2>&1 || true; }
trap cleanup EXIT

start() { # a fresh container with build/ and tests/ mounted read-only, and a user 'tester'
    cleanup
    NAME="lat-rpm-check-$1-$$"
    podman run -d --name "$NAME" -v "$PWD/build:/rpms:ro,Z" -v "$PWD/tests:/src-tests:ro,Z" \
        "$IMAGE" sleep infinity >/dev/null
    run 'useradd -m tester && mkdir /tests && cp -r /src-tests/. /tests/ && chown -R tester /tests'
}
run() { podman exec "$NAME" bash -c "$*"; }
as_tester() { podman exec -u tester -w /home/tester "$NAME" bash -c "$*"; }
install() { run "dnf -q -y install /rpms/$1 >/dev/null 2>&1 || dnf -y install /rpms/$1"; }

echo "==> fresh install of $(basename "$RPM")"
start fresh
install "$(basename "$RPM")"
check "rpm -V clean" run "rpm -V $PKG"
check "lat --version is $VERSION" run "[[ \"\$(lat --version)\" == 'lat $VERSION ($PKG)' ]]"
check "requires python3 and openldap-clients" run "rpm -q python3 openldap-clients >/dev/null"
check "template installed as config(noreplace)" run "rpm -qc $PKG | grep -qx /etc/rcs/lat/config.json.template"
INIT_OPTS="--uri ldaps://dc.example.edu --user-base DC=example,DC=edu --bind-dn tester-admin@example.edu"
check "template holds no site settings" run "! grep -Eiq 'alaska|uaf|dc=|ldaps://|@' /etc/rcs/lat/config.json.template"
check "lat init refuses root" run "! lat init $INIT_OPTS 2>/dev/null"
check "lat init without a terminal needs the settings" as_tester "! lat init 2>/dev/null"
check "lat init as a user" as_tester "lat init $INIT_OPTS >/dev/null"
check "app home ~/.rcs/lat: conf/config.json 0600; home, conf, logs 0700" as_tester \
    "[[ \$(stat -c %a ~/.rcs/lat/conf/config.json) == 600 && \$(stat -c %a ~/.rcs/lat ~/.rcs/lat/conf ~/.rcs/lat/logs | sort -u) == 700 ]]"
check "READ_ONLY and READ_WRITE bind as the admin" as_tester \
    "python3 -c 'import json,os; c=json.load(open(os.path.expanduser(\"~/.rcs/lat/conf/config.json\"))); assert c[\"READ_ONLY\"][\"bind_dn\"] == c[\"READ_WRITE\"][\"bind_dn\"] == \"tester-admin@example.edu\"'"
check "lat init --password-file: conf/secret.pass 0600, used by both profiles" as_tester \
    "printf 'pw\\n' | lat init --force $INIT_OPTS --password-file >/dev/null && [[ \$(stat -c %a ~/.rcs/lat/conf/secret.pass) == 600 ]] && [[ \$(lat config | grep -c '\"credential_file\": \"/home/tester/.rcs/lat/conf/secret.pass\"') == 2 ]]"
check "lat config" as_tester "lat config >/dev/null"
echo "  … test suite against /usr/bin/lat"
if as_tester "set -o pipefail; LAT_BIN=/usr/bin/lat python3 -m unittest discover -s /tests 2>&1 | tail -n 4"; then
    pass "test suite"
else
    fail "test suite"
fi

if [[ -n "$PREVIOUS" ]]; then
    echo "==> upgrade from $PREVIOUS"
    start upgrade
    install "$PREVIOUS"
    run "sed -i 's/\"nettimeout\": 10/\"nettimeout\": 42/' /etc/rcs/lat/config.json.template"
    # From 0.1.4 on the template is empty and init needs the settings; older versions take
    # --admin-user only.
    check "previous version: lat init as a user" as_tester \
        "lat init $INIT_OPTS >/dev/null 2>&1 || lat init --admin-user tester-admin >/dev/null"
    OLD_LAYOUT=0
    as_tester "[[ -f ~/.rcs/lat/config.json && ! -f ~/.rcs/lat/conf/config.json ]]" && OLD_LAYOUT=1
    install "$(basename "$RPM")"
    check "upgraded to $VERSION" run "[[ \"\$(rpm -q --qf '%{VERSION}' $PKG)\" == '$VERSION' ]]"
    check "lat --version is $VERSION" run "[[ \"\$(lat --version)\" == 'lat $VERSION ($PKG)' ]]"
    check "site template edit kept" run "grep -q '\"nettimeout\": 42' /etc/rcs/lat/config.json.template"
    check "previous version's config still found" as_tester "lat config >/dev/null 2>&1"
    if [[ "$OLD_LAYOUT" -eq 1 ]]; then
        check "legacy note points at lat init --migrate" as_tester "lat config 2>&1 >/dev/null | grep -q 'lat init --migrate'"
        check "lat init --migrate" as_tester "lat init --migrate >/dev/null && [[ \$(stat -c %a ~/.rcs/lat/conf/config.json) == 600 ]]"
        check "migrated config used, admin kept" as_tester \
            "lat config | grep -q '\"config_file\": \"/home/tester/.rcs/lat/conf/config.json\"' && grep -q tester-admin ~/.rcs/lat/conf/config.json"
    fi
else
    echo "==> upgrade: no older RPM in build/; skipped"
fi

if [[ "$FAILED" -ne 0 ]]; then
    echo "✘ rpm-check failed"
    exit 1
fi
echo "✔ rpm-check passed for $(basename "$RPM")"
