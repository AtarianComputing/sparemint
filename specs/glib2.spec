%define pkgname glib2

%rpmint_header

# only for glib-mkenums and glib-genmarshal, which developers use
%global __requires_exclude ^/usr/bin/(python3?|env)$

Summary:        The library under GTK and Midnight Commander, version 2
Name:           %{crossmint}%{pkgname}
Version:        2.56.4
Release:        3
License:        LGPL-2.1-or-later
Group:          Development/Libraries/C and C++

Packager:       %{packager}
URL:            https://www.gtk.org/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://download.gnome.org/sources/glib/2.56/glib-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/glib2/glib2-mint.patch
Patch1: patches/glib2/glib2-no-cas.patch


%rpmint_essential
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libtool
BuildRequires:  pkgconfig
BuildRequires:  make
BuildRequires:  %{crossmint}pth
BuildRequires:  %{crossmint}libffi
BuildRequires:  %{crossmint}gettext
Provides:       %{crossmint}glib2-devel = %{version}

%rpmint_build_arch

%description
GLib has the lists, strings, main loops and other basic functions that many
programs from the Unix world share. Without the gio part (files, network).
Threads work through GNU pth.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n glib-%{version}
%patch0 -p1
%patch1 -p1


for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags
COMMON_CFLAGS+=" -fno-strict-aliasing"

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

STACKSIZE="-Wl,-stack,256k"
# what configure can't find out without running a program
export PYTHON=python3 # not the build machine's path
export glib_cv_stack_grows=no glib_cv_uscore=no ac_cv_func_posix_getpwuid_r=yes ac_cv_func_posix_getgrgid_r=yes
export ac_cv_func_printf_unix98=yes ac_cv_func_vsnprintf_c99=yes ac_cv_func_snprintf_c99=yes glib_cv_long_long_format=ll
D="glib gthread gmodule gobject"
CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--enable-static
	--disable-shared
	--with-pcre=internal
	--with-threads=posix
	--disable-libmount
	--disable-selinux
	--disable-man
	--disable-gtk-doc
	--disable-fam
	--disable-xattr
	--disable-nls
"

for CPU in ${ALL_CPUS}; do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE}" \
	CC="${TARGET}-gcc $CPU_CFLAGS" LIBS="-liconv" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	for d in $D; do
		make %{?_smp_mflags} -C $d
		make DESTDIR=%{buildroot}%{_rpmint_sysroot} -C $d install
	done
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install-pkgconfigDATA
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} -C m4macros install
	rm -rf %{buildroot}%{_rpmint_libdir}$multilibdir/pkgconfig/gio* %{buildroot}%{_rpmint_target_prefix}/share/{gdb,systemtap}
	rm -rf %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/share/{gdb,systemtap,glib-2.0}
	rm -f %{buildroot}%{_rpmint_bindir}/gtester*

	rm -f %{buildroot}%{_rpmint_infodir}/dir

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
%license COPYING
%doc NEWS README
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/include/*
%{_isysroot}%{_rpmint_target_prefix}/lib/*
%{_isysroot}%{_rpmint_target_prefix}/share/aclocal/*
%if "%{buildtype}" == "cross"
%{_rpmint_cross_pkgconfigdir}
%endif



%changelog
* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- glib-genmarshal and glib-mkenums: call python3

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out
- No cas instruction, which a 68060 has only for aligned addresses

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New package, glib 2.56.4: the last version with a configure script
