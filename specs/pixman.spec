%define pkgname pixman

%rpmint_header

Summary:        Pixel manipulation library
Name:           %{crossmint}%{pkgname}
Version:        0.42.2
Release:        2
License:        MIT
Group:          Development/Libraries/C and C++

Packager:       %{packager}
URL:            https://gitlab.freedesktop.org/pixman/pixman

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://www.cairographics.org/releases/%{pkgname}-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  autoconf
BuildRequires:  pkgconfig
BuildRequires:  make
Provides:       %{crossmint}lib%{pkgname}-devel = %{version}

%rpmint_build_arch

%description
Pixman is a pixel manipulation library for X and cairo.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
# SpareMiNT: the test programs clash with unistd.h (access); not packaged
sed -i "s/^SUBDIRS = pixman demos test$/SUBDIRS = pixman/" Makefile.am Makefile.in

autoreconf -fiv
cp %{S:1} config.sub

%build

%rpmint_cflags
COMMON_CFLAGS+=" -fno-strict-aliasing"

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--enable-static
	--disable-shared
"

for CPU in ${ALL_CPUS}; do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}

	# SpareMiNT: no thread-local storage on MiNT (__m68k_read_tp)
	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS -DPIXMAN_NO_TLS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE}" \
	ac_cv_tls=none \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# remove obsolete pkg config files for multilibs
	%rpmint_remove_pkg_configs

	# compress manpages
	%rpmint_gzip_docs
	rm -f %{buildroot}%{_rpmint_libdir}$multilibdir/charset.alias

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	make clean
done


%install

%rpmint_cflags

%rpmint_strip_archives

%if "%{buildtype}" == "cross"
configured_prefix="%{_rpmint_target_prefix}"
%rpmint_copy_pkg_configs
%else
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


%files
%defattr(-,root,root)
%license COPYING
%{_isysroot}%{_rpmint_target_prefix}/include
%{_isysroot}%{_rpmint_target_prefix}/lib
%if "%{buildtype}" == "cross"
%{_rpmint_cross_pkgconfigdir}
%endif



%changelog
* Mon Dec 21 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Build without thread-local storage (MiNT has no __m68k_read_tp):
  PIXMAN_NO_TLS, so it doesn't matter whether a threads library is installed
- Skip the test programs (they clash with unistd.h's access)

* Mon Nov 06 2023 Thorsten Otto <admin@tho-otto.de>
- RPMint spec file
