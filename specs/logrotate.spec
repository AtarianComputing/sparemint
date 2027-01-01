%define pkgname logrotate

%rpmint_header

Summary:        Keeps the log files from growing for ever
Name:           %{crossmint}%{pkgname}
Version:        3.22.0
Release:        3
License:        GPL-2.0-or-later
Group:          System/Base

Packager:       %{packager}
URL:            https://github.com/logrotate/logrotate

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/logrotate/logrotate/releases/download/%{version}/logrotate-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/logrotate/logrotate-mint.patch
Patch1: patches/logrotate/logrotate-mint-copytruncate.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}popt-devel
Requires:       cronie
Requires:       gzip

%rpmint_build_arch

%description
logrotate starts a new log file once a week and keeps the last four. cron
runs it every day (/etc/cron.daily/logrotate). The settings are in
/etc/logrotate.conf, those of single packages in /etc/logrotate.d.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch1 -p1
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--with-state-file-path=/var/lib/logrotate.status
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

	mkdir -p %{buildroot}%{_rpmint_sysroot}/etc/logrotate.d %{buildroot}%{_rpmint_sysroot}/etc/cron.daily
	sed -e 's/^dateext/#dateext/' examples/logrotate.conf > %{buildroot}%{_rpmint_sysroot}/etc/logrotate.conf
	printf '#!/bin/sh\nexec /usr/sbin/logrotate /etc/logrotate.conf\n' > %{buildroot}%{_rpmint_sysroot}/etc/cron.daily/logrotate
	chmod 755 %{buildroot}%{_rpmint_sysroot}/etc/cron.daily/logrotate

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
%license COPYING
%doc ChangeLog.md README.md
%dir /etc/logrotate.d
%config(noreplace) /etc/logrotate.conf
%config(noreplace) /etc/cron.daily/logrotate
%{_isysroot}%{_rpmint_target_prefix}/sbin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Fri Jan 01 2027 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- copytruncate: no zero bytes at the start of a log that is in use

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, logrotate 3.22.0 (the old SpareMiNT had 3.5.9)
