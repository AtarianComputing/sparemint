%define pkgname inetutils

%rpmint_header

Summary:        Network programs: telnet, tftp, whois, hostname
Name:           %{crossmint}%{pkgname}
Version:        2.8
Release:        4
License:        GPL-3.0-or-later
Group:          Productivity/Networking/System

Packager:       %{packager}
URL:            https://www.gnu.org/software/inetutils/

Prereq:         /sbin/install-info
Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://ftp.gnu.org/gnu/%{pkgname}/%{pkgname}-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/inetutils/inetutils-mint.patch
Patch90: patches/inetutils/inetutils-mint-names.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses
Requires:       ncurses

%rpmint_build_arch

%description
telnet connects to a port of another computer, tftp copies files to and from
simple servers, whois looks up the owner of a domain or address, hostname
shows or sets the name of this computer and dnsdomainname its domain.

The servers are in inetutils-servers. ping, traceroute, ftp and ssh have
their own packages.

%package servers
Summary:        ftp and tftp servers, and inetd that starts them
Group:          System/Daemons
Requires:       mintos

%description servers
inetd waits for connections and starts the right server for each. It reads
/etc/inetd.conf, where all servers are switched off at first. The servers
here are ftpd and tftpd.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch90 -p1
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
	--localstatedir=/var
	--disable-telnetd
	--disable-syslogd
	--disable-ping
	--disable-ping6
	--disable-traceroute
	--disable-ifconfig
	--disable-logger
	--disable-ftp
	--disable-rcp
	--disable-rexec
	--disable-rlogin
	--disable-rsh
	--disable-rshd
	--disable-rlogind
	--disable-rexecd
	--disable-uucpd
	--disable-talk
	--disable-talkd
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

	for d in lib libinetutils libtelnet libls src telnet ftpd whois; do
		make %{?_smp_mflags} -C $d || exit 1
	done
	d=%{buildroot}%{_rpmint_sysroot}
	mkdir -p $d%{_rpmint_target_prefix}/{bin,sbin,share/man/man1,share/man/man8,share/info} $d/etc/rc.d
	install -m 755 telnet/telnet whois/whois src/{tftp,hostname,dnsdomainname} $d%{_rpmint_target_prefix}/bin/
	install -m 755 src/{inetd,tftpd} ftpd/ftpd $d%{_rpmint_target_prefix}/sbin/
	for m in telnet whois tftp hostname dnsdomainname; do install -m 644 man/$m.1 $d%{_rpmint_target_prefix}/share/man/man1/; done
	for m in inetd tftpd ftpd; do install -m 644 man/$m.8 $d%{_rpmint_target_prefix}/share/man/man8/; done
	install -m 644 doc/inetutils.info* $d%{_rpmint_target_prefix}/share/info/
	cat > $d/etc/inetd.conf <<'EOF'
# /etc/inetd.conf: the servers that inetd starts when somebody connects.
# Remove the # in front of those you want, then: /etc/rc.d/inetd start
# Passwords go over the network unencrypted: only use them at home. ssh,
# scp and sftp (the openssh package) are the safe way.
#
# service type protocol wait user program arguments
#ftp	stream	tcp	nowait	root	/usr/sbin/ftpd	ftpd -l
#tftp	dgram	udp	wait	nobody	/usr/sbin/tftpd	tftpd -s /var/tftp
EOF
	printf '# /etc/ftpusers: users who may not log in with ftp\nroot\nnobody\nsshd\n' > $d/etc/ftpusers
	cat > $d/etc/rc.d/inetd <<'EOF'
#!/bin/sh
# /etc/rc.d/inetd: start or stop inetd, if /etc/inetd.conf has a server
case "$1" in
start)	grep -q '^[a-z]' /etc/inetd.conf || exit 0
	echo "Starting inetd"; /usr/sbin/inetd ;;
stop)	[ -f /var/run/inetd.pid ] && kill "$(cat /var/run/inetd.pid)" ;;
*)	echo "usage: $0 start|stop" >&2; exit 1 ;;
esac
EOF
	chmod 755 $d/etc/rc.d/inetd

	rm -f %{buildroot}%{_rpmint_infodir}/dir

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
%{_rpmint_target_prefix}/bin/*
%{_rpmint_target_prefix}/share/man/man1/*
%{_rpmint_target_prefix}/share/info/*

%files servers
%defattr(-,root,root)
%config(noreplace) /etc/inetd.conf
%config(noreplace) /etc/ftpusers
%dir /etc/rc.d
%config(noreplace) /etc/rc.d/inetd
%{_rpmint_target_prefix}/sbin/*
%{_rpmint_target_prefix}/share/man/man8/*


%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Example for tftpd: /var/tftp, because new folders in / are not possible

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New package, inetutils 2.8 (the old SpareMiNT had netkit 0.17)
