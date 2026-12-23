%define pkgname mintbin
# the commit our cross toolchain is built from (toolchain-sources.txt on the site)
%define commit 536a0419562ffe9352715fe8e6bbea842b593735

%rpmint_header

Summary:        Tools for MiNT executables: stack, flags and others
Name:           %{pkgname}
Version:        0.4
Release:        2
License:        GPL-2.0-or-later
Group:          Development/Tools/Building
URL:            https://github.com/freemint/mintbin

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/freemint/mintbin/archive/%{commit}.tar.gz#/mintbin-%{commit}.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_build_arch

%description
Tools to look at and change things in finished programs: stack for the stack
size, flags for the program flags (memory type, protection), and others.

%prep
%setup -q -n mintbin-%{commit}
find . -name config.sub -exec cp %{S:1} {} \;

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" LDFLAGS="$CPU_CFLAGS -s" \
	./configure --host=${TARGET} --prefix=%{_rpmint_target_prefix} --disable-nls
make
make DESTDIR=%{buildroot}%{_rpmint_sysroot} install
rm -f %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/bin/-*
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
%license COPYING
%{_rpmint_target_prefix}/bin/*
%{_rpmint_target_prefix}/include/*
%{_rpmint_target_prefix}/share

%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version, from the sources of our cross toolchain
