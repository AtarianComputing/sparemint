%define pkgname timezone

%rpmint_header

Summary:        Time zones of the world, and the programs to set yours
Name:           %{crossmint}%{pkgname}
Version:        2026f
Release:        2
License:        BSD-3-Clause AND LicenseRef-Public-Domain AND LGPL-2.1-or-later
Group:          System/Base

Packager:       %{packager}
URL:            https://www.iana.org/time-zones

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://data.iana.org/time-zones/releases/tzdb-%{version}.tar.lz
Source1: patches/timezone/tzinit.c
Source2: patches/timezone/tzinit.8

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
The rules for every time zone, including when summer time starts and ends.
tzselect helps to find the name of yours, for example Europe/Helsinki; link
/etc/localtime to its file in /usr/share/zoneinfo, or set TZ. tzinit tells
the MiNT kernel about it.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n tzdb-%{version}
cp %{S:1} tzinit.c

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

STACKSIZE="-Wl,-stack,64k"

# zic for the build host, to compile the rules
make CC=gcc CFLAGS=-O2 zic
mv zic zic_for_build
rm -f *.o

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

	CC="%{_rpmint_target_gcc} $CPU_CFLAGS"
	DEFS="-DHAVE_GETTEXT=0 -DHAVE_MEMPCPY=1 -DHAVE_SETRESGID=0 -DHAVE_SETRESUID=0"
	make tzselect
	# -O1: at -O2 GCC writes an invalid sub.l (GCC bug 115010)
	$CC $COMMON_CFLAGS -O1 $DEFS ${STACKSIZE} -s zic.c -o zic
	# zdump with mintlib's localtime(), the one that programs use
	$CC $COMMON_CFLAGS $DEFS -DUSE_LTZ=0 ${STACKSIZE} -s zdump.c -o zdump
	$CC $COMMON_CFLAGS ${STACKSIZE} -s tzinit.c -o tzinit

	root=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
	mkdir -p $root/sbin $root/share/zoneinfo $root/share/man/man5 $root/share/man/man8
	install -m 755 zic zdump tzselect tzinit $root/sbin/
	install -m 644 tzfile.5 $root/share/man/man5/
	install -m 644 zic.8 zdump.8 tzselect.8 %{S:2} $root/share/man/man8/
	install -m 644 iso3166.tab zone.tab zone1970.tab leapseconds leap-seconds.list $root/share/zoneinfo/

	# "fat" files also hold the old format, for programs with an old mintlib
	./zic_for_build -b fat -d $root/share/zoneinfo \
		africa antarctica asia australasia europe northamerica southamerica etcetera factory backward
	ln -s /etc/localtime $root/share/zoneinfo/localtime
	[ -f $root/share/zoneinfo/Europe/Helsinki ] || exit 1

	# compress manpages
	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	rm -f *.o zic zdump tzselect tzinit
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
%license LICENSE
%doc NEWS README
%{_isysroot}%{_rpmint_target_prefix}/sbin/*
%{_isysroot}%{_rpmint_target_prefix}/share/zoneinfo
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New spec: time zone data 2026f from IANA (was 2022g, built with mintlib);
  tzinit still comes from mintlib
- Without the "posix" copy of all files and the "right" ones that count
  leap seconds
