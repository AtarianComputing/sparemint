%define pkgname lrzsz

%rpmint_header

Summary:        File transfer over a serial line: zmodem, ymodem, xmodem
Name:           %{crossmint}%{pkgname}
Version:        0.12.21
Release:        3
License:        GPL-2.0-or-later
Group:          Productivity/Networking/Other

Packager:       %{packager}
URL:            https://www.ohse.de/uwe/software/lrzsz.html

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://deb.debian.org/debian/pool/main/l/lrzsz/lrzsz_%{version}.orig.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch90: patches/lrzsz/lrzsz-mint-names.patch

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
sz and rz send and receive files over a serial line, with the zmodem
protocol; sb, rb, sx and rx use the older ymodem and xmodem. minicom uses
them.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n lrzsz-990823
%patch90 -p1
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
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

	# an old configure: it needs the name of the compiler
	export CC=${TARGET}-gcc ac_cv_prog_cc_cross=yes
	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	A="ACLOCAL=: AUTOCONF=: AUTOMAKE=: AUTOHEADER=:"
	make $A
	make $A prefix=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix} \
		mandir=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/share/man install

	for p in rz sz rb sb rx sx; do mv %{buildroot}%{_rpmint_bindir}/l$p %{buildroot}%{_rpmint_bindir}/$p; done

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
%license COPYING
%doc AUTHORS NEWS README
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, lrzsz 0.12.21 (the old SpareMiNT had 0.12.20)
