%define pkgname sudo

%rpmint_header

Summary:        Run single commands as another user, usually root
Name:           %{crossmint}%{pkgname}
Version:        1.9.17p2
Release:        4
License:        ISC
Group:          System/Base

Packager:       %{packager}
URL:            https://www.sudo.ws/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://www.sudo.ws/dist/%{pkgname}-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/sudo/sudo-mint.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}zlib

%rpmint_build_arch

%description
sudo lets the users listed in /etc/sudoers run commands as root or another
user, after giving their own password. Use visudo to edit that file.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
cp %{S:1} scripts/config.sub

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--mandir=%{_rpmint_target_prefix}/share/man
	--docdir=%{_rpmint_target_prefix}/share/doc/packages/sudo
	--disable-shared
	--disable-hardening
	--disable-poll
	--enable-static-sudoers
	--disable-nls
	--disable-openssl
	--disable-log-client
	--disable-log-server
	--disable-tmpfiles.d
	--without-pam
	--without-sendmail
	--with-rundir=/var/run/sudo
	--with-vardir=/var/lib/sudo
"
STACKSIZE="-Wl,-stack,64k"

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

	# mintlib: st_mtim holds only nanoseconds
	ac_cv_member_struct_stat_st_mtim=no \
	ac_cv_member_struct_stat_st_mtim_tv_nsec=no \
	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	# not built as root: rpm sets the owners (%%attr in %%files)
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} INSTALL_OWNER= \
		install_uid=$(id -u) install_gid=$(id -g) \
		sudoers_uid=$(id -u) sudoers_gid=$(id -g) install
	chmod -R u+rw %{buildroot}%{_rpmint_sysroot}
	rm -rf %{buildroot}%{_rpmint_sysroot}/var/run \
		%{buildroot}%{_rpmint_sysroot}/etc/sudoers.dist \
		%{buildroot}%{_rpmint_sysroot}%{_prefix}/include \
		%{buildroot}%{_rpmint_sysroot}%{_prefix}/share/doc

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


%files
%defattr(-,root,root)
%license LICENSE.md
%doc README.md NEWS docs/TROUBLESHOOTING.md examples/sudoers
%attr(0440,root,root) %config(noreplace) %{_isysroot}/etc/sudoers
%attr(0644,root,root) %config(noreplace) %{_isysroot}/etc/sudo.conf
%attr(0750,root,root) %dir %{_isysroot}/etc/sudoers.d
%attr(4755,root,root) %{_isysroot}%{_rpmint_target_prefix}/bin/sudo
%{_isysroot}%{_rpmint_target_prefix}/bin/sudoedit
%attr(0755,root,root) %{_isysroot}%{_rpmint_target_prefix}/bin/cvtsudoers
%attr(0755,root,root) %{_isysroot}%{_rpmint_target_prefix}/bin/sudoreplay
%attr(0755,root,root) %{_isysroot}%{_rpmint_target_prefix}/sbin/visudo
%attr(0711,root,root) %dir %{_isysroot}/var/lib/sudo
%attr(0700,root,root) %dir %{_isysroot}/var/lib/sudo/lectured
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack for the programs (256 KB)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with zlib

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, sudo 1.9.17p2 (SpareMiNT had 1.5.9p1)
