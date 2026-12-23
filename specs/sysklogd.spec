%define pkgname sysklogd

%rpmint_header

Summary:        System log daemon
Name:           %{crossmint}%{pkgname}
Version:        1.5.1
Release:        2
License:        BSD-4-Clause-UC and GPL-2.0-or-later
Group:          System/Daemons

Packager:       %{packager}
URL:            https://www.infodrom.org/projects/sysklogd/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://www.infodrom.org/projects/sysklogd/download/%{pkgname}-%{version}.tar.gz
Patch0: patches/sysklogd/sysklogd-mint.patch

%rpmint_essential
BuildRequires:  make
Requires:       mintos

%rpmint_build_arch

%description
syslogd collects the messages of system programs (sshd, login, su, sudo,
useradd...) in the files under /var/log. Which message goes where is set in
/etc/syslog.conf.

/etc/rc starts it at boot (/etc/rc.d/syslogd; chmod -x it to stop that).
Without it these programs print "/pipe/log: No such file or directory".

klogd, for the messages of the Linux kernel, is not included. On MiNT
programs send their messages through the pipe u:\pipe\log.

Install logrotate too, to keep the files from growing for ever.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

for CPU in %{buildtype}
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	make syslogd CC="${TARGET}-gcc $CPU_CFLAGS" LDFLAGS="-s -Wl,-stack,256k" \
		SKFLAGS="$COMMON_CFLAGS -DSYSV -fno-strict-aliasing"
done

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
mkdir -p %{buildroot}%{_rpmint_target_prefix}/{sbin,share/man/man5,share/man/man8} %{buildroot}/etc/rc.d %{buildroot}/var/log
install -m 755 syslogd %{buildroot}%{_rpmint_target_prefix}/sbin/syslogd
install -m 644 syslogd.8 sysklogd.8 %{buildroot}%{_rpmint_target_prefix}/share/man/man8/
install -m 644 syslog.conf.5 %{buildroot}%{_rpmint_target_prefix}/share/man/man5/
gzip -9nf %{buildroot}%{_rpmint_target_prefix}/share/man/man*/*

cat > %{buildroot}/etc/syslog.conf <<'EOF'
# /etc/syslog.conf: where syslogd writes the messages, see syslog.conf(5).
# After a change: kill -HUP $(cat /var/run/syslogd.pid)

# Everything from "info" up, except mail and login messages
*.info;mail.none;authpriv.none		/var/log/messages

# Logins, su and sudo: only root can read this file
authpriv.*				/var/log/secure

# Mail
mail.*					/var/log/maillog

# Emergencies go to everybody who is logged in
*.emerg					*
EOF

cat > %{buildroot}/etc/rc.d/syslogd <<'EOF'
#!/bin/sh
# /etc/rc.d/syslogd: start or stop the system log daemon
case "$1" in
start)	echo "Starting syslogd"; /usr/sbin/syslogd ;;
stop)	[ -f /var/run/syslogd.pid ] && kill "$(cat /var/run/syslogd.pid)" ;;
*)	echo "usage: $0 start|stop" >&2; exit 1 ;;
esac
EOF
chmod 755 %{buildroot}/etc/rc.d/syslogd

mkdir -p %{buildroot}/etc/logrotate.d
cat > %{buildroot}/etc/logrotate.d/syslogd <<'EOF'
/var/log/messages /var/log/secure /var/log/maillog {
	missingok
	notifempty
	sharedscripts
	postrotate
		[ ! -f /var/run/syslogd.pid ] || kill -HUP $(cat /var/run/syslogd.pid)
	endscript
}
EOF
for f in messages secure maillog; do : > %{buildroot}/var/log/$f; done

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%license COPYING
%doc CHANGES NEWS README.1st
%config(noreplace) /etc/syslog.conf
%dir /etc/rc.d
%config(noreplace) /etc/rc.d/syslogd
%dir /etc/logrotate.d
%config(noreplace) /etc/logrotate.d/syslogd
%{_rpmint_target_prefix}/sbin/syslogd
%{_rpmint_target_prefix}/share/man/man*/*
%attr(0600,root,root) %config(noreplace) %verify(not md5 size mtime) /var/log/messages
%attr(0600,root,root) %config(noreplace) %verify(not md5 size mtime) /var/log/secure
%attr(0600,root,root) %config(noreplace) %verify(not md5 size mtime) /var/log/maillog

%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, sysklogd 1.5.1 (the old SpareMiNT had 1.3). Reads the
  messages from /pipe/log, as Guido Flohr's port of 1.3 did
