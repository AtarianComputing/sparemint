%define pkgname sl

%rpmint_header

Summary:        A steam locomotive for those who type sl instead of ls
Name:           %{crossmint}%{pkgname}
Version:        5.02
Release:        1
License:        SL
Group:          Amusements/Toys/Other

Packager:       %{packager}
URL:            https://github.com/mtoyoda/sl

Requires:       ncurses
Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/mtoyoda/sl/archive/refs/tags/%{version}.tar.gz#/sl-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses-devel

%rpmint_build_arch

%description
sl shows a steam locomotive that drives across the terminal, as a cure for the
bad habit of typing sl instead of ls.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n sl-%{version}

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

STACKSIZE="-Wl,-stack,256k"

%if "%{buildtype}" == "cross"
for CPU in 000
%else
for CPU in %{buildtype}
%endif
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}

	${TARGET}-gcc $CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s -o sl sl.c -lncurses
	install -D -m 755 sl %{buildroot}%{_rpmint_bindir}/sl
	install -D -m 644 sl.1 %{buildroot}%{_rpmint_mandir}/man1/sl.1

	# compress manpages
	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	%rpmint_make_bin_archive $CPU
	%endif
done

%install
%if "%{buildtype}" != "cross"
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%license LICENSE
%doc README.md
%{_isysroot}%{_rpmint_target_prefix}/bin/sl
%{_isysroot}%{_rpmint_target_prefix}/share/man/man1/sl.1*

%changelog
* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version for SpareMiNT 2
