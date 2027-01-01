#!/bin/bash
# Put the own tests of findutils together for MiNT (run this on Linux).
#   prepare.sh FOLDER findutils-4.11.0.tar.xz
# FOLDER must not exist yet. Copy it to the MiNT machine and run run.sh there.
set -e
H=$(cd "$(dirname "$0")" && pwd); D=$1
[ -n "$2" ] && [ ! -e "$D" ] || { sed -n 2,4p "$0"; exit 1; }
T=$(mktemp -d); tar xf "$2" -C "$T"; S=$(echo "$T"/findutils-*); mkdir -p "$D"
for d in find xargs locate; do mkdir -p "$D/$d"; cp -r "$S/$d/testsuite" "$D/$d/"; done
cp -r "$S/tests" "$D/"; for f in init.cfg NEWS COPYING; do [ ! -f "$S/$f" ] || cp "$S/$f" "$D/"; done
mkdir "$D/bin"; cp "$H/../coreutils/getlimits.sh" "$D/bin/getlimits"; chmod 755 "$D/bin/getlimits"
echo "${S##*-}" > "$D/version"; cp "$H/run.sh" "$H/dejagnu.tcl" "$D/"; rm -rf "$T"
echo "$(find "$D" -name "*.exp" | grep -vc config) Tcl tests, $(find "$D/tests" -name "*.sh" | grep -vc init.sh) shell tests"
