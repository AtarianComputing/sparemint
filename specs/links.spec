%define pkgname links

%rpmint_header

Summary:        A web browser for the text screen
Name:           %{crossmint}%{pkgname}
Version:        2.29
Release:        3
License:        GPL-2.0-or-later
Group:          Productivity/Networking/Web/Browsers

Packager:       %{packager}
URL:            http://links.twibright.com/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://deb.debian.org/debian/pool/main/l/links2/links2_%{version}.orig.tar.bz2
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  %{crossmint}bzip2-devel
BuildRequires:  %{crossmint}zstd-devel
BuildRequires:  make
BuildRequires:  %{crossmint}openssl
BuildRequires:  %{crossmint}zlib
Requires:       ca-certificates

%rpmint_build_arch

%description
links shows web pages as text, with tables and frames, menus and HTTPS.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--without-x
	--disable-graphics
	--with-ssl
	--disable-ssl-pkgconfig
	--without-pthreads
	--mandir=/usr/share/man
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
	CC="${TARGET}-gcc" LIBS="-lssl -lcrypto -lz" "./configure" ${CONFIGURE_FLAGS} \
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
%doc AUTHORS NEWS README
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with openssl

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, links 2.29 (the old SpareMiNT had 0.96)
