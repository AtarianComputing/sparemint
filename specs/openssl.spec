%define pkgname openssl

%rpmint_header

# tsget.pl (timestamp client in /etc/ssl/misc) uses WWW::Curl::Easy, which
# is not part of perl; do not let it make openssl uninstallable
%global __requires_exclude ^perl\\(WWW::Curl::Easy\\)$
Summary:        Secure Sockets and Transport Layer Security
Name:           %{crossmint}%{pkgname}
Version:        3.5.10
Release:        4
License:        Apache-2.0
Group:          Productivity/Networking/Security

Packager:       Thorsten Otto <admin@tho-otto.de>
URL:            https://www.openssl.org/

Prefix:         %{_prefix}
Docdir:         %{_prefix}/share/doc
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/openssl/openssl/releases/download/openssl-%{version}/%{pkgname}-%{version}.tar.gz
Source1: patches/openssl/50-mint.conf
Patch0: patches/openssl/openssl-no-threads-no-atomics.patch
Patch1: patches/openssl/openssl-m68k-multiply.patch

%rpmint_essential
BuildRequires:  pkgconfig
BuildRequires:  %{crossmint}zlib
Provides:       pkgconfig(%{crossmint}libssl) = %{version}
Provides:       pkgconfig(%{crossmint}libcrypto) = %{version}
Provides:       pkgconfig(%{crossmint}openssl) = %{version}

%rpmint_build_arch

%define SSLETCDIR /etc/ssl

%description
OpenSSL encrypts connections: https in curl, wget and git, and the logins of
ssh use it. This package has the openssl program and the libraries.

3.5 is a long-term version, with security fixes until April 2030. Left out,
because nothing in SpareMiNT uses them: QUIC, DTLS, engines, SRP, CMP,
timestamps, certificate transparency and binary-field curves.

The manual pages for programmers are in the package openssl-doc.

%if "%{buildtype}" != "cross"
%package doc
Summary:        Manual pages for programmers who use OpenSSL's libraries
Group:          Documentation

%description doc
The manual pages of OpenSSL's functions (sections 3 and 7), more than 6000
files. The pages for the openssl program are in the package openssl.
%endif

%prep
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch1 -p1
cp %{S:1} Configurations/50-mint.conf


%build

%rpmint_cflags

CONFIGURE_FLAGS="--prefix=%{_rpmint_target_prefix} --cross-compile-prefix=${TARGET}- ${CONFIGURE_FLAGS_AMIGAOS}
	--openssldir=%{SSLETCDIR}
	no-shared no-threads no-asm no-async no-dso no-module no-tests
	no-quic no-dtls no-engine no-srp no-cmp no-ts no-ct no-ec2m
	no-afalgeng no-ktls no-secure-memory zlib
"

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

targetconf_000=mint
targetconf_020=mint020
targetconf_v4e=mintv4e


for CPU in ${ALL_CPUS}; do
	eval targetconf=\${targetconf_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	"./Configure" ${CONFIGURE_FLAGS} --libdir=lib$multilibdir $targetconf

	make %{?_smp_mflags}
	make MANDIR=%{_rpmint_target_prefix}/share/man DESTDIR=%{buildroot}%{_rpmint_sysroot} install_sw install_ssldirs install_man_docs

	# compress manpages
	%rpmint_gzip_docs
	# remove obsolete pkg config files for multilibs
	%rpmint_remove_pkg_configs

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	make distclean
done


%install

%rpmint_cflags

%rpmint_strip_archives

%if "%{buildtype}" == "cross"
configured_prefix="%{_rpmint_target_prefix}"
%rpmint_copy_pkg_configs
%else
rm -rf %{buildroot}/etc
mv %{buildroot}%{_rpmint_sysroot}/etc %{buildroot}/etc
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


%files
%defattr(-,root,root)
%if "%{buildtype}" == "cross"
%{_rpmint_bindir}
%{_rpmint_includedir}
%{_rpmint_libdir}
%{_rpmint_cross_pkgconfigdir}/*.pc
%{_rpmint_datadir}
%{_rpmint_sysroot}%{SSLETCDIR}
%else
%{_rpmint_target_prefix}/bin
%{_rpmint_target_prefix}/include
%{_rpmint_target_prefix}/lib
%{_rpmint_target_prefix}/share
%exclude %{_rpmint_target_prefix}/share/man/man3
%exclude %{_rpmint_target_prefix}/share/man/man7
%{SSLETCDIR}

%files doc
%defattr(-,root,root)
%{_rpmint_target_prefix}/share/man/man3/*
%{_rpmint_target_prefix}/share/man/man7/*
%endif




%changelog
* Fri Jan 01 2027 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- The 6400 manual pages for programmers are in the new package openssl-doc.
  With them, rpm could not install openssl on a computer with 14 MB

* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- RSA, elliptic curves and X25519 are several times faster on a 68020 to
  68040: the program uses their 32 x 32 = 64 bit multiplication when the
  processor has it. A 68060 gets loops of its own

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out
- No cas instruction, which a 68060 has only for aligned addresses

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 3.5.10, a long-term version; 1.1.1 gets no public security
  fixes any more. No source patches needed, only MiNT's build settings
- Without QUIC, DTLS, engines, SRP, CMP, TS, CT and binary-field curves

* Sun Dec 20 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- man1/passwd.1 renamed openssl-passwd.1 (passwd.1 is shadow's)
* Sat Dec 19 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Do not require perl(WWW::Curl::Easy) (only tsget.pl uses it)

* Mon Sep 18 2023 Thorsten Otto <admin@tho-otto.de>
- Fix missing 68020 & coldfire libraries

* Sun Mar 5 2023 Thorsten Otto <admin@tho-otto.de>
- Rewritten as RPMint spec file
- Upgraded to 1.1.1p

* Thu Dec 09 2010 Keith Scroggins <kws@radix.net>
- Upgraded to 1.0.0c

* Mon Dec 06 2010 Keith Scroggins <kws@radix.net>
- Upgraded to 1.0.0b

* Wed Jun 09 2010 Keith Scroggins <kws@radix.net>
- Upgraded to 1.0.0a and added the ability to Cross Compile the RPM

* Sun May 23 2010 Keith Scroggins <kws@radix.net>
- Upgraded to 1.0.0 and incorporated assembly code from Howard Chu for 68020+
- target.

* Tue Jan 19 2010 Keith Scroggins <kws@radix.net>
- Modified to build libraries for 68000 / 68020-60 / 5475

* Sat Jan 16 2010 Keith Scroggins <kws@radix.net>
- Updated to the latest version of OpenSSL.

* Wed May 6 2009 Keith Scroggins <kws@radix.net>
- Updated to the latest version of OpenSSL.

* Sun Mar 1 2009 Keith Scroggins <kws@radix.net>
- Updated to the latest version of OpenSSL.

* Fri Mar 19 2004 Keith Scroggins <kws@radix.net>
- Updated package to the latest security fixed version

* Mon Feb 9 2004 Keith Scroggins <kws@radix.net>
- Updated packaged to the latest version (had a security fix) and compiled
- against the newest MiNTLib release.

* Tue Oct 14 2003 Keith Scroggins <kws@radix.net>
- Updated package to the latest secure version of OpenSSL and fixed the patches
- to apply to this version.  Otherwise, patches are the same as the original
- packagers.

* Tue Dec 05 2000 Thomas Binder <gryf@hrzpub.tu-darmstadt.de>
- recompiled with correct gcc optimizations

* Sun Nov 26 2000 Thomas Binder <gryf@hrzpub.tu-darmstadt.de>
- initial release for Sparemint, based on original .spec-file found
  in openssl-0.9.6.tar.gz
