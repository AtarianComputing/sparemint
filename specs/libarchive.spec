%define pkgname libarchive
# converts between all character sets, East Asian ones included
%define full_iconv 1

%rpmint_header

Summary:        Creates and reads several different streaming archive formats
%if "%{buildtype}" == "cross"
Name:           cross-mint-%{pkgname}
%else
Name:           %{pkgname}
%endif
Version:        3.8.12
Release:        2
License:        BSD-2-Clause
Group:          Productivity/Archiving/Compression

Packager:       Thorsten Otto <admin@tho-otto.de>
URL:            http://rhash.anz.ru/?l=en

Prefix:         %{_prefix}
Docdir:         %{_prefix}/share/doc
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/libarchive/libarchive/releases/download/v%{version}/libarchive-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/%{pkgname}/libarchive-mint-filetypes.patch
Patch1: patches/%{pkgname}/libarchive-low-memory.patch
Patch90: patches/libarchive/libarchive-mint-names.patch

%rpmint_essential
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libtool
BuildRequires:  pkgconfig
BuildRequires:  m4
BuildRequires:  make
%if "%{buildtype}" == "cross"
BuildRequires:  cross-mint-bzip2-devel
BuildRequires:  cross-mint-zlib-devel
BuildRequires:  cross-mint-xz-devel
BuildRequires:  cross-mint-zstd-devel
BuildRequires:  cross-mint-libxml2-devel
%else
BuildRequires:  libbz2-devel
BuildRequires:  zlib-devel
BuildRequires:  xz
BuildRequires:  zstd-devel
BuildRequires:  libxml2-devel
%endif

%rpmint_build_arch

%description
Libarchive is a programming library that can create and read several
different streaming archive formats, including most popular tar
variants and several cpio formats. It can also write shar archives and
read ISO9660 CDROM images. The bsdtar program is an implementation of
tar(1) that is built on top of libarchive. It started as a test
harness, but has grown and is now the standard system tar for FreeBSD 5
and 6.

%prep
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch1 -p1
%patch90 -p1

cp %{S:1} build/autoconf/config.sub
# mintlib's st_mtim only has the nanoseconds
sed -i 's/st_mtim\.tv_sec/st_mtime/' unzip/bsdunzip.c

%build

%rpmint_cflags

COMMON_CFLAGS="-O2 -fomit-frame-pointer"
CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
    --docdir=%{_rpmint_target_prefix}/share/doc/%{pkgname}
    --disable-shared
    --enable-static
    --enable-bsdcpio
    --without-openssl
"

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

for CPU in ${ALL_CPUS}; do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE}" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir
	echo '#undef HAVE_PTHREAD_H' >> config.h

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install
	# no library path of the build machine
	sed -i 's@ [^ ]*/libiconv\.a@@g' %{buildroot}%{_rpmint_libdir}$multilibdir/pkgconfig/libarchive.pc

	# compress manpages
	%rpmint_gzip_docs
	rm -f %{buildroot}%{_rpmint_libdir}$multilibdir/charset.alias
	# remove obsolete pkg config files for multilibs
	%rpmint_remove_pkg_configs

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
%if "%{buildtype}" == "cross"
%{_rpmint_bindir}
%{_rpmint_includedir}
%{_rpmint_libdir}
%{_rpmint_cross_pkgconfigdir}
%{_rpmint_datadir}
%else
%{_rpmint_target_prefix}/bin
%{_rpmint_target_prefix}/include
%{_rpmint_target_prefix}/lib
%{_rpmint_target_prefix}/share
%endif



%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 3.8.12 (security and bug fixes)
- bsdtar: 7-Zip and xz archives also on machines with less memory

* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- libarchive.pc: no path of the build machine

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack for the programs (256 KB)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 3.8.11 (was 3.3.2)

* Tue Mar 7 2023 Thorsten Otto <admin@tho-otto.de>
- RPMint spec file
