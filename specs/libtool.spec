%define pkgname libtool

%rpmint_header

Summary:        Builds libraries the same way on every system
Name:           %{crossmint}%{pkgname}
Version:        2.6.2
Release:        1
License:        GPL-2.0-or-later
Group:          Development/Tools

Packager:       %{packager}
URL:            https://www.gnu.org/software/libtool/

Prereq:         /sbin/install-info
Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://ftp.gnu.org/gnu/%{pkgname}/%{pkgname}-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  make
Requires:       autoconf
Requires:       automake
Requires:       gcc

%rpmint_build_arch

%description
libtool hides the differences between systems when a program builds a
library. Programs that use autoconf and automake need libtoolize from here
when their configure script has to be made again.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
"
STACKSIZE="-Wl,-stack,256k"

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

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	rm -f %{buildroot}%{_rpmint_infodir}/dir
	# this script remembers the paths of the cross compiler; programs make
	# their own with libtoolize and configure
	rm -f %{buildroot}%{_rpmint_bindir}/libtool %{buildroot}%{_rpmint_mandir}/man1/libtool.1
	# libltdl loads shared libraries, which MiNT does not have
	rm -rf %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/{lib,include}

	# compress manpages
	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	make clean >/dev/null
done


%install

%if "%{buildtype}" != "cross"
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


%post
%rpmint_install_info %{pkgname}

%preun
%rpmint_uninstall_info %{pkgname}


%files
%defattr(-,root,root)
%license COPYING
%doc AUTHORS NEWS README
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*
%{_isysroot}%{_rpmint_target_prefix}/share/info/*
%{_isysroot}%{_rpmint_target_prefix}/share/libtool
%{_isysroot}%{_rpmint_target_prefix}/share/aclocal/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, libtool 2.6.2 (the old SpareMiNT had 1.4)
