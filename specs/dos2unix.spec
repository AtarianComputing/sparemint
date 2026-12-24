%define pkgname dos2unix

%rpmint_header

Summary:        Changes the line endings of text files
Name:           %{crossmint}%{pkgname}
Version:        7.5.7
Release:        1
License:        BSD-2-Clause
Group:          Productivity/Text/Convertors

Packager:       %{packager}
URL:            https://waterlan.home.xs4all.nl/dos2unix.html

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://deb.debian.org/debian/pool/main/d/dos2unix/dos2unix_%{version}.orig.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
dos2unix changes DOS line endings (as in most Atari text files) to those of
Unix, unix2dos does the opposite.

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

	A="ENABLE_NLS= UCS= LFS= CC=${TARGET}-gcc STRIP=${TARGET}-strip prefix=%{_rpmint_target_prefix}"
	make $A CFLAGS_OS="$CPU_CFLAGS $COMMON_CFLAGS" LDFLAGS_USER="$CPU_CFLAGS ${STACKSIZE} -s" \
		dos2unix unix2dos mac2unix unix2mac
	d=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
	mkdir -p $d/bin $d/share/man/man1
	install -m 755 dos2unix unix2dos $d/bin/
	ln -s dos2unix $d/bin/mac2unix; ln -s unix2dos $d/bin/unix2mac
	install -m 644 man/man1/dos2unix.1 $d/share/man/man1/

	# compress manpages
	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	make $A clean >/dev/null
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
%license COPYING.txt
%doc ChangeLog.txt NEWS.txt README.txt
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 7.5.7

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, dos2unix 7.5.2 (the old SpareMiNT had 3.1)
