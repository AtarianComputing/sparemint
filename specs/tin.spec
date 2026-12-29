%define pkgname tin
# converts between all character sets, East Asian ones included
%define full_iconv 1

%rpmint_header

Summary:        A newsreader for Usenet
Name:           %{crossmint}%{pkgname}
Version:        2.6.7
Release:        6
License:        BSD-3-Clause
Group:          Productivity/Networking/News/Clients

Packager:       %{packager}
URL:            http://www.tin.org/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://deb.debian.org/debian/pool/main/t/tin/tin_%{version}~20260927.orig.tar.xz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  %{crossmint}curl
BuildRequires:  %{crossmint}libidn2
BuildRequires:  %{crossmint}libpsl
BuildRequires:  %{crossmint}libssh2
BuildRequires:  %{crossmint}libunistring
BuildRequires:  %{crossmint}nghttp2
BuildRequires:  %{crossmint}openssl
BuildRequires:  %{crossmint}zlib
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses
Requires:       ncurses

%rpmint_build_arch

%description
tin reads and writes Usenet articles, from a news server or from local files,
sorted by thread.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}~20260927
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--without-ispell
	--with-screen=ncursesw
	--disable-ipv6
"
STACKSIZE="-Wl,-stack,256k"
export LIBS="-lintl -liconv"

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

	# these two are in the mutt package
	rm -f %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/share/man/man5/{mbox,mmdf}.5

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
%license README
%doc README doc/CHANGES
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/locale/*/LC_MESSAGES/tin.mo
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with curl

* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with openssl

* Fri Dec 25 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with the current list of domain endings in libpsl

* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with libpsl

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, tin 2.6.7 (the old SpareMiNT had 1.4)
