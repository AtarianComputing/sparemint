#!/bin/bash
# Build the m68k-atari-mintelf cross toolchain SpareMiNT packages are built
# with: binutils 2.42, GCC 13 (C and C++, with libstdc++), mintlib (68000,
# 68020-60 and ColdFire 5475), fdlibm, gemlib, mintbin. All from the FreeMiNT
# GitHub sources.
#
#   PREFIX=~/atari-work/cross-spm SRC=~/atari-work/src BLD=~/atari-work/build \
#       build/build-toolchain.sh
#
# Needs a host GCC, make, bison, flex, texinfo, libgmp/mpfr/mpc headers.
set -euo pipefail
PREFIX=${PREFIX:?}; SRC=${SRC:?}; BLD=${BLD:?}
J=${J:-$(nproc)}
T=m68k-atari-mintelf
SYS=$PREFIX/$T/sys-root
export PATH=$PREFIX/bin:$PATH
mkdir -p "$SRC" "$BLD" "$SYS/usr/include"

clone() { [ -d "$SRC/$2" ] || git clone -q --depth 1 ${3:+-b $3} "https://github.com/freemint/$1.git" "$SRC/$2"; }
clone m68k-atari-mint-binutils-gdb binutils binutils-2_42-mintelf
clone m68k-atari-mint-gcc gcc gcc-13-mintelf
for r in mintlib fdlibm gemlib mintbin; do clone $r $r; done
# mintlib fixes not in mintlib yet (0004: freemint/mintlib#99; 0005, the
# getaddrinfo() overflow, not sent yet); skipped once mintlib contains them.
# #96 was merged; #97 and #98 were fixed upstream in another way.
REPO=$(cd "$(dirname "$0")/.." && pwd)
for p in "$REPO"/patches/mintlib/*.patch; do
	if git -C "$SRC/mintlib" apply --check "$p" 2>/dev/null; then
		git -C "$SRC/mintlib" apply "$p"
	elif ! git -C "$SRC/mintlib" apply --reverse --check "$p" 2>/dev/null; then
		echo "mintlib patch does not apply: $p" >&2; exit 1
	fi
done

mkdir -p "$BLD/binutils" && cd "$BLD/binutils"
"$SRC/binutils/configure" --target=$T --prefix="$PREFIX" --disable-nls --disable-werror \
  --disable-gdb --disable-gdbserver --disable-sim --disable-gprofng
make -j$J && make install

mkdir -p "$BLD/mintbin" && cd "$BLD/mintbin"
"$SRC/mintbin/configure" --target=$T --prefix="$PREFIX" --disable-nls
make && make install

# GCC: compiler first, libgcc after the mintlib headers, libstdc++ after mintlib.
# (The official build, github.com/mikrosk/m68k-atari-mint-build, configures a
# second, full GCC after mintlib instead; regenerating limits.h below gives the
# same headers with one GCC build.)
rm -rf "$BLD/gcc-cxx" && mkdir -p "$BLD/gcc-cxx" && cd "$BLD/gcc-cxx"
"$SRC/gcc/configure" --target=$T --prefix="$PREFIX" --with-sysroot="$SYS" --enable-languages=c,c++ \
  --disable-nls --disable-libssp --disable-libgomp --disable-lto --disable-libquadmath \
  --disable-libstdcxx-pch --disable-threads --disable-shared --disable-bootstrap --with-cpu=m68000
make -j$J all-gcc && make install-gcc

MLARGS="SHELL=/bin/bash CROSS_TOOL=$T WITH_V4E_LIB=yes WITH_DEBUG_LIB=no"
make -C "$SRC/mintlib" $MLARGS -C include prefix="$SYS/usr" install
# GCC made its limits.h before the mintlib headers existed, so it doesn't chain
# to them (no PATH_MAX). Regenerate it the way fixincludes would have.
GINC=$("$PREFIX/bin/$T-gcc" -print-file-name=include)
cat "$SRC/gcc/gcc/limitx.h" "$SRC/gcc/gcc/glimits.h" "$SRC/gcc/gcc/limity.h" > "$GINC/limits.h"
cp "$SRC/gcc/gcc/gsyslimits.h" "$GINC/syslimits.h"
cd "$BLD/gcc-cxx" && make -j$J all-target-libgcc && make install-target-libgcc
make -C "$SRC/mintlib" clean >/dev/null 2>&1 || true
make -C "$SRC/mintlib" -j$J $MLARGS && make -C "$SRC/mintlib" $MLARGS prefix="$SYS/usr" install

cd "$SRC/fdlibm" && ./configure --host=$T --prefix=/usr && make -j$J && make install DESTDIR="$SYS"
cd "$BLD/gcc-cxx" && make -j$J all-target-libstdc++-v3 && make install-target-libstdc++-v3

make -C "$SRC/gemlib" -j$J SHELL=/bin/bash CROSS_TOOL=$T
make -C "$SRC/gemlib" SHELL=/bin/bash CROSS_TOOL=$T PREFIX="$SYS/usr" install
echo "Toolchain ready in $PREFIX"
