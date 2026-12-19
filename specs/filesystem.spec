Summary:        The basic directory layout of a SpareMiNT system
Name:           filesystem
Version:        2.0
Release:        1
License:        Public Domain
Group:          System/Fhs
URL:            https://github.com/AtarianComputing/sparemint
Packager:       %{packager}
Vendor:         SpareMiNT
BuildArch:      noarch
BuildRoot:      %{_tmppath}/%{name}-root

%define _os mint
%global _binary_payload %{spm_payload}

%description
This package owns the basic directories of a SpareMiNT system, following
the FHS. It is installed first; every other package puts its files here.

On MiNT the root directory (U:\) holds only the links made with sln in
mint.cnf, so the installer creates the top-level folders (bin sbin etc home
mnt opt root tmp usr var) on the root partition and links them; this package
then owns them.

%prep

%build

%install
rm -rf %{buildroot}
for d in bin sbin etc etc/opt etc/rpm home mnt opt root tmp \
	usr usr/bin usr/sbin usr/lib usr/lib/sysimage usr/libexec usr/include \
	usr/local usr/local/bin usr/local/sbin usr/local/lib usr/local/include \
	usr/local/share usr/share usr/share/doc usr/share/info usr/share/licenses \
	usr/share/locale usr/share/misc usr/share/pixmaps usr/share/applications \
	usr/share/man usr/share/man/man1 usr/share/man/man2 usr/share/man/man3 \
	usr/share/man/man4 usr/share/man/man5 usr/share/man/man6 usr/share/man/man7 \
	usr/share/man/man8 usr/share/man/mann usr/src \
	var var/adm var/cache var/lib var/lib/misc var/local var/lock var/log \
	var/mail var/opt var/run var/spool var/tmp
do
	mkdir -p %{buildroot}/$d
done
# multilib folders used by the RPMint library layout
for c in m68020-60 m5475; do mkdir -p %{buildroot}/usr/lib/$c; done

%files
%defattr(-,root,root)
%dir /bin
%dir /sbin
%dir /etc
%dir /etc/opt
%dir /etc/rpm
%dir /home
%dir /mnt
%dir /opt
%dir %attr(0700,root,root) /root
%dir %attr(1777,root,root) /tmp
%dir /usr
/usr/*
%dir /var
/var/adm
/var/cache
/var/lib
/var/local
/var/lock
/var/log
/var/mail
/var/opt
/var/run
/var/spool
%dir %attr(1777,root,root) /var/tmp

%changelog
* Sat Dec 19 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version for SpareMiNT 2; top-level folders match the sln links
