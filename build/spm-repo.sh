#!/bin/bash
# Assemble the SpareMiNT package repository (the GitHub Pages site):
#   SITE/index.html                        asks for the CPU (build/site-pages.py)
#   SITE/68020/                            the packages for the 68020-60 with FPU:
#      m68020/*.rpm, noarch/*.rpm,
#      SPMINDEX (tools/rpmtool.py index), index.html,
#      sparemint2-test-68020.tar.gz (build/test-archive.sh)
#   SITE/68000/                            the same without FPU (m68k/*.rpm)
#   SITE/logo.svg                          docs/logo/sparemint2.svg
#   SITE/toolchain-sources.txt             commits of mintlib, GCC etc.
#   SRC/*.src.rpm, SRC/SRPMINDEX           source rpms of all packages in SITE
# Usage: WORK=~/atari-work spm-repo.sh SITE [SRC]      (SRC: default SITE-src)
# The source rpms go to the GitHub release "source-rpms"
# (build/spm-publish-src.sh); every package must have one.
# Takes the target packages from $WORK/spm-build/RPMS (not the cross-mint*
# packages, which are for the build host) plus build/thirdparty.txt.
set -euo pipefail
: "${WORK:?set WORK}"
SITE=${1:?usage: spm-repo.sh SITE [SRC]}
SRC=${2:-$SITE-src}
SRCURL=https://github.com/AtarianComputing/sparemint/releases/download/source-rpms
REPO=$(cd "$(dirname "$0")/.." && pwd)
RPMS=$WORK/spm-build/RPMS
TP=$WORK/thirdparty
export RPMTOOL_BIN=${RPMTOOL_BIN:-$WORK/hosttools/root/usr/bin}
rm -rf "$SITE" "$SRC" && mkdir -p "$SITE/68020"/{m68020,noarch} "$SITE/68000"/{m68k,noarch} "$SRC" "$TP"
M=$SITE/68020 O=$SITE/68000
cp "$RPMS"/m68020/*.rpm "$M/m68020/"
cp "$REPO/docs/logo/sparemint2.svg" "$SITE/logo.svg"
for f in "$RPMS"/noarch/*.rpm; do
	case ${f##*/} in cross-*) ;; *) cp "$f" "$M/noarch/";; esac
done
# (the list may be empty: grep then fails)
{ grep -v '^#' "$REPO/build/thirdparty.txt" || :; } | while read -r f sum url; do
	[ -n "$f" ] || continue
	src=
	[ "$f" = src ] && { src=1; f=$sum; sum=${url%% *}; url=${url#* }; }
	[ -f "$TP/$f" ] || curl -fsSL --retry 2 -o "$TP/$f" "$url"
	echo "$sum  $TP/$f" | sha256sum -c --quiet
	[ -n "$src" ] && { cp "$TP/$f" "$SRC/"; continue; }
	python3 "$REPO/tools/rpmtool.py" repack "$TP/$f" "$M/m68020"
done
python3 "$REPO/tools/rpmtool.py" index "$M"
# the 68000 set, with the noarch packages it needs. It has its own index because
# the package names are the same
cp "$RPMS"/m68k/*.rpm "$O/m68k/"
for n in filesystem setup ca-certificates bzip2-doc; do cp "$M/noarch/$n"-[0-9]*.rpm "$O/noarch/"; done
python3 "$REPO/tools/rpmtool.py" index "$O"
# every package must be installable from its set, versions included
for s in "$M" "$O"; do python3 "$REPO/tools/check-deps.py" "$s"; done
# the archives for tests on real hardware (docs/testing.md)
for s in "$M" "$O"; do bash "$REPO/build/test-archive.sh" "$s"; done
# the source rpm of every package: a missing one stops the build
sed -n 's/^Source: //p' "$M/SPMINDEX" "$O/SPMINDEX" | sort -u | while read -r s; do
	[ -f "$SRC/$s" ] && continue
	cp "$WORK/spm-build/SRPMS/$s" "$SRC/" || { echo "no source rpm: $s" >&2; exit 1; }
done
python3 "$REPO/tools/rpmtool.py" srcindex "$SRC"
cp "$WORK/cross-spm/SOURCES.txt" "$SITE/toolchain-sources.txt"
touch "$SITE/.nojekyll"
python3 "$REPO/build/site-pages.py" "$SITE" "$SRCURL"
