%define pkgname cmake

%rpmint_header

Summary:        Creates makefiles for programs, whatever the system
Name:           %{pkgname}
Version:        3.31.12
Release:        2
License:        BSD-3-Clause
Group:          Development/Tools/Building
URL:            https://cmake.org/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/Kitware/CMake/releases/download/v%{version}/cmake-%{version}.tar.gz
Patch0: patches/cmake/cmake-3.31.12-mint.patch

BuildRequires:  cmake
BuildRequires:  make
BuildRequires:  %{crossmint}bzip2
BuildRequires:  %{crossmint}curl
BuildRequires:  %{crossmint}expat
BuildRequires:  %{crossmint}ncurses
BuildRequires:  %{crossmint}openssl
BuildRequires:  %{crossmint}rhash
BuildRequires:  %{crossmint}xz
BuildRequires:  %{crossmint}zlib
BuildRequires:  %{crossmint}zstd
Requires:       make
Recommends:     gcc

%rpmint_build_arch

%description
Many programs come with a CMakeLists.txt instead of a configure script. cmake
reads it and writes makefiles, or files for ninja with "-G Ninja":
"cmake -B build && cmake --build build && cmake --install build". ctest runs
the tests of such a program. cmake needs about 14 MB of memory, besides the compiler.

%package extras
Summary:        cpack and ccmake, two more programs of CMake
Group:          Development/Tools/Building
Requires:       cmake = %{version}

%description extras
cpack makes archives of a program built with cmake. ccmake shows and changes
the options of a build in the terminal.

%prep
%setup -q -n cmake-%{version}
%patch -P 0 -p1

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
# without -D_GNU_SOURCE, mintlib's headers hide strdup and others from C++11
F="$CPU_CFLAGS -fomit-frame-pointer -ffunction-sections -fdata-sections -D_GNU_SOURCE -D_POSIX_THREAD_SYSCALL_SOFT=0"
mkdir b && cd b
# -Os only for C++: mintlib has __cmsg_nxthdr() only as an inline function
# libarchive in this set is older than cmake needs, libuv needs changes
cmake .. -DCMAKE_TOOLCHAIN_FILE=%{_spm_cmake_toolchain} -DCMAKE_BUILD_TYPE=Release \
	-DCMAKE_INSTALL_PREFIX=%{_rpmint_target_prefix} \
	-DCMAKE_C_FLAGS="$F" -DCMAKE_CXX_FLAGS="$F" \
	-DCMAKE_C_FLAGS_RELEASE=-O2 -DCMAKE_CXX_FLAGS_RELEASE=-Os \
	-DCMAKE_EXE_LINKER_FLAGS="$F -s -Wl,--gc-sections -Wl,-stack,512k" \
	-DCMAKE_CXX_STANDARD_LIBRARIES="$(pkg-config --static --libs-only-l libcurl)" \
	-DCMAKE_USE_SYSTEM_LIBRARIES=ON -DCMAKE_USE_SYSTEM_LIBRARY_LIBUV=OFF \
	-DCMAKE_USE_SYSTEM_LIBRARY_JSONCPP=OFF -DCMAKE_USE_SYSTEM_LIBRARY_CPPDAP=OFF \
	-DCMAKE_USE_SYSTEM_LIBRARY_KWIML=OFF -DCMAKE_USE_SYSTEM_LIBRARY_LIBARCHIVE=OFF \
	-DBUILD_TESTING=OFF -DBUILD_QtDialog=OFF -DBUILD_CursesDialog=ON \
	-DCMake_ENABLE_DEBUGGER=OFF -DCMAKE_DOC_DIR=share/doc/packages/cmake
make %{?_smp_mflags}
make DESTDIR=%{buildroot}%{_rpmint_sysroot} install
cd %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
rm -rf share/emacs share/vim share/bash-completion share/doc
cd - >/dev/null
%rpmint_make_bin_archive %{buildtype}

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%license Copyright.txt
%{_rpmint_target_prefix}/bin/cmake
%{_rpmint_target_prefix}/bin/ctest
%{_rpmint_target_prefix}/share/cmake-*
%{_rpmint_target_prefix}/share/aclocal/cmake.m4

%files extras
%defattr(-,root,root)
%{_rpmint_target_prefix}/bin/ccmake
%{_rpmint_target_prefix}/bin/cpack

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with curl

* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 3.31.12, the last series that accepts projects for CMake < 3.5
