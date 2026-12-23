%define pkgname faad2

%rpmint_header

Summary:        Freeware Advanced Audio (AAC) Decoder including SBR decoding
Name:           %{crossmint}%{pkgname}
Version:        2.11.4
Release:        2
License:        GPL-2.0-or-later
Group:          Development/Libraries/C and C++

Packager:       %{packager}
URL:            https://github.com/knik0/faad2

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/knik0/faad2/archive/refs/tags/%{version}.tar.gz#/faad2-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  autoconf
BuildRequires:  pkgconfig
BuildRequires:  make
Provides:       %{crossmint}lib%{pkgname}-devel = %{version}

%rpmint_build_arch

%description
FAAD2 is a HE, LC, MAIN and LTP profile, MPEG2 and MPEG-4 AAC decoder.
FAAD2 includes code for SBR (HE AAC) decoding.
FAAD2 is licensed under the GPL.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}


%build

%rpmint_cflags
COMMON_CFLAGS+=" -fno-strict-aliasing"

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


for CPU in ${ALL_CPUS}; do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}

	rm -rf b && cmake -S . -B b \
		-DCMAKE_BUILD_TYPE=Release \
		-DCMAKE_INSTALL_PREFIX=%{_rpmint_target_prefix} \
		-DCMAKE_INSTALL_LIBDIR=lib$multilibdir \
		-DBUILD_SHARED_LIBS=OFF \
		-DFAAD_BUILD_CLI=$(test "%{buildtype}" = "$CPU" && echo ON || echo OFF) \
		-DCMAKE_SYSTEM_NAME="${TARGET##*-}" \
		-DCMAKE_C_COMPILER="${TARGET}-gcc" \
		-DCMAKE_C_FLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
		-DCMAKE_TOOLCHAIN_FILE="%{_spm_cmake_toolchain}"
	make -C b VERBOSE=1 %{?_smp_mflags}
	make -C b DESTDIR=%{buildroot}%{_rpmint_sysroot} install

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

	rm -rf b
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
%doc AUTHORS ChangeLog README*
%{_isysroot}%{_rpmint_target_prefix}/include
%{_isysroot}%{_rpmint_target_prefix}/lib
%if "%{buildtype}" != "cross"
%{_isysroot}%{_rpmint_target_prefix}/bin
%endif
%{_isysroot}%{_rpmint_target_prefix}/share/man
%if "%{buildtype}" == "cross"
%{_rpmint_cross_pkgconfigdir}
%endif



%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 2.11.4 (was 2.10.1)

* Mon Nov 06 2023 Thorsten Otto <admin@tho-otto.de>
- RPMint spec file
