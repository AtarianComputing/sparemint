%define pkgname lynx
# converts between all character sets, East Asian ones included
%define full_iconv 1

%rpmint_header

Summary:        A web browser for the text screen
Name:           %{crossmint}%{pkgname}
Version:        2.9.3
Release:        5
License:        GPL-2.0-only
Group:          Productivity/Networking/Web/Browsers

Packager:       %{packager}
URL:            https://lynx.invisible-island.net/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://invisible-island.net/archives/lynx/tarballs/lynx%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  %{crossmint}libidn2
BuildRequires:  %{crossmint}zstd-devel
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses
BuildRequires:  %{crossmint}openssl
BuildRequires:  %{crossmint}zlib-devel
BuildRequires:  %{crossmint}bzip2-devel
Requires:       ncurses
Requires:       ca-certificates

%rpmint_build_arch

%description
lynx shows web pages as text, also those with https. The arrow keys move
between the links; "lynx -dump ADDRESS" writes a page to the screen or a
file.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n lynx%{version}
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
	--with-ssl
	--with-zlib
	--with-bzlib
	--with-screen=ncurses
	--enable-default-colors
	--disable-full-paths
	--with-pkg-config=no
	--libdir=/etc
"
STACKSIZE="-Wl,-stack,256k"
# the programs of SpareMiNT, not those of the build machine (empty: we have none)
export ac_cv_prog_NCURSES_CONFIG=none
export ac_cv_path_TELNET=/usr/bin/telnet ac_cv_path_ZIP=/usr/bin/zip ac_cv_path_UNZIP=/usr/bin/unzip
export ac_cv_path_ZSTD=/usr/bin/zstd ac_cv_path_UUDECODE=/usr/bin/uudecode
export ac_cv_path_BROTLI= ac_cv_path_COMPRESS= ac_cv_path_RLOGIN= ac_cv_path_TN3270=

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
	CPPFLAGS="-DUSE_OPENSSL_INCL=1" LIBS="-lcrypto -lz" \
	"./configure" ${CONFIGURE_FLAGS} \


	# (CPPFLAGS and LIBS: where ssl.h is, and what a static libssl needs. Without
	# them configure says nothing and leaves https out)
	grep -q "define USE_SSL 1" lynx_cfg.h || exit 1

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# no SSL_CERT_FILE: OpenSSL finds the certificates of ca-certificates itself
	sed -i "s|^SSL_CERT_FILE:|#&|" %{buildroot}%{_rpmint_sysroot}/etc/lynx.cfg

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
%doc AUTHORS CHANGES README
%config(noreplace) %{_isysroot}/etc/lynx.*
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with openssl

* Fri Dec 25 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- https works: configure had left it out without a word, and lynx.cfg named a
  file with certificates that doesn't exist here

* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- telnet links work and brotli is not offered, whatever the build machine has

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, lynx 2.9.3 (the old SpareMiNT had 2.8.4)
