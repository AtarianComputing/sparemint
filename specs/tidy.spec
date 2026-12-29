%define pkgname tidy

%rpmint_header

Summary:        Checks and cleans up HTML pages
Name:           %{pkgname}
Version:        5.8.0
Release:        1
License:        W3C
Group:          Productivity/Text/Utilities
URL:            https://www.html-tidy.org/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/htacg/tidy-html5/archive/refs/tags/%{version}.tar.gz#/tidy-html5-%{version}.tar.gz

BuildRequires:  cmake
BuildRequires:  make

%rpmint_build_arch

%description
tidy finds mistakes in HTML pages, such as a missing end tag, and corrects them.
It can indent a page, turn it into XHTML and remove what Word leaves in its
pages: "tidy -indent -modify page.html".

%prep
%setup -q -n tidy-html5-%{version}

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
# the manual page is written by tidy itself (and xsltproc): a tidy for the build machine
mkdir host && cd host
cmake .. -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DBUILD_SHARED_LIB=OFF
make %{?_smp_mflags} tidy man
cd ..
mkdir b && cd b
cmake .. -DCMAKE_TOOLCHAIN_FILE=%{_spm_cmake_toolchain} -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
	-DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIB=OFF -DSUPPORT_CONSOLE_APP=ON \
	-DCMAKE_C_FLAGS="$CPU_CFLAGS -fomit-frame-pointer -DSUPPORT_POSIX_MAPPED_FILES=0" \
	-DCMAKE_C_FLAGS_RELEASE=-O2 -DCMAKE_EXE_LINKER_FLAGS="$CPU_CFLAGS -s -Wl,-stack,256k"
make %{?_smp_mflags} tidy
D=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
mkdir -p $D/bin $D/share/man/man1
install -m 755 tidy $D/bin/tidy
install -m 644 ../host/tidy.1 $D/share/man/man1/tidy.1
cd ..
%rpmint_gzip_docs
%rpmint_make_bin_archive %{buildtype}

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%license README/LICENSE.md
%{_rpmint_target_prefix}/bin/tidy
%{_rpmint_target_prefix}/share/man/man1/tidy.1.gz

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 5.8.0
