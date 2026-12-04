# Sourced by tools/build.sh and tools/package.sh (from rcs-infosec-portal).
#
# Every distinct build carries a new version: a version is bound to the source it was first
# packaged or released from. Rebuilding that same source is fine (for example from its release
# tag); anything else must start a new version with `havers newvers`.
#
# Source is compared as git trees, not commits: `havers release merge` tags the merge commit on
# main, whose tree equals the branch tip the package was built from.

# require_new_version PACKAGE VERSION: fail unless VERSION is unused, or used by this exact tree.
require_new_version() {
    local pkg="$1" version="$2" here
    here=$(git rev-parse 'HEAD^{tree}')

    if git rev-parse -q --verify "refs/tags/v$version" >/dev/null; then
        if [[ "$(git rev-parse "v$version^{tree}")" != "$here" ]]; then
            echo "✘ v$version is already released from different source; start a new version: havers newvers" >&2
            return 1
        fi
    fi

    local record revision
    for record in build/"$pkg-$version"-*.rpm.json build/"$pkg-$version".tar.gz.json; do
        [[ -e "$record" ]] || continue
        revision=$(jq -er '.source_revision' "$record") || {
            echo "✘ unreadable build record $record" >&2
            return 1
        }
        if ! git cat-file -e "$revision^{tree}" 2>/dev/null \
            || [[ "$(git rev-parse "$revision^{tree}")" != "$here" ]]; then
            echo "✘ $version was already built from ${revision:0:7} ($(basename "$record" .json));" \
                "every new build needs a new version: havers newvers" >&2
            return 1
        fi
    done
}
