%define pkgname unfs3

%rpmint_header

Summary:        NFS server: shares folders with other computers
Name:           %{pkgname}
Version:        0.9.23
Release:        1
License:        BSD-3-Clause
Group:          Productivity/Networking/NFS
URL:            https://github.com/unfs3/unfs3

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/unfs3/unfs3/releases/download/unfs3-%{version}/unfs3-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/unfs3/unfs3-0.9.23-mint.patch

BuildRequires:  make
BuildRequires:  flex
BuildRequires:  bison
Requires:       portmap
Provides:       nfs-server = 3
Obsoletes:      nfs-server < 3

%rpmint_build_arch

%description
unfsd shares folders with other computers by NFS version 3, which Linux,
macOS, Windows and FreeMiNT's nfs3.xfs can use. It replaces the old
nfs-server, which only had version 2.

1. Write the folders into /etc/exports (examples are in the file).
2. /etc/rc.d/portmap start; /etc/rc.d/unfsd start
   To start both at boot: chmod +x /etc/rc.d/portmap /etc/rc.d/unfsd

From Linux: mount -t nfs -o vers=3,nolock ATARI:/home /mnt

Don't mount a folder on the machine that shares it: writing then hangs until
a time limit, because fsync() on MiNT waits for all file systems.

There is no password: whoever has an address listed in /etc/exports can use
the folder. Use it in your own network, not on the Internet.

%prep
%setup -q -n unfs3-%{version}
%patch0 -p1
cp %{S:1} config.sub

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
ac_cv_func_svc_getreq_poll=no LEXLIB= CFLAGS="$CPU_CFLAGS -O2 -fomit-frame-pointer" LDFLAGS="$CPU_CFLAGS -s -Wl,-stack,256k" \
./configure --host=${TARGET} --prefix=%{_rpmint_target_prefix} --sbindir=/usr/sbin
make
D=%{buildroot}%{_rpmint_sysroot}
mkdir -p $D/usr/sbin $D/usr/share/man/man8 $D/etc/rc.d
install -m 755 unfsd $D/usr/sbin/
install -m 644 unfsd.8 $D/usr/share/man/man8/
cat > $D/etc/exports <<'EOF'
# /etc/exports: folders that other computers can use by NFS, see unfsd(8)
# FOLDER COMPUTERS(OPTIONS). ro: only read, rw: read and write
#
#/home 192.168.1.0/24(rw)
#/usr/share/doc 192.168.1.10(ro)
EOF
cat > $D/etc/rc.d/unfsd <<'EOF'
#!/bin/sh
# /etc/rc.d/unfsd: start or stop the NFS server. At boot: chmod +x this file
# and /etc/rc.d/portmap
case "$1" in
start)	echo "Starting unfsd"; /usr/sbin/unfsd -i /var/run/unfsd.pid ;;
stop)	[ -f /var/run/unfsd.pid ] && kill "$(cat /var/run/unfsd.pid)" ;;
reload)	[ -f /var/run/unfsd.pid ] && kill -HUP "$(cat /var/run/unfsd.pid)" ;;
*)	echo "usage: $0 start|stop|reload" >&2; exit 1 ;;
esac
EOF
chmod 644 $D/etc/rc.d/unfsd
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
%license LICENSE
%doc NEWS README.md CREDITS
%config(noreplace) /etc/exports
%config(noreplace) /etc/rc.d/unfsd
%{_rpmint_target_prefix}/sbin/unfsd
%{_rpmint_target_prefix}/share/man/man8/*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 0.9.23, with the fixes of 0.10 and 0.11 for moved files, new
  files and the time of links
- MiNT: at most 8 groups for each visitor, descriptor 0 stays open
