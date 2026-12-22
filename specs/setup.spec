Summary:        The SpareMiNT user, group and shell tables
Name:           setup
Version:        2.0
Release:        3
License:        Public Domain
Group:          System/Base
URL:            https://github.com/AtarianComputing/sparemint
Packager:       %{packager}
Vendor:         SpareMiNT
BuildArch:      noarch
BuildRoot:      %{_tmppath}/%{name}-root
Requires:       filesystem

%define _os mint
%global _binary_payload %{spm_payload}

%description
The system tables every multi-user program reads: /etc/passwd and
/etc/group with the root, nobody and sshd accounts, /etc/shells,
/etc/hosts and /etc/hostname (the machine name, "atari" to begin with). They are configuration files: rpm keeps local changes on
update.

root has no password. Programs that check passwords (sshd) then refuse
password logins for root; use keys, or set a password.

%prep

%build

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}/etc
cat > %{buildroot}/etc/passwd <<'EOF'
root::0:0:root:/root:/bin/bash
sshd:*:74:74:Privilege-separated SSH:/var/empty:/bin/false
nobody:*:65534:65534:nobody:/var/empty:/bin/false
EOF
cat > %{buildroot}/etc/group <<'EOF'
root::0:
wheel::10:root
man::15:
sshd::74:
nogroup::65534:
EOF
cat > %{buildroot}/etc/shells <<'EOF'
/bin/sh
/bin/bash
EOF
cat > %{buildroot}/etc/hosts <<'EOF'
127.0.0.1	localhost atari
EOF
echo atari > %{buildroot}/etc/hostname

%files
%defattr(-,root,root)
%config(noreplace) /etc/passwd
%config(noreplace) /etc/group
%config(noreplace) /etc/shells
%config(noreplace) /etc/hosts
%config(noreplace) /etc/hostname

%changelog
* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Group man, for the formatted manual pages

* Sun Dec 20 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- /etc/hostname (mintlib reads the machine name from it)
* Sat Dec 19 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- SpareMiNT 2: first version
