%define pkgname ncftp

%rpmint_header

Summary:        An easy FTP client
Name:           %{crossmint}%{pkgname}
Version:        3.2.7
Release:        3
License:        ClArtistic
Group:          Productivity/Networking/Ftp/Clients

Packager:       %{packager}
URL:            https://www.ncftp.com/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://deb.debian.org/debian/pool/main/n/ncftp/ncftp_%{version}.orig.tar.xz
Source1: patches/automake/mintelf-config.sub
Patch90: patches/ncftp/ncftp-mint-names.patch

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
ncftp is an FTP client with bookmarks, command line editing, and copying of
whole folders; ncftpget and ncftpput do the same from scripts.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch90 -p1
for f in $(find . -name config.sub); do cp %{S:1} $f; done
# configure asks the build machine what system it is
sed -i 's/^os=`uname -s.*/os=freemint/; s/^arch=`uname -m.*/arch=m68k/' configure

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--without-curses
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
	CC="${TARGET}-gcc" ac_cv_prog_cc_cross=yes "./configure" ${CONFIGURE_FLAGS} \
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
%license doc/LICENSE.txt
%doc README.txt
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, ncftp 3.2.7 (the old SpareMiNT had 3.0)
