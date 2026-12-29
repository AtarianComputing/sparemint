#!/bin/bash
# SpareMiNT test machine for ARAnyM, laid out like a real EasyMiNT install:
#   C: FAT boot partition (TOS boots from it): \MINT\1-19-CUR with the kernel
#      modules, ext2.xfs and mint.cnf
#   D: ext2 root partition built from RPM payloads (no rpm needed on the host)
#   H: hostfs exchange folder ($WORK/spm/drive_c): test script and its log
#
#   WORK=~/atari-work scripts/spm-machine.sh RPM...      build $WORK/spm
#   WORK=~/atari-work scripts/spm-machine.sh --run [secs] boot it, show the log
#   SPM_INIT=1 ... --run 90   boot the installed system through /sbin/init
#
# The partition holds the unpacked packages ("bootstrap" root, like EasyMiNT's
# ROOTFS.TGZ) plus /root/rpms with every RPM given, so rpm can reinstall them.
# mint.cnf links D: to /bin /usr ... and runs H:\spmtest.sh, which logs to H:\spmtest.log.
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd)
WORK=${WORK:?}; A=$WORK/spm; OLD=$WORK/aranym
FM=${FM:-$WORK/src/freemint}
export RPMTOOL_BIN=${RPMTOOL_BIN:-$WORK/hosttools/root/usr/bin}

if [ "${1:-}" = "--run" ]; then
	WAIT=${2:-120}
	pgrep -f 'Xvfb :99' >/dev/null || { Xvfb :99 -screen 0 1024x768x24 >/dev/null 2>&1 & sleep 2; }
	export DISPLAY=:99 SDL_AUDIODRIVER=dummy
	# a program name of its own, and only its own process is ended: another
	# ARAnyM may be running on this computer
	E=$A/aranym-spm
	cmp -s "$WORK/aranym-bin/bin/aranym-mmu" "$E" || cp "$WORK/aranym-bin/bin/aranym-mmu" "$E"
	[ -f "$A/aranym.pid" ] && [ "$(cat /proc/"$(cat "$A/aranym.pid")"/comm 2>/dev/null)" = aranym-spm ] &&
		kill "$(cat "$A/aranym.pid")" && sleep 1
	rm -f "$A/drive_c/spmtest.log" "$A/drive_c/spmtest.done"
	# SPM_INIT=1: boot through /sbin/init (mintos) instead of running the
	# install test; /etc/rc.local then runs H:\inittest.sh
	if [ "${SPM_INIT:-}" ]; then cnf=$REPO/test/mint-init.cnf; else cnf=$REPO/test/mint.cnf; fi
	# (TOS rewrites a boot sector field mtools checks)
	MTOOLS_SKIP_CHECK=1 mcopy -o -i "$A/boot.img" "$cnf" ::/mint/1-19-cur/mint.cnf
	cp "$REPO/test/inittest.sh" "$A/drive_c/inittest.sh"
	cd "$A" && { "$E" -c config >"$A/aranym.log" 2>&1 & echo $! > "$A/aranym.pid"; }
	for _ in $(seq "$WAIT"); do
		[ -f "$A/drive_c/spmtest.done" ] && break
		kill -0 "$(cat "$A/aranym.pid")" 2>/dev/null || { echo "ARAnyM ended early"; break; }
		sleep 1
	done
	sleep 2
	import -display :99 -window root /tmp/spmraw.png 2>/dev/null &&
		convert /tmp/spmraw.png -crop 640x480+192+144 +repage "$A/shot.png" || true
	kill "$(cat "$A/aranym.pid")" 2>/dev/null || true
	rm -f "$A/aranym.pid"
	cat "$A/drive_c/spmtest.log" 2>/dev/null || echo "(no log)"
	exit 0
fi

[ $# -gt 0 ] || { echo "usage: $0 RPM... | --run [secs]"; exit 1; }
M=$A/boot/mint/1-19-cur
rm -rf "$A/root" "$A/boot" && mkdir -p "$A/root/root/rpms" "$M" "$A/drive_c/rpms"
rm -f "$A/drive_c/rpms"/*
# Packages named in SPM_BOOT (default: all) are unpacked as the bootstrap root;
# every RPM is also copied to /root/rpms for rpm to install properly.
for r in "$@"; do
	n=$(python3 "$REPO/tools/rpmtool.py" info "$r" | head -1 | sed 's/-[^-]*-[^-]* .*//')
	if [ -z "${SPM_BOOT:-}" ] || [[ " $SPM_BOOT " == *" $n "* ]]; then
		python3 "$REPO/tools/rpmtool.py" x "$r" "$A/root"
	fi
	cp "$r" "$A/root/root/rpms/"
	# mke2fs -d leaves out blocks of zeros. If the last one is left out and only
	# a byte or two long, reading it can crash (docs/mint-gaps.md, bzero): the
	# test script copies such a file again from H:.
	t=$(($(stat -c %s "$r") % 1024))
	if [ $t -gt 0 ] && [ $t -lt 3 ] && [ -z "$(tail -c $t "$r" | tr -d '\0')" ]; then
		cp "$r" "$A/drive_c/rpms/"
	fi
done
# the same for unpacked programs (expiry is one): two or three more zeros at
# the end change nothing for a program
find "$A/root" -type f -perm /111 -size +1k | while read -r f; do
	t=$(($(stat -c %s "$f") % 1024))
	if [ $t -gt 0 ] && [ $t -lt 3 ] && [ -z "$(tail -c $t "$f" | tr -d '\0')" ]; then
		truncate -s +$((4 - t)) "$f"; echo "padded: ${f#"$A/root"}"
	fi
done
[ -z "${SPM_KEYS:-}" ] || cp $SPM_KEYS "$A/root/root/rpms/"
# Top-level folders: MiNT's root (U:\) holds only the sln links from mint.cnf,
# so the installer creates their targets; the filesystem package owns them.
mkdir -p "$A/root"/{bin,sbin,etc,home,mnt,opt,root,tmp,usr/lib/sysimage/rpm,var/tmp,var/lib}
chmod 1777 "$A/root/tmp" "$A/root/var/tmp"
# SpareMiNT rpm configuration (platform m68020, see rpm-config/)
[ "${SPM_NO_CONFIG:-}" ] || cp -r "$REPO/rpm-config/." "$A/root/"

# boot partition contents: FreeMiNT 1.19 sys-root, ext2.xfs, mint.cnf
[ -d "$A/emutos" ] || cp -r "$OLD/emutos" "$A/"
cp "$OLD/mintara.prg" "$A/"
rm -rf "$M/sys-root" && cp -r "$OLD/drive_c/mint/1-19-cur/sys-root" "$M/"
cp "$FM/sys/xfs/ext2fs/.compile_02060/ext2.xfs" "$M/"
# TCP/IP stack (loopback only: the ssh test talks to itself). Build it with
# make -C $FM/sys/sockets CROSSPREFIX=m68k-atari-mintelf- 02060
I4=$FM/sys/sockets/.compile_02060/inet4.xdd
if [ -f "$I4" ]; then cp "$I4" "$M/"; else echo "note: no $I4, no networking"; fi
cp "$REPO/test/mint.cnf" "$M/mint.cnf"
cp "$REPO/test/spmtest.sh" "$A/drive_c/spmtest.sh"

# C: FAT16 boot partition (Atari variant). TOS can't boot from ext2.
rm -f "$A/boot.img"
mkfs.fat -A -F 16 -n SPMBOOT -C "$A/boot.img" "${SPM_BOOT_KB:-65536}" >/dev/null
mcopy -s -i "$A/boot.img" "$A/boot/mint" ::/

# D: ext2 root partition (features old ext2.xfs understands)
rm -f "$A/rootfs.img"
# unshare -r: the files belong to root there, as when rpm installs them (a
# setuid ping that belonged to user 1000 could not open its socket)
unshare -r mke2fs -q -t ext2 -b 1024 -I 128 -O ^dir_index,^resize_inode,^ext_attr,^large_file \
	-L spmroot -d "$A/root" "$A/rootfs.img" "${SPM_SIZE_KB:-2097152}"

sed -e "s|^EmuTOS = .*|EmuTOS = $A/emutos/emutos-aranym.img|" \
    -e "s|^C = .*drive_c|C =|" -e "0,/^H =.*/s|^H =.*|H = $A/drive_c|" \
    -e "s|^FastRAM = .*|FastRAM = ${SPM_FASTRAM:-64}|" \
    "$REPO/test/aranym.config" > "$A/config"
# SPM_FASTRAM (MB, default 64): Thorsten's xz -9 packages need >64 MB free to unpack.
# Attach both images: EmuTOS letters partitions in order, so boot.img is C:
# and rootfs.img D:. BGM for C: and RAW for D: (EmuTOS gives no letter to LNX
# partitions, and e2fsck wants LNX or RAW). ByteSwap = Yes: without it ARAnyM
# hands the image over with 16-bit words swapped.
python3 - "$A/config" "$A/boot.img" "$A/rootfs.img" "${SPM_PARTID:-RAW}" <<'EOF'
import sys, re
p, boot, root, pid = sys.argv[1:5]
t = open(p).read()
part = lambda n, img, i: ('[PARTITION%d]\nPath = %s\nPresent = Yes\nPartID = %s\n'
                          'ByteSwap = Yes\nReadOnly = No\n' % (n, img, i))
t = re.sub(r'\[PARTITION0\]\n(?:[^\[\n][^\n]*\n)*', part(0, boot, 'BGM') + '\n'
           + part(1, root, pid) + '\n', t)
open(p, 'w').write(t)
EOF
grep -A2 '^\[PARTITION' "$A/config"
echo "SpareMiNT test machine ready in $A"
