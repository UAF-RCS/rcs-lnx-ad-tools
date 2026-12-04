#!/usr/bin/env bash
# Install-test the .deb as root inside throwaway Ubuntu containers (rootless podman; no sudo on
# the host). Run it alone: rpm-check and deb-check relabel tests/ for their containers. Usage: tools/deb-check.sh [VERSION]   (default: metadata.json's)
# LAT_DEB_IMAGE picks the image (default docker.io/library/ubuntu:24.04).
#
# Scenarios:
#   fresh    apt install (pulls python3 and ldap-utils); dpkg --verify; lat --version; the
#            conffile template (no site settings); 'lat init' as a regular user and refused for
#            root; then the whole test suite, as a regular user, against /usr/bin/lat and the
#            real ldapsearch/ldapmodify (tests/mock_ldap.py serves a synthetic directory);
#            apt remove keeps the user's ~/.rcs/lat.
#   upgrade  PREVIOUS (default: the newest older .deb in build/, if any), with an edited site
#            template and a user's 'lat init' under it, then this version: the edit is kept,
#            lat reports the new version and still finds the user's config.
set -euo pipefail
cd "$(dirname "$0")/.."

IMAGE=${LAT_DEB_IMAGE:-docker.io/library/ubuntu:24.04}
VERSION=${1:-$(jq -er '.METADATA.version' metadata.json)}
PKG=$(jq -er '.package' conf/build.json)
RELEASE=$(jq -er '.formats.deb.release' conf/build.json)
DEB="build/${PKG}_$VERSION-${RELEASE}_all.deb"
[[ -f "$DEB" ]] || { echo "✘ no $(basename "$DEB") in build/; run tools/package.sh deb" >&2; exit 1; }
PREVIOUS=${PREVIOUS:-$(find build -maxdepth 1 -name "${PKG}_*_all.deb" ! -name "${PKG}_$VERSION-*" -printf '%f\n' | sort -V | tail -n1)}

FAILED=0
pass() { echo "  ✔ $*"; }
fail() { echo "  ✘ $*"; FAILED=1; }
check() { local what=$1; shift; if "$@"; then pass "$what"; else fail "$what"; fi; }

NAME=""
cleanup() { [[ -n "$NAME" ]] && podman rm -f "$NAME" >/dev/null 2>&1 || true; }
trap cleanup EXIT

start() { # a fresh container with build/ and tests/ mounted read-only, and a user 'tester'
    cleanup
    NAME="lat-deb-check-$1-$$"
    podman run -d --name "$NAME" -v "$PWD/build:/debs:ro,Z" -v "$PWD/tests:/src-tests:ro,Z" \
        "$IMAGE" sleep infinity >/dev/null
    run 'useradd -m tester && mkdir /tests && cp -r /src-tests/. /tests/ && chown -R tester /tests'
    # Ubuntu's container images skip /usr/share/doc (dpkg path-exclude); full systems don't.
    run 'rm -f /etc/dpkg/dpkg.cfg.d/excludes'
    run 'export DEBIAN_FRONTEND=noninteractive; apt-get -qq update >/dev/null'
}
run() { podman exec "$NAME" bash -c "$*"; }
as_tester() { podman exec -u tester -w /home/tester "$NAME" bash -c "$*"; }
install() { # apt resolves the dependencies; a site-edited conffile is kept (--force-confold)
    run "export DEBIAN_FRONTEND=noninteractive; apt-get -qq -y -o Dpkg::Options::=--force-confold install /debs/$1 >/dev/null 2>&1 \
        || apt-get -y -o Dpkg::Options::=--force-confold install /debs/$1"
}
INIT_OPTS="--uri ldaps://dc.example.edu --user-base DC=example,DC=edu --bind-dn tester-admin@example.edu"

echo "==> fresh install of $(basename "$DEB") on $IMAGE"
start fresh
install "$(basename "$DEB")"
check "dpkg --verify clean" run "[[ -z \"\$(dpkg --verify $PKG)\" ]]"
check "lat --version is $VERSION" run "[[ \"\$(lat --version)\" == 'lat $VERSION ($PKG)' ]]"
check "depends on python3 and ldap-utils (installed)" run "dpkg -s python3 ldap-utils >/dev/null"
check "template is a conffile" run "dpkg-query -W -f='\${Conffiles}' $PKG | grep -q '^ /etc/rcs/lat/config.json.template '"
check "template holds no site settings" run "! grep -Eiq 'alaska|uaf|dc=|ldaps://|@' /etc/rcs/lat/config.json.template"
check "docs and copyright installed" run "[[ -f /usr/share/doc/$PKG/copyright && -f /usr/share/doc/$PKG/README.md ]]"
check "lat init refuses root" run "! lat init $INIT_OPTS 2>/dev/null"
check "lat init without a terminal needs the settings" as_tester "! lat init 2>/dev/null"
check "lat init as a user" as_tester "lat init $INIT_OPTS >/dev/null"
check "app home ~/.rcs/lat: conf/config.json 0600; home, conf, logs 0700" as_tester \
    "[[ \$(stat -c %a ~/.rcs/lat/conf/config.json) == 600 && \$(stat -c %a ~/.rcs/lat ~/.rcs/lat/conf ~/.rcs/lat/logs | sort -u) == 700 ]]"
check "lat init --password-file: conf/secret.pass 0600, used by both profiles" as_tester \
    "printf 'pw\\n' | lat init --force $INIT_OPTS --password-file >/dev/null && [[ \$(stat -c %a ~/.rcs/lat/conf/secret.pass) == 600 ]] && [[ \$(lat config | grep -c '\"credential_file\": \"/home/tester/.rcs/lat/conf/secret.pass\"') == 2 ]]"
check "lat config" as_tester "lat config >/dev/null"
echo "  … test suite against /usr/bin/lat"
if as_tester "set -o pipefail; LAT_BIN=/usr/bin/lat python3 -m unittest discover -s /tests 2>&1 | tail -n 4"; then
    pass "test suite"
else
    fail "test suite"
fi
check "apt remove keeps the user's ~/.rcs/lat" run \
    "DEBIAN_FRONTEND=noninteractive apt-get -qq -y remove $PKG >/dev/null 2>&1 && ! command -v lat >/dev/null && [[ -f /home/tester/.rcs/lat/conf/config.json ]]"

if [[ -n "$PREVIOUS" ]]; then
    echo "==> upgrade from $PREVIOUS"
    start upgrade
    install "$PREVIOUS"
    run "sed -i 's/\"nettimeout\": 10/\"nettimeout\": 42/' /etc/rcs/lat/config.json.template"
    check "previous version: lat init as a user" as_tester "lat init $INIT_OPTS >/dev/null"
    install "$(basename "$DEB")"
    check "upgraded to $VERSION" run "[[ \"\$(dpkg-query -W -f='\${Version}' $PKG)\" == '$VERSION-$RELEASE' ]]"
    check "lat --version is $VERSION" run "[[ \"\$(lat --version)\" == 'lat $VERSION ($PKG)' ]]"
    check "site template edit kept" run "grep -q '\"nettimeout\": 42' /etc/rcs/lat/config.json.template"
    check "previous version's config still found" as_tester "lat config >/dev/null 2>&1"
else
    echo "==> upgrade: no older .deb in build/; skipped"
fi

if [[ "$FAILED" -ne 0 ]]; then
    echo "✘ deb-check failed"
    exit 1
fi
echo "✔ deb-check passed for $(basename "$DEB")"
