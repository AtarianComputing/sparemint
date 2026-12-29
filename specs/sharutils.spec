%define pkgname sharutils

%rpmint_header

Summary:        Text files that contain others: shar and uuencode
Name:           %{crossmint}%{pkgname}
Version:        4.15.2
Release:        1
License:        GPL-3.0-or-later
Group:          Productivity/Archiving/Compression

Packager:       %{packager}
URL:            https://www.gnu.org/software/sharutils/

Prereq:         /sbin/install-info
Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://ftp.gnu.org/gnu/%{pkgname}/%{pkgname}-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
shar packs files into a shell script that unpacks itself; uuencode turns a
file into text for mail, uudecode turns it back.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
for f in $(find . -name config.sub); do cp %{S:1} $f; done

# a test that only runs on the Atari itself: popen() with "rb"
sed -i 's/as_fn_error $? "cannot run test program while cross compiling/: "not tested/' configure

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
	gl_cv_func_getopt_posix=yes
	gl_cv_func_posix_spawn_works=no
"
STACKSIZE="-Wl,-stack,256k"
COMMON_CFLAGS+=" -include libintl.h -Wl,-z,muldefs"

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
	LIBS="-lintl -liconv" \
	ac_cv_path_COMPRESS= \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	rm -f %{buildroot}%{_rpmint_infodir}/dir
	rm -rf %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/lib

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
%doc AUTHORS NEWS README
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*
%{_isysroot}%{_rpmint_target_prefix}/share/info/*


%changelog
* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 4.15.2

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, sharutils 4.15 (the old SpareMiNT had 4.2.1)
