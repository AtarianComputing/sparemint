%define pkgname figlet

%rpmint_header

Summary:        Writes text in large letters
Name:           %{crossmint}%{pkgname}
Version:        2.2.5
Release:        2
License:        BSD-3-Clause
Group:          Amusements/Toys

Packager:       %{packager}
URL:            http://www.figlet.org/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://deb.debian.org/debian/pool/main/f/figlet/figlet_%{version}.orig.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
figlet writes text in large letters made of ordinary characters, in many
styles: figlet Atari.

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

	# without TOIlet fonts: with them, every letter comes out as commas
	make XCFLAGS= CC=${TARGET}-gcc LD=${TARGET}-gcc CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
		LDFLAGS="$CPU_CFLAGS ${STACKSIZE} -s" prefix=%{_rpmint_target_prefix} \
		MANDIR=%{_rpmint_target_prefix}/share/man
	make XCFLAGS= DESTDIR=%{buildroot}%{_rpmint_sysroot} prefix=%{_rpmint_target_prefix} \
		MANDIR=%{_rpmint_target_prefix}/share/man install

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
%license LICENSE
%doc CHANGES FAQ README
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/figlet
%{_isysroot}%{_rpmint_target_prefix}/share/man/man6/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, figlet 2.2.5 (the old SpareMiNT had 2.2)
