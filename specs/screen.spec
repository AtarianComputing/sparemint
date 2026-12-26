%define pkgname screen

%rpmint_header

Summary:        Several terminals in one, which keep running
Name:           %{crossmint}%{pkgname}
Version:        5.0.4
Release:        3
License:        GPL-3.0-or-later
Group:          System/Base

Packager:       %{packager}
URL:            https://www.gnu.org/software/screen/

Prereq:         /sbin/install-info
Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://ftp.gnu.org/gnu/%{pkgname}/%{pkgname}-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/screen/screen-mint.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses
Requires:       ncurses

%rpmint_build_arch

%description
screen runs several shells in one terminal. They keep running when the
connection is lost or closed: Ctrl-A D leaves them, "screen -r" comes back,
also from another terminal or over ssh.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-pam
	--with-system_screenrc=/etc/screenrc
	--with-pty-mode=0620
	--with-pty-group=0
"
STACKSIZE="-Wl,-stack,256k"
COMMON_CFLAGS+=" -DPATH_MAX=1024 -Dexplicit_bzero=bzero"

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
	install -m 644 -D etc/etcscreenrc %{buildroot}%{_rpmint_sysroot}/etc/screenrc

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
%doc NEWS README
%config(noreplace) /etc/screenrc
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*
%{_isysroot}%{_rpmint_target_prefix}/share/info/*
%{_isysroot}%{_rpmint_target_prefix}/share/screen


%changelog
* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Shells work in it: they stopped at once, because they did not own their terminal

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, screen 5.0.4 (the old SpareMiNT had none)
