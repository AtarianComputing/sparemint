%define pkgname openssh

%rpmint_header

Summary:        Secure Shell client and server (remote login program)
Name:           %{pkgname}
Version:        10.6p2
Release:        8
License:        BSD-2-Clause AND MIT
Group:          Productivity/Networking/SSH

Packager:       %{packager}
URL:            https://www.openssh.com/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/%{pkgname}-%{version}.tar.gz
Patch0:  patches/openssh/openssh-10.6p2-mint.patch
Patch90: patches/openssh/openssh-mint-names.patch

BuildRequires:  cross-mintelf-zlib
BuildRequires:  cross-mintelf-openssl
Requires:       setup
Requires(pre):  grep
Requires(post): coreutils

%rpmint_build_arch

%description
SSH (Secure Shell) is a program for logging into and executing commands
on a remote machine. It replaces rlogin, rsh and telnet, and provides
encrypted communication between two hosts over an insecure network. This
package has the client (ssh, scp, sftp, ssh-keygen, ssh-agent) and the
server (sshd).

On first install an Ed25519 host key is made (a few seconds on a 68060).
To also offer RSA and ECDSA host keys, run "ssh-keygen -A" (RSA takes
minutes on a 68030). With mintos, /etc/rc starts the server at boot
(/etc/rc.d/sshd; chmod -x it to stop that); otherwise run /usr/sbin/sshd.
Log in with a key in ~/.ssh/authorized_keys.

SpareMiNT build notes: no PAM, no PKCS#11 or FIDO tokens (FreeMiNT has
no dlopen), no sandbox for the pre-authentication process (privilege
separation and the /var/empty chroot are used).

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch90 -p1

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

# libcrypto.a uses zlib; mintlib's st_mtim holds only the nanoseconds (the
# seconds are in st_mtime), so it must not be used as a struct timespec
export LIBS="-lz"
export ac_cv_member_struct_stat_st_mtim=no
# MiNT sockets can't pass file descriptors (SCM_RIGHTS), so the privileged
# monitor can't hand a pty to the session process: let that process open
# the pty itself, as OpenSSH does on Cygwin
export CPPFLAGS="-DDISABLE_FD_PASSING"
STACKSIZE="-Wl,-stack,256k"

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix}
	--sysconfdir=/etc/ssh
	--libexecdir=%{_rpmint_target_prefix}/libexec/ssh
	--with-privsep-path=/var/empty
	--with-privsep-user=sshd
	--with-pid-dir=/var/run
	--without-pam
	--disable-strip
	--with-mantype=man
"

for CPU in %{buildtype}
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE}" \
	./configure ${CONFIGURE_FLAGS}

	make %{?_smp_mflags}
	# install-nokeys: host keys are made on the target, in %%post
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install-nokeys

	%rpmint_gzip_docs
	%rpmint_make_bin_archive $CPU

	make distclean
done

%install

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :
mkdir -p %{buildroot}/var/empty %{buildroot}/etc/rc.d
# service script for /etc/rc (mintos): chmod -x to keep sshd from starting
cat > %{buildroot}/etc/rc.d/sshd <<'EOF'
#!/bin/sh
# /etc/rc.d/sshd: start or stop the OpenSSH server
case "$1" in
start)	# a system that was copied, not installed, has no key of its own yet
	[ -f /etc/ssh/ssh_host_ed25519_key ] || {
		echo "Making a host key for sshd"
		/usr/bin/ssh-keygen -q -t ed25519 -N '' -f /etc/ssh/ssh_host_ed25519_key; }
	echo "Starting sshd"; /usr/sbin/sshd ;;
stop)	[ -f /var/run/sshd.pid ] && kill "$(cat /var/run/sshd.pid)" ;;
*)	echo "usage: $0 start|stop" >&2; exit 1 ;;
esac
EOF
chmod 755 %{buildroot}/etc/rc.d/sshd
# PKCS#11 and FIDO providers are shared libraries, which FreeMiNT cannot load
rm -f %{buildroot}%{_rpmint_target_prefix}/libexec/ssh/ssh-pkcs11-helper \
	%{buildroot}%{_rpmint_target_prefix}/libexec/ssh/ssh-sk-helper \
	%{buildroot}%{_rpmint_target_prefix}/share/man/man8/ssh-pkcs11-helper.8* \
	%{buildroot}%{_rpmint_target_prefix}/share/man/man8/ssh-sk-helper.8*

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%pre
# the privilege separation user, for systems whose /etc/passwd predates it
if [ -f /etc/passwd ] && ! grep -q '^sshd:' /etc/passwd; then
	echo 'sshd:*:74:74:Privilege-separated SSH:/var/empty:/bin/false' >> /etc/passwd
fi
if [ -f /etc/group ] && ! grep -q '^sshd:' /etc/group; then
	echo 'sshd::74:' >> /etc/group
fi

%post
if [ ! -f /etc/ssh/ssh_host_ed25519_key ]; then
	/usr/bin/ssh-keygen -q -t ed25519 -N '' -f /etc/ssh/ssh_host_ed25519_key || :
fi

%files
%defattr(-,root,root)
%license LICENCE
%doc README README.platform CREDITS
%dir /etc/ssh
%config(noreplace) /etc/ssh/ssh_config
%config(noreplace) /etc/ssh/sshd_config
%config /etc/ssh/moduli
%dir /etc/rc.d
%config(noreplace) /etc/rc.d/sshd
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/sbin/sshd
%{_isysroot}%{_rpmint_target_prefix}/libexec/ssh
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*
%dir %attr(0755,root,root) /var/empty
%ghost %attr(0600,root,root) %config(noreplace) /etc/ssh/ssh_host_ed25519_key
%ghost %attr(0644,root,root) %config(noreplace) /etc/ssh/ssh_host_ed25519_key.pub

%changelog
* Wed Dec 30 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- The start script makes the host key if there is none

* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with openssl

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with OpenSSL 3.5

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Set UNIXMODE in sessions again: without it, programs run over ssh wrote
  files with DOS line endings (lost in the update to 10.6)

* Sun Dec 20 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- /etc/rc.d/sshd service script; rebuilt with mintlib's getaddrinfo() fix.
* Sat Dec 19 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- SpareMiNT 2: OpenSSH 10.6p2 for FreeMiNT, with OpenSSL 1.1.1. Patch: no
  mmap in lib_contains_symbol(), use mintlib's struct statvfs.
