#!/bin/bash
# Build a SpareMiNT 2 package from a th-otto/rpmint spec with our GCC 13 mintelf
# toolchain. Usage: WORK=~/atari-work spm-rpmbuild.sh NAME [CPU...]
#   CPU: 020 (default), 000, v4e, or cross (library headers+archives, installed
#   into the toolchain sys-root). Output: $WORK/spm-build/RPMS/<arch>/
# SPM_RPMBUILD=-bc stops after %build, before packaging and stripping (for
# addr2line, remove the spec's closing "make distclean" first).
set -e
: "${WORK:?set WORK}"
REPO=$(cd "$(dirname "$0")/.." && pwd)
RPMINT=${RPMINT:-$WORK/src/rpmint}
B=$WORK/spm-build
H=$WORK/hosttools/root
# toolchain from build/build-toolchain.sh (default $WORK/cross-spm)
CROSS=${CROSS:-$WORK/cross-spm}
# WSL appends the Windows PATH; drop it so no Windows program (such as Git for
# Windows' autopoint) is run in place of a missing Linux one
PATH=$(printf %s "$PATH" | tr : '\n' | grep -v '^/mnt/' | paste -sd:)
export PATH=$CROSS/bin:$H/usr/bin:$PATH
export LD_LIBRARY_PATH=$H/usr/lib/x86_64-linux-gnu
export RPM_CONFIGDIR=$H/usr/lib/rpm
# host tools unpacked from Ubuntu packages into $H (no root needed): gettext's
# autopoint, tclsh, lzip, xsltproc, help2man, gperf
export gettext_datadir=$H/usr/share/gettext
export ACLOCAL_PATH=$H/usr/share/aclocal${ACLOCAL_PATH:+:$ACLOCAL_PATH}
export TCL_LIBRARY=$H/usr/share/tcltk/tcl8.6
export TCL8_6_TM_PATH=$H/usr/share/tcltk/tcl8.6/tcl8
# DocBook stylesheets and DTDs from the docbook-xsl/docbook-xml packages, so
# xsltproc finds them locally instead of fetching them from the internet
export XML_CATALOG_FILES="$H/usr/share/xml/docbook/stylesheet/docbook-xsl/catalog.xml $(echo $H/usr/share/xml/docbook/schema/dtd/*/catalog.xml) $H/usr/share/xml/entities/xml-iso-entities-8879.1986/catalog.xml"
[ -x "$H/usr/bin/tclsh8.6" ] && ln -sfn tclsh8.6 "$H/usr/bin/tclsh"
[ -x "$H/usr/bin/lzip.lzip" ] && ln -sfn lzip.lzip "$H/usr/bin/lzip"
name=$1; shift
cpus=${*:-020}
mkdir -p "$B"/{SOURCES,SPECS,BUILD,BUILDROOT,RPMS,SRPMS,logs}
ln -sfn "$RPMINT/patches" "$B/SOURCES/patches"
# rpmbuild --target rereads the macro path, dropping --load files, so link the
# RPMint macros and our overrides into the private host rpm's macros.d (r < s).
ln -sfn "$RPMINT/patches/rpm/rpm-macros.rpmint" "$RPM_CONFIGDIR/macros.d/macros.rpmint"
ln -sfn "$REPO/build/macros.sparemint" "$RPM_CONFIGDIR/macros.d/macros.sparemint"
# host tool paths for this machine; rpmuncompress reads these from macros.d
# itself (it does not see --define)
printf "%%__lzip %s\n" "$H/usr/bin/lzip" > "$RPM_CONFIGDIR/macros.d/macros.zz-host"
spec=$RPMINT/www/rpm/SPECS/$name.spec
[ -f "$REPO/specs/$name.spec" ] && spec=$REPO/specs/$name.spec
# rpm 4.18 looks up Source/Patch files by basename only, so link the spec's
# local files flat into SOURCES: "patches/x/y" from our patches/ (newer patches
# from Thorsten's crossmint downloads) or rpmint's, a bare name searched for.
for f in $(rpmspec -P --define "buildtype 020" --define "_topdir $B" "$spec" 2>/dev/null |
		sed -n 's/^\(Source\|Patch\)[0-9]*:[[:space:]]*\([^[:space:]]*\).*/\2/p' | grep -v '://'); do
	base=${f##*/}
	if [ -f "$REPO/$f" ]; then src=$REPO/$f
	elif [ -f "$RPMINT/$f" ]; then src=$RPMINT/$f
	elif [ -f "$RPMINT/patches/$name/$base" ]; then src=$RPMINT/patches/$name/$base
	else src=$(find "$REPO/patches" "$RPMINT/patches" -name "$base" | head -1); fi
	[ -n "$src" ] && ln -sfn "$src" "$B/SOURCES/$base"
done
# Download missing sources into SOURCES: sources.txt first (dead or missing
# URLs), else the spec's URL (ftp.gnu.org over https).
for u in $(rpmspec -P --define "buildtype 020" --define "_topdir $B" "$spec" 2>/dev/null |
		sed -n 's/^Source[0-9]*:[[:space:]]*\([^[:space:]]*\).*/\1/p'); do
	f=${u##*/}
	[ -e "$B/SOURCES/$f" ] && continue
	alt=$(awk -v f="$f" '$1 == f { print $2 }' "$REPO/build/sources.txt")
	case $u in *://*) ;; *) [ -n "$alt" ] || continue;; esac
	url=${alt:-$u}; url=${url/#ftp:\/\/ftp.gnu.org/https://ftp.gnu.org}
	case $url in *.src.rpm)
		# only in Thorsten Otto's source rpm (his own snapshot, or a dead
		# URL): take the archive out of it
		mkdir -p "$B/SRPMS-cache"
		s=$B/SRPMS-cache/${url##*/}
		[ -f "$s" ] || curl -fsSL --retry 2 --connect-timeout 30 -o "$s" "$url" || rm -f "$s"
		[ -f "$s" ] && (cd "$B/SOURCES" && rpm2cpio "$s" | cpio -i --quiet "$f")
		[ -f "$B/SOURCES/$f" ] || { echo "download failed: $f ($url)"; exit 1; }
		continue;;
	esac
	curl -fsSL --retry 2 --connect-timeout 30 -o "$B/SOURCES/$f" "$url" ||
		{ rm -f "$B/SOURCES/$f"; echo "download failed: $f ($url); add it to build/sources.txt"; exit 1; }
done
for cpu in $cpus; do
	if [ "$cpu" = cross ]; then
		# cross-mintelf-NAME (noarch): headers and libraries for all CPUs,
		# installed into our toolchain's sys-root so later packages build.
		rpmbuild -bb --nodeps \
			--define "_topdir $B" \
			--define "_rpmint_installdir $CROSS/m68k-atari-mintelf" \
			--define "buildtype cross" \
			"$spec" > "$B/logs/$name-cross.log" 2>&1 || { tail -25 "$B/logs/$name-cross.log"; exit 1; }
		for r in $(sed -n 's|^Wrote: \(.*/RPMS/noarch/.*\.rpm\)$|\1|p' "$B/logs/$name-cross.log"); do
			python3 "$REPO/tools/rpmtool.py" x "$r" / >/dev/null
			echo "installed into sys-root: ${r##*/}"
		done
		continue
	fi
	case $cpu in 000) arch=m68k;; 020) arch=m68020;; v4e) arch=m5475;; esac
	rpmbuild ${SPM_RPMBUILD:--bb} --nodeps \
		--define "_topdir $B" \
		--define "_rpmint_installdir $CROSS/m68k-atari-mintelf" \
		--define "buildtype $cpu" --define "_arch $arch" \
		--target "$arch-atari-mint" \
		"$spec" > "$B/logs/$name-$cpu.log" 2>&1 || { tail -25 "$B/logs/$name-$cpu.log"; exit 1; }
	grep '^Wrote:' "$B/logs/$name-$cpu.log" || true
done
