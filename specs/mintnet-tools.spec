%define pkgname mintnet-tools
# FreeMiNT, 19 December 2026
%define commit 1b8190594b2691aef1f4ac8bd5e68a8c9327d65d

%rpmint_header

Summary:        Network settings for FreeMiNT: ifconfig, route, netstat, mount_nfs
Name:           %{pkgname}
Version:        1.19.20261219
Release:        1
License:        GPL-2.0-or-later
Group:          Productivity/Networking/System
URL:            https://github.com/freemint/freemint

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/freemint/freemint/archive/%{commit}.tar.gz#/freemint-%{commit}.tar.gz

BuildRequires:  make

%rpmint_build_arch

%description
The programs that belong to FreeMiNT's network driver, inet4.xdd:

ifconfig    address and state of a network card
route       which way the packets go
netstat     open connections, routes, statistics
arp         addresses of the computers in the same network
iflink, slattach, pppconf, diald    network over a serial or parallel cable
masqconf    lets other computers use this one's connection
ifstats     counters of a network card
mount_nfs   connects a folder of an NFS server (version 2, with nfs.xfs)
mount_nfs3  the same for version 3 and nfs3.xfs, in u:/nfs3

For a fixed address, in MINT.CNF after the "sln" lines:

	exec u:/sbin/ifconfig en0 addr 192.168.1.10 netmask 255.255.255.0 up
	exec u:/sbin/route add default en0 gw 192.168.1.1

%prep
%setup -q -n freemint-%{commit}

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
D=%{buildroot}%{_rpmint_sysroot}
mkdir -p $D/sbin $D/bin $D/usr/share/man/man8
cc() { o=$1; shift; ${TARGET}-gcc $CPU_CFLAGS -O2 -fomit-frame-pointer -Wall -o $D/$o "$@" -s -Wl,-stack,64k; }
cd tools/net-tools
cc sbin/ifconfig ifconfig.c ifopts.c
cc bin/netstat netstat.c
for p in arp diald iflink ifstats masqconf pppconf route slattach; do cc sbin/$p $p.c; done
install -m 644 ifconfig.8 netstat.8 route.8 $D/usr/share/man/man8/
for v in "" 3; do
	cd ../nfs$v
	cc sbin/mount_nfs$v mount.c mount_xdr.c nfsmnt.c
	install -m 644 mount.8 $D/usr/share/man/man8/mount_nfs$v.8
done
cp README ../../README.mount_nfs3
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
%license tools/net-tools/COPYING
%doc README.mount_nfs3
/bin/netstat
/sbin/*
%{_rpmint_target_prefix}/share/man/man8/*

%changelog
* Wed Dec 30 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version, from FreeMiNT of 19 December 2026
