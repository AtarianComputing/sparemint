#!/bin/bash
# Put the own tests of sed, grep, diffutils and gzip together for MiNT (run this on Linux).
#   prepare.sh FOLDER ARCHIVE...     for example: prepare.sh gnutests sed-4.10.tar.xz grep-3.12.tar.xz
# FOLDER must not exist yet. Copy it to the MiNT machine and run run.sh there.
set -e
H=$(cd "$(dirname "$0")" && pwd); D=$1; shift
[ -n "$1" ] && [ ! -e "$D" ] || { sed -n 2,4p "$0"; exit 1; }
T=$(mktemp -d); mkdir -p "$D"
for f; do
	a=$(basename "$f"); a=${a%.tar*}; p=${a%-*}; tar xf "$f" -C "$T"; S=$T/$a
	t=tests; [ -d "$S/$t" ] || t=testsuite
	mkdir -p "$D/$p/src" "$D/$p/sed"; cp -r "$S/$t" "$D/$p/"
	for x in init.cfg configure.ac NEWS README COPYING; do [ ! -f "$S/$x" ] || cp "$S/$x" "$D/$p/"; done
	c=$(find "$S" -name config.hin | head -1); [ -z "$c" ] || cp "$c" "$D/$p/config.h"
	echo "${a##*-}" > "$D/$p/version"; echo $t > "$D/$p/dir"
	(cd "$D/$p"; grep -lE 'init\.sh|CuTmpdir|Coreutils' $t/* 2>/dev/null | grep -v 'init.sh\|init.cfg\|\.am$\|\.in$\|\.mk$\|\.pm$\|README\|invoke\|~$' | sort > list; echo "$p: $(wc -l < list) tests")
done
cp "$H/run.sh" "$D/"; rm -rf "$T"
