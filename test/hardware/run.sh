#!/bin/sh
# SpareMiNT 2 hardware test. Start it with:  sh run.sh
# It runs the programs in this folder, changes nothing outside of it and
# writes result.txt. With "sh run.sh net" it also fetches a web page.
cd "$(dirname "$0")" || exit 1
here=$(pwd)
[ -n "$SPM_INSIDE" ] || { SPM_INSIDE=1; export SPM_INSIDE; exec "$here/bin/bash" "$here/run.sh" "$@"; }

PATH=$here/bin:$here/usr/bin; export PATH
mkdir -p work; export TMPDIR=$here/work HOME=$here/work LC_ALL=C TERM=vt52
export OPENSSL_CONF=/dev/null UNIXMODE=/brUs
R=$here/result.txt W=$here/work TIMEFORMAT=%R
ok=0 bad=0 skip=0
say() { echo "$*"; echo "$*" >> "$R"; }

# t NAME EXPECTED COMMAND...: the output must be EXPECTED. The name is on the
# disk before the test starts: if the computer stops, the last line says where.
t() {
	name=$1 want=$2; shift 2
	printf '%-34s ' "$name"; printf '%-34s ' "$name" >> "$R"; sync
	{ time "$@" > "$W/out" 2> "$W/err" < /dev/null; echo $? > "$W/rc"; } 2> "$W/time"
	read -r rc < "$W/rc"; sec=$(tail -n 1 "$W/time"); got=$(head -c 300 "$W/out")
	if [ "$got" = "$want" ] && [ "$rc" = 0 ]; then ok=$((ok + 1)); say "OK      ${sec}s"
	else
		bad=$((bad + 1)); say "FAILED  ${sec}s"
		say "    exit code $rc, expected: $want"
		say "    got: $got"
		[ -s "$W/err" ] && say "    messages: $(head -c 400 "$W/err")"
	fi
}
free() { sed -n 's/^MemFree:[^0-9]*\([0-9]*\).*/\1/p' /kern/meminfo 2>/dev/null; }
# needs KB NAME: is there enough memory for the test?
needs() {
	f=$(free); [ "${f:-999999}" -ge "$1" ] && return 0
	skip=$((skip + 1)); say "$(printf '%-34s skipped: needs %s KB of free memory' "$2" "$1")"; return 1
}

: > "$R"
say "SpareMiNT 2 hardware test, $(cat VERSION)"
say "date: $(date '+%Y-%m-%d %H:%M')   free memory: $(free) KB"
say "system: $(uname -srvm)"
for f in version cpuinfo meminfo; do
	[ -r /kern/$f ] && { say "-- /kern/$f"; sed 's/^/  /' /kern/$f >> "$R"; }
done
say ""

say "== Does every program start?"
crash=
for f in bin/* usr/bin/*; do
	[ -f "$f" ] && [ ! -L "$f" ] || continue
	p=${f##*/}
	case $p in run.sh|yes|c_rehash|*.sh|bashbug|zgrep|egrep|fgrep) continue;; esac
	echo "now: $p" > "$W/now"; sync
	timeout 60 "$f" --version > "$W/out" 2>&1 < /dev/null; rc=$?
	# 124: too slow; from 128: ended by a crash
	if [ $rc -ge 124 ] || grep -qi 'requires a 68\|requires a cold\|insufficient memory' "$W/out"; then
		crash="$crash $p($rc)"; fi
	n=$((n + 1))
done
if [ -z "$crash" ]; then ok=$((ok + 1)); say "$n programs started                OK"
else bad=$((bad + 1)); say "$n programs started, FAILED:$crash"; fi

say "== Text and files"
seq 1 20000 > work/numbers
awk 'BEGIN { x = 1; for (i = 0; i < 5000; i++) { x = (x * 16807) % 2147483647; print x } }' > work/random
wc20() { for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do wc -l work/numbers || return; done | sort -u; }
t "wc, 20 times" "20000 work/numbers" wc20
t "wc, all numbers" " 20000  20000 108894 work/numbers" wc work/numbers
rnd() { sort -n work/random | sha256sum; }
t "awk and sort" "b637d13f8235be7a0a1bd6889af1effa6c9e8237153c35e68f66a728427bff8b  -" rnd
t "grep" 3579 grep -c '[13579]7' work/numbers
sd() { sed 's/9/nine/g; 100q' work/numbers | md5sum; }
t "sed" "1b10eaa0821867aa266e056d97aa2825  -" sd
df1() { df . | wc -l; }
t "df" 2 df1
fnd() { find usr/bin -name 'g*zip' | sort | tr '\n' ' '; }
t "find" "usr/bin/gunzip usr/bin/gzip " fnd
pat() { sed 's/^150$/hundred and fifty/' work/numbers > work/n2; cp work/numbers work/n3; diff -u work/n3 work/n2 > work/p
	patch -s work/n3 < work/p; cmp work/n3 work/n2 && echo same; }
t "diff and patch" same pat

say "== Numbers (FPU)"
t "awk: square root, exp, pi, sin, log" "1.4142135624 2.7182818285 3.1415926536 2.7572338064" \
	awk 'BEGIN { printf "%.10f %.10f %.10f %.10f\n", sqrt(2), exp(1), atan2(1, 1) * 4, sin(1) * cos(1) + log(10) }'
t "awk: 3000 divisions" 1.6446007891 awk 'BEGIN { s = 0; for (i = 1; i <= 3000; i++) s += 1 / (i * i); printf "%.10f\n", s }'
pi() { echo 'scale=40; 4*a(1)' | bc -l; }
t "bc: 40 digits of pi" 3.1415926535897932384626433832795028841968 pi
big() { echo '2^200' | bc; }
t "bc: 2^200" 1606938044258990275541962092341162602522202993782792835301376 big

say "== Compression"
S=$(sha256sum < work/numbers)
z() { "$@" < work/numbers > work/z && "$1" -dc < work/z | sha256sum; }
t "gzip" "$S" z gzip -9
t "bzip2" "$S" z bzip2
needs 16000 xz && t "xz" "$S" z xz -1
needs 16000 zstd && t "zstd" "$S" z zstd -q
tr1() { tar czf work/t.tgz usr/share && mkdir -p work/x && tar xzf work/t.tgz -C work/x && diff -r usr/share work/x/usr/share && echo same; }
t "tar" same tr1

say "== Cryptography and database"
t "sha256" "f6351f5ead9a700e34275480b3856ea738122a7c57bdeb744a631251c069587a  work/numbers" sha256sum work/numbers
aes() { openssl enc -aes-256-ctr -K 00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff -iv 0102030405060708090a0b0c0d0e0f10 -in work/numbers -out work/e &&
	openssl enc -d -aes-256-ctr -K 00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff -iv 0102030405060708090a0b0c0d0e0f10 -in work/e | cmp - work/numbers && echo same; }
t "openssl: encrypt and decrypt" same aes
sig() { openssl genpkey -algorithm ed25519 -out work/k && openssl pkey -in work/k -pubout -out work/pub &&
	openssl pkeyutl -sign -rawin -inkey work/k -in work/random -out work/sig && openssl pkeyutl -verify -rawin -pubin -inkey work/pub -in work/random -sigfile work/sig; }
t "openssl: sign and verify" "Signature Verified Successfully" sig
sq() { rm -f work/d; sqlite3 work/d "create table t(a integer primary key, b); with recursive c(x) as (select 1 union all select x+1 from c where x<2000) insert into t select x, x*x from c; select sum(b), count(*) from t; pragma integrity_check;" | tr '\n' ' '; }
t "sqlite: 2000 rows" "2668667000|2000 ok " sq

if [ "$1" = net ]; then
	say "== Network"
	net() { curl -sS --cacert usr/share/cert.pem https://atariancomputing.github.io/sparemint/ | grep -c '<title>SpareMiNT 2 packages</title>'; }
	t "curl: a page over https" 1 net
fi

say ""
say "result: $ok OK, $bad failed, $skip skipped"
say "free memory at the end: $(free) KB"
sync; rm -rf work
echo
echo "Everything is in $R"
echo "Please send it: https://github.com/AtarianComputing/sparemint/issues/new/choose"
