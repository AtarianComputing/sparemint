#!/bin/bash
# Upload the source rpms spm-repo.sh collected in SRC to the GitHub release
# "source-rpms". Older versions stay there, so earlier packages keep their
# sources. Only new or changed ones are uploaded (compared with the
# release's SRPMINDEX, which is written last).
# Usage: build/spm-publish-src.sh SRC      (needs gh with write access;
#        SPM_DRY_RUN=1 only lists what would be uploaded)
set -euo pipefail
SRC=${1:?usage: spm-publish-src.sh SRC}
R=${GITHUB_REPOSITORY:-AtarianComputing/sparemint}
TAG=source-rpms
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
touch "$T/old"
if gh release view $TAG -R "$R" --json assets -q '.assets[].name' > "$T/assets" 2>"$T/err"; then
	if grep -qx SRPMINDEX "$T/assets"; then
		gh release download $TAG -R "$R" -p SRPMINDEX -O "$T/old" --clobber
	fi
elif grep -qi 'not found' "$T/err"; then
	[ -n "${SPM_DRY_RUN:-}" ] || gh release create $TAG -R "$R" --latest=false --title "Source RPMs" \
		--notes "Source rpms of the packages on https://atariancomputing.github.io/sparemint/ : original source code, patches and spec file. Uploaded by the package build."
else
	cat "$T/err" >&2; exit 1
fi
n=0
while read -r f sum; do
	old=$(awk -v f="$f" '$1 == f { print $2 }' "$T/old")
	[ "$old" = "$sum" ] && continue
	[ -n "$old" ] && echo "::warning::$f: contents changed, but not the release number (rpm won't offer it as an update)"
	n=$((n + 1))
	if [ -n "${SPM_DRY_RUN:-}" ]; then echo "would upload $f"; continue; fi
	gh release upload $TAG -R "$R" --clobber "$SRC/$f" < /dev/null
done < "$SRC/SRPMINDEX"
echo "source rpms: $n new or changed of $(wc -l < "$SRC/SRPMINDEX")"
[ -n "${SPM_DRY_RUN:-}" ] && exit 0
# keep the entries of older versions
awk 'NR == FNR { new[$1] = 1; print; next } !($1 in new)' "$SRC/SRPMINDEX" "$T/old" | sort > "$T/SRPMINDEX"
gh release upload $TAG -R "$R" --clobber "$T/SRPMINDEX"
