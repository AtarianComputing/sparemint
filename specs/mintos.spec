%define pkgname mintos

%rpmint_header

Summary:        BSD-style init for MiNT, with lean rc scripts
Name:           %{pkgname}
Version:        1.4.1
Release:        5
# init.c carries only "(c) S.R.Usher 1991-94"; getttyent.c and ttyent.h
# were placed into the public domain on 10 September 1994. The rc
# scripts, halt, reboot and this spec are SpareMiNT's (GPL-3.0).
License:        Distributable (no explicit licence) AND Public Domain AND GPL-3.0-or-later
Group:          System/Base

Packager:       %{packager}
URL:            https://ftp.funet.fi/pub/atari/mint/

Prefix:         %{_rpmint_target_prefix}
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://ftp.funet.fi/pub/atari/mint/mnts141s.tgz
Patch0:  patches/mintos/mintos-1.4.1-sparemint.patch

Requires:       bash
Requires:       setup
# for bootcheck
Recommends:     dash
Recommends:     e2fsprogs

%rpmint_build_arch

%description
The init(8) of MiNTOS by Stephen R. Usher (1991-1994), modelled on
SunOS 4.1.x and used by MiNT systems ever since. It runs /etc/rc at
boot, then starts a getty for each terminal marked "on" in /etc/ttytab
and restarts it when the session ends.

Boot with INIT=u:/sbin/init in mint.cnf. /etc/rc runs every executable
script in /etc/rc.d with "start" (chmod -x a script to disable it), then
/etc/rc.local. "halt" stops all processes, syncs the file systems and
halts the machine; "reboot" restarts it. Both first run /etc/rc.shutdown,
which stops the /etc/rc.d services. "kill -HUP 1" rereads /etc/ttytab;
"kill -INT 1" goes to single-user mode.

Only init itself comes from MiNTOS; getty and login are mingetty and
shadow's login.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1

%build
%rpmint_cflags

for CPU in %{buildtype}
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	cd usrsbin/init
	cp ../../include/ttyent.h .
	echo '#define MINTOSVERS "MiNTOS %{version} init (SpareMiNT)"' > version.h
	${TARGET}-gcc $CPU_CFLAGS $COMMON_CFLAGS -std=gnu89 -DMINT -DSYNC_FILESYS -I. \
		-w -o init init.c ../../lib/getttyent.c
	cd ../..
done

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
mkdir -p %{buildroot}/sbin %{buildroot}/etc/rc.d %{buildroot}/var/log
# login records: init, login and last append only to files that exist
: > %{buildroot}/var/log/wtmp
: > %{buildroot}/var/log/lastlog
install -m 755 usrsbin/init/init %{buildroot}/sbin/init

cat > %{buildroot}/etc/ttytab <<'EOF'
# /etc/ttytab: terminals init(8) starts a getty on.
# name	getty command			type	status	flags
console	"/sbin/mingetty console"	vt52	on	secure
EOF

cat > %{buildroot}/etc/rc <<'EOF'
#!/bin/sh
# /etc/rc: multi-user startup, run by init(8) at boot.
# Services: every executable script in /etc/rc.d, run with "start".
# Local additions go in /etc/rc.local.
PATH=/bin:/usr/bin:/sbin:/usr/sbin; export PATH
HOME=/; export HOME
rm -f /etc/nologin /var/run/*.pid
for s in /etc/rc.d/*; do
	[ -x "$s" ] && "$s" start
done
[ -f /etc/rc.local ] && . /etc/rc.local
exit 0
EOF

cat > %{buildroot}/etc/rc.local <<'EOF'
# /etc/rc.local: run at the end of /etc/rc. Add local commands here.
EOF

cat > %{buildroot}/etc/rc.shutdown <<'EOF'
#!/bin/sh
# /etc/rc.shutdown: run by init(8) on halt and reboot, before it stops the
# remaining processes. Stops the services in /etc/rc.d (in reverse order),
# after /etc/rc.shutdown.local.
PATH=/bin:/usr/bin:/sbin:/usr/sbin; export PATH
[ -f /etc/rc.shutdown.local ] && . /etc/rc.shutdown.local
for s in $(ls -r /etc/rc.d); do
	[ -x "/etc/rc.d/$s" ] && "/etc/rc.d/$s" stop
done
exit 0
EOF

cat > %{buildroot}/etc/rc.single <<'EOF'
#!/bin/sh
# /etc/rc.single: run by init(8) before the single-user shell.
EOF

cat > %{buildroot}/sbin/halt <<'EOF'
#!/bin/sh
# halt: ask init(8) to stop all processes, sync and end.
[ "$(id -u)" = 0 ] || { echo "halt: you must be root" >&2; exit 1; }
echo "System is going down."
kill -TERM 1
EOF
cat > %{buildroot}/sbin/reboot <<'EOF'
#!/bin/sh
# reboot: like halt, then init restarts the machine (cold boot).
[ "$(id -u)" = 0 ] || { echo "reboot: you must be root" >&2; exit 1; }
echo "System is going down for reboot."
kill -USR1 1
EOF
cat > %{buildroot}/sbin/bootcheck <<'EOF'
#!/bin/sh
# bootcheck DRIVE...: check ext2 partitions while the computer starts.
#
# For MINT.CNF, after the "sln" lines and before anything else is started:
#
#	exec u:/bin/dash u:/sbin/bootcheck d
#
# After a normal halt that takes a moment. After a crash the partition is
# checked in full and repaired, as far as that is possible without a risk.
# If it isn't, this stops and asks.
#
# The partition may be the one with the system: e2fsck gets it for itself, and
# MiNT mounts it again afterwards. But then no file on it may be open, not
# even this one. So the script is handed to a new shell as text.
exec /bin/dash -c '
export EXT2FS_NO_MTAB_OK=1
for d; do
	d=${d%:}
	echo "Checking drive $d:"
	/sbin/e2fsck -p -C 0 "$d:"
	r=$?
	# 0: clean, 1: repaired; 2 and 3 ask for a restart, which is only needed
	# for a partition in use
	while [ $r -ge 4 ]; do
		echo
		echo "Drive $d: has errors that need a decision (e2fsck: $r)."
		echo "  r  repair it now, with a question for each error"
		echo "  y  repair it now, yes to every question"
		echo "  c  continue without a repair (more files may get damaged)"
		printf "Your choice: "
		read -r a </dev/console || break
		case $a in
		r) /sbin/e2fsck -C 0 "$d:" </dev/console; r=$?;;
		y) /sbin/e2fsck -y -C 0 "$d:"; r=$?;;
		c) break;;
		esac
	done
done
exit 0
' bootcheck "$@"
EOF
chmod 755 %{buildroot}/sbin/bootcheck %{buildroot}/sbin/halt %{buildroot}/sbin/reboot %{buildroot}/etc/rc %{buildroot}/etc/rc.shutdown %{buildroot}/etc/rc.single
ln -s halt %{buildroot}/sbin/shutdown

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%doc README.1ST Notes NewStuff
/sbin/init
/sbin/bootcheck
/sbin/halt
/sbin/reboot
/sbin/shutdown
%dir /etc/rc.d
%config(noreplace) /etc/ttytab
%config(noreplace) /etc/rc
%config(noreplace) /etc/rc.local
%config(noreplace) /etc/rc.shutdown
%config(noreplace) /etc/rc.single
%attr(0644,root,root) %config(noreplace) %verify(not md5 size mtime) /var/log/wtmp
%attr(0644,root,root) %config(noreplace) %verify(not md5 size mtime) /var/log/lastlog

%changelog
* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- bootcheck: checks ext2 partitions at boot, in full only after a crash

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack for the programs (256 KB)

* Sun Dec 20 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- /etc/rc.shutdown stops the /etc/rc.d services on halt and reboot; then
  init sends SIGTERM twice and SIGKILL, 1 s apart (was SIGHUP first and
  5 s per round). The process scan skips "." and "..", which it counted
  as processes that never died: every shutdown waited for the 30 s alarm.
  Halt now takes about 2 s.

* Sun Dec 20 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- SpareMiNT 2: MiNTOS 1.4.1 init, ported to today's mintlib; own rc
  scripts, ttytab, halt and reboot. init ends with Shutdown(), since
  FreeMiNT reboots whenever init exits.
