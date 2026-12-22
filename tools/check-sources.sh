#!/bin/bash
# check-sources.sh [NAME...]: can every source archive be downloaded?
#
#   WORK=~/atari-work tools/check-sources.sh          all packages
#   WORK=~/atari-work tools/check-sources.sh arj git  only these
#
# Starts with an empty SOURCES folder, like GitHub's first build of a package.
# A normal build, and spm-cleanbuild.sh, use archives that are already there,
# so they can't notice that one has no address. Downloads several hundred MB
# for the whole set; exit status 1 if anything is missing. Archives without a
# checksum yet are added to build/sources.sha256.
: "${WORK:?set WORK}"
REPO=$(cd "$(dirname "$0")/.." && pwd)
T=$WORK/check-sources
exec 9> "$WORK/check-sources.lock"; flock -n 9 || { echo "already running"; exit 1; }
rm -rf "$T"; mkdir -p "$T/src"
ln -s "$WORK/cross-spm" "$T/cross-spm"
ln -s "$WORK/hosttools" "$T/hosttools"
ln -s "$(readlink -f "${RPMINT:-$WORK/src/rpmint}")" "$T/src/rpmint"
[ $# -gt 0 ] || set -- $(bash "$REPO/build/spm-buildall.sh" --list | tr ' ' '\n' | awk '!s[$0]++')
bad=
for n; do
	WORK=$T SPM_FETCH_ONLY=1 bash "$REPO/build/spm-rpmbuild.sh" "$n" 020 > "$T/log" 2>&1 ||
		{ bad="$bad $n"; echo "== $n"; tail -3 "$T/log"; }
done
for f in "$T"/spm-build/SOURCES/*; do
	[ -f "$f" ] && [ ! -L "$f" ] || continue
	grep -q "  ${f##*/}$" "$REPO/build/sources.sha256" 2>/dev/null && continue
	(cd "${f%/*}" && sha256sum "${f##*/}") >> "$REPO/build/sources.sha256"; echo "checksum added: ${f##*/}"
done
echo "$# packages checked, $(du -shL "$T/spm-build/SOURCES" --exclude=patches | cut -f1) downloaded; missing:${bad:- none}"
rm -rf "$T"
[ -z "$bad" ]
