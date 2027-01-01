%define pkgname dash

%rpmint_header

Summary:        POSIX-compliant Implementation of /bin/sh
Name:           %{crossmint}%{pkgname}
Version:        0.5.13.6
Release:        5
License:        BSD-3-Clause
Group:          System/Shells

Packager:       %{packager}
URL:            http://gondor.apana.org.au/~herbert/dash/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: http://gondor.apana.org.au/~herbert/dash/files/dash-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Source2: patches/dash/dash-as-sh
Patch0: patches/dash/dash-0.5.13-mint.patch
Patch1: patches/dash/dash-0.5.13-long-lists.patch
Patch2: patches/dash/dash-0.5.13-mint-vfork.patch


%rpmint_essential
BuildRequires:  autoconf
BuildRequires:  make
BuildRequires:  %{crossmint}libedit

%rpmint_build_arch

%description
DASH is a POSIX-compliant implementation of /bin/sh that aims to be as small as
possible without sacrificing speed where possible.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch1 -p1
%patch2 -p1
sed -i '/^#include <sys\/mman.h>/d' src/redir.c
# MiNT's readdir() does not tell file types: look at every entry
sed -i '/if (c \&\& dp->d_type != DT_DIR/,/goto check_int;/d' src/expand.c

autoreconf -fiv
rm -rf autom4te.cache config.h.in.orig

cp %{S:1} config.sub

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--enable-fnmatch \
	--enable-glob \
	--with-libedit \
	--disable-memfd-create \
"
STACKSIZE="-Wl,-stack,128k"

#
# there are no libraries in this package, so we
# have to build for the target CPU only
#
%if "%{buildtype}" == "cross"
for CPU in 000
%else
for CPU in %{buildtype}
%endif
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}

	build_dir=`pwd`

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	./configure ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# compress manpages
	%rpmint_gzip_docs
	rm -f %{buildroot}%{_rpmint_libdir}$multilibdir/charset.alias

	mkdir -p %{buildroot}%{_rpmint_sysroot}/bin
	mv %{buildroot}%{_rpmint_bindir}/dash %{buildroot}%{_rpmint_sysroot}/bin
	cd %{buildroot}%{_rpmint_bindir}
	$LN_S ../../bin/dash dash

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
		rm -f %{buildroot}%{_rpmint_sysroot}/bin/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	cd "$build_dir"
	make clean >/dev/null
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
mkdir -p %{buildroot}/usr/sbin
install -m 755 %{S:2} %{buildroot}/usr/sbin/dash-as-sh
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


%files
%defattr(-,root,root)
%license COPYING
%doc ChangeLog
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}/bin/*
%if "%{buildtype}" != "cross"
/usr/sbin/dash-as-sh
%endif
%{_isysroot}%{_rpmint_target_prefix}/share/man/*/*


%if "%{buildtype}" != "cross"
# an update of bash brings its own /bin/sh again
%triggerin -- bash
[ ! -x /usr/sbin/dash-as-sh ] || /usr/sbin/dash-as-sh again

# without dash there would be no /bin/sh
%preun
[ "$1" != 0 ] || /usr/sbin/dash-as-sh off > /dev/null
%endif

%changelog
* Fri Jan 01 2027 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- dash-as-sh: makes dash /bin/sh and back, also when bash is updated.
  Nothing changes unless you call it

* Sat Dec 26 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Subshells and long here-documents no longer crash: no vfork() (a kernel bug)
- Functions with thousands of commands no longer overflow the stack

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- [ -x FILE ] is no longer true for every file when you are root (mintlib)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 0.5.13.6 (was 0.5.12)

* Wed Oct 04 2023 Thorsten Otto <admin@tho-otto.de>
- RPMint spec file for version 0.5.12
