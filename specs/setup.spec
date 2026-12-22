Summary:        The SpareMiNT user, group and shell tables
Name:           setup
Version:        2.0
Release:        4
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
cat > %{buildroot}/etc/protocols <<'EOF'
# Internet protocols
ip	0	IP
icmp	1	ICMP
igmp	2	IGMP
tcp	6	TCP
udp	17	UDP
ipv6	41	IPv6
gre	47	GRE
esp	50	IPSEC-ESP
ah	51	IPSEC-AH
ospf	89	OSPFIGP
EOF
cat > %{buildroot}/etc/services <<'EOF'
# Network services: name, port/protocol, other names
echo		7/tcp
echo		7/udp
discard		9/tcp		sink null
discard		9/udp		sink null
daytime		13/tcp
daytime		13/udp
chargen		19/tcp		ttytst source
chargen		19/udp		ttytst source
ftp-data	20/tcp
ftp		21/tcp
ssh		22/tcp
telnet		23/tcp
smtp		25/tcp		mail
time		37/tcp		timserver
time		37/udp		timserver
whois		43/tcp		nicname
domain		53/tcp
domain		53/udp
bootps		67/udp
bootpc		68/udp
tftp		69/udp
gopher		70/tcp
finger		79/tcp
http		80/tcp		www
kerberos	88/tcp
kerberos	88/udp
pop3		110/tcp		pop-3
sunrpc		111/tcp		portmapper
sunrpc		111/udp		portmapper
auth		113/tcp		ident
nntp		119/tcp
ntp		123/udp
netbios-ns	137/udp
netbios-dgm	138/udp
netbios-ssn	139/tcp
imap2		143/tcp		imap
snmp		161/udp
snmp-trap	162/udp		snmptrap
irc		194/tcp
ldap		389/tcp
https		443/tcp
https		443/udp
microsoft-ds	445/tcp
submissions	465/tcp		smtps
exec		512/tcp
login		513/tcp
shell		514/tcp		cmd syslog
syslog		514/udp
printer		515/tcp		spooler
talk		517/udp
ntalk		518/udp
rtsp		554/tcp
nntps		563/tcp
submission	587/tcp
ipp		631/tcp
ldaps		636/tcp
rsync		873/tcp
ftps-data	989/tcp
ftps		990/tcp
telnets		992/tcp
imaps		993/tcp
pop3s		995/tcp
socks		1080/tcp
nfs		2049/tcp
nfs		2049/udp
cvspserver	2401/tcp
svn		3690/tcp
mysql		3306/tcp
rdp		3389/tcp
postgresql	5432/tcp
vnc		5900/tcp
x11		6000/tcp
ircd		6667/tcp
http-alt	8080/tcp	webcache
git		9418/tcp
EOF

%files
%defattr(-,root,root)
%config(noreplace) /etc/passwd
%config(noreplace) /etc/group
%config(noreplace) /etc/shells
%config(noreplace) /etc/hosts
%config(noreplace) /etc/hostname
%config(noreplace) /etc/protocols
%config(noreplace) /etc/services

%changelog
* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- /etc/services and /etc/protocols: names for network ports and protocols

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Group man, for the formatted manual pages

* Sun Dec 20 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- /etc/hostname (mintlib reads the machine name from it)
* Sat Dec 19 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- SpareMiNT 2: first version
