%define pkgname gcc
# the commit our cross toolchain is built from (toolchain-sources.txt on the site)
%define commit 442596ccca5a6cc14826c3e705941851b03c3abc

%rpmint_header

Summary:        GNU C compiler
Name:           %{pkgname}
Version:        13.5.0
Release:        2
License:        GPL-3.0-or-later
Group:          Development/Languages/C and C++
URL:            https://github.com/freemint/m68k-atari-mint-gcc

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/freemint/m68k-atari-mint-gcc/archive/%{commit}.tar.gz#/mint-gcc-%{commit}.tar.gz

BuildRequires:  cross-mint-gmp-devel
BuildRequires:  cross-mint-mpfr-devel
BuildRequires:  cross-mint-mpc-devel
Requires:       binutils mintlib fdlibm
Provides:       c_compiler

%rpmint_build_arch

%define libdir %{_rpmint_target_prefix}/lib/gcc/%{_rpmint_target}/%{version}
%define execdir %{_rpmint_target_prefix}/libexec/gcc/%{_rpmint_target}/%{version}

%description
The GNU C compiler, running on the Atari: FreeMiNT's GCC 13 for programs in
the ELF format. It builds for the 68020 to 68060 with FPU unless told
otherwise (-m68000, -mcpu=5475 for the FireBee), and uses the same libraries as
the SpareMiNT packages.

Needs about 40 MB of free memory. Programs that need more than 64 KB of stack
say so when they are linked: -Wl,-stack,256k

%package c++
Summary:        GNU C++ compiler
Group:          Development/Languages/C and C++
Requires:       gcc = %{version}
Provides:       c++-compiler libstdc++-devel

%description c++
The GNU C++ compiler with the standard C++ library. Even a small program with
iostreams needs about 75 MB of free memory to compile, large templates more.

%prep
%setup -q -n m68k-atari-mint-gcc-%{commit}
# The libraries for the 68000 are in lib/, those for the 68020 to 68060 in
# lib/m68020-60: that needs --with-cpu=m68000. But without an option, compile
# for the 68020 and up.
sed -i '/{ "cpu",/,/},/s/-%%(VALUE)/-m68020-60/' gcc/config/m68k/m68k.h
grep -q -- '-m68020-60}}}}" }' gcc/config/m68k/m68k.h
# the libraries come from the toolchain: it must be the same source
grep -q "%{commit}" %{_rpmint_installdir}/../SOURCES.txt || {
	echo "the toolchain was not built from commit %{commit}" >&2; exit 1; }

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
S=%{_rpmint_installdir}/sys-root%{_rpmint_target_prefix}
export CFLAGS="$CPU_CFLAGS -O2 -fomit-frame-pointer" CXXFLAGS="$CPU_CFLAGS -O2 -fomit-frame-pointer"
export LDFLAGS="$CPU_CFLAGS -Wl,-stack,1000k -s"
mkdir b && cd b
../configure --build=x86_64-pc-linux-gnu --host=${TARGET} --target=${TARGET} \
	--prefix=%{_rpmint_target_prefix} --with-sysroot=/ --with-build-sysroot=%{_rpmint_installdir}/sys-root \
	--with-native-system-header-dir=%{_rpmint_target_prefix}/include --with-cpu=m68000 \
	--with-gmp-include=$S/include --with-gmp-lib=$S/lib/m68020-60 \
	--with-mpfr-include=$S/include --with-mpfr-lib=$S/lib/m68020-60 \
	--with-mpc-include=$S/include --with-mpc-lib=$S/lib/m68020-60 --without-isl --without-zstd \
	--enable-languages=c,c++ --disable-nls --disable-libssp --disable-libgomp --disable-lto \
	--disable-plugin --disable-libquadmath --disable-libstdcxx-pch --disable-threads \
	--disable-shared --disable-bootstrap
unset CFLAGS CXXFLAGS LDFLAGS
# (without EXTRA_BUILD_FLAGS, helpers for the build host get the Atari's flags)
make %{?_smp_mflags} all-gcc "EXTRA_BUILD_FLAGS=CFLAGS=-O2 CXXFLAGS=-O2 LDFLAGS="
make DESTDIR=%{buildroot}%{_rpmint_sysroot} install-gcc
# libgcc and libstdc++: those of the toolchain, the same as in our packages
X=%{_rpmint_installdir}/..
D=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
L=%{buildroot}%{_rpmint_sysroot}%{libdir}
cp -a $X/lib/gcc/%{_rpmint_target}/%{version}/. $L/
mkdir -p $D/include/c++
cp -a %{_rpmint_installdir}/include/c++/%{version} $D/include/c++/
cp -a %{_rpmint_installdir}/lib/. $D/lib/
cd $D
rm -rf lib/pkgconfig lib/mshort lib/mfastcall lib/*/mshort lib/*/mfastcall lib/ldscripts lib/*.py lib/*/*.py lib/*.la lib/*/*.la
rm -rf $L/{plugin,install-tools,mshort,mfastcall} $L/*/{mshort,mfastcall}
find lib $L -name '*.a' | xargs %{_rpmint_target}-strip -g
rm -rf libexec/gcc/%{_rpmint_target}/%{version}/install-tools share/gcc-%{version}/python share/man/man7
# one copy of each program is enough
cd bin
for f in gcc g++ c++ gcc-ar gcc-nm gcc-ranlib; do ln -sf $f %{_rpmint_target}-$f; done
ln -sf gcc %{_rpmint_target}-gcc-%{version}; ln -sf g++ c++; ln -sf gcc cc
cd - >/dev/null
%rpmint_gzip_docs
%rpmint_make_bin_archive %{buildtype}

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%license COPYING COPYING3 COPYING.RUNTIME
%{_rpmint_target_prefix}/bin/*
%exclude %{_rpmint_target_prefix}/bin/*++
%dir %{_rpmint_target_prefix}/lib/gcc
%dir %{_rpmint_target_prefix}/lib/gcc/%{_rpmint_target}
%{libdir}
%dir %{_rpmint_target_prefix}/libexec/gcc
%dir %{_rpmint_target_prefix}/libexec/gcc/%{_rpmint_target}
%{execdir}
%exclude %{execdir}/cc1plus
%{_rpmint_target_prefix}/share/info/*
%{_rpmint_target_prefix}/share/man/man1/*
%exclude %{_rpmint_target_prefix}/share/man/man1/*++*

%files c++
%defattr(-,root,root)
%{_rpmint_target_prefix}/bin/*++
%{execdir}/cc1plus
%{_rpmint_target_prefix}/include/c++
%{_rpmint_target_prefix}/lib/*.a
%{_rpmint_target_prefix}/lib/m5475
%{_rpmint_target_prefix}/lib/m68020-60
%{_rpmint_target_prefix}/share/man/man1/*++*

%post
for i in cpp gcc cppinternals gccinstall gccint; do
	[ -f %{_rpmint_target_prefix}/share/info/$i.info.gz ] && /sbin/install-info %{_rpmint_target_prefix}/share/info/$i.info.gz %{_rpmint_target_prefix}/share/info/dir || :
done

%preun
[ "$1" = 0 ] || exit 0
for i in cpp gcc cppinternals gccinstall gccint; do
	[ -f %{_rpmint_target_prefix}/share/info/$i.info.gz ] && /sbin/install-info --delete %{_rpmint_target_prefix}/share/info/$i.info.gz %{_rpmint_target_prefix}/share/info/dir || :
done

%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: GCC 13.5, from the sources of our cross toolchain
