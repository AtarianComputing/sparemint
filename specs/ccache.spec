%define pkgname ccache

%rpmint_header

Summary:        Remembers what was compiled, so that it takes seconds next time
Name:           %{pkgname}
Version:        3.7.12
Release:        1
License:        GPL-3.0-or-later
Group:          Development/Tools
URL:            https://ccache.dev/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

# the last version in C: 4.x needs threads and mmap
Source0: https://github.com/ccache/ccache/releases/download/v%{version}/ccache-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub

BuildRequires:  make
BuildRequires:  %{crossmint}zlib
Recommends:     gcc

%rpmint_build_arch

%description
ccache keeps the results of the compiler. When the same file is compiled again
with the same options, for example after "make clean", it copies the result
instead. Use "ccache gcc" in place of gcc, "./configure CC='ccache gcc'", or put
/usr/lib/ccache first in PATH. The results are in ~/.ccache; "ccache -s" shows
how often it helped. They take up to 200 MB (/etc/ccache.conf, or "ccache -M").

%prep
%setup -q -n ccache-%{version}
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
export CFLAGS="$CPU_CFLAGS -O2 -fomit-frame-pointer" LDFLAGS="$CPU_CFLAGS -s"
./configure --build=x86_64-pc-linux-gnu --host=${TARGET} \
	--prefix=%{_rpmint_target_prefix} --sysconfdir=/etc \
	--mandir=%{_rpmint_target_prefix}/share/man
make %{?_smp_mflags}
make DESTDIR=%{buildroot}%{_rpmint_sysroot} install
cd %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
mkdir -p lib/ccache share/man/man1
for f in cc gcc c++ g++; do ln -s ../../bin/ccache lib/ccache/$f; done
mkdir -p ../etc
cat > ../etc/ccache.conf <<'C'
# The most space that saved results may take, for every user. Without it: 5 GB.
max_size = 200M
C
cd - >/dev/null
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
%license LICENSE.* GPL-3.0.txt
%doc doc/MANUAL.*
%config(noreplace) /etc/ccache.conf
%{_rpmint_target_prefix}/bin/ccache
%{_rpmint_target_prefix}/lib/ccache
%{_rpmint_target_prefix}/share/man/man1/*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 3.7.12
