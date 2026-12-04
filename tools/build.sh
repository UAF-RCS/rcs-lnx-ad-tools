#!/usr/bin/env bash
# Check, test and stage lat as build/<package>-<version>.tar.gz with a provenance record
# (source revision, sha256). The tarball is made from the committed tree, never the working tree,
# and is the RPM's Source0 (tools/package.sh).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
umask 022

fail() { echo "✘ $*" >&2; exit 1; }

APP=$(jq -er '.app' conf/build.json) || fail "failed to read .app from conf/build.json"
PKG=$(jq -er '.package' conf/build.json) || fail "failed to read .package from conf/build.json"
jq -e '.formats.tarball.enabled == true' conf/build.json >/dev/null \
    || fail "formats.tarball is not enabled in conf/build.json; nothing to build"
VERSION=$(jq -er '.METADATA.version' metadata.json)
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || fail "metadata.json version '$VERSION' is not X.Y.Z"

# Everything the package is made from must be committed, so the record names what was built.
[[ -z "$(git status --porcelain -- bin conf tools tests docs README.md LICENSE metadata.json changelog.json)" ]] \
    || fail 'commit source changes before building, so the build records its source revision'

# A version already built or released from other source can't be built again.
source tools/lib/version-guard.sh
require_new_version "$PKG" "$VERSION" || exit 1

echo "==> Checks"
for f in metadata.json changelog.json conf/build.json conf/config.json.template tests/fixtures/*.json; do
    jq empty "$f" || fail "$f is not valid JSON"
done
python3 - bin/lat tests/*.py <<'PY' || fail "Python syntax check failed"
import ast, sys
for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as f:
        ast.parse(f.read(), path)
PY
for f in tools/*.sh tools/lib/*.sh; do bash -n "$f" || fail "bash syntax error in $f"; done
if command -v shellcheck >/dev/null 2>&1; then
    shellcheck -S warning tools/*.sh tools/lib/*.sh
else
    echo "… shellcheck not installed; skipped"
fi
[[ "$(grep -c '@LAT_VERSION@' bin/lat)" == 1 ]] || fail "bin/lat must hold exactly one @LAT_VERSION@ placeholder"
# The README's install commands name this version's release asset (published by tools/publish.sh).
RELEASE=$(jq -er '.formats.rpm.release' conf/build.json)
RPM_NAME="$PKG-$VERSION-$RELEASE.el10.noarch.rpm"
grep -qF "releases/download/v$VERSION/$RPM_NAME" README.md \
    || fail "README.md install URL must be releases/download/v$VERSION/$RPM_NAME"
STALE=$(grep -oE "$PKG-[0-9]+\.[0-9]+\.[0-9]+-[0-9]+\.el10\.noarch\.rpm" README.md | grep -vxF "$RPM_NAME" || true)
[[ -z "$STALE" ]] || fail "README.md names another version's RPM: $(head -n1 <<< "$STALE")"
DEB_RELEASE=$(jq -er '.formats.deb.release' conf/build.json)
DEB_NAME="${PKG}_$VERSION-${DEB_RELEASE}_all.deb"
grep -qF "releases/download/v$VERSION/$DEB_NAME" README.md \
    || fail "README.md install URL must be releases/download/v$VERSION/$DEB_NAME"
STALE=$(grep -oE "${PKG}_[0-9]+\.[0-9]+\.[0-9]+-[0-9]+_all\.deb" README.md | grep -vxF "$DEB_NAME" || true)
[[ -z "$STALE" ]] || fail "README.md names another version's .deb: $(head -n1 <<< "$STALE")"

echo "==> Tests"
python3 -m unittest discover -s tests

echo "==> Staging $PKG-$VERSION"
REVISION=$(git rev-parse HEAD)
WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
DIR="$WORK/$PKG-$VERSION"
git archive --format=tar --prefix="$PKG-$VERSION/" "$REVISION" \
    bin/lat conf/config.json.template README.md LICENSE docs/CHANGELOG.md docs/BUILD.md \
    | tar -x -C "$WORK"
sed -i "s/@LAT_VERSION@/$VERSION/" "$DIR/bin/$APP"
grep -q "^VERSION = \"$VERSION\"$" "$DIR/bin/$APP" || fail "version stamp failed"
[[ "$(python3 "$DIR/bin/$APP" --version)" == "$APP $VERSION ($PKG)" ]] || fail "staged lat reports the wrong version"

mkdir -p build
OUT="build/$PKG-$VERSION.tar.gz"
# Reproducible: fixed order, owners and times (the commit's), and no gzip timestamp.
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime="@$(git log -1 --format=%ct "$REVISION")" \
    -C "$WORK" -cf - "$PKG-$VERSION" | gzip -n -9 > "$OUT"
# build/ holds the current version's tarball only; released versions rebuild from their tags.
find build -maxdepth 1 -name "$PKG-*.tar.gz*" ! -name "$PKG-$VERSION.tar.gz*" -delete

jq -n \
    --arg version "$VERSION" \
    --arg source_revision "$REVISION" \
    --arg sha256 "$(sha256sum "$OUT" | cut -d' ' -f1)" \
    --arg lat_sha256 "$(sha256sum "$DIR/bin/$APP" | cut -d' ' -f1)" \
    --arg python "$(python3 --version 2>&1)" \
    '{version: $version, source_revision: $source_revision, sha256: $sha256,
      lat_sha256: $lat_sha256, tested_with: $python}' > "$OUT.json"
echo "✔ Built $OUT (${REVISION:0:7})"
