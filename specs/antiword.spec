%define pkgname antiword

%rpmint_header

Summary:        Shows Microsoft Word documents as text
Name:           %{crossmint}%{pkgname}
Version:        0.37
Release:        2
License:        GPL-2.0-or-later
Group:          Productivity/Text/Convertors

Packager:       %{packager}
URL:            http://www.winfield.demon.nl/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://deb.debian.org/debian/pool/main/a/antiword/antiword_%{version}.orig.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
antiword reads .doc files of Word 2 to 2003 and prints their text, or turns
them into PostScript.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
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

	make -f Makefile.Linux clean
	make -f Makefile.Linux CC=${TARGET}-gcc LD=${TARGET}-gcc \
		CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS -DNDEBUG -DGLOBAL_ANTIWORD_DIR=\\\"/usr/share/antiword\\\"" \
		LDFLAGS="$CPU_CFLAGS $STACKSIZE -s" all
	R=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
	mkdir -p $R/bin $R/share/antiword $R/share/man/man1
	cp antiword $R/bin/; cp Resources/*.txt Resources/fontnames $R/share/antiword/; cp Docs/antiword.1 $R/share/man/man1/

	# compress manpages
	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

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
%license Docs/COPYING
%doc Docs/ChangeLog Docs/ReadMe
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/antiword
%{_isysroot}%{_rpmint_target_prefix}/share/man/man1/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New package, antiword 0.37
