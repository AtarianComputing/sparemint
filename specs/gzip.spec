%define pkgname gzip

%rpmint_header

Summary:        GNU Zip Compression Utilities
Name:           %{crossmint}%{pkgname}
Version:        1.15
Release:        5
License:        GPL-3.0-or-later
Group:          Productivity/Archiving/Compression


Packager:       %{packager}
URL:            http://www.gnu.org/software/gzip/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://ftp.gnu.org/gnu/gzip/gzip-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub

Patch2: patches/%{pkgname}/gzip-non-exec-stack.diff
Patch5: patches/%{pkgname}/gzip-manpage-no-date.patch
Patch6: patches/%{pkgname}/gzip-1.9-mint.patch
Patch90: patches/gzip/gzip-mint-names.patch
Patch91: patches/gzip/gzip-mint-times.patch

%rpmint_essential
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  make

%rpmint_build_arch

%description
Gzip reduces the size of the named files using Lempel-Ziv coding LZ77.
Whenever possible, each file is replaced by one with the extension .gz,
while keeping the same ownership modes and access and modification
times.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}

%patch2 -p1
%patch5 -p1
%patch6 -p1
%patch90 -p1
%patch91 -p1

cp %{S:1} build-aux/config.sub

%build

%rpmint_cflags

# zless is there whether or not the build machine has less
export ac_cv_prog_LESS=less

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--docdir=%{_rpmint_target_prefix}/share/doc/packages/%{pkgname}
	--config-cache
"
COMMON_CFLAGS+=" -O3"
STACKSIZE=-Wl,-stack,128k

create_config_cache()
{
cat <<EOF >config.cache
ac_cv_header_pthread_h=no
gl_have_pthread_h=no
EOF
	%rpmint_append_gnulib_cache
cat <<EOF >>config.cache
ac_cv_func_strerror_r=yes
ac_cv_have_decl_strerror_r=yes
gl_cv_func_working_strerror=yes
gl_cv_func_strerror_r_works=yes
EOF
}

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

	create_config_cache

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	CXXFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# remove obsolete pkg config files for multilibs
	%rpmint_remove_pkg_configs

	# compress manpages
	%rpmint_gzip_docs
	rm -f %{buildroot}%{_rpmint_libdir}$multilibdir/charset.alias

	# install via macro later
	rm -fv %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/share/doc/packages/%{pkgname}/COPYING*

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	make clean >/dev/null
done


%install

%rpmint_cflags

%rpmint_strip_archives

%if "%{buildtype}" == "cross"
configured_prefix="%{_rpmint_target_prefix}"
%rpmint_copy_pkg_configs
%else
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


%files
%defattr(-,root,root)
%license COPYING*
%doc AUTHORS README* NEWS THANKS TODO ChangeLog*
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/info/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/*/*


%post
%rpmint_install_info %{pkgname}

%preun
%rpmint_uninstall_info %{pkgname}


%changelog
* Wed Dec 30 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Files keep their exact time: odd seconds and times before 1980

* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- zless, also when less is missing on the build machine

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 1.15 (was 1.9)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- No longer requires install-info, which needs gzip itself

* Fri Apr 07 2023 Thorsten Otto <admin@tho-otto.de>
- Rewritten as RPMint spec file
- Update to version 1.9

* Fri Sep 07 2001 Frank Naumann <fnaumann@freemint.de>
- updated to 1.3

* Thu Feb 03 2000 Edgar Aichinger <eaiching@t0.or.at>
- fixed symlink bug in specfile
- changed location of manpages to /usr/share/man
- added german summary/description (release 4)

* Wed Aug 25 1999 Frank Naumann <fnaumann@cs.uni-magdeburg.de>
- compressed manpages
- correct Packager and Vendor
