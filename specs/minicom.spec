%define pkgname minicom

%rpmint_header

Summary:        Terminal program for serial ports and modems
Name:           %{crossmint}%{pkgname}
Version:        2.11.1
Release:        3
License:        GPL-2.0-or-later
Group:          Applications/Communications

Packager:       %{packager}
URL:            https://salsa.debian.org/minicom-team/minicom

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://salsa.debian.org/minicom-team/minicom/-/archive/%{version}/%{pkgname}-%{version}.tar.bz2
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses
Requires:       ncurses
BuildRequires:  autoconf
BuildRequires:  automake

%rpmint_build_arch

%description
minicom talks to whatever is connected to a serial port: modems, BBSs,
routers, or another computer. It has a phone book, a script language and
ANSI and VT102 emulation.

Start it as "minicom -s" to choose the port and speed. The default is
/dev/modem1 at 19200, the most the ST's own serial chip can do.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
# MiNT has no ioctl to set RTS (hardware flow control handles it)
sed -i 's/defined(TIOCM_RTS) && defined(TIOCMODG)/defined(TIOCM_RTS) \&\& defined(TIOCMODG) \&\& defined(TIOCMODS)/' src/sysdep1.c
grep -q 'defined(TIOCMODS)' src/sysdep1.c || exit 1
# minicom sets and reads the screen size itself, in variables it borrows from
# ncurses; ours is built reentrant and has functions instead
echo 'int LINES, COLS;' >> src/window.c
AUTOPOINT=true autoreconf -fiv
rm -rf autom4te.cache
find . -name config.sub -exec cp %{S:1} {} \;

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
	--enable-dfl-port=/dev/modem1
	--enable-dfl-baud=19200
	--enable-lock-dir=/var/lock
"
STACKSIZE="-Wl,-stack,64k"

#
# there are no libraries in this package, so we
# have to build for the target CPU only
#
%if "%{buildtype}" == "cross"
for CPU in 000
%else
for CPU in %{buildtype}
%endif
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# compress manpages
	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	make clean >/dev/null
done


%install

%if "%{buildtype}" != "cross"
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


%files
%defattr(-,root,root)
%license COPYING
%doc AUTHORS ChangeLog NEWS README
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack for the programs (256 KB)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New spec, minicom 2.11.1 (was 2.00.0)

* Wed Mar 29 2023 Thorsten Otto <admin@tho-otto.de>
- Rewritten as RPMint spec file
- Update to version 2.00.0

* Sat Mar 2 2002 Jan Krupka <jkrupka@volny.cz>
- first release for Sparemint
