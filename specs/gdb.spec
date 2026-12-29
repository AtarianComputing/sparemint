%define pkgname gdb

%rpmint_header

Summary:        Debugger for C, C++ and other languages
Name:           %{pkgname}
Version:        14.2
Release:        1
License:        GPL-3.0-or-later
Group:          Development/Tools/Debuggers
URL:            https://www.gnu.org/software/gdb/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://sourceware.org/pub/gdb/releases/gdb-%{version}.tar.xz
# the changes of FreeMiNT's branch gdb-14-mintelf (e6591b01a2, by Vincent
# Riviere) against GDB 14.1: https://github.com/freemint/m68k-atari-mint-binutils-gdb
Patch0: patches/gdb/gdb-14.2-mintelf.patch
# attaching to a running program, FPU registers
Patch1: patches/gdb/gdb-14.2-mint-attach-fpu.patch

BuildRequires:  make
BuildRequires:  %{crossmint}gmp
BuildRequires:  %{crossmint}mpfr
BuildRequires:  %{crossmint}expat
BuildRequires:  %{crossmint}ncurses
BuildRequires:  %{crossmint}zlib

%rpmint_build_arch

%description
gdb runs a program step by step, stops it at chosen places and shows its
variables, registers and memory. It also shows where a program crashed.
Programs need to be compiled with -g and must not be stripped.
"gdb --tui PROGRAM" shows the source text in the upper half of the screen.

%prep
%setup -q -n gdb-%{version}
%patch -P 0 -p1
%patch -P 1 -p1

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
# the toolchain has no thread-local storage
export ac_cv_tls=
# in a library, but not in the headers; gdb has no threads here
export ac_cv_func_pthread_sigmask=no
export CFLAGS="$CPU_CFLAGS -O2 -fomit-frame-pointer" CXXFLAGS="$CPU_CFLAGS -O2 -fomit-frame-pointer"
export LDFLAGS="$CPU_CFLAGS -Wl,-stack,512k -s"
mkdir b && cd b
../configure --build=x86_64-pc-linux-gnu --host=${TARGET} --target=${TARGET} \
	--prefix=%{_rpmint_target_prefix} --with-sysroot=/ \
	--disable-nls --disable-werror --disable-shared --disable-threading \
	--disable-binutils --disable-gas --disable-ld --disable-gold --disable-gprof \
	--disable-gprofng --disable-sim --disable-gdbserver --disable-source-highlight \
	--without-python --without-guile --without-babeltrace --without-debuginfod \
	--without-xxhash --without-lzma --without-intel-pt --with-system-zlib \
	--with-expat --with-curses --enable-tui
make %{?_smp_mflags} all-gdb
make DESTDIR=%{buildroot}%{_rpmint_sysroot} install-gdb
cd %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
rm -rf include lib share/locale
# a shell script that needs gcore's Linux files, and one for the index of ELF
# files on Linux
rm -f bin/gcore bin/gdb-add-index share/man/man1/{gcore,gdb-add-index,gdbserver}.1
rm -f share/man/man5/gdbinit.5.tmp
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
%license COPYING COPYING3
%doc gdb/NEWS
%{_rpmint_target_prefix}/bin/gdb
%{_rpmint_target_prefix}/share/gdb
%{_rpmint_target_prefix}/share/info/*
%{_rpmint_target_prefix}/share/man/man*/*

%post
for i in annotate gdb stabs; do
	[ -f %{_rpmint_target_prefix}/share/info/$i.info.gz ] && /sbin/install-info %{_rpmint_target_prefix}/share/info/$i.info.gz %{_rpmint_target_prefix}/share/info/dir || :
done

%preun
[ "$1" = 0 ] || exit 0
for i in annotate gdb stabs; do
	[ -f %{_rpmint_target_prefix}/share/info/$i.info.gz ] && /sbin/install-info --delete %{_rpmint_target_prefix}/share/info/$i.info.gz %{_rpmint_target_prefix}/share/info/dir || :
done

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 14.2 with FreeMiNT's changes by Vincent Riviere
