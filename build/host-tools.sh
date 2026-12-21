#!/bin/bash
# Unpack the host tools the package builds need into $WORK/hosttools/root,
# from Ubuntu 24.04 packages, without root: rpmbuild 4.18, zstd, gettext tools
# (autopoint, msgfmt), autoconf-archive and gpgme m4 macros, tclsh, lzip,
# xsltproc with the DocBook XSL stylesheets and DTDs, help2man, gperf, cmake,
# unzip, dos2unix.
# spm-rpmbuild.sh puts $WORK/hosttools/root/usr/bin on PATH and sets the
# variables these tools need to run from there.
#
#   WORK=~/atari-work build/host-tools.sh
set -euo pipefail
: "${WORK:?set WORK}"
D=$WORK/hosttools
mkdir -p "$D/root"
cd "$D"
PKGS="rpm rpm-common rpm2cpio librpm9t64 librpmbuild9t64 librpmio9t64 librpmsign9t64
debugedit libfsverity0 liblua5.3-0 libarchive13t64 cpio zstd libzstd1
gettext autopoint autoconf-archive libgpgme-dev
tcl8.6 libtcl8.6 lzip xsltproc libxslt1.1 docbook-xsl docbook-xml sgml-data help2man gperf
cmake cmake-data libjsoncpp25 librhash0 libuv1t64 unzip dos2unix"
apt-get download $PKGS
for p in $PKGS; do
	for d in "${p}"_*.deb; do dpkg-deb -x "$d" root; done
done
# some files are links to /etc (Debian conffiles): point them into root/etc
find root/usr -type l -lname "/etc/*" | while read -r l; do
	ln -sfn "$D/root$(readlink "$l")" "$l"
done
echo "host tools in $D/root"
