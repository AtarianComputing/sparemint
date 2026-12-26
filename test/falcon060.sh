#!/bin/bash
# Test in Hatari as a Falcon with a 68060 and memory protection off, like a
# Falcon with a CT60. ARAnyM is a 68040 and can't show what fails only on a
# 68060: on 23 December 2026 curl froze a real one with a "cas" instruction.
#
#   WORK=~/atari-work HATARI=/path/hatari TOS=/path/tos.img \
#       test/falcon060.sh SITE/68020 [SECONDS]
#
# SITE/68020 holds the packages and sparemint2-test-68020.tar.gz (the test for
# real machines, build/test-archive.sh). HATARI may be the Windows program,
# started from WSL. TOS is a Falcon TOS or EmuTOS.
#
# Three checks of run.sh fail here and pass on a real Falcon 060: awk needs
# fetox and the like, which a 68060 leaves to software (FPSP) that this setup
# doesn't have. They are listed in KNOWN; anything else that fails is new.
# Exit status 0: only the known ones failed. The log is $WORK/falcon060/log.
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd)
: "${WORK:?set WORK}" "${HATARI:?set HATARI}" "${TOS:?set TOS}"
SITE=${1:?usage: falcon060.sh SITE/68020 [SECONDS]} SECS=${2:-1500}
FM=${FM:-$WORK/src/freemint} T=$WORK/falcon060
KERNEL=${KERNEL:-$FM/sys/.compile_060/mint060.prg}
KNOWN='awk and sort|awk: square root|openssl: sign and verify'
rm -rf "$T"; mkdir -p "$T/c/AUTO" "$T/c/mint/1-19-cur" "$T/r"

# D: the packages the test script needs, without manuals and libraries
for p in filesystem setup bash coreutils sed grep gawk findutils diffutils \
	curl ca-certificates groff m4 rhash p7zip lzip ninja gifsicle wget openssh git mc; do
	f=$(ls -t "$SITE"/*/"$p"-[0-9]*.rpm | head -1)
	python3 "$REPO/tools/rpmtool.py" x "$f" "$T/r" >/dev/null
done
mkdir -p "$T/r"/{tmp,root,var/tmp,mnt,home,opt,test}
rm -rf "$T/r"/usr/share/{doc,man,info,locale,licenses} "$T/r/usr/include"
find "$T/r/usr/lib" -name '*.a' -delete
tar -C "$T/r/test" -xzf "$SITE/sparemint2-test-68020.tar.gz"
cat > "$T/r/t.sh" <<'EOF'
export PATH=/bin:/usr/bin:/sbin:/usr/sbin HOME=/root
s() { echo "$SECONDS $*"; sync; }
s start
for t in "groff --version" "m4 --version" "rhash --version" 7za "lzip --version" \
	"ninja --version" "gifsicle --version" "wget --version" "ssh -V" "git --version" "mc --version"; do
	$t > /tmp/o 2>&1; r=$?; [ $r = 0 ] && k=OK || k=FAILED; s "$k $t rc=$r"
done
[ "$(echo 'define(x,42)x' | m4)" = 42 ] && s "OK m4 works" || s "FAILED m4 works"
[ "$(printf '.TH A 1\n.SH NAME\nabc\n' | groff -man -Tascii | grep -c abc)" = 1 ] && s "OK groff works" || s "FAILED groff works"
curl --connect-timeout 20 http://127.0.0.1:1/ > /tmp/o 2>&1; r=$?
[ $r = 7 ] && s "OK curl: connection refused" || s "FAILED curl rc=$r (7 is right)"
cd /d/test/sparemint2-test-68020 && sh run.sh
s END
EOF

# C: FreeMiNT
cp "$KERNEL" "$T/c/AUTO/MINT060.PRG"
M=$T/c/mint/1-19-cur
cp "$FM/sys/xfs/ext2fs/.compile_02060/ext2.xfs" "$FM/sys/sockets/.compile_02060/inet4.xdd" "$M/"
sed 's,^exec .*,exec d:/bin/bash d:/t.sh,' "$REPO/test/mint.cnf" > "$M/mint.cnf"
printf 'MEM_PROT=NO\r\nDEBUG_LEVEL=1\r\nBOOT_DELAY=0\r\nXFS_LOAD=YES\r\nXDD_LOAD=YES\r\nEXE_AUTO=YES\r\n' \
	| tee "$T/c/mint/mint.ini" > "$M/mint.ini"

# one disk with both partitions
mkfs.fat -A -F 16 -n F060 -C "$T/c.img" 65536 >/dev/null
mcopy -s -i "$T/c.img" "$T"/c/* ::/
unshare -r mke2fs -q -t ext2 -b 1024 -I 128 -O ^dir_index,^resize_inode,^ext_attr,^large_file \
	-d "$T/r" "$T/r.img" 409600
python3 - "$T/disk.img" "$T/c.img" "$T/r.img" <<'EOF'
import os, struct, sys
out, *parts = sys.argv[1:]
root, pos, table = bytearray(512), 64, []
for p in parts:
    table.append((pos, os.path.getsize(p) // 512))
    pos += table[-1][1]
struct.pack_into('>I', root, 0x1c2, pos + 64)
for i, (start, n) in enumerate(table):
    struct.pack_into('>B3sII', root, 0x1c6 + 12 * i, 1, b'BGM', start, n)
with open(out, 'wb') as f:
    f.write(root)
    f.truncate((pos + 64) * 512)
    for p, (start, _) in zip(parts, table):
        f.seek(start * 512)
        with open(p, 'rb') as g:
            while d := g.read(1 << 20):
                if d.count(0) == len(d):
                    f.seek(len(d), 1)
                else:
                    f.write(d)
EOF
rm -rf "$T/c.img" "$T/r.img" "$T/r"

w() { case $HATARI in *.exe) wslpath -w "$1";; *) echo "$1";; esac; }
export SDL_AUDIODRIVER=dummy WSLENV=${WSLENV:-}:SDL_AUDIODRIVER
"$HATARI" --alert-level fatal --confirm-quit off --sound off --disk-a "" --disk-b "" \
	--machine falcon --cpulevel 6 --mmu on --fpu internal --addr24 off --memsize 14 --ttram 64 \
	--tos "$(w "$TOS")" --ide-master "$(w "$T/disk.img")" --fast-forward on --conout 2 \
	</dev/null > "$T/log" 2>&1 & H=$!
for ((i = 0; i < SECS; i += 5)); do
	sleep 5
	kill -0 $H 2>/dev/null || break
	! grep -aq '^[0-9]* END' "$T/log" || break
done
kill $H 2>/dev/null || :
# started from WSL, that ends only the Linux side: end the Windows program that
# has our disk image open, and no other Hatari
case $HATARI in *.exe)
	D=$(w "$T/disk.img") WSLENV=$WSLENV:D powershell.exe -NoProfile -Command '
		Get-CimInstance Win32_Process -Filter "Name='\''hatari.exe'\''" |
		Where-Object { $_.CommandLine.Contains($env:D) } |
		ForEach-Object { Stop-Process -Id $_.ProcessId -Force }' </dev/null || :;;
esac
# "name  OK  1.5s"; when MiNT stopped the program, its message comes after the
# name, and the result is on the next line
tr -d '\033\r' < "$T/log" | awk '
	/^[^ ].*[^ ]  +(OK|FAILED|NO MEMORY|skipped)( |$)/ { print; name = ""; next }
	/^(OK|FAILED|NO MEMORY|skipped)( |$)/ { print name "  " $0; name = ""; next }
	/^[^ ].* pid [0-9]+ \(/ { name = $0; sub(/ +pid [0-9]+ \(.*/, "", name) }
	{ print }' > "$T/log.txt"
grep -aE '^[0-9]+ (OK|FAILED) |  (OK|FAILED|NO MEMORY|skipped)( |$)|NO MEMORY for:|^result:' "$T/log.txt" || :
grep -aq '^[0-9]* END' "$T/log.txt" || { echo "NOT FINISHED after ${i}s: frozen? See $T/log"; exit 1; }
if grep -aE '^[0-9]+ FAILED |  (FAILED|NO MEMORY)( |$)|(FAILED|NO MEMORY for):' "$T/log.txt" | grep -avE "$KNOWN" > "$T/new"; then
	echo "NEW FAILURES:"; cat "$T/new"; exit 1
fi
echo "only the known failures (${i}s)"
