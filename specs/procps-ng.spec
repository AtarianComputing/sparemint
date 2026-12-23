%define pkgname procps-ng

%rpmint_header

Summary:        Show running programs, memory and load: ps, top, free, w
Name:           %{crossmint}%{pkgname}
Version:        4.0.8
Release:        2
License:        GPL-2.0-or-later AND LGPL-2.1-or-later
Group:          System/Monitoring

Packager:       %{packager}
URL:            https://gitlab.com/procps-ng/procps

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://downloads.sourceforge.net/project/procps-ng/Production/%{pkgname}-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/procps-ng/procps-ng-mint.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses

%rpmint_build_arch

%description
Programs that show what the system is doing:

ps      the running programs
top     the same, updated all the time, with processor use and memory
free    how much memory is free
w       who is logged in and what they are running
pgrep   find programs by name; pkill sends them a signal
watch   run a command again and again and show its output
tload   a graph of the system load

The information comes from FreeMiNT's /kern. The other procps programs
(vmstat, slabtop, pmap, sysctl ...) need information that MiNT does not
provide; kill and uptime are in coreutils.

Mark Duckworth first ported procps-ng to MiNT, version 3.3.2 in 2015.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
cp %{S:1} config.sub
[ ! -f build-aux/config.sub ] || cp %{S:1} build-aux/config.sub

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
	--disable-shared --enable-static
	--disable-numa --disable-pidwait --disable-pidof --disable-kill --disable-modern-top
	--disable-harden-flags
	ac_cv_func_malloc_0_nonnull=yes
	ac_cv_func_realloc_0_nonnull=yes
"
STACKSIZE="-Wl,-stack,256k"
PROGS="src/ps/pscommand src/top/top src/free src/pgrep src/pkill src/tload src/w src/watch"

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
	CPPFLAGS="-include $PWD/local/mint.h -D__thread=" \
	NCURSES_CFLAGS=" " NCURSES_LIBS="-lncursesw -ltinfow" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags} $PROGS
	mkdir -p %{buildroot}%{_rpmint_bindir} %{buildroot}%{_rpmint_mandir}/man1
	for p in $PROGS; do
		n=${p##*/}
		test $n != pscommand || n=ps
		install -m 755 $p %{buildroot}%{_rpmint_bindir}/$n
		install -m 644 man/$n.1 %{buildroot}%{_rpmint_mandir}/man1/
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
%license COPYING
%doc AUTHORS ChangeLog README.md
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First package: procps-ng 4.0.8 with a new MiNT patch. Mark Duckworth's
  package of version 3.3.2 (2015) showed that /kern has what ps and top need
