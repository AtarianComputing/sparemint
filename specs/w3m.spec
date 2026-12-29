%define pkgname w3m
%define commit ee66aabc3987000c2851bce6ade4dcbb0b037d81

%rpmint_header

Summary:        Web browser for the terminal, with tables and frames
Name:           %{pkgname}
Version:        0.5.3+git20230718
Release:        1
License:        MIT
Group:          Productivity/Networking/Web/Browsers
URL:            https://github.com/tats/w3m

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/tats/w3m/archive/%{commit}.tar.gz#/w3m-%{commit}.tar.gz
Source1: patches/automake/mintelf-config.sub

BuildRequires:  make
BuildRequires:  %{crossmint}gc
BuildRequires:  %{crossmint}ncurses
BuildRequires:  %{crossmint}openssl
BuildRequires:  %{crossmint}zlib
Requires:       ca-certificates

%rpmint_build_arch

%description
w3m shows web pages in the terminal and keeps tables in shape. It is also good
at turning a page into text: "w3m -dump page.html". H shows the keys, q ends it.
w3mman shows manual pages with links.

%prep
%setup -q -n w3m-%{commit}
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
export CC=${TARGET}-gcc AR=${TARGET}-ar RANLIB=${TARGET}-ranlib
export CFLAGS="$CPU_CFLAGS -O2 -fomit-frame-pointer" LDFLAGS="$CPU_CFLAGS -s -Wl,-stack,512k"
export ac_cv_func_setpgrp_void=yes
./configure --build=x86_64-pc-linux-gnu --host=${TARGET} --prefix=%{_rpmint_target_prefix} \
	--sysconfdir=/etc --mandir=%{_rpmint_target_prefix}/share/man \
	--libexecdir=%{_rpmint_target_prefix}/lib --with-termlib=ncurses \
	--disable-image --disable-mouse --disable-nls --disable-w3mmailer --with-charset=ISO-8859-1 \
	--with-gc=%{_rpmint_sysroot}%{_rpmint_target_prefix} \
	--with-ssl=%{_rpmint_sysroot}%{_rpmint_target_prefix}
grep -q '^#define USE_SSL_VERIFY' config.h
# terminals on MiNT show Latin-1, unless LANG says something else; pages that don't
# name their character set are rather in UTF-8
sed -i 's,^#define DOCUMENT_CHARSET .*,#define DOCUMENT_CHARSET WC_CES_UTF_8,' config.h
# mktable runs here, during the build: for this machine, without the library gc
mkdir hostgc
cat > hostgc/gc.h <<'H'
#include <stdlib.h>
#include <string.h>
#define GC_MALLOC(n) calloc(1, n)
#define GC_MALLOC_ATOMIC(n) calloc(1, n)
#define GC_malloc(n) calloc(1, n)
#define GC_malloc_atomic(n) calloc(1, n)
#define GC_REALLOC(p, n) realloc(p, n)
#define GC_realloc(p, n) realloc(p, n)
#define GC_FREE free
#define GC_free free
#define GC_INIT()
H
gcc -w -std=gnu89 -DDUMMY -Ihostgc -I. -o mktable mktable.c Str.c hash.c myctype.c
touch -d "+1 hour" mktable
make
make DESTDIR=%{buildroot}%{_rpmint_sysroot} install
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
%license COPYING
%doc NEWS README doc
%{_rpmint_target_prefix}/bin/*
%{_rpmint_target_prefix}/lib/w3m
%{_rpmint_target_prefix}/share/w3m
%{_rpmint_target_prefix}/share/man/man1/*
%{_rpmint_target_prefix}/share/man/de/man1/*
%{_rpmint_target_prefix}/share/man/ja/man1/*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 0.5.3 with everything up to July 2023
