%define pkgname pkgconf

%rpmint_header

Summary:        Package compiler and linker metadata toolkit (pkg-config)
Name:           %{crossmint}%{pkgname}
Version:        2.5.1
Release:        1
License:        ISC
Group:          Development/Tools/Building

URL:            http://pkgconf.org/
Packager:       %{packager}

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc
BuildRoot:      %{_tmppath}/%{name}-root

Source0:        https://distfiles.ariadne.space/pkgconf/%{pkgname}-%{version}.tar.xz
Source1:        patches/automake/mintelf-config.sub
Patch0:         patches/pkgconf/pkgconf-no-readlinkat.patch

Provides:       pkgconfig = %{version}
Provides:       pkg-config = %{version}
Provides:       /usr/bin/pkg-config

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
pkgconf is a program which helps to configure compiler and linker flags
for development libraries. It is a drop-in replacement for pkg-config.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
find . -name config.sub -exec cp %{S:1} '{}' \;

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

# keeps several 64 KB buffers on the stack: crashes with 256 KB
STACKSIZE="-Wl,-stack,512k"

%if "%{buildtype}" == "cross"
for CPU in 000
%else
for CPU in %{buildtype}
%endif
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	./configure --host=${TARGET} --prefix=%{_rpmint_target_prefix} \
		--disable-shared --enable-static \
		--with-pkg-config-dir=/usr/lib/pkgconfig:/usr/share/pkgconfig \
		--with-system-libdir=/usr/lib \
		--with-system-includedir=/usr/include

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# runtime package: the tool only (no libpkgconf headers/archive yet)
	rm -rf %{buildroot}%{_rpmint_includedir} %{buildroot}%{_rpmint_libdir}
	ln -sf pkgconf %{buildroot}%{_rpmint_bindir}/pkg-config
	mkdir -p %{buildroot}%{_rpmint_libdir}/pkgconfig %{buildroot}%{_rpmint_datadir}/pkgconfig

	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	%rpmint_make_bin_archive $CPU
	%endif

	make clean >/dev/null
done

%install
%if "%{buildtype}" != "cross"
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%license COPYING
%doc NEWS README.md AUTHORS
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%dir %{_isysroot}%{_rpmint_target_prefix}/lib/pkgconfig
%dir %{_isysroot}%{_rpmint_target_prefix}/share/pkgconfig
%{_isysroot}%{_rpmint_target_prefix}/share/aclocal
%{_isysroot}%{_rpmint_target_prefix}/share/man

%changelog
* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 2.5.1

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack: --libs and --cflags crashed

* Sat Dec 19 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version for SpareMiNT 2: pkgconf replaces pkg-config
  (provides /usr/bin/pkg-config, which many RPMint packages require)
