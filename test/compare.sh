#!/bin/bash
# compare.sh: what do the programs write? Run on MiNT once with the old
# packages and once with the new ones (test/spm-machine.sh); then compare the two
# logs with diff. Nothing here depends on the time, the process numbers or the
# speed, so every difference is a change in a program: wanted, or a regression.
#   compare.sh LOG
LOG=${1:-/h/compare.log}
exec 3>"$LOG"
export PATH=/bin:/usr/bin:/sbin:/usr/sbin LC_ALL=C TZ=UTC0 TERM=vt52 COLUMNS=80 HOME=/tmp/cmp-home OPENSSL_CONF=/dev/null PYTHONDONTWRITEBYTECODE=1
unset LINES
W=/tmp/cmp; rm -rf $W $HOME; mkdir -p $W $HOME; cd $W || exit 1
# c NAME COMMAND: output, messages and exit code. A program that is not installed is noted.
c() {
	n=$1; shift; printf '== %s\n' "$n" >&3; sync
	p=${1%%[ ;|]*}; case $p in *=*|mkdir|printf|echo) p=bash;; esac
	set -- $p "$*"
	type "$1" >/dev/null 2>&1 || { echo "(no $1)" >&3; return; }
	timeout 300 bash -c "$2" >$W/.out 2>$W/.err </dev/null; r=$?
	if [ "$(wc -c < $W/.out)" -gt 6000 ]; then echo "[$(wc -lc < $W/.out | tr -s ' ') $(md5sum < $W/.out)]"; else cat $W/.out; fi >&3
	sed 's/^/! /' $W/.err | head -40 >&3; echo "-> $r" >&3
}
# input, made without the programs under test where possible
i=0; while [ $i -lt 3000 ]; do i=$((i + 1)); echo "$i line $((i * 7919 % 1009)) word$((i % 13)) The quick brown fox"; done > text
printf 'b 2\na 10\nC 3\na 9\n\nd\t4\n' > small
printf 'Gr\374\337e \344\366\345 \351t\351\n' > latin1; printf 'Gr\303\274\303\237e \342\202\254 \316\261\316\262 \320\226\n' > utf8
printf '\223\372\226\173\214\352\n' > sjis; printf '\306\374\313\334\270\354\n' > eucjp
i=0; while [ $i -lt 256 ]; do printf "\\x$(printf %x $i)"; i=$((i + 1)); done > allbytes

# messages of every program: --version and --help
for f in /bin/* /usr/bin/*; do
	p=${f##*/}; [ -f "$f" ] && [ -x "$f" ] || continue
	[ "$(head -c 2 "$f" | od -An -tx1 | tr -d ' ')" = 601a ] || continue
	case $p in yes|sh|login|su|init|vlock|screen|yuvconstants|windom-demo.app|ftgamma|ftgrid|ftmulti|ftstring|ftview|ftdiff|mc|mcedit|mcview|reset|clear|tset|sudo*|halt|reboot|passwd|chsh|chfn|newgrp|sulogin|agetty|mingetty|tload|top|slabtop|watch) continue;; esac
	for o in --version --help; do
		# (the name first and on the disk: some program may stop the machine)
		printf '== %s %s\n' "$p" $o >&3; sync
		timeout 40 "$f" $o </dev/null >$W/.o 2>&1; r=$?
		if [ "$(wc -c < $W/.o)" -gt 1500 ]; then echo "[$(wc -lc < $W/.o | tr -s ' ') $(md5sum < $W/.o)]"; else cat $W/.o; fi >&3; echo "-> $r" >&3
	done
done
rm -rf core $W/a.out

# text
c wc 'wc text small allbytes; wc -m utf8; wc -L text'
for o in '' -r -n -u -f -s '-k2,2n -k1,1r' '-t: -k1' -V -h -M -R\ --random-source=allbytes; do c "sort $o" "sort $o small; sort $o text | md5sum"; done
c uniq 'cut -d" " -f4 text | sort | uniq -c; uniq -d small; uniq -u small'
c 'cut paste join' 'cut -c3-9 small; cut -b2- small; paste small small; paste -sd, small; sort small > s1; join s1 s1; comm s1 small'
c 'tr' 'tr a-z A-Z < small; tr -d "\n" < small; tr -s " " < text | md5sum; tr -c "[:alnum:]" . < allbytes; echo'
c 'head tail' 'head -c 20 text; head -n -2990 text; tail -n 3 text; tail -c 12 text; tail -n +2998 text; tac small; rev small 2>/dev/null; nl small'
c 'od' 'od -c allbytes | head -20; od -An -tx4 -tf8 -N32 allbytes; od -Ad -td2 -j3 -N10 allbytes'
c 'fmt fold pr' 'fmt -w 40 text | head; fold -w 17 -s text | head -5; pr -h x -l 20 small | grep -v 20..-; expand small; unexpand -a small'
c 'numbers' 'seq 1 .25 3; seq -w 8 11; factor 600851475143 97 1000000; numfmt --to=iec 123456789; numfmt --from=si 1.5M; expr 17 % 5 \* 3; printf "%08.3f|%-6s|%x|%e|%q\n" 3.14159 ab 255 12345.678 "a b"'
c 'date' 'date -u -d @1000000000; date -u -d "2026-12-24 12:00 +3 days" "+%F %T %a %j %V %s"; date -u -d "last friday 2026-01-01" 2>&1; date -d nonsense'
c 'sums' 'md5sum text; sha1sum text; sha256sum text; sha512sum text; b2sum text; cksum text; sum text; cksum -a crc32b text; base64 allbytes; base32 latin1; basenc --base16 latin1'
c 'files' 'mkdir -p d/e/f; echo x > d/x; ln -s x d/l; ln d/x d/h; cp -a d d2; ls -R d2; readlink d2/l; stat -c "%a %h %s %F %N" d/x d/l d; mv d2 d3; rmdir d3; rm -r d3; ls d3; touch -d 2001-02-03 d/x; ls -l --time-style=+%F d | cut -c1-10,30-; chmod 751 d/x; stat -c %a d/x; chmod u+s,g-r d/x; stat -c %A d/x; du -a --apparent-size d; df --output=target . | tail -1; realpath d/../d/x; basename a/b.c .c; dirname a/b/c; mktemp -u aXXX | wc -c; install -m 640 text i1; stat -c %a i1; truncate -s 5 i1; cat i1; dd if=text bs=7 skip=3 count=2 2>/dev/null; split -n 3 small sp; cat spaa; csplit -s small /C/; cat xx01; shred -u i1; ls i1; tsort small; ptx -G small | head -3; test 3 -gt 2; echo $?; id; env -i A=1 env; nice; pathchk "a*"'
c 'errors' 'cat nofile; cp nofile x; ls --nosuch; rm nofile; sort -k0 small; head -n x small'
c grep 'grep -n "word1[02]" text | head -3; grep -c fox text; grep -E "^(1|2)00+ " text; grep -oP "line \K\d+(?= word12)" text | head -3; grep -iv B small; grep -rl fox . | sort | head; grep -w 77 text; grep -A1 -B1 "^50 " text; grep -F "a 1" small; grep -c . utf8 latin1; grep "[" small; grep -P "\x{fc}" latin1 | wc -c'
c sed 'sed -n "5,7p;\$=" text; sed -E "s/([a-z]+) ([0-9]+)/\2 \1/" small; sed "y/abc/xyz/;/^\$/d" small; sed -s -n "\$p" small text; sed "1!G;h;\$!d" small; cp small s2; sed -i.bak "s/a/Q/g" s2; cat s2; sed "/a 10/,/a 9/{s/a/&&/;N;P;D}" small; sed "s/x" small'
c awk 'awk "{ s += \$3; w[\$4]++ } END { print s; n = asorti(w, k); for (i = 1; i <= n; i++) print k[i], w[k[i]] }" text; awk "BEGIN { printf \"%.15g %.15g %d %c %5.2f|%-5s|%05d\n\", exp(1), 1/3, 2^31, 65, 2.345, \"ab\", 42; print length(\"abc\"), substr(\"hello\", 2, 3), index(\"hello\", \"l\"), toupper(\"x\"), sprintf(\"%x\", 3000000000); print 1e300 * 1e10, -log(0), int(-3.7), 7 % -3; print strftime(\"%F\", 0, 1); print gensub(/(a)(b)/, \"\\\\2\\\\1\", \"g\", \"abab\") }"; awk -F"[ \t]" -v OFS=: "{ \$1 = \$1; print NR, NF, \$0 }" small; awk "BEGIN { getline x < \"small\"; print x; \"echo sub\" | getline y; print y; print substr(\"abc\", 0), srand(1), srand(2) }"; awk "BEGIN { print 1 / 0 }"; awk -M "BEGIN { PREC = 200; print 2 ^ 100 }"'
c 'diff patch' 'sed "s/^150 .*/changed/;200d" text > t2; diff text t2; diff -u text t2 | tail -n +3 | md5sum; diff -y -W 40 small s2; diff3 small s2 s2.bak; cp text t3; diff text t2 | patch t3; cmp t3 t2; cmp text t2; sdiff -s small s2; diff -r d d'
c find 'find d | sort; find d -type l; find d -name "[xh]" -size -2 -exec echo {} + | tr " " "\n" | sort; find d -newer text; find . -maxdepth 1 -name "s*" -print0 | sort -z | xargs -0 -n2 echo; echo "1 2 3" | xargs -n1 -I{} echo "<{}>"; find d -perm -u+s -printf "%f %s %m\n"; find nodir'
c bash 'x=abcabc; echo ${x//b/_} ${x^^} ${x:1:3} ${#x} ${x%c*}; a=(3 1 2); echo ${a[@]} ${#a[@]} ${!a[@]}; declare -A h=([k]=v); echo ${h[k]}; echo $((2**62 / 7)) $((0x1f & ~3)) $((-7 % 3)); [[ abc =~ b(.) ]] && echo ${BASH_REMATCH[1]}; for i in {a..c}{1..2}; do printf "%s " $i; done; echo; case xyz in x*) echo c;; esac; f() { local z=5; return $z; }; f; echo $?; trap "echo bye" EXIT; (exit 4); echo $?; cat <(echo ps) <<< here; set -o pipefail; false | true; echo $?; printf "%(%F)T\n" 0; read -r q <<< "a\\b"; echo "$q"; echo "$(kill -l 9)"; shopt -s extglob; echo ${x/+(a|b)/-}; mapfile -t m < small; echo ${#m[@]}; ulimit -c; let y=3*4; echo $y; coproc cat; echo co >&${COPROC[1]}; read r <&${COPROC[0]}; echo $r; echo ${nosuch?message}'
for s in dash ksh mksh zsh; do c $s "$s -c 'x=5; echo \$((x * 3)); f() { echo f \$1; }; f a; for i in 1 2; do echo \$i; done; echo \${x:-n} \${y:-n}; trap \"echo t\" 0; false || echo or; echo a b | { read p q; echo \$q; }; cd /; pwd; exit 3'"; done

# characters
for s in LATIN1 LATIN-9 ATARIST CP437 CP850 CP1252 MACINTOSH KOI8-R UTF-16 UTF-7; do c "iconv $s" "iconv -c -f UTF-8 -t $s utf8 | od -c; iconv -f UTF-8 -t $s//TRANSLIT utf8 | od -c"; done
c 'iconv from' 'iconv -f LATIN1 -t UTF-8 latin1; iconv -f ATARIST -t UTF-8 allbytes | md5sum; iconv -f SJIS -t UTF-8 sjis; iconv -f EUC-JP -t UTF-8 eucjp; iconv -f UTF-8 utf8 -t LATIN1; iconv -f nosuch -t UTF-8 small; iconv -l | md5sum'
printf '\306\374\313\334\270\354\n<html><head><title>t</title></head><body><h1>H</h1><p>caf&eacute; &euro; <a href="x">l</a><ul><li>one<li>two</ul><table><tr><td>a<td>b</table></body></html>\n' > e.html
for s in iso-8859-1 euc-jp utf-8; do c "lynx $s" "lynx -dump -nolist -assume_charset=$s -display_charset=utf-8 e.html"; done
c lynx-links 'lynx -dump e.html; links -dump e.html'
printf '<?xml version="1.0" encoding="EUC-JP"?><r a="1"><b>\306\374</b><c/></r>\n' > j.xml; printf '<?xml version="1.0" encoding="ISO-8859-1"?><r a="1"><b>\374</b><c/></r>\n' > l.xml
c xmllint 'xmllint j.xml; xmllint --encode UTF-8 l.xml; xmllint --format l.xml; xmllint --xpath "string(/r/@a)" l.xml; xmllint small; xmllint --encode SHIFT_JIS j.xml | od -c'
printf '.TH T 1\n.SH NAME\nt \\- a test\n.PP\nSome \\fBbold\\fR text caf\\[u00E9]\n.TS\nl l.\na\tb\n.TE\n' > t.1
c groff 'groff -t -man -Tascii t.1; groff -t -man -Tutf8 t.1 | md5sum; groff -t -man -Tps t.1 | grep -v "^%%" | md5sum; preconv -e EUC-JP eucjp; preconv -r -e UTF-8 utf8'
printf 'msgid ""\nmsgstr "Content-Type: text/plain; charset=EUC-JP\\n"\nmsgid "a"\nmsgstr "\306\374"\n' > j.po
c gettext 'msgfmt -o j.mo j.po; msgunfmt j.mo; msgconv -t UTF-8 j.po; printf "puts(_(\"hi\"));" > a.c; xgettext -k_ -o - a.c | grep -v POT-C'
printf 'From: =?ISO-2022-JP?B?GyRCRnxLXBsoQg==?= <a@example.org>\nTo: b@example.org\nSubject: =?EUC-JP?B?xvzL3A==?= test\nDate: Sat, 3 Feb 2001 04:05:06 +0000\n\nbody\n' > m; { echo 'From a@example.org Sat Feb  3 04:05:06 2001'; cat m; echo; } > mbox
c mutt 'mutt -v | tail -n +2 | md5sum; mutt -n -F /dev/null -f mbox -R -e "set charset=utf-8" -D | md5sum'
c idn 'idn2 b\303\274cher.example; idn2 $(printf "b\303\274cher.example"); idn2 -d xn--bcher-kva.example; psl --print-reg-domain www.example.co.uk'
c vim 'vim -u NONE -es -c "set enc=utf-8 fencs=euc-jp" -c "e eucjp" -c "set fenc=utf-8" -c "w! v1" -c "%s/a/b/ge" -c "qa!"; cat v1; vim -u NONE -es -c "e small" -c "%s/a/ZZ/g" -c "sort" -c "w! v2" -c "qa!"; cat v2; vim --version | md5sum; nano --version | tail -1'

# archives: made and unpacked
touch -d 2001-02-03 d d/* text small allbytes
A='d/x text small allbytes'
for z in 'gzip -9n' 'gzip -1n' bzip2 'xz -1' 'xz -9e' 'zstd -3' 'zstd -19' lzip lzop compress; do c "$z" "$z -c < text > z1; md5sum < z1; ${z%% *} -dc < z1 | cmp - text && echo same; head -c 100 z1 > z2; ${z%% *} -dc < z2 | wc -c; echo junk | ${z%% *} -dc"; done
c tar "tar --format=gnu --owner=0 --group=0 -cf 1.tar $A; md5sum 1.tar; tar --format=gnu --owner=0 --group=0 -cf 3.tar $A; cmp -l 1.tar 3.tar | head; tar tvf 1.tar; tar czf 1.tgz d;  tar tzf 1.tgz; tar cJf 1.txz text; mkdir x1; tar xf 1.txz -C x1; cmp text x1/text; tar -xOf 1.tar small; tar xf small; tar --format=pax -cf 2.tar d; tar tf 2.tar; tar --delete -f 1.tar text; tar tf 1.tar"
c cpio 'find d | sort | cpio -o -H newc 2>/dev/null | cpio -t; ls small text | cpio -o --quiet -R 0:0 | wc -c'
c zip "zip -X -q 1.zip $A; unzip -l 1.zip; unzip -p 1.zip small; unzip -tq 1.zip; zipinfo -1 1.zip; bsdtar tf 1.zip; bsdtar -cf - --format=ustar small | wc -c; unzip small"
c 'other archives' "lha c 1.lzh small text; lha p 1.lzh small; zoo a 1 small; zoo xp 1 small; arj a -y 1.arj small | tail -2; 7za a -bd 1.7z small | grep -c Everything; 7za e -so 1.7z; shar small | sh -c 'wc -l'; uuencode small x; uuencode -m small x | uudecode -o -"
c file 'file text small allbytes utf8 latin1 1.tar 1.zip z1 j.xml e.html /bin/ls t.1 j.mo a.c d'

# programs that calculate
c bc 'echo "scale=50; 4*a(1); e(1); s(1); sqrt(2); 2^300; 100!=3; ibase=16; FF" | bc -l; echo "20k 2v p 3 5 ^ p" | dc; units -t "3 miles" km'
c sqlite3 'sqlite3 t.db "create table t(a integer primary key, b text, c real); with recursive x(i) as (select 1 union all select i + 1 from x where i < 500) insert into t select i, hex(i * i), i / 7.0 from x; create index ib on t(b); select count(*), sum(c), max(b) from t; select * from t where b like '\''%39'\'' limit 3; select upper('\''abc'\''), round(2.5), printf('\''%.3f'\'', 1e10 / 3), date(0, '\''unixepoch'\''); pragma integrity_check; select nosuch;"'
c perl 'perl -e "use strict; my %h = map { \$_ => ord } qw(a b c); print join(q(,), map { qq(\$_=\$h{\$_}) } sort keys %h), qq(\n); print sprintf(q(%.10f %s %x), atan2(1,1)*4, 1e21, 255), qq(\n); \$_ = q(hello world); s/(\w+)/\u\$1/g; print; print qq(\n), scalar reverse(q(abc)), qq( ), join(q(|), split(/,/, q(a,b,,c))), qq(\n); use List::Util qw(sum first); print sum(1..100), qq(\n); use Digest::SHA qw(sha256_hex); print sha256_hex(q(x)), qq(\n); use Encode; print length(decode(q(iso-8859-15), qq(\xc6\xfc))), qq(\n); use POSIX; print floor(-1.5), strftime(q( %F), gmtime(0)), qq(\n); die q(end)"; perl -ne "print if /fox/ && \$. % 1000 == 0" text; perl -c small'
c python3 'python3 -c "import json, re, math, hashlib, struct, datetime, decimal, zlib, bz2, lzma, sqlite3, collections, itertools; print(json.dumps({\"a\": [1, 2.5, None, \"\u00e9\"]}), re.sub(r\"(\w)(\d)\", r\"\2\1\", \"a1b2\")); print(math.pi, 2 ** 200, 0.1 + 0.2, 1e22, round(2.675, 2), 7 // -2, float(\"nan\")); print(hashlib.sha256(b\"x\").hexdigest(), struct.pack(\">hd\", 5, 1.5), struct.pack(\"=i\", 1)); print(datetime.date(2026, 12, 24).isocalendar(), decimal.Decimal(1) / 7); d = open(\"text\", \"rb\").read(); print([len(m.decompress(m.compress(d))) for m in (zlib, bz2, lzma)]); print(b\"\\xa4\\xfa\".decode(\"iso8859-15\").encode(\"utf-8\"), sorted(collections.Counter(\"hello\").items())); print(sum(1 for _ in itertools.permutations(range(6)))); 1 / 0"'
c 'lua tcl' 'lua -e "print(1 / 3, 7 // 2, (\"x\"):rep(3), string.format(\"%5.2f\", 2.345), #{1, 2, 3}); for k in (\"a b\"):gmatch(\"%a\") do print(k) end; error(\"e\")"'
c m4 'printf "define(f, \`\$2 \$1\x27)f(a, b) eval(2**10) len(abc) substr(hello, 1, 3) regexp(abc, b)\n" | m4; m4 nofile'
c 'flex bison' 'printf "%%%%\n[a-z]+ printf(\"w\");\n%%%%\n" > l.l; flex -o l.c l.l; wc -l l.c; md5sum l.c; printf "%%%%\ns: \x27a\x27 s | ;\n%%%%\n" > y.y; bison -o y.c y.y; md5sum y.c; byacc -o y2.c y.y; md5sum y2.c; gperf -L ANSI-C small | md5sum'
c make 'printf "X := \$(shell echo sh)\nall: b\n\t@echo \$(X) \$(patsubst %%.c,%%.o,a.c) \$(words a b c)\nb:\n\t@echo b\nbad:\n\tfalse\n" > mk; make -f mk; make -f mk bad; make -n -f mk; make -f mk nosuch'
c gcc 'printf "#include <stdio.h>\n#include <math.h>\nint main(int c, char **v) { double x = c; printf(\"%%.12f %%d\\\\n\", sqrt(x + 1) * M_PI, c << 5); return 7; }\n" > p.c; gcc -O2 -S -o p.s p.c && grep -v ident p.s | md5sum; gcc -O2 p.c -o p -lm && ./p; echo $?; nm p | wc -l; objdump -d p.o; size p; strip p; ./p; ar --version | head -1; echo "int x = ;" > q.c; gcc -c q.c'
c 'indent etc' 'echo "int f(a){if(a){return 1;}}" > i.c; indent -st i.c; ctags -f - i.c; cflow i.c; cproto i.c; diffstat < /dev/null; echo "a;b" | dos2unix; figlet Hi; tree --noreport d; ncdu -o - d 2>/dev/null | wc -l; hexedit --version; ed -s small <<< $(printf ",p\nq")'
c git 'git init -q g; cd g; git config user.name a; git config user.email a@example.org; export GIT_AUTHOR_DATE="2001-02-03T04:05:06Z" GIT_COMMITTER_DATE="2001-02-03T04:05:06Z"; cp ../text .; git add text; git commit -q -m one; git rev-parse HEAD; sed -i 5d text; git diff --stat; git commit -qam two; git log --format="%H %s"; git checkout -q -b br HEAD~1; echo n > n; git add n; git commit -qm three; git merge -q -m m master 2>&1 || git merge -q -m m main; git rev-parse HEAD; git gc -q; git fsck; git status --short; git show nosuch'
c 'rcs cvs' 'cp small r1; ci -q -l -d"2001/02/03 04:05:06" -wa -t-x r1; cat r1,v; echo n >> r1; rcsdiff -q r1; cvs -d $PWD/cv init; ls cv'
c openssl 'openssl version -v; for a in aes-256-cbc chacha20 camellia-128-ctr des-ede3-cbc; do openssl enc -$a -K 00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff -iv 000102030405060708090a0b0c0d0e0f -in text 2>/dev/null | md5sum; done; for a in sha3-256 blake2s256 ripemd160 sha512-256; do openssl dgst -$a small; done; openssl prime 1000003 1000001; openssl genrsa 512 2>/dev/null | wc -l; openssl s_client -connect nohost:1 2>&1 | tail -1; openssl ciphers | md5sum; openssl passwd -6 -salt ab pw; openssl list -public-key-algorithms | md5sum'
c gpg 'mkdir -m 700 gh; echo hi | gpg --homedir gh --batch --passphrase x --symmetric --cipher-algo AES256 -o s.gpg; gpg --homedir gh --batch --passphrase x -q -d s.gpg; gpg --homedir gh --print-md SHA256 small'
c net 'curl -V | tail -n +2; curl file://$PWD/small; curl http://127.0.0.1:1/; wget -nv http://127.0.0.1:1/; ssh -V; ssh-keygen -y -f nofile; ssh -Q cipher; ssh-keygen -q -t ed25519 -N "" -C c -f k; ssh-keygen -l -f k.pub | cut -c1-10; rsync -a d/ rs/; ls rs; rsync --version | head -1'
c rpm 'rpm -q bash coreutils libiconv | wc -l; rpm --version; rpm -E "%{_arch} %{_prefix}"; rpm -q --qf "%{NAME} %{LICENSE}\n" bash; rpm -qf /bin/ls | cut -d- -f1; rpm -q --requires curl; rpm -ql which; rpmspec --version; rpm -q nosuch'
c system 'uname -s; hostname | wc -l; ps -ef | head -1; pgrep -x nosuch; free | head -1; getopt -o ab: -- -a -b c d; cal 12 2026; look 100 text | head -2; column -t small; hexdump -C allbytes | tail -3; namei /bin/ls; logger --version; crontab -l; lsattr nofile; mke2fs -q -F -b 1024 fs1 200 && e2fsck -fn fs1; dumpe2fs -h fs1 2>/dev/null | grep "^Block count"'

# pictures and sound: made here, converted, compared
{ echo "P3 16 16 255"; i=0; while [ $i -lt 256 ]; do echo "$i $((255 - i)) $((i * 7 % 256))"; i=$((i + 1)); done; } > p.ppm
c pictures 'cjpeg -quality 90 p.ppm > p.jpg; md5sum p.jpg; djpeg p.jpg | md5sum; cwebp -quiet -lossless p.ppm -o p.webp; dwebp -quiet p.webp -ppm -o p2.ppm; md5sum p2.ppm; convert p.ppm -resize 50% -rotate 90 p.gif; md5sum p.gif; gifsicle -I p.gif; ppm2tiff p.ppm p.tif; tiffinfo p.tif; identify p.jpg; convert p.ppm p.png; pngfix p.png 2>&1 | tail -1'
c sound 'sox -D -n -r 8000 -b 16 -c 1 s.wav synth 0.5 sine 440; md5sum s.wav; sox s.wav -n stat; flac -s -f s.wav -o s.flac; flac -s -d -f s.flac -o s2.wav; cmp s.wav s2.wav; oggenc -Q --serial 1 s.wav -o s.ogg; md5sum < s.ogg; ogginfo s.ogg | tail -5; lame -S -b 64 s.wav s.mp3; md5sum s.mp3; mpg123 -q -s s.mp3 | md5sum'
printf '%%!PS\n/Helvetica findfont 20 scalefont setfont 72 700 moveto (Test) show 100 100 200 50 rectfill showpage\n' > t.ps
c gs 'gs -q -dNOPAUSE -dBATCH -sDEVICE=ppmraw -r36 -sOutputFile=gs.ppm t.ps; md5sum gs.ppm; gs -q -dNOPAUSE -dBATCH -sDEVICE=pdfwrite -sOutputFile=gs.pdf t.ps; head -c 8 gs.pdf; gs -q -dNOPAUSE -dBATCH -sDEVICE=txtwrite -sOutputFile=- gs.pdf'
echo "== finished" >&3; sync
