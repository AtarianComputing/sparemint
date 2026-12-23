%define pkgname libiconv
# the iconv program converts between all character sets
%define full_iconv 1

%rpmint_header

Summary:        Libiconv is a conversion library
%if "%{buildtype}" == "cross"
Name:           cross-mint-%{pkgname}
%else
Name:           %{pkgname}
%endif
Version:        1.18
Release:        3
License:        LGPL-2.1-or-later AND GPL-3.0-or-later
Group:          System/Libraries

Packager:       Thorsten Otto <admin@tho-otto.de>
URL:            http://www.gnu.org/software/libiconv

Prefix:         %{_prefix}
Docdir:         %{_prefix}/share/doc
BuildRoot:      %{_tmppath}/%{name}-root

Source0: http://ftp.gnu.org/pub/gnu/%{pkgname}/%{pkgname}-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch1: libiconv-1.18-aliases.patch
Source2: patches/libiconv/libiconv-no-east-asian.patch

%rpmint_essential
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libtool
BuildRequires:  m4

%rpmint_build_arch

%description
The libiconv library provides an iconv() implementation, for use on
systems which don't have one, or whose implementation cannot convert
from/to Unicode.

%prep
%setup -q -n %{pkgname}-%{version}
%patch1 -p1

cp %{S:1} build-aux/config.sub

%build

%rpmint_cflags

export CHOST=$TARGET

COMMON_CFLAGS="-O2 -fomit-frame-pointer"
CONFIGURE_FLAGS="--host=%{_rpmint_target} --prefix=%{_rpmint_target_prefix}
	--docdir=%{_rpmint_target_prefix}/share/doc/%{pkgname} \
	--enable-extra-encodings
"

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

for CPU in ${ALL_CPUS}; do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	%if "%{buildtype}" == "cross"
	# Only for building our own programs: they are linked statically, and the
	# tables for the old Chinese, Japanese and Korean character sets would add
	# 850 KB to each. So the toolchain's libiconv.a has no converters for these;
	# iconv_open() fails for them as for any unknown name. UTF-8 and all others
	# stay. Programs that need them (mail, news, gettext...) are linked with
	# the complete library: -L.../lib/MULTILIB/full. The package for the Atari has
	# only the complete one, as before.
	L=%{buildroot}%{_rpmint_libdir}$multilibdir
	mkdir -p $L/full
	mv $L/libiconv.a $L/full/
	patch -p1 < %{S:2}
	make -C lib clean > /dev/null
	make %{?_smp_mflags} -C lib
	cp lib/.libs/libiconv.a $L/
	patch -R -p1 < %{S:2}
	%endif

	# compress manpages
	%rpmint_gzip_docs
	# remove obsolete pkg config files
	%rpmint_remove_pkg_configs

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	make distclean
done


%install

%rpmint_cflags

# already done in loop above
# make install DESTDIR=%{buildroot}%{_rpmint_sysroot}

%rpmint_strip_archives

%if "%{buildtype}" == "cross"
configured_prefix="%{_rpmint_target_prefix}"
%rpmint_copy_pkg_configs
%else
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :
%endif

# Bootstrap: gettext needs libiconv, and libiconv's translations need
# gettext's libintl. Built before gettext, libiconv has no translations, so
# keep the locale directory for %files (spm-buildall.sh builds libiconv
# again after gettext).
mkdir -p %{buildroot}%{_isysroot}%{_rpmint_target_prefix}/share/locale

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


%files
%defattr(-,root,root)
%{_isysroot}%{_rpmint_target_prefix}/include
%{_isysroot}%{_rpmint_target_prefix}/lib
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man
%{_isysroot}%{_rpmint_target_prefix}/share/doc
%{_isysroot}%{_rpmint_target_prefix}/share/locale



%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- For building our own programs: a second library without the East Asian
  character sets. This package is still complete

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack for the programs (256 KB)

* Sat Dec 19 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 1.18, as in Thorsten Otto's libiconv-1.18-build.sh (crossmint)
- Keep the locale directory when built before gettext (bootstrap order)

* Wed Mar 1 2023 Thorsten Otto <admin@tho-otto.de>
- RPMint spec file

* Sun Oct 24 2010 Ole Loots <ole@monochrom.net>
- updated to version 1.13
- enabled extra-encodings

* Wed Apr 02 2008 Marc-Anton Kehr <makehr@ndh.net>
- updated to version 1.12

* Wed Apr 20 2001 Frank Naumann <fnaumann@freemint.de>
- initial Sparemint release
