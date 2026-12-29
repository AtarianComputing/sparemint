#!/bin/bash
# Put coreutils' own tests together for MiNT (run this on Linux).
#   prepare.sh coreutils-9.7.tar.xz FOLDER
# FOLDER must not exist yet. Copy it to the MiNT machine and run run.sh there.
set -e
H=$(cd "$(dirname "$0")" && pwd); A=$1; D=$2
[ -f "$A" ] && [ -n "$D" ] && [ ! -e "$D" ] || { sed -n 2,4p "$0"; exit 1; }
T=$(mktemp -d); tar xf "$A" -C "$T"; S=$(echo "$T"/coreutils-*)
mkdir -p "$D/src" "$D/lib"; cp -r "$S/tests" "$S/init.cfg" "$D/"; cp "$S/lib/config.hin" "$D/lib/config.h"
# the number limits of MiNT; coreutils has a program for that, which is not installed
cp "$H/getlimits.sh" "$D/src/getlimits"; cp "$H/run.sh" "$D/"
(cd "$D"; find tests -name '*.sh' -o -name '*.pl' | grep -v 'init.sh\|sample-test\|/d_type-check' | sort > list)
sed 's/.*-//;s/\.tar.*//' <<< "$A" > "$D/version"
echo "$(wc -l < "$D/list") tests in $D"; rm -rf "$T"
