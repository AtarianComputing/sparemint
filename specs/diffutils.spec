%define pkgname diffutils

%rpmint_header

Summary:        GNU diff Utilities
Name:           %{crossmint}%{pkgname}
Version:        3.12
Release:        2
License:        GFDL-1.2 and GPL-3.0-or-later
Group:          Productivity/Text/Utilities

Prereq:         /sbin/install-info

Packager:       %{packager}
URL:            https://www.gnu.org/software/diffutils/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://ftp.gnu.org/gnu/diffutils/diffutils-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub


%rpmint_essential
BuildRequires:  autoconf
BuildRequires:  libtool
BuildRequires:  make

%rpmint_build_arch

%description
The GNU diff utilities find differences between files. diff is used to
make source code patches, for instance.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}

# gnulib's own tests want threads
sed -i '/^SUBDIRS/s, gnulib-tests,,' Makefile.in
# mintlib has no SA_RESTART
sed -i 's/! SA_RESTART/1/' lib/cmpbuf.c
sed -i 's/= SA_RESTART;/= 0;/' src/sdiff.c

cp %{S:1} build-aux/config.sub

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
	--disable-shared
	--config-cache
"
STACKSIZE="-Wl,-stack,128k"

create_config_cache()
{
cat <<EOF >config.cache
ac_cv_header_pthread_h=no
gl_have_pthread_h=no
gl_cv_func_strcasecmp_works=yes
EOF
	%rpmint_append_gnulib_cache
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
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	# ignore any PR program found on the build system
cat << EOF >> lib/config.h
#undef PR_PROGRAM
#define PR_PROGRAM "/usr/bin/pr"
EOF

	# make sure man-pages are not regenerated using help2man,
	# it tries to execute the just build programs
	touch man/*.1

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# remove obsolete pkg config files for multilibs
	%rpmint_remove_pkg_configs

	# compress manpages
	%rpmint_gzip_docs
	rm -f %{buildroot}%{_rpmint_libdir}$multilibdir/charset.alias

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
%license COPYING
%doc ABOUT-NLS AUTHORS COPYING ChangeLog NEWS README THANKS TODO
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share


%post
%rpmint_install_info %{pkgname}

%preun
%rpmint_uninstall_info %{pkgname}

%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 3.12 (was 3.6)

* Thu Apr 06 2023 Thorsten Otto <admin@tho-otto.de>
- Rewritten as RPMint spec file
- Update to version 8.32

* Wed Aug 11 1999 Guido Flohr <gufl0000@stud.uni-sb.de>
- Changed vendor to Sparemint.
