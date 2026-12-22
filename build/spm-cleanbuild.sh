#!/bin/bash
# Build the whole set from scratch, the way GitHub does: a fresh work folder,
# an untouched toolchain, freshly unpacked host tools and the pinned rpmint
# checkout. Libraries left in a long-used local sys-root can hide a missing
# dependency or a wrong build order; this build cannot see them.
#
#   WORK=~/atari-work build/spm-cleanbuild.sh [NAME...]
#
# Runs in $WORK/clean/work (deleted and recreated each time). The toolchain is
# built once per version of build/build-toolchain.sh and patches/mintlib (like
# GitHub's cache) and kept in $WORK/clean/toolchain-*. Source archives come
# from $WORK/spm-build/SOURCES and $WORK/thirdparty (hard links), so this does
# not check downloads: SPM_FETCH_ONLY=1 with an empty SOURCES does that.
# Afterwards: tools/check-order.py on the new logs, then tools/cmp-configure.py
# (configure results that differ from the local build) and the repository in
# $WORK/clean/site. Summary in $WORK/clean/summary.txt.
set -uo pipefail
: "${WORK:?set WORK}"
REPO=$(cd "$(dirname "$0")/.." && pwd)
C=$WORK/clean
CW=$C/work
mkdir -p "$C"
key=$(cat "$REPO/build/build-toolchain.sh" "$REPO"/patches/mintlib/* | sha256sum | cut -c1-12)
TC=$C/toolchain-$key
log() { echo "=== $* $(date +%T)"; }

rm -rf "$CW" "$C/site"
mkdir -p "$CW/spm-build"

# The toolchain is built at its final path ($CW/cross-spm), as on GitHub,
# and a copy is kept for later runs.
if [ ! -d "$TC" ]; then
	log "toolchain ($key)"
	rm -rf "$C/src" "$C/build-tc"          # fresh clones, as on GitHub
	PREFIX=$CW/cross-spm SRC=$C/src BLD=$C/build-tc "$REPO/build/build-toolchain.sh" \
		> "$C/toolchain.log" 2>&1 || { echo "toolchain failed: $C/toolchain.log"; exit 1; }
	rm -rf "$C"/toolchain-* "$C/build-tc"
	cp -a "$CW/cross-spm" "$TC"
else
	cp -a "$TC" "$CW/cross-spm"
fi

log "host tools"
WORK=$CW "$REPO/build/host-tools.sh" > "$C/host-tools.log" 2>&1 \
	|| { echo "host tools failed: $C/host-tools.log"; exit 1; }

# rpmint at the commit the workflow pins, unmodified
pin=$(sed -n 's/^ *RPMINT_COMMIT: *//p' "$REPO/.github/workflows/packages.yml")
L=$WORK/src/rpmint
if [ "$(git -C "$L" rev-parse HEAD 2>/dev/null)" = "$pin" ] && [ -z "$(git -C "$L" status --porcelain)" ]; then
	mkdir -p "$CW/src" && cp -a "$L" "$CW/src/rpmint"
else
	log "rpmint $pin"
	git init -q "$CW/src/rpmint" && git -C "$CW/src/rpmint" fetch -q --depth 1 \
		https://github.com/th-otto/rpmint.git "$pin" && git -C "$CW/src/rpmint" checkout -q FETCH_HEAD \
		|| { echo "rpmint checkout failed"; exit 1; }
fi

cp -al "$WORK/spm-build/SOURCES" "$CW/spm-build/SOURCES"
[ -d "$WORK/thirdparty" ] && cp -al "$WORK/thirdparty" "$CW/thirdparty"

log "packages"
WORK=$CW "$REPO/build/spm-buildall.sh" "$@" > "$C/buildall.log" 2>&1
failed=$(sed -n 's/^=== FAILED://p' "$C/buildall.log")
built=$(sed -n 's/^=== built://p' "$C/buildall.log" | wc -w)

{
	echo "clean build $(date '+%F %T'), $(git -C "$REPO" log --oneline -1)"
	echo "built: $built packages; failed:${failed:- none}"
	echo
	WORK=$CW python3 "$REPO/tools/check-order.py" "$CW/spm-build/logs"
	echo
	python3 "$REPO/tools/cmp-configure.py" "$CW/spm-build/logs" "$WORK/spm-build/logs"
	echo
	rm -f "$C/repo.ok"
	if [ -z "$failed" ]; then
		WORK=$CW "$REPO/build/spm-repo.sh" "$C/site" "$C/srpms" > "$C/repo.log" 2>&1 && touch "$C/repo.ok"
		tail -2 "$C/repo.log"
		[ -e "$C/repo.ok" ] || echo "site: FAILED ($C/repo.log)"
	fi
} > "$C/summary.txt" 2>&1
cat "$C/summary.txt"
[ -z "$failed" ] && [ -e "$C/repo.ok" ]
