%define pkgname ghostscript

%rpmint_header

Summary:        Shows, prints and converts PostScript and PDF
Name:           %{crossmint}%{pkgname}
Version:        10.08.1
Release:        1
License:        AGPL-3.0-or-later
Group:          Productivity/Office/Other

Packager:       %{packager}
URL:            https://www.ghostscript.com/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/ArtifexSoftware/ghostpdl-downloads/releases/download/gs10081/ghostscript-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
Ghostscript turns PostScript and PDF files into images or into the language
of a printer, and makes PDF files. It needs about 20 MB of free memory.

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
	--disable-cups
	--without-libidn
	--disable-gtk
	--with-drivers=FILES
	--without-tesseract
	--disable-compile-inits
"
STACKSIZE="-Wl,-stack,512k"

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

	rm -rf %{buildroot}%{_rpmint_mandir}/de %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/share/{ghostscript/*/{examples,doc},doc/ghostscript}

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
%doc doc/News.html
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/ghostscript
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 10.08.1 (security fixes)

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, ghostscript 10.04.0 (the old SpareMiNT had 5.50)
