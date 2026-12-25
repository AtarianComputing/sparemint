#!/bin/bash
# The archive for tests on real hardware (docs/testing.md): programs of the
# base system, unpacked, with test/hardware/run.sh. They are linked statically,
# so they run from any folder, without rpm.
# Usage: WORK=~/atari-work build/test-archive.sh SITE/68020
# writes SITE/68020/sparemint2-test-68020.tar.gz
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd)
export RPMTOOL_BIN=${RPMTOOL_BIN:-${WORK:?set WORK}/hosttools/root/usr/bin}
SET=${1:?usage: test-archive.sh SITE/SET}
name=sparemint2-test-$(basename "$SET")
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
D=$T/$name; mkdir -p "$D" "$T/all"
for p in bash dash coreutils grep sed gawk findutils diffutils patch gzip bzip2 xz zstd \
	tar bc less openssl sqlite3 curl ca-certificates; do
	r=$(ls "$SET"/*/"$p"-[0-9]*.rpm)
	python3 "$REPO/tools/rpmtool.py" x "$r" "$T/all" > /dev/null
	basename "$r" .rpm >> "$T/list"
done
mkdir -p "$D/usr/share"
cp -a "$T/all/bin" "$D/"; cp -a "$T/all/usr/bin" "$D/usr/"
cp -a "$T/all/usr/share/licenses" "$D/usr/share/" 2>/dev/null || :
cp -r "$T/all/etc/ssl/certs" "$D/usr/share/"; rm -f "$D/usr/share/certs/ca-bundle.crt"
cp "$REPO/test/hardware/run.sh" "$D/run.sh"; chmod 755 "$D/run.sh"
# which build this is: a checksum over the package names and versions
echo "$(basename "$SET") set, $(wc -l < "$T/list") packages, id $(md5sum < "$T/list" | cut -c1-8)" > "$D/VERSION"
{ echo "Programs in this folder, from https://atariancomputing.github.io/sparemint/"
  echo "(their source code is linked there, package by package):"; echo; cat "$T/list"; } > "$D/PACKAGES"
# plain ustar, which the oldest tar on an Atari can read
tar -C "$T" --format=ustar --owner=0 --group=0 --sort=name -cf - "$name" | gzip -9 > "$SET/$name.tar.gz"
echo "$SET/$name.tar.gz: $(($(stat -c %s "$SET/$name.tar.gz") / 1024)) KB"
