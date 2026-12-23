#!/bin/bash
# Build a SpareMiNT 2 package from a th-otto/rpmint spec with our GCC 13 mintelf
# toolchain. Usage: WORK=~/atari-work spm-rpmbuild.sh NAME [CPU...]
#   CPU: 020 (default), 000, v4e, or cross (library headers+archives, installed
#   into the toolchain sys-root). Output: $WORK/spm-build/RPMS/<arch>/ and
#   the source rpm in $WORK/spm-build/SRPMS/
# SPM_RPMBUILD=-bc stops after %build, before packaging and stripping (for
# addr2line, remove the spec's closing "make distclean" first).
# SPM_FETCH_ONLY=1 stops once the sources are downloaded (to check them).
# SPM_REUSE=FOLDER keeps the built packages there, and takes them from there if
# nothing in them changed (tools/reuse.py).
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
# the cross pkg-config files, also for checks in %prep (the SDL_* specs look
# for sdl.pc there, before %rpmint_cflags sets this)
export PKG_CONFIG_LIBDIR=$CROSS/m68k-atari-mintelf/lib/pkgconfig PKG_CONFIG_PATH=
# cmake platform/toolchain file for "mintelf" (Thorsten's cmake package
# installs it into the host's /usr/share/cmake): his file with our paths.
# Specs in specs/ use it as -DCMAKE_TOOLCHAIN_FILE=%{_spm_cmake_toolchain}.
mkdir -p "$B/cmake/Platform"
for n in mintelf m68k-atari-mintelf; do
	{ echo "list(APPEND CMAKE_MODULE_PATH \"$B/cmake\")"
	  sed -e "s|/usr/\${TARGET}/sys-root|$CROSS/m68k-atari-mintelf/sys-root|" \
	      -e "s|\"/usr/bin/\${TARGET}-|\"$CROSS/bin/\${TARGET}-|" \
	      "$RPMINT/patches/cmake/cmake-mintelf-cross.cmake"
	} > "$B/cmake/Platform/$n.cmake"
done
# autoconf macros our packages installed into the sys-root (sdl.m4, ogg.m4...),
# for specs that run aclocal: only those the host doesn't have itself, so the
# host's newer gettext etc. macros win
mkdir -p "$B/aclocal-cross" && rm -f "$B/aclocal-cross"/*.m4
for m in "$CROSS/m68k-atari-mintelf/sys-root/usr/share/aclocal"/*.m4; do
	[ -e "$m" ] || continue
	[ -e "$H/usr/share/aclocal/${m##*/}" ] || [ -e "/usr/share/aclocal/${m##*/}" ] ||
		ln -s "$m" "$B/aclocal-cross/"
done
export ACLOCAL_PATH=$ACLOCAL_PATH:$B/aclocal-cross
# Old *-config scripts that the newer packages no longer install (pkg-config
# replaced them) but older configure scripts still look for: stand-ins that
# ask pkg-config. First on PATH, so a build host's own copy is never used.
mkdir -p "$B/config-shims" && rm -f "$B/config-shims"/*
for s in freetype-config:freetype2 gpg-error-config:gpg-error; do
	[ -e "$PKG_CONFIG_LIBDIR/${s#*:}.pc" ] || continue
	cat > "$B/config-shims/${s%%:*}" <<-EOF
	#!/bin/sh
	for a; do case \$a in
	--cflags) pkg-config --cflags ${s#*:};;
	--libs|--mt-libs) pkg-config --libs ${s#*:};;
	--version|--modversion|--ftversion) pkg-config --modversion ${s#*:};;
	--prefix) pkg-config --variable=prefix ${s#*:};;
	--exec-prefix) pkg-config --variable=exec_prefix ${s#*:};;
	--host) pkg-config --variable=host ${s#*:};;
	--variable=*) pkg-config "\$a" ${s#*:};;
	esac; done
	EOF
	chmod +x "$B/config-shims/${s%%:*}"
done
# and the cross-prefixed pkg-config some configure scripts ask for (ffmpeg);
# PKG_CONFIG_LIBDIR above points it at the cross packages
printf '#!/bin/sh\nexec pkg-config "$@"\n' > "$B/config-shims/m68k-atari-mintelf-pkg-config"
chmod +x "$B/config-shims/m68k-atari-mintelf-pkg-config"
export PATH=$B/config-shims:$PATH
# automake: write the full commands to the logs; tools/rebuild-bumps.py reads
# from them which libraries a program contains
export V=1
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
# an rpmint spec listed in release-bumps.txt gets a higher Release and a
# changelog entry, in a copy under $B/SPECS-bumped
bump=$(awk -v n="$name" '$1 == n { print; exit }' "$REPO/build/release-bumps.txt")
if [ -n "$bump" ] && [ "$spec" = "$RPMINT/www/rpm/SPECS/$name.spec" ]; then
	mkdir -p "$B/SPECS-bumped"
	echo "$bump" | awk -v spec="$spec" '{
		by = $2; date = $3 " " $4 " " $5 " " $6
		$1 = $2 = $3 = $4 = $5 = $6 = ""; sub(/^ +/, ""); note = $0
		while ((getline l < spec) > 0) {
			if (!r && l ~ /^Release[ \t]*:[ \t]*[0-9]+/) {
				match(l, /[0-9]+/)
				l = substr(l, 1, RSTART - 1) (substr(l, RSTART, RLENGTH) + by) substr(l, RSTART + RLENGTH)
				r = 1
			}
			print l
			if (!c && l ~ /^%changelog/) {
				print "* " date " SpareMiNT <https://github.com/AtarianComputing/sparemint>"
				print "- " note; print ""; c = 1
			}
		}
		if (!r || !c) { print "release-bumps: no Release or %changelog in " spec > "/dev/stderr"; exit 1 }
	}' > "$B/SPECS-bumped/$name.spec" || exit 1
	spec=$B/SPECS-bumped/$name.spec
fi
# rpm 4.18 looks up Source/Patch files by basename only, so link the spec's
# local files flat into SOURCES: "patches/x/y" from our patches/ (newer patches
# from Thorsten's crossmint downloads) or rpmint's, a bare name searched for.
srclines() {
	# Source and Patch lines as the 020 and the cross build see them (some
	# patches are only applied in one of them)
	for t in 020 cross; do
		rpmspec -P --define "buildtype $t" --define "_topdir $B" "$spec" 2>/dev/null
	done | sed -n 's/^\(Source\|Patch\)[0-9]*:[[:space:]]*\([^[:space:]]*\).*/\1 \2/Ip' | sort -u
}
for f in $(srclines | awk '{print $2}' | grep -v '://'); do
	base=${f##*/}
	if [ -f "$REPO/$f" ]; then src=$REPO/$f
	elif [ -f "$RPMINT/$f" ]; then src=$RPMINT/$f
	elif [ -f "$RPMINT/patches/$name/$base" ]; then src=$RPMINT/patches/$name/$base
	else src=$(find "$REPO/patches" "$RPMINT/patches" -name "$base" | head -1); fi
	[ -n "$src" ] && ln -sfn "$src" "$B/SOURCES/$base"
done
# larger stacks for some programs, as "PROGRAM:SIZE ..."
stacks=$(awk -v n="$name" '$1 == n { printf "%s:%s ", $2, $3 }' "$REPO/build/stack-sizes.txt")
# reuse: skip (this part changes nothing in the packages: not in the checksum)
# (the 68000 build of a package is stored as NAME@68000)
as=$name; [ "$cpus" = 000 ] && as=$name@68000
if [ -n "$SPM_REUSE" ] && [ -z "$SPM_FETCH_ONLY" ]; then
	# a checksum of all that is the package's own
	inputs=$({
		# (the path, because the library packages contain it)
		echo "$cpus $CROSS $stacks"; cat "$spec"
		for f in $(srclines | awk '{ print $2 }' | sed 's,.*/,,' | sort -u); do
			echo "== $f"
			if [ -L "$B/SOURCES/$f" ]; then cat "$B/SOURCES/$f"
			else awk -v f="$f" '$2 == f' "$REPO/build/sources.sha256"; fi
		done
		sed '/^# reuse: skip/,/^# reuse: end/d' "$REPO/build/spm-rpmbuild.sh"
		cat "$REPO/build/macros.sparemint" "$REPO/build/host-tools.sh" \
			"$RPMINT/patches/rpm/rpm-macros.rpmint" \
			"$RPMINT/patches/cmake/cmake-mintelf-cross.cmake" "$CROSS/SOURCES.txt"
		cat "$REPO/build/build-toolchain.sh" "$REPO"/patches/mintlib/*
	} | sha256sum | cut -d' ' -f1)
	if python3 "$REPO/tools/reuse.py" check "$as" "$inputs"; then
		echo "reused: $as"; exit 0; fi
	export SPM_STARTED=$(date +%s) SUNPRO_DEPENDENCIES=$B/logs/$name.headers
	rm -f "$SUNPRO_DEPENDENCIES"
fi
# Download missing sources into SOURCES: sources.txt first (dead or missing
# URLs, and patches found only in a source rpm), else the spec's URL
# (ftp.gnu.org over https).
# A spec can name one file under different URLs (the cross build's can be
# wrong, e.g. gnu/cross-mint-m4/): a file fails only if no URL gives it.
missing=
for u in $(srclines | awk '{print $2}'); do
	f=${u##*/}
	[ -e "$B/SOURCES/$f" ] && continue
	alt=$(awk -v f="$f" '$1 == f { print $2 }' "$REPO/build/sources.txt")
	case $u in *://*) ;; *) [ -n "$alt" ] || { missing="$missing $f (no-address)"; continue; };; esac
	url=$(printf %s "${alt:-$u}" | sed -E 's,^(ftp|https?)://ftp\.gnu\.org/(pub/)?(gnu/)?,https://ftp.gnu.org/gnu/,')
	case $url in *.src.rpm)
		# only in Thorsten Otto's source rpm (his own snapshot, or a dead
		# URL): take the archive out of it
		mkdir -p "$B/SRPMS-cache"
		s=$B/SRPMS-cache/${url##*/}
		[ -f "$s" ] || curl -fsSL --retry 2 --connect-timeout 30 -o "$s" "$url" || rm -f "$s"
		[ -f "$s" ] && (cd "$B/SOURCES" && rpm2cpio "$s" | cpio -i --quiet "$f")
		[ -f "$B/SOURCES/$f" ] || missing="$missing $f ($url)"
		continue;;
	esac
	case $url in
	https://ftp.gnu.org/*)	# often unreachable: then one of its mirrors
		curl -fsSL --connect-timeout 8 -o "$B/SOURCES/$f" "$url" ||
		curl -fsSL --retry 2 --connect-timeout 30 -o "$B/SOURCES/$f" "https://ftpmirror.gnu.org/${url#https://ftp.gnu.org/}";;
	*)	curl -fsSL --retry 2 --connect-timeout 30 -o "$B/SOURCES/$f" "$url";;
	esac ||
		{ rm -f "$B/SOURCES/$f"; missing="$missing $f ($url)"; }
done
for m in $missing; do
	case $m in \(*) continue;; esac
	[ -e "$B/SOURCES/$m" ] && continue
	echo "download failed: $m; add it to build/sources.txt"; exit 1
done
# every archive must be the one we built with before (build/sources.sha256;
# tools/check-sources.sh adds new ones)
for u in $(srclines | awk '$1 ~ /^[Ss]/ { print $2 }'); do
	f=${u##*/}
	[ -f "$B/SOURCES/$f" ] && [ ! -L "$B/SOURCES/$f" ] || continue
	sum=$(awk -v f="$f" '$2 == f { print $1 }' "$REPO/build/sources.sha256")
	if [ -z "$sum" ]; then echo "no checksum for $f: run tools/check-sources.sh $name"; [ -n "$SPM_FETCH_ONLY" ] || exit 1
	elif [ "$sum" != "$(sha256sum < "$B/SOURCES/$f" | cut -d' ' -f1)" ]; then
		echo "wrong checksum: $f"; rm -f "$B/SOURCES/$f"; exit 1; fi
done
# SPM_FETCH_ONLY=1: stop once the sources are there (to check downloads)
[ -n "$SPM_FETCH_ONLY" ] && { echo "fetched: $name"; exit 0; }
# reuse: end
for cpu in $cpus; do
	if [ "$cpu" = cross ]; then
		# cross-mintelf-NAME (noarch): headers and libraries for all CPUs,
		# installed into our toolchain's sys-root so later packages build.
		rpmbuild -bb --nodeps \
			--define "_topdir $B" \
			--define "_rpmint_installdir $CROSS/m68k-atari-mintelf" \
			--define "_spm_cmake_toolchain $B/cmake/Platform/mintelf.cmake" \
		--define "spm_stacks ${stacks:-%{nil}}" \
			--define "buildtype cross" \
			"$spec" > "$B/logs/$name-cross.log" 2>&1 || { tail -25 "$B/logs/$name-cross.log"; exit 1; }
		for r in $(sed -n 's|^Wrote: \(.*/RPMS/noarch/.*\.rpm\)$|\1|p' "$B/logs/$name-cross.log"); do
			# only the sys-root part (some put docs in the host's /usr)
			python3 "$REPO/tools/rpmtool.py" x "$r" / "$CROSS" >/dev/null
			echo "installed into sys-root: ${r##*/}"
		done
		continue
	fi
	case $cpu in 000) arch=m68k;; 020) arch=m68020;; v4e) arch=m5475;; esac
	rpmbuild ${SPM_RPMBUILD:--ba} --nodeps \
		--define "_topdir $B" \
		--define "_rpmint_installdir $CROSS/m68k-atari-mintelf" \
		--define "_spm_cmake_toolchain $B/cmake/Platform/mintelf.cmake" \
		--define "spm_stacks ${stacks:-%{nil}}" \
		--define "buildtype $cpu" --define "_arch $arch" \
		--target "$arch-atari-mint" \
		"$spec" > "$B/logs/$name-$cpu.log" 2>&1 || { tail -25 "$B/logs/$name-$cpu.log"; exit 1; }
	grep '^Wrote:' "$B/logs/$name-$cpu.log" || true
done
if [ -n "$SPM_REUSE" ]; then
	unset SUNPRO_DEPENDENCIES
	python3 "$REPO/tools/reuse.py" store "$as" "$inputs"
	rm -f "$B/logs/$name.headers"
fi
