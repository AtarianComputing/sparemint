%define pkgname psmisc

%rpmint_header

Summary:        Show the process tree and stop programs by name
Name:           %{crossmint}%{pkgname}
Version:        23.7
Release:        3
License:        GPL-2.0-or-later
Group:          System/Monitoring

Packager:       %{packager}
URL:            https://gitlab.com/psmisc/psmisc

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://downloads.sourceforge.net/project/psmisc/psmisc/%{pkgname}-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/psmisc/psmisc-mint.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses

%rpmint_build_arch

%description
pstree shows the running programs as a tree: which one started which.
killall sends a signal to all programs with a given name, usually to stop
them.

The other psmisc programs (fuser, prtstat, pslog, peekfd) need information
that MiNT does not provide.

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
	--disable-statx
	--disable-harden-flags
	ac_cv_func_malloc_0_nonnull=yes
	ac_cv_func_realloc_0_nonnull=yes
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

	make %{?_smp_mflags} src/pstree src/killall
	mkdir -p %{buildroot}%{_rpmint_bindir} %{buildroot}%{_rpmint_mandir}/man1
	install -m 755 src/pstree src/killall %{buildroot}%{_rpmint_bindir}/
	ln -s pstree %{buildroot}%{_rpmint_bindir}/pstree.x11
	install -m 644 doc/pstree.1 doc/killall.1 %{buildroot}%{_rpmint_mandir}/man1/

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
- Larger stack for the programs (256 KB)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, psmisc 23.7 (SpareMiNT had 19)
