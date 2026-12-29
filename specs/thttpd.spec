%define pkgname thttpd

%rpmint_header

Summary:        Small and fast web server
Name:           %{pkgname}
Version:        2.29
Release:        1
License:        BSD-2-Clause
Group:          Productivity/Networking/Web/Servers
URL:            https://www.acme.com/software/thttpd/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://www.acme.com/software/thttpd/thttpd-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub

BuildRequires:  make

%rpmint_build_arch

%description
thttpd shows the files in /var/www to web browsers. It is one small program
for all visitors, can run your own programs (CGI) and can limit how fast
files are sent.

It doesn't start by itself. Try it with "thttpd -C /etc/thttpd.conf"; to
start it at boot: chmod +x /etc/rc.d/thttpd

It reads a file into memory as a whole before it sends it, so files must be
smaller than the free memory. It has no encryption (https).

%prep
%setup -q -n thttpd-%{version}
chmod -R u+w .
cp %{S:1} config.sub
# keep at most 8 MB of files in memory, not 1 GB: there is no mmap here
sed -i 's/DESIRED_MAX_MAPPED_FILES 1000$/DESIRED_MAX_MAPPED_FILES 200/
	s/DESIRED_MAX_MAPPED_BYTES 1000000000$/DESIRED_MAX_MAPPED_BYTES 8000000/
	s/^#define LISTEN_BACKLOG 1024/#define LISTEN_BACKLOG 64/
	s,"/usr/local/bin:/usr/ucb:/bin:/usr/bin","/bin:/usr/bin",' config.h
# descriptor 0 stays open: select() on MiNT counts closed ones on top of the
# error number when a signal interrupts it (docs/mint-gaps.md)
sed -i 's,(void) fclose( stdin );,(void) freopen( "/dev/null"\, "r"\, stdin );,' thttpd.c
grep -q 'freopen( "/dev/null", "r", stdin )' thttpd.c
[ $(grep -c 'FILES 200$\|BYTES 8000000$\|BACKLOG 64$\|"/bin:/usr/bin"' config.h) = 4 ]

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
ac_cv_func_poll=no ac_cv_func_mmap_fixed_mapped=no \
CC=${TARGET}-gcc CFLAGS="$CPU_CFLAGS -std=gnu89 -O2 -fomit-frame-pointer" \
LDFLAGS="$CPU_CFLAGS -s -Wl,-stack,128k" ./configure --host=${TARGET} --prefix=%{_rpmint_target_prefix}
make CCOPT="$CPU_CFLAGS -std=gnu89 -O2 -fomit-frame-pointer" STATICFLAG= thttpd
make -C extras CCOPT="$CPU_CFLAGS -std=gnu89 -O2 -fomit-frame-pointer -include crypt.h" STATICFLAG= htpasswd
D=%{buildroot}%{_rpmint_sysroot}
mkdir -p $D/usr/sbin $D/usr/bin $D/usr/share/man/man1 $D/usr/share/man/man8 $D/etc/rc.d $D/var/www
install -m 755 thttpd $D/usr/sbin/
install -m 755 extras/htpasswd $D/usr/bin/
install -m 644 extras/htpasswd.1 $D/usr/share/man/man1/
install -m 644 thttpd.8 $D/usr/share/man/man8/
cat > $D/etc/thttpd.conf <<'EOF'
# /etc/thttpd.conf: settings of the web server, see thttpd(8)
port=80
dir=/var/www
user=nobody
nochroot
pidfile=/var/run/thttpd.pid
# programs that visitors may start:
#cgipat=/cgi-bin/*
# messages go to syslogd; to have them in a file:
#logfile=/var/log/thttpd.log
EOF
cat > $D/var/www/index.html <<'EOF'
<!DOCTYPE html>
<html><head><title>thttpd on MiNT</title></head>
<body><h1>It works</h1><p>This page is /var/www/index.html.</p></body></html>
EOF
cat > $D/etc/rc.d/thttpd <<'EOF'
#!/bin/sh
# /etc/rc.d/thttpd: start or stop the web server. At boot: chmod +x this file
case "$1" in
start)	echo "Starting thttpd"; /usr/sbin/thttpd -C /etc/thttpd.conf ;;
stop)	[ -f /var/run/thttpd.pid ] && kill "$(cat /var/run/thttpd.pid)" ;;
*)	echo "usage: $0 start|stop" >&2; exit 1 ;;
esac
EOF
chmod 644 $D/etc/rc.d/thttpd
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
%doc README TODO
%config(noreplace) /etc/thttpd.conf
%config(noreplace) /etc/rc.d/thttpd
%dir /var/www
%config(noreplace) /var/www/index.html
%{_rpmint_target_prefix}/sbin/thttpd
%{_rpmint_target_prefix}/bin/htpasswd
%{_rpmint_target_prefix}/share/man/man1/*
%{_rpmint_target_prefix}/share/man/man8/*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 2.29
