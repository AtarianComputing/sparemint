%define pkgname mintlib
# the commit our cross toolchain is built from (toolchain-sources.txt on the site)
%define commit 3c66ef3453b8c0d9f1d4d1051d11d27bbd4529b7

%rpmint_header

Summary:        C library and headers for FreeMiNT programs
Name:           %{pkgname}
Version:        0.60.1.20261220
Release:        2
License:        LGPL-2.1-or-later AND GPL-2.0-or-later
Group:          System/Libraries
URL:            https://github.com/freemint/mintlib

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/freemint/mintlib/archive/%{commit}.tar.gz#/mintlib-%{commit}.tar.gz
Patch0: patches/mintlib/0005-Fix-heap-overflow-in-getaddrinfo-with-AI_CANONNAME.patch
Patch1: patches/mintlib/0006-access-root-needs-an-x-bit.patch
Patch2: patches/mintlib/0007-MB_LEN_MAX-6.patch
Patch3: patches/mintlib/0008-strndup-reads-past-n.patch

Requires:       fdlibm
Provides:       libc-devel mintlib-devel

%rpmint_build_arch

%description
The MiNTLib, the C library for FreeMiNT, with its header files: needed to
compile programs. For the 68000, the 68020 to 68060 and ColdFire. The
mathematical functions are in fdlibm.

%prep
%setup -q -n mintlib-%{commit}
%patch0 -p1
%patch1 -p1
%patch2 -p1
%patch3 -p1
# the libraries come from the toolchain: it must be the same source
grep -q "%{commit}" %{_rpmint_installdir}/../SOURCES.txt || {
	echo "the toolchain was not built from commit %{commit}" >&2; exit 1; }

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
D=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
A="SHELL=/bin/bash CROSS_TOOL=${TARGET} WITH_V4E_LIB=yes WITH_DEBUG_LIB=no"
make $A %{?_smp_mflags}
make $A prefix=$D install
cd $D
# timezone is a package of its own; no libraries for 16 bit int and fastcall
rm -rf sbin share/zoneinfo share/man/man8 share/man/man5/tzfile* share/man/man3/*zone* lib/mshort lib/mfastcall lib/*/mshort lib/*/mfastcall
cd - >/dev/null
%rpmint_gzip_docs
%rpmint_make_bin_archive %{buildtype}

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%license COPYING COPYING.LIB
%doc README* NEWS
%{_rpmint_target_prefix}/include
%{_rpmint_target_prefix}/lib
%{_rpmint_target_prefix}/share/man/*/*

%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- The same fixes as in the C library our own programs are linked with: access()
  for root, MB_LEN_MAX, strndup()

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version, from the sources of our cross toolchain
