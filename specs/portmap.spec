%define pkgname portmap

%rpmint_header

Summary:        Tells other computers which port an RPC service uses
Name:           %{pkgname}
Version:        6.0.0
Release:        1
License:        BSD-3-Clause
Group:          Productivity/Networking/System
URL:            https://archive.debian.org/debian/pool/main/p/portmap/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://archive.debian.org/debian/pool/main/p/portmap/portmap_%{version}.orig.tar.gz

BuildRequires:  make

%rpmint_build_arch

%description
Some network services, above all NFS (sharing folders between computers),
don't have a fixed port. They tell portmap theirs, and other computers ask
portmap. An NFS server needs it, a client doesn't.

It doesn't start by itself. To start it at boot: chmod +x /etc/rc.d/portmap

Only programs on this machine can change the list, but everyone who can
reach the machine can read it: use it in your own network, not on the
Internet. pmap_dump shows the list.

%prep
%setup -q -n portmap-%{version}
# only needed for /etc/hosts.allow, which we don't have
sed -i '/tcpd\.h/d' pmap_check.c
# its perror() writes to syslog, and without syslogd mintlib's syslog() calls
# perror(): once is enough
sed -i 's/^	syslog(LOG_ERR, "%s: %m", what);/	static int busy;\n	if (busy) return;\n	busy = 1;\n&\n	busy = 0;/' portmap.c
grep -q 'static int busy' portmap.c
# the process number for "portmap stop", while it is still root
sed -i 's,^	check_startup();,	{ FILE *f = fopen("/var/run/portmap.pid"\, "w"); if (f) { fprintf(f\, "%d\\n"\, (int) getpid()); fclose(f); } }\n&,' portmap.c
grep -q 'portmap.pid' portmap.c

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
D=%{buildroot}%{_rpmint_sysroot}
for p in "portmap pmap_check.c from_local.c" pmap_dump pmap_set; do
	set -- $p; o=$1; shift
	${TARGET}-gcc $CPU_CFLAGS -O2 -fomit-frame-pointer -Wall \
		-DCHECK_PORT -DLOOPBACK_SETUNSET -DIGNORE_SIGCHLD -DFACILITY=LOG_DAEMON \
		-DDAEMON_UID=65534 -DDAEMON_GID=65534 \
		-o $o $o.c "$@" -s -Wl,-stack,64k
done
mkdir -p $D/usr/sbin $D/usr/share/man/man8 $D/etc/rc.d
install -m 755 portmap pmap_dump pmap_set $D/usr/sbin/
sed -e 's/RPCUSER//' -e 's/DAEMON_UID/65534/' -e 's/DAEMON_GID/65534/' portmap.8 > $D/usr/share/man/man8/portmap.8
install -m 644 pmap_dump.8 pmap_set.8 $D/usr/share/man/man8/
# only spaces: mintlib splits at the first space, else at tabs
cat > $D/etc/rpc <<'EOF'
# /etc/rpc: names and numbers of RPC services
portmapper   100000 portmap sunrpc
rstatd       100001 rstat rup perfmeter
rusersd      100002 rusers
nfs          100003 nfsprog
ypserv       100004 ypprog
mountd       100005 mount showmount
ypbind       100007
walld        100008 rwall shutdown
rquotad      100011 rquotaprog quota rquota
sprayd       100012 spray
nlockmgr     100021
status       100024
pcnfsd       150001
EOF
cat > $D/etc/rc.d/portmap <<'EOF'
#!/bin/sh
# /etc/rc.d/portmap: start or stop portmap. At boot: chmod +x this file
case "$1" in
# without the list of the last time: those services are gone
start)	echo "Starting portmap"; rm -f /var/run/portmap_mapping; /usr/sbin/portmap ;;
stop)	[ -f /var/run/portmap.pid ] && kill "$(cat /var/run/portmap.pid)" ;;
*)	echo "usage: $0 start|stop" >&2; exit 1 ;;
esac
EOF
chmod 644 $D/etc/rc.d/portmap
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
%doc README CHANGES BLURBv5
%config(noreplace) /etc/rc.d/portmap
%config(noreplace) /etc/rpc
%{_rpmint_target_prefix}/sbin/*
%{_rpmint_target_prefix}/share/man/man8/*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 6.0.0
