%define pkgname recode

%rpmint_header

Summary:        Converts texts between character sets, also Atari ST
Name:           %{pkgname}
Version:        3.7.17
Release:        1
License:        GPL-3.0-or-later AND LGPL-3.0-or-later
Group:          Productivity/Text/Convertors
URL:            https://github.com/rrthomas/recode

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/rrthomas/recode/releases/download/v%{version}/recode-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub

BuildRequires:  make
Prereq:         /sbin/install-info
BuildRequires:  cross-mint-libiconv

%rpmint_build_arch

%description
recode converts a text from one character set to another, about 300 of them,
and the ends of lines as well:

  recode atarist..utf8 file.txt      (in the file itself)
  recode utf8..atarist < in > out
  recode -l                          lists the character sets

It also knows HTML, LaTeX, Base64 and quoted-printable.

%prep
%setup -q -n recode-%{version}
cp %{S:1} build-aux/config.sub

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
D=%{buildroot}%{_rpmint_sysroot}
ac_cv_prog_CYTHON= ac_cv_func_vfork=no ac_cv_func_vfork_works=no \
CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS -s -Wl,-stack,256k" \
./configure --host=${TARGET} --prefix=%{_rpmint_target_prefix} --disable-shared --disable-nls
make %{?_smp_mflags} -C lib
make %{?_smp_mflags} -C src
make -C src DESTDIR=$D install
mkdir -p $D/usr/share/info; install -m 644 doc/recode.info $D/usr/share/info/
rm -rf $D/usr/lib $D/usr/include
%rpmint_gzip_docs
%rpmint_make_bin_archive %{buildtype}

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%post
%rpmint_install_info %{pkgname}

%preun
%rpmint_uninstall_info %{pkgname}


%files
%defattr(-,root,root)
%license COPYING
%doc AUTHORS NEWS README TODO
%{_rpmint_target_prefix}/bin/recode
%{_rpmint_target_prefix}/share/man/man1/*
%{_rpmint_target_prefix}/share/info/*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 3.7.17
