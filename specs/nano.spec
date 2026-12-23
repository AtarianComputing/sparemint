%define pkgname nano

%rpmint_header

Summary:        A small, friendly text editor
Name:           %{crossmint}%{pkgname}
Version:        9.4
Release:        3
License:        GPL-3.0-or-later
Group:          Productivity/Text/Editors

Packager:       %{packager}
URL:            https://www.nano-editor.org/

Prereq:         /sbin/install-info
Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://www.nano-editor.org/dist/v9/%{pkgname}-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/nano/nano-st_mtim.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses
Requires:       ncurses

%rpmint_build_arch

%description
nano is a small and easy to use text editor. The most important keys are
shown at the bottom of the screen. It has search and replace, undo, syntax
highlighting, line numbers and several buffers.

/etc/nanorc holds the system-wide settings, ~/.nanorc your own.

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
	--disable-libmagic
	--disable-nls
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

	# syntax highlighting on, everything else at nano's defaults
	mkdir -p %{buildroot}%{_rpmint_sysroot}/etc
	sed -e 's|^# *\(include .*share/nano/\*\.nanorc\)|\1|' doc/sample.nanorc \
		> %{buildroot}%{_rpmint_sysroot}/etc/nanorc
	grep -q '^include .*/\*\.nanorc' %{buildroot}%{_rpmint_sysroot}/etc/nanorc || exit 1
	rm -f %{buildroot}%{_rpmint_infodir}/dir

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


%post
%rpmint_install_info %{pkgname}

%preun
%rpmint_uninstall_info %{pkgname}


%files
%defattr(-,root,root)
%license COPYING
%doc AUTHORS NEWS README THANKS TODO
%config(noreplace) %{_isysroot}/etc/nanorc
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/nano
%{_isysroot}%{_rpmint_target_prefix}/share/doc/nano
%{_isysroot}%{_rpmint_target_prefix}/share/info/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with ncurses

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, nano 9.4 (SpareMiNT had 1.0.0)
