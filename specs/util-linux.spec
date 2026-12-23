%define pkgname util-linux

%rpmint_header

Summary:        Small standard programs: cal, column, getopt, hexdump, logger...
Name:           %{crossmint}%{pkgname}
Version:        2.42.4
Release:        2
License:        GPL-2.0-or-later and BSD-4-Clause-UC and LGPL-2.1-or-later
Group:          System/Base

Packager:       %{packager}
URL:            https://github.com/util-linux/util-linux

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://www.kernel.org/pub/linux/utils/util-linux/v2.42/util-linux-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/util-linux/util-linux-mint.patch
Patch1: patches/util-linux/util-linux-hexdump-address.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses

%rpmint_build_arch

%description
cal shows a calendar, column puts text in columns, getopt reads the options
of a shell script, hexdump shows the bytes of a file, logger writes to the
system log, whereis finds a program and its manual. Also: colcrt, colrm,
mcookie, mesg, namei, renice, rev and setsid.

The rest of util-linux needs a Linux kernel, or is in another package
(login, su, kill, more...).

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch1 -p1
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
	--disable-widechar
	--with-ncurses=yes
	--without-ncursesw
	--without-tinfo
	--disable-liblastlog2
	--disable-libuuid
	--disable-libblkid
	--disable-libmount
	--disable-libfdisk
	--without-python
	--without-systemd
	--disable-year2038
	--disable-asciidoc
"
STACKSIZE="-Wl,-stack,256k"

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

	P="cal column rev getopt logger hexdump whereis renice colcrt colrm namei mcookie mesg setsid"
	for p in $P; do
		make %{?_smp_mflags} $p CPPFLAGS="-include $PWD/include/mint.h" || exit 1
	done
	mkdir -p %{buildroot}%{_rpmint_bindir} %{buildroot}%{_rpmint_mandir}/man1
	for p in $P; do
		install -m 755 $p %{buildroot}%{_rpmint_bindir}/
		install -m 644 */$p.1 %{buildroot}%{_rpmint_mandir}/man1/
	done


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
%license COPYING Documentation/licenses/COPYING.*
%doc AUTHORS NEWS README
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out
- hexdump: correct addresses

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New package, util-linux 2.42.4
