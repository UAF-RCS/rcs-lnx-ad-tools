#!/usr/bin/env bash
# Publish a released version to GitHub (origin): push main and the vX.Y.Z tag, then create the
# GitHub Release with the RPM and the .deb attached. Usage: tools/publish.sh [--dry-run] [VERSION]
#
# Run after `havers release merge`, on a host with push access to origin and the gh CLI signed in
# (gh auth login). It always writes build/release-notes-vX.Y.Z.md first, so the release can also
# be created by hand in the web UI (Releases > Draft a new release > tag vX.Y.Z > attach the packages).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

DRY=0
[[ "${1:-}" == --dry-run ]] && { DRY=1; shift; }
fail() { echo "✘ $*" >&2; exit 1; }

PKG=$(jq -er '.package' conf/build.json)
RELEASE=$(jq -er '.formats.rpm.release' conf/build.json)
VERSION=${1:-$(git show main:metadata.json | jq -er '.METADATA.version')}
TAG="v$VERSION"
RPM="build/$PKG-$VERSION-$RELEASE.el10.noarch.rpm"
DEB_RELEASE=$(jq -er '.formats.deb.release' conf/build.json)
DEB="build/${PKG}_$VERSION-${DEB_RELEASE}_all.deb"
REPO_URL=$(git remote get-url origin)

git rev-parse -q --verify "refs/tags/$TAG" >/dev/null || fail "no tag $TAG; run havers release merge first"
[[ "$(git rev-parse "$TAG^{commit}")" == "$(git rev-parse main)" ]] || fail "$TAG is not main's tip"
# Every package must have been built from the tagged source (same git tree) and match its record.
PACKAGES=("$RPM")
if jq -e '.formats.deb.enabled == true' conf/build.json >/dev/null; then PACKAGES+=("$DEB"); fi
for P in "${PACKAGES[@]}"; do
    [[ -f "$P" && -f "$P.json" ]] || fail "missing $P; build and package $VERSION first"
    REVISION=$(jq -er '.source_revision' "$P.json")
    [[ "$(git rev-parse "$REVISION^{tree}")" == "$(git rev-parse "$TAG^{tree}")" ]] \
        || fail "$P was built from ${REVISION:0:7}, not from $TAG's source"
    [[ "$(sha256sum "$P" | cut -d' ' -f1)" == "$(jq -er '.sha256' "$P.json")" ]] \
        || fail "$P does not match its build record"
done

NOTES="build/release-notes-$TAG.md"
{
    jq -r --arg v "$VERSION" 'first(.releases[] | select(.version == $v)) | (.summary + "\n\n" + .notes)' changelog.json
    echo
    echo "## Install"
    echo
    BASE="https://github.com/UAF-RCS/rcs-lnx-ad-tools/releases/download/$TAG"
    echo "EL10 (RHEL, Rocky, Alma):"
    echo
    echo '```sh'
    echo "sudo dnf install $BASE/$(basename "$RPM")"
    echo "lat init"
    echo '```'
    if [[ " ${PACKAGES[*]} " == *" $DEB "* ]]; then
        echo
        echo "Debian / Ubuntu:"
        echo
        echo '```sh'
        echo "curl -LO $BASE/$(basename "$DEB")"
        echo "sudo apt install ./$(basename "$DEB")"
        echo "lat init"
        echo '```'
    fi
    echo
    echo "sha256:"
    echo
    for P in "${PACKAGES[@]}"; do echo "- \`$(sha256sum "$P" | cut -d' ' -f1)\`  $(basename "$P")"; done
} > "$NOTES"
echo "✔ Wrote $NOTES"

TITLE="$TAG: $(jq -r --arg v "$VERSION" 'first(.releases[] | select(.version == $v)) | .summary' changelog.json)"
run() { if [[ "$DRY" -eq 1 ]]; then echo "  (dry run) $*"; else "$@"; fi; }
echo "==> Publishing $TAG to $REPO_URL"
run havers release push
command -v gh >/dev/null 2>&1 || fail "gh not installed: create the release in the web UI with $NOTES and ${PACKAGES[*]}"
run gh release create "$TAG" "${PACKAGES[@]}" --title "$TITLE" --notes-file "$NOTES" --verify-tag
echo "✔ Published $TAG"
