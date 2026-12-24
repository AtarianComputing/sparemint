%define pkgname libwebp

%rpmint_header

Summary:        Library and tools for the WebP graphics format
Name:           %{crossmint}%{pkgname}
Version:        1.6.0
Release:        2
License:        BSD-3-Clause
Group:          Development/Libraries/C and C++

Packager:       Thorsten Otto <admin@tho-otto.de>
URL:            https://chromium.googlesource.com/webm/libwebp

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://storage.googleapis.com/downloads.webmproject.org/releases/webp/libwebp-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/libwebp/libwebp-1.6.0-mint.patch

%rpmint_essential
BuildRequires:  %{crossmint}jpeg
BuildRequires:  %{crossmint}libpng
BuildRequires:  %{crossmint}tiff-devel
BuildRequires:  %{crossmint}zlib
BuildRequires:  %{crossmint}zstd-devel
BuildRequires:  autoconf
BuildRequires:  libtool
BuildRequires:  make
Provides:       %{crossmint}libwebp-devel
Provides:       %{crossmint}libwebp-tools

%rpmint_build_arch

%description
WebP codec is a library to encode and decode images in WebP format.
This package contains the library that can be used in other programs to
add WebP support, as well as the command line tools &apos;cwebp&apos; and &apos;dwebp&apos;
to compress and decompress images respectively.</br>

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1

autoreconf -fiv
rm -f config.sub
cp %{S:1} config.sub

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

#
# SDL is only needed for the example
#
CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--disable-sdl
	--disable-threading
	--enable-libwebpmux
	--enable-libwebpdemux
	--enable-libwebpdecoder
	--enable-libwebpextras
"

for CPU in ${ALL_CPUS}; do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	CXXFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE}" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make V=1 %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install
	# programs only ask for -lwebp: put the SharpYuv part into it
	for l in %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/lib$multilibdir/libwebp.a; do
		rm -rf sy && mkdir sy && (cd sy && ${ar} x ${l%/*}/libsharpyuv.a && ${ar} r $l *.o && ${ranlib} $l)
		rm -rf sy
	done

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
	%else
	%{_rpmint_target_strip} %{buildroot}%{_rpmint_bindir}/* || :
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
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


%files
%defattr(-,root,root)
%doc COPYING
%doc PATENTS
%doc AUTHORS
%doc NEWS
%doc README.md
%doc doc/*
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/include/webp/*.h
%{_isysroot}%{_rpmint_target_prefix}/include/webp/sharpyuv
%{_isysroot}%{_rpmint_target_prefix}/lib
%{_isysroot}%{_rpmint_target_prefix}/share
%if "%{buildtype}" == "cross"
%{_rpmint_cross_pkgconfigdir}
%endif



%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 1.6.0 (was 1.3.2)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with jpeg, libpng, xz, zlib

* Mon Dec 21 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Package the sharpyuv headers (new in 1.3)

* Fri Oct 14 2023 Thorsten Otto <admin@tho-otto.de>
- Update to version 1.3.2

* Fri Mar 31 2023 Thorsten Otto <admin@tho-otto.de>
- RPMint spec file
