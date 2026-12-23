%define pkgname cronie

%rpmint_header

Summary:        Runs programs at set times
Name:           %{crossmint}%{pkgname}
Version:        1.8.0
Release:        3
License:        ISC and BSD-3-Clause and GPL-2.0-or-later
Group:          System/Daemons

Packager:       %{packager}
URL:            https://github.com/cronie-crond/cronie

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/cronie-crond/cronie/releases/download/cronie-%{version}/cronie-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/cronie/cronie-mint.patch

%rpmint_essential
BuildRequires:  make
Requires:       mintos

%rpmint_build_arch

%description
crond runs programs at set times. "crontab -e" edits your own list; the
system's is /etc/crontab, which runs the scripts in /etc/cron.hourly,
cron.daily, cron.weekly and cron.monthly. The machine has to be on at that
time.

/etc/rc starts it at boot (/etc/rc.d/crond; chmod -x it to stop that).

The output of the programs is sent by mail if there is a mail program
(/usr/sbin/sendmail).

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
for f in $(find . -name config.sub); do cp %{S:1} $f; done
sed -i 's/MAX_ENVSTR	131072/MAX_ENVSTR	16384/' src/macros.h
grep -q 'MAX_ENVSTR.16384' src/macros.h

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--without-pam
	--without-selinux
	--without-audit
	--without-inotify
	--disable-anacron
	--localstatedir=/var
	SYSCRONTAB=/etc/crontab
	SYS_CROND_DIR=/etc/cron.d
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

	d=%{buildroot}%{_rpmint_sysroot}
	rm -f $d/usr/bin/cronnext $d/usr/share/man/man1/cronnext*
	mkdir -p $d/etc/cron.d $d/etc/cron.{hourly,daily,weekly,monthly} $d/etc/rc.d $d/var/spool/cron
	cat > $d/etc/crontab <<'EOF'
# /etc/crontab: the system's list for crond, see crontab(5)
SHELL=/bin/sh
PATH=/sbin:/bin:/usr/sbin:/usr/bin
MAILTO=root
# minute hour day-of-month month day-of-week user command
1  *  * * *  root  run-parts /etc/cron.hourly
2  4  * * *  root  run-parts /etc/cron.daily
22 4  * * 0  root  run-parts /etc/cron.weekly
42 4  1 * *  root  run-parts /etc/cron.monthly
EOF
	# without this file only root may use crontab
	echo "# /etc/cron.deny: users who may not use crontab, one per line" > $d/etc/cron.deny
	cat > $d/usr/bin/run-parts <<'EOF'
#!/bin/sh
# run-parts FOLDER: run every program in the folder, in alphabetical order
[ -d "$1" ] || { echo "usage: run-parts FOLDER" >&2; exit 1; }
for f in "$1"/*; do
	case $f in *~|*.rpmsave|*.rpmorig|*.rpmnew|*,) continue;; esac
	[ -f "$f" ] && [ -x "$f" ] && { "$f" || echo "$f: exit status $?"; }
done
exit 0
EOF
	cat > $d/etc/rc.d/crond <<'EOF'
#!/bin/sh
# /etc/rc.d/crond: start or stop cron
case "$1" in
start)	echo "Starting crond"; /usr/sbin/crond ;;
stop)	[ -f /var/run/crond.pid ] && kill "$(cat /var/run/crond.pid)" ;;
*)	echo "usage: $0 start|stop" >&2; exit 1 ;;
esac
EOF
	chmod 755 $d/usr/bin/run-parts $d/etc/rc.d/crond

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
%doc AUTHORS ChangeLog README
%config(noreplace) /etc/crontab
%config(noreplace) /etc/cron.deny
%config(noreplace) /etc/rc.d/crond
%dir /etc/rc.d
%dir /etc/cron.d
%dir /etc/cron.hourly
%dir /etc/cron.daily
%dir /etc/cron.weekly
%dir /etc/cron.monthly
%attr(0700,root,root) %dir /var/spool/cron
%attr(4755,root,root) %{_rpmint_target_prefix}/bin/crontab
%{_isysroot}%{_rpmint_target_prefix}/sbin/crond
%{_isysroot}%{_rpmint_target_prefix}/bin/run-parts
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Buffers for lines in a crontab of 16 KB instead of 128: together they were
  larger than the stack

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, cronie 1.8.0 (the old SpareMiNT had vixie-cron 3.0.1)
