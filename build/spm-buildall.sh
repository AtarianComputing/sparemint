#!/bin/bash
# Build the SpareMiNT 2 base and network sets in dependency order. Libraries (specs that
# loop over ALL_CPUS) are built as cross packages first, so later packages
# can link against them. Usage: WORK=~/atari-work spm-buildall.sh [NAME...]
: "${WORK:?set WORK}"
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/.." && pwd)
RPMINT=${RPMINT:-$WORK/src/rpmint}
BASE="filesystem
zlib bzip2 xz zstd libiconv gettext libiconv ncurses readline expat popt lua53 sqlite3
gmp mpfr libgpg-error libgcrypt libbeecrypt db libunistring libxml2 libidn2 libpsl
openssl c-ares nghttp2 libssh2 libmetalink libarchive curl wget
bash coreutils sed grep gawk findutils gzip tar cpio patch make file
unzip zip pkgconf info tree"
# network set: user tables, TLS root certificates, FTP client, SSH
NET="setup ca-certificates tnftp openssh"
# boot set: init (MiNTOS), getty, login and account tools
BOOT="mintos mingetty shadow"
# Not built yet; Thorsten Otto's packages are used for now:
#   timezone (no spec in rpmint), perl (needs his perl-cross-mint.tar.gz, which
#   was never published), rpm (needs perl).
list=${*:-$BASE $NET $BOOT}
ok=""; bad=""
for n in $list; do
	spec=$RPMINT/www/rpm/SPECS/$n.spec
	[ -f "$REPO/specs/$n.spec" ] && spec=$REPO/specs/$n.spec
	if grep -q 'CPU in \${ALL_CPUS}' "$spec"; then cpus="cross 020"; else cpus="020"; fi
	echo "=== $n ($cpus) $(date +%T)"
	if bash "$HERE/spm-rpmbuild.sh" "$n" $cpus; then ok="$ok $n"; else bad="$bad $n"; fi
done
echo "=== built:$ok"
echo "=== FAILED:$bad"
