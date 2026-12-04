#!/usr/bin/env bash
# Package the staged tarball (tools/build.sh) per conf/build.json formats:
#   rpm  noarch RPM for EL10 (rpmbuild)
#   deb  Architecture: all .deb for Debian/Ubuntu, assembled with ar and tar (no dpkg needed)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
# Packaged files get standard modes (0644/0755) whatever the caller's umask.
umask 022

FORMAT="${1:?usage: tools/package.sh rpm|deb}"
fail() { echo "✘ $*" >&2; exit 1; }

jq -e --arg f "$FORMAT" '.formats[$f].enabled == true' conf/build.json >/dev/null \
    || fail "$FORMAT is not enabled in conf/build.json"
case "$FORMAT" in
    rpm) TOOLS="rpmbuild rpm2cpio cpio jq" ;;
    deb) TOOLS="ar tar gzip md5sum jq" ;;
    *) fail "unknown format $FORMAT" ;;
esac
for cmd in $TOOLS; do
    command -v "$cmd" >/dev/null 2>&1 || fail "$cmd not found (dnf install rpm-build cpio binutils jq)"
done

APP=$(jq -er '.app' conf/build.json)
PKG=$(jq -er '.package' conf/build.json)
RELEASE=$(jq -er --arg f "$FORMAT" '.formats[$f].release' conf/build.json)
REQUIRES=$(jq -er --arg f "$FORMAT" '.requires[$f] | join(", ")' conf/build.json)
VERSION=$(jq -er '.METADATA.version' metadata.json)
TITLE=$(jq -er '.METADATA.project' metadata.json)
DESCRIPTION=$(jq -er '.METADATA.description' metadata.json)
LICENSE=$(jq -er '.METADATA.license' metadata.json)
AUTHOR=$(jq -er '.METADATA.author' metadata.json)
AUTHOR_EMAIL=$(jq -er '.METADATA.author_email' metadata.json)
VENDOR=$(jq -er '[.METADATA.organization, .METADATA.institution, .METADATA.department] | join(", ")' metadata.json)
HOMEPAGE=$(jq -r '.METADATA.homepage // ""' metadata.json)
SUMMARY=$(jq -r --arg v "$VERSION" 'first(.releases[] | select(.version == $v) | .summary) // ""' changelog.json)

# A version already packaged or released from other source can't be packaged again.
source tools/lib/version-guard.sh
require_new_version "$PKG" "$VERSION" || exit 1

TARBALL="build/$PKG-$VERSION.tar.gz"
[[ -f "$TARBALL" && -f "$TARBALL.json" ]] || fail "missing $TARBALL; run tools/build.sh first"
EXPECTED=$(jq -er '.sha256' "$TARBALL.json")
LAT_SHA=$(jq -er '.lat_sha256' "$TARBALL.json")
REVISION=$(jq -er '.source_revision' "$TARBALL.json")
[[ "$(sha256sum "$TARBALL" | cut -d' ' -f1)" == "$EXPECTED" ]] || fail "$TARBALL does not match its build record"
[[ "$(git rev-parse HEAD)" == "$REVISION" && -z "$(git status --porcelain -- tools conf metadata.json changelog.json)" ]] \
    || fail "check out ${REVISION:0:7} with clean tools/, conf/ and metadata before packaging"

WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT

# record OUT: write OUT's build record and report it.
record() {
    jq -n --arg source_revision "$REVISION" --arg sha256 "$(sha256sum "$1" | cut -d' ' -f1)" \
        --arg tarball_sha256 "$EXPECTED" --arg lat_sha256 "$LAT_SHA" \
        '{source_revision: $source_revision, sha256: $sha256, tarball_sha256: $tarball_sha256,
          lat_sha256: $lat_sha256}' > "$1.json"
    echo "✔ Packaged $1"
}
# prune GLOB: build/ keeps this version's package and the newest older one, which the install
# checks upgrade from; earlier ones go. Released versions stay reproducible from their tags.
prune() {
    local older keep old
    older=$(find build -maxdepth 1 -name "$1" ! -name "*$VERSION-$RELEASE*" ! -name '*.json' -printf '%f\n' | sort -V)
    keep=$(tail -n1 <<< "$older")
    while read -r old; do
        if [[ -n "$old" && "$old" != "$keep" ]]; then
            rm -f "build/$old" "build/$old.json"
        fi
    done <<< "$older"
}

if [[ "$FORMAT" == deb ]]; then
    # Debian package: data.tar.gz (the files), control.tar.gz (metadata), in an ar archive.
    MTIME=$(git log -1 --format=%ct "$REVISION")
    tar -xzf "$TARBALL" -C "$WORK"
    SRC="$WORK/$PKG-$VERSION"
    ROOT="$WORK/root"
    DOC="$ROOT/usr/share/doc/$PKG"
    install -Dpm 0755 "$SRC/bin/$APP" "$ROOT/usr/bin/$APP"
    install -Dpm 0644 "$SRC/conf/config.json.template" "$ROOT/etc/rcs/lat/config.json.template"
    install -Dpm 0644 "$SRC/LICENSE" "$DOC/copyright"
    install -pm 0644 "$SRC/README.md" "$SRC/docs/CHANGELOG.md" "$SRC/docs/BUILD.md" "$DOC/"
    install -pm 0644 "$TARBALL.json" "$DOC/BUILD.json"
    find "$ROOT" -type d -exec chmod 0755 {} +

    CTRL="$WORK/control"
    mkdir -p "$CTRL"
    echo /etc/rcs/lat/config.json.template > "$CTRL/conffiles"
    (cd "$ROOT" && find . -type f ! -path ./etc/\* -printf '%P\n' | LC_ALL=C sort | xargs md5sum) > "$CTRL/md5sums"
    {
        echo "Package: $PKG"
        echo "Version: $VERSION-$RELEASE"
        echo "Architecture: all"
        echo "Maintainer: $AUTHOR <$AUTHOR_EMAIL>"
        echo "Installed-Size: $(du -sk --apparent-size "$ROOT" | cut -f1)"
        echo "Depends: $REQUIRES"
        echo "Section: admin"
        echo "Priority: optional"
        [[ -n "$HOMEPAGE" ]] && echo "Homepage: $HOMEPAGE"
        echo "Description: $TITLE ($APP)"
        echo " $DESCRIPTION"
        echo " ."
        echo " One command, $APP, with modes: init, config, auth, user, group, computer, ou"
        echo " and tree. Each user runs '$APP init' once; sites may edit"
        echo " /etc/rcs/lat/config.json.template to offer their defaults."
    } > "$CTRL/control"
    chmod 0644 "$CTRL"/*

    TARFLAGS=(--sort=name --owner=0 --group=0 --numeric-owner --mtime="@$MTIME")
    tar "${TARFLAGS[@]}" -C "$ROOT" -cf - . | gzip -9n > "$WORK/data.tar.gz"
    tar "${TARFLAGS[@]}" -C "$CTRL" -cf - . | gzip -9n > "$WORK/control.tar.gz"
    echo "2.0" > "$WORK/debian-binary"
    DEB="$WORK/${PKG}_$VERSION-${RELEASE}_all.deb"
    (cd "$WORK" && ar rcD "$DEB" debian-binary control.tar.gz data.tar.gz)

    PACKAGED=$(ar p "$DEB" data.tar.gz | tar -xzO "./usr/bin/$APP" | sha256sum | cut -d' ' -f1)
    [[ "$PACKAGED" == "$LAT_SHA" ]] || fail "packaged $APP in $(basename "$DEB") differs from the staged one"
    [[ "$(ar t "$DEB" | tr '\n' ' ')" == "debian-binary control.tar.gz data.tar.gz " ]] \
        || fail "$(basename "$DEB"): unexpected ar members"

    OUT="build/$(basename "$DEB")"
    install -m 0644 "$DEB" "$OUT"
    record "$OUT"
    prune "${PKG}_*_all.deb"
    exit 0
fi

mkdir -p "$WORK/SOURCES"
cp "$TARBALL" "$WORK/SOURCES/"
cp "$TARBALL.json" "$WORK/SOURCES/BUILD.json"

CHANGELOG_DATE=$(LC_ALL=C date -u '+%a %b %d %Y')
URL_LINE=""
[[ -n "$HOMEPAGE" ]] && URL_LINE="URL:            $HOMEPAGE"

cat > "$WORK/$PKG.spec" <<SPEC
# Generated by tools/package.sh from metadata.json, conf/build.json and changelog.json.
Name:           $PKG
Version:        $VERSION
Release:        $RELEASE%{?dist}
Summary:        $TITLE ($APP)
License:        $LICENSE
Vendor:         $VENDOR
Packager:       $AUTHOR <$AUTHOR_EMAIL>
$URL_LINE
BuildArch:      noarch
Source0:        %{name}-%{version}.tar.gz
Source1:        BUILD.json
Requires:       $REQUIRES

%description
$DESCRIPTION

One command, $APP, with modes: init, config, user, group (list, members, add, delete),
computer, ou and tree. Each user runs '$APP init' once to create ~/.rcs/lat/conf/config.json from
/etc/rcs/lat/config.json.template.

%prep
%setup -q
cp -p %{SOURCE1} .

%build

%install
install -Dpm 0755 bin/$APP %{buildroot}%{_bindir}/$APP
install -Dpm 0644 conf/config.json.template %{buildroot}%{_sysconfdir}/rcs/lat/config.json.template

%files
%license LICENSE
%doc README.md docs/CHANGELOG.md docs/BUILD.md BUILD.json
%{_bindir}/$APP
%dir %{_sysconfdir}/rcs
%dir %{_sysconfdir}/rcs/lat
# Sites may edit the template (base OUs, credential file); upgrades keep their edits.
%config(noreplace) %{_sysconfdir}/rcs/lat/config.json.template

%changelog
* $CHANGELOG_DATE $AUTHOR <$AUTHOR_EMAIL> - $VERSION-$RELEASE
- ${SUMMARY:-Release $VERSION}
SPEC

rpmbuild --quiet -bb --define "_topdir $WORK" --define "_sourcedir $WORK/SOURCES" \
    "$WORK/$PKG.spec" >/dev/null
RPM=$(find "$WORK/RPMS" -name "$PKG-$VERSION-$RELEASE*.noarch.rpm" -print -quit)
[[ -n "$RPM" ]] || fail "rpmbuild produced no package"

PACKAGED=$(rpm2cpio "$RPM" | cpio -i --quiet --to-stdout "./usr/bin/$APP" | sha256sum | cut -d' ' -f1)
[[ "$PACKAGED" == "$LAT_SHA" ]] || fail "packaged $APP in $(basename "$RPM") differs from the staged one"

OUT="build/$(basename "$RPM")"
install -m 0644 "$RPM" "$OUT"
cp "$WORK/$PKG.spec" "build/$PKG.spec"
record "$OUT"
prune "$PKG-*.rpm"
