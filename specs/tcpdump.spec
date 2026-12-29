%define pkgname tcpdump

%rpmint_header

Summary:        Shows the packets of the network
Name:           %{pkgname}
Version:        4.99.7
Release:        1
License:        BSD-3-Clause
Group:          Productivity/Networking/Diagnostic
URL:            https://www.tcpdump.org/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://www.tcpdump.org/release/tcpdump-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub

BuildRequires:  make
BuildRequires:  cross-mint-libpcap

%rpmint_build_arch

%description
tcpdump shows what goes over the network, packet by packet, or writes it to
a file for Wireshark on another computer:

  tcpdump -i en0
  tcpdump -i en0 -n port 80
  tcpdump -i en0 -w file.pcap

Only root can use it, and it sees only packets from and to this machine and
those for all.

%prep
%setup -q -n tcpdump-%{version}
cp %{S:1} config.sub
# mintlib has no if_indextoname(): show the number, for files from Linux
sed -i 's/if_indextoname(\([^,]*\), *\([^)]*\))/NULL/' print-sll.c
! grep -q 'if_indextoname *(' print-sll.c

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS -s -Wl,-stack,256k" \
./configure --host=${TARGET} --prefix=%{_rpmint_target_prefix} --without-crypto --without-smi --without-cap-ng
make %{?_smp_mflags}
D=%{buildroot}%{_rpmint_sysroot}
mkdir -p $D/usr/sbin $D/usr/share/man/man1
install -m 755 tcpdump $D/usr/sbin/
install -m 644 tcpdump.1 $D/usr/share/man/man1/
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
%doc CHANGES CREDITS README.md
%{_rpmint_target_prefix}/sbin/tcpdump
%{_rpmint_target_prefix}/share/man/man1/*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 4.99.7
