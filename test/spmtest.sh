# Test 7: the SpareMiNT 2 base set built from our specs (build/spm-buildall.sh)
# all with dependency checks
# (no --nodeps). Bootstrap: rpm, bash, coreutils unpacked. One package per rpm
# run, repeated passes until nothing more installs.
exec >/h/spmtest.log 2>&1
cd /root/rpms
for f in /h/rpms/*.rpm; do [ -f "$f" ] && rm -f ${f##*/} && cp "$f" . && echo "copied: ${f##*/}"; done
ALL=$(ls *.rpm)
rpm --initdb
rpm --import /root/rpms/atari-mint-cross.asc
echo "== dependency check of the whole set"
rpm -ivh --test $ALL 2>&1; echo "test rc=$?"
SECONDS=0
rpm -ivh filesystem-*.noarch.rpm
left="$ALL"
for pass in 1 2 3 4 5 6; do
	next=""
	for f in $left; do
		rpm -q --quiet ${f%-*-*} && continue
		if rpm -i --replacefiles $f >/tmp/out 2>&1; then echo "pass $pass: $f ok"
		else next="$next $f"; fi
	done
	[ "$next" = "$left" ] && break
	left="$next"
done
echo "total ${SECONDS}s; not installed: $left"
for f in $left; do rpm -i --replacefiles $f; done
echo "== rpm -Va"
rpm -Va; echo "Va rc=$?"
echo "installed: $(rpm -qa | wc -l)"
# an undefined macro ends up literally in a scriptlet (as %{ext_info} once did)
bad=$(for p in $(rpm -qa); do rpm -q --scripts "$p" | grep -q '%{' && echo "$p"; done)
echo "scripts with unexpanded macros: ${bad:-none}"
echo "== memory protection"
# memory protection must be on (config: MEM_PROT=YES) and work: a second
# program reads the memory of a running one and has to end with a bus error.
# The two are started separately: without KERN_MPFLAGS=1 in mint.cnf, a program
# started with vfork and exec can still reach the memory of its starter.
grep -q "turned off the memory protection" /kern/welcome && echo "memory protection is OFF"
rm -f /tmp/mp.addr
perl -e '$s = "x" x 100000; open F, ">/tmp/mp.addr"; printf F "%lu\n", unpack("L", pack("p", $s)); close F; sleep 20' &
MP=$!; while [ ! -s /tmp/mp.addr ]; do sleep 1; done
perl -e '$x = unpack("P4", pack("L", $ARGV[0])); print "read: $x\n"' "$(cat /tmp/mp.addr)" 2>/dev/null
rc=$?; [ $rc = 138 ] && echo "memory protection OK" || echo "memory protection NOT WORKING (rc=$rc, expected 138)"
kill $MP; wait $MP 2>/dev/null
echo "== tools"
for c in "bash --version" "ls --version" "sed --version" "grep --version" \
	"gawk --version" "find --version" "tar --version" "gzip --version" \
	"bzip2 --help" "xz --version" "zstd --version" "cpio --version" \
	"patch --version" "make --version" "file --version" "unzip -v" "zip -v" \
	"pkg-config --version" "install-info --version" "tree --version" \
	"openssl version" "curl --version" "wget --version" "gettext --version" \
	"iconv --version" "sqlite3 --version"; do
	printf '%-22s ' "$c:"; $c 2>&1 | grep -v "^$" | head -1
done
# xz -6 (the default) needs ~94 MB to compress; -1 about 10 MB
echo hello sparemint | xz -1 -c | xz -dc
echo hello sparemint | bzip2 | bzip2 -dc
echo hello sparemint | zstd -q | zstd -dqc
echo "1 2 3" | gawk '{print $1+$2+$3}'
file /bin/bash
# man pages: man unpacks the page, groff formats it, less is the pager
# (coreutils ships no man pages: they are made by running the programs)
GROFF_NO_SGR=1 MANPAGER=cat man less 2>&1 | sed "s/.\x08//g" | grep -m1 -A1 "^NAME"; echo "man rc=$? (0)"
printf "line1\nline2\n" | less -F -X | tail -1
printf 'ab\n' > /tmp/t.txt && (cd /tmp && zip -q t.zip t.txt && unzip -l t.zip | tail -1)
cat /kern/meminfo | head -2
echo "== init set"
ls -l /sbin/init /sbin/mingetty /bin/login /bin/su /etc/ttytab /etc/rc /etc/rc.d/sshd
su -s /bin/sh nobody -c id; echo "su rc=$?"
# the next boot (spm-machine.sh with SPM_INIT=1) runs init; /etc/rc.local
# then starts the init test
echo '[ -f /h/inittest.sh ] && /bin/bash /h/inittest.sh &' >> /etc/rc.local
echo "== network set"
printf '%-22s ' "tnftp:"; tnftp -? 2>&1 | head -1
printf '%-22s ' "CA bundle:"; grep -c "BEGIN CERTIFICATE" /etc/ssl/ca-bundle.pem
openssl verify -CAfile /etc/ssl/ca-bundle.pem /etc/ssl/ca-bundle.pem 2>&1 | tail -1
# each one is found in the folder under its own name, without any option
[ -e /etc/ssl/cert.pem ] && echo "cert.pem is back: OpenSSL reads all of it each time"
n=0; for c in $(ls /etc/ssl/certs/*.[0-9] | head -5); do openssl verify $c >/dev/null 2>&1 && n=$((n+1)); done; echo "certificates found by name: $n of 5"
printf '%-22s ' "ssh -V:"; ssh -V 2>&1
ls -l /etc/ssh/ssh_host_ed25519_key.pub /var/empty -d
echo "== sshd over loopback"
# rpm owns /var/empty; /root and its .ssh are made here, so chown them for
# sshd's StrictModes check
chown root:root /root
mkdir -p /root/.ssh && chmod 700 /root/.ssh
SECONDS=0
ssh-keygen -q -t ed25519 -N '' -f /root/.ssh/id_ed25519
echo "client key: ${SECONDS}s"
cp /root/.ssh/id_ed25519.pub /root/.ssh/authorized_keys
chmod 600 /root/.ssh/authorized_keys
/usr/sbin/sshd -E /tmp/sshd.log; echo "sshd rc=$?"
sleep 3
SO="-o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=60"
SECONDS=0
ssh $SO root@127.0.0.1 'echo SSH-OK; id; echo $SSH_CONNECTION'; echo "ssh rc=$? (${SECONDS}s)"
SECONDS=0
scp -q $SO /bin/bash root@127.0.0.1:/tmp/bash.copy && [ "$(md5sum < /bin/bash)" = "$(md5sum < /tmp/bash.copy)" ] && echo "scp OK (${SECONDS}s, $(wc -c < /bin/bash) bytes)"
printf 'cd /tmp\nput /etc/ssl/ca-bundle.pem cert.copy\nls -l cert.copy\n' | sftp -q $SO -b - root@127.0.0.1 && [ "$(md5sum < /etc/ssl/ca-bundle.pem)" = "$(md5sum < /tmp/cert.copy)" ] && echo "sftp OK"
echo "-- sshd.log"; cat /tmp/sshd.log
echo "== psmisc"
cp /bin/sleep /tmp/spm-a-rather-long-name
# by process number: bash 5.3 still knows a job that has ended by its %number
sleep 600 & k1=$!; sleep 601 & k2=$!; /tmp/spm-a-rather-long-name 602 & k3=$!
sleep 1
pstree -p | head -12
[ $(pstree | grep -c sleep) -ge 1 ] && echo "pstree OK"
killall -v sleep 2>&1 | sort | sed 's/([0-9]*)/(PID)/'; sleep 1
kill -0 $k1 2>/dev/null || kill -0 $k2 2>/dev/null || echo "killall by name OK"
kill -0 $k3 && echo "other program left alone OK"
killall /tmp/spm-a-rather-long-name; sleep 1; kill -0 $k3 2>/dev/null || echo "killall by path OK"
killall no-such-program; echo "killall rc=$? (1)"
rm -f /tmp/spm-a-rather-long-name
echo "== users and manuals"
useradd -m again >/dev/null 2>&1 && userdel -r again >/dev/null 2>&1; useradd -m again >/dev/null 2>&1 && echo "same user twice OK"; userdel -r again >/dev/null 2>&1
for i in gzip grep find gawk make nano; do grep -q "($i)" /usr/share/info/dir || echo "manual $i missing in the info menu"; done
rpm -e --nodeps chkconfig && rpm -i --nodeps $(ls /root/rpms/chkconfig-*.rpm) && echo "chkconfig removable OK"
echo "== sudo"
visudo -c; echo "visudo rc=$?"
useradd -m -s /bin/sh tester 2>&1; echo 'tester:right-Pw1' | chpasswd; echo "chpasswd rc=$?"
T='su tester -c'
# not listed in sudoers: refused, even with the right password
$T "echo right-Pw1 | sudo -S -p '' id -u" 2>&1 | tail -1
echo 'tester ALL=(ALL) ALL' > /etc/sudoers.d/tester; chmod 440 /etc/sudoers.d/tester; visudo -c >/dev/null
[ "$($T "echo right-Pw1 | sudo -k -S -p '' id -u" 2>/dev/null)" = 0 ] && echo "sudo password OK"
[ -z "$($T "echo wrong | sudo -k -S -p '' id -u" 2>/dev/null)" ] && echo "sudo wrong password refused OK"
echo 'tester ALL=(ALL) NOPASSWD: /usr/bin/id' > /etc/sudoers.d/tester
[ "$($T 'sudo -n id -u' 2>/dev/null)" = 0 ] && echo "sudo nopasswd OK"
$T 'sudo -n cat /etc/shadow' >/dev/null 2>&1 || echo "sudo other command refused OK"
rm -f /etc/sudoers.d/tester; userdel -r tester 2>/dev/null
echo "== e2fsprogs"
# in an image file: create, write and read back, then damage and repair
cd /tmp && dd if=/dev/zero of=e2.img bs=1k count=2048 2>/dev/null
mke2fs -q -F e2.img; echo "mke2fs rc=$?"
debugfs -w -R "write /etc/ssl/ca-bundle.pem cert" e2.img >/dev/null 2>&1
debugfs -R "cat cert" e2.img 2>/dev/null | cmp - /etc/ssl/ca-bundle.pem && echo "debugfs OK"
e2fsck -fn e2.img >/dev/null 2>&1; echo "e2fsck clean rc=$? (0)"
debugfs -w -R "clri cert" e2.img >/dev/null 2>&1
e2fsck -fy e2.img >/tmp/e2.log 2>&1; echo "e2fsck repair rc=$? (1)"
e2fsck -fn e2.img >/dev/null 2>&1; echo "e2fsck after repair rc=$? (0)"
# with a file open on the root partition, opening it for writing must be refused
exec 7</etc/passwd
debugfs -w -R quit d: </dev/null 2>&1 | grep -q "Can't lock partition" && echo "e2fsprogs in-use partition refused OK"
exec 7<&-
rm -f e2.img; cd /
echo "== rsync"
# local copy, an update that must send only the changed file, --delete, and
# a copy over ssh; names with Atari umlauts converted to UTF-8 and back
rm -rf /tmp/rs && mkdir -p /tmp/rs/a/sub && cd /tmp/rs
cp /bin/sh a/sub/; echo one > a/one; echo two > a/two; ln -s one a/link
rsync -a a/ b/ && diff -r a b && [ -L b/link ] && echo "rsync local OK"
echo changed-one > a/one; rm a/two
rsync -ai --delete a/ b/; diff -r a b && [ ! -e b/two ] && echo "rsync update OK"
rsync -a -e "ssh $SO" a/ root@127.0.0.1:/tmp/rs/c/ && diff -r a c && echo "rsync ssh OK"
# with mintlib's nanosleep() about one copy in 15 never ended
r=0; for i in $(seq 40); do timeout 60 rsync -a --delete -e "ssh $SO" a/ root@127.0.0.1:/tmp/rs/c/ || r="$r $i"; done
[ "$r" = 0 ] && echo "rsync ssh 40 times OK" || echo "rsync ssh: failed or hung in run$r"
n=$(printf 'm\204kr\224'); echo x > "a/$n"
rsync -a --iconv=ATARIST,UTF-8 a/ -e "ssh $SO" root@127.0.0.1:/tmp/rs/d/ 2>&1 | head -3
[ -e "d/$(printf 'm\303\244kr\303\266')" ] && echo "rsync iconv OK"
cd / && rm -rf /tmp/rs
printf '%-22s ' "nano:"; nano --version 2>&1 | head -1
echo "== sudo on a terminal"
useradd -m -s /bin/sh tester >/dev/null 2>&1; echo 'tester:right-Pw1' | chpasswd 2>/dev/null
echo 'tester ALL=(ALL) ALL' > /etc/sudoers.d/tester; chmod 440 /etc/sudoers.d/tester
[ "$(sudo sh -c 'echo $UNIXMODE' 2>/dev/null)" = "$UNIXMODE" ] && echo "sudo keeps UNIXMODE OK"
cat > /tmp/su.sh <<'XX'
echo "tty: $(tty)"; echo right-Pw1 | sudo -S -p '' id -un; echo "rc=$?"
sudo -n sh -c 'exit 7'; echo "exit code $? (7)"
sudo -n tty; sudo -n sh -c 'gawk "BEGIN{print 1}" > /tmp/su.out; sleep 1; echo end of command'
sudo -k; sudo -n id 2>&1 | tail -1
XX
chmod 755 /tmp/su.sh
ssh -tt $SO root@127.0.0.1 'su tester -c /tmp/su.sh' 2>&1 | tr -d '\r'
sudo sleep 60 & sleep 2; kill $!; sleep 2; pstree 2>/dev/null | grep -q 'sleep' && echo "sudo: command still running after kill" || echo "sudo passes on a stop signal OK"
rm -f /etc/sudoers.d/tester /tmp/su.sh /tmp/su.out; userdel -r tester 2>/dev/null
echo "== perl"
perl -v | sed -n 2p
perl -Mstrict -Mwarnings -MPOSIX=floor -MList::Util=sum -MDigest::SHA=sha256_hex -MData::Dumper -MJSON::PP -MTime::HiRes -MFcntl -MStorable=dclone -MEncode -e '
	die "sum" unless sum(1..100) == 5050; die "float" unless abs(sqrt(2)**2 - 2) < 1e-12 and floor(-1.5) == -2;
	die "sha" unless sha256_hex("abc") =~ /^ba7816bf/; die "json" unless decode_json(q({"a":[1,2,{"b":"c"}]}))->{a}[2]{b} eq "c";
	die "64" if length(2**31 + 1) < 10; my %h = map { $_ => length } qw(one three); die "hash" unless dclone(\%h)->{three} == 5;
	die "utf8" unless length(decode("UTF-8", "\xc3\xa4")) == 1; print "perl modules OK\n"'
perl -e 'for (qw(Digest::SHA Digest::MD5 Compress::Raw::Zlib Compress::Raw::Bzip2 Time::HiRes Time::Piece Unicode::Normalize Unicode::Collate Filter::Util::Call IPC::SysV Sys::Syslog DB_File Cwd Socket B Opcode Encode MIME::Base64)) { eval "require $_; $_->import; 1" or push @bad, "$_: $@" } print @bad ? "perl modules missing: @bad" : "perl built-in modules OK\n"; eval { require DynaLoader; DynaLoader::bootstrap("No::Such") }; print "perl message OK\n" if $@ =~ /not built into this perl/'
perl -MCompress::Zlib -e '$x = "abc" x 1000; print uncompress(compress($x)) eq $x ? "perl zlib OK\n" : "bad\n"'
[ "$(perl -e '$p = fork; if (!$p) { exit 3 } waitpid($p, 0); print $? >> 8')" = 3 ] && echo "perl fork OK"
[ "$(perl -e 'print `echo from shell`; open F, "ls / |"; @a = <F>; close F; print scalar(@a) > 3 ? "pipe" : "none"')" = "from shell
pipe" ] && echo "perl pipes OK"
perl -MIO::Socket::INET -e '$s = IO::Socket::INET->new("127.0.0.1:22") or die $!; print <$s> =~ /^SSH-2/ ? "perl sockets OK\n" : "bad\n"'
perl -MGDBM_File -e 'tie %d, "GDBM_File", "/tmp/p.db", &GDBM_WRCREAT, 0644 or die $!; $d{x} = 1; untie %d; print -s "/tmp/p.db" ? "perl gdbm OK\n" : ""'; rm -f /tmp/p.db
echo "== git"
export HOME=/root GIT_AUTHOR_DATE="2026-12-22T12:00:00+0200" GIT_COMMITTER_DATE="2026-12-22T12:00:00+0200"
git config --global user.name Tester; git config --global user.email t@example.org; git config --global init.defaultBranch main
rm -rf /tmp/g && mkdir -p /tmp/g/a/sub && cd /tmp/g/a
git init -q . && echo one > one && printf '#!/bin/sh\necho hi\n' > run.sh && chmod 755 run.sh && ln -s one link && cp /bin/sh sub/bin
git add . && git commit -q -m first && echo two >> one && git commit -q -a -m second && echo "git commit OK"
# file types must have git's numbers, not MiNT's: other systems read them
[ "$(git ls-tree -r HEAD | cut -c1-6 | tr '\n' ' ')" = "120000 100644 100755 100755 " ] && echo "git file types OK" || git ls-tree -r HEAD
git checkout -q -b topic && echo three > three && git add three && git commit -q -m third && git checkout -q main && echo four > four && git add four && git commit -q -m fourth && git merge -q -m merged topic && echo "git merge OK"
[ "$(git log --oneline | wc -l)" -eq 5 ] && echo "git log OK"
git repack -a -d -q && git fsck --strict 2>&1 | grep -v '^notice' ; git fsck >/dev/null 2>&1 && echo "git fsck OK"
export GIT_SSH_COMMAND="ssh $SO"
git clone -q root@127.0.0.1:/tmp/g/a /tmp/g/b && diff -r -x .git /tmp/g/a /tmp/g/b && [ -L /tmp/g/b/link ] && [ -x /tmp/g/b/run.sh ] && echo "git clone over ssh OK"
cd /tmp/g/b && echo five > five && git add five && git commit -q -m fifth && git push -q origin HEAD:refs/heads/fromclone && git -C /tmp/g/a rev-parse -q --verify fromclone >/dev/null && echo "git push over ssh OK"
cd /; rm -rf /tmp/g; unset GIT_AUTHOR_DATE GIT_COMMITTER_DATE GIT_SSH_COMMAND
echo "== archives and text tools"
mkdir /tmp/ar; cd /tmp/ar; mkdir s
i=0; while [ $i -lt 300 ]; do echo "line $i of the test"; i=$((i+1)); done > s/a
ln -s a s/l; ln s/a s/h
for f in ustar pax newc zip; do rm -rf x; mkdir x
	bsdtar -c --format $f -f t.$f s && bsdtar -xf t.$f -C x && diff -r s x/s && [ -L x/s/l ] && echo "bsdtar $f OK"; done
for z in z j zstd; do case $z in zstd) o=--zstd;; *) o=-$z;; esac
	rm -rf x; mkdir x; bsdtar -c $o -f t.$z s && bsdtar -xf t.$z -C x && diff -r s x/s && echo "bsdtar -$z OK"; done
rm -rf x; mkdir x; tar xf t.ustar -C x && diff -r s x/s && [ -L x/s/l ] && echo "tar reads bsdtar's archive OK"
sed 's/line 150 /LINE 150 /; 280d' s/a > b; diff -u s/a b > p; cp s/a c; patch c < p && cmp b c && echo "diff and patch OK"
gzip -9 < s/a | gzip -dc | cmp - s/a && echo "gzip OK"
xz -1 < s/a | xz -dc | cmp - s/a && echo "xz OK"
[ "$(grep -c -E '^(line|LINE) 1[0-9][0-9] ' b)" = 100 ] && echo "grep OK"
sqlite3 t.db "create table t(a integer primary key, b text); insert into t(b) values('one'),('two'); create virtual table f using fts5(x); insert into f values('hello atari');"
[ "$(sqlite3 t.db "pragma integrity_check; select b from t where a=2; select x from f where f match 'atari';" | tr '\n' ' ')" = "ok two hello atari " ] && echo "sqlite OK"
cd /root/rpms; rm -rf /tmp/ar
echo "== sh, df, find, pkg-config"
[ "$(echo abc | fribidi --nopad)" = abc ] && asapconv --version > /dev/null && png-fix-itxt < /dev/null > /dev/null 2>&1; [ $? -lt 128 ] && sndfile-cmp > /tmp/sc 2>&1; grep -qi usage /tmp/sc && echo "programs with a large stack OK"
[ "$(seq 1 200000 | wc)" = " 200000  200000 1288895" ] && seq 1 200000 > /tmp/wc1 && [ "$(wc -l < /tmp/wc1)" = 200000 ] && echo "wc with large files OK"; rm -f /tmp/wc1
sh -c 'if (exit 5); then :; fi; (true && echo "sh status OK") || echo "sh status WRONG"'
df / > /tmp/df1 && df > /tmp/df2 && grep -q '/d$' /tmp/df2 && df /dev /tmp > /dev/null && echo "df OK"
[ "$(find /dev -maxdepth 1 -name null)" = /dev/null ] && [ "$(find /kern -maxdepth 1 -name version)" = /kern/version ] && echo "find in /dev and /kern OK"
[ "$(find /etc/ -maxdepth 0 -printf %F)" = ext2 ] && echo "find knows filesystems OK"
[ "$(pkg-config --libs zlib | tr -d ' ')" = -lz ] && echo "pkg-config OK"
echo "== images and sound"
mkdir /tmp/im; cd /tmp/im; PATH=$PATH:/usr/X11R6/bin
printf 'P3\n2 2\n255\n255 0 0 0 255 0\n0 0 255 9 9 9\n' > a.ppm
for t in png gif tif jpg bmp; do convert a.ppm a.$t && [ $(stat -c %s a.$t) -gt 30 ] && convert a.$t b.ppm && echo "ImageMagick $t OK"; done
cwebp -quiet -lossless a.png -o a.webp && dwebp -quiet a.webp -o c.png && echo "webp OK"
{ printf 'RIFF\044\254\0\0WAVEfmt \020\0\0\0\001\0\001\0\042\126\0\0\104\254\0\0\002\0\020\0data\0\254\0\0'; head -c 44032 /bin/bash; } > a.wav
flac -s a.wav && flac -s -d a.flac -o b.wav && cmp a.wav b.wav && echo "flac OK"
lame --quiet a.wav a.mp3 && mpg123 -q -w c.wav a.mp3 && [ $(stat -c %s c.wav) -gt 40000 ] && echo "lame and mpg123 OK"
oggenc -Q a.wav -o a.ogg && oggdec -Q a.ogg -o d.wav && echo "ogg OK"
cd /root/rpms; rm -rf /tmp/im
echo "== compiler"
mkdir /tmp/cc; cd /tmp/cc; mkdir sub
printf '#include <stdio.h>\n#include <math.h>\n#include <zlib.h>\nint main(void){printf("%%s %%.3f\\n",zlibVersion(),sqrt(2.0));return 0;}\n' > a.c
for m in "" -m68000 -m68060; do gcc $m -O2 -Wall a.c -o a -lz -lm && [ "$(./a | cut -d' ' -f2)" = 1.414 ] && echo "gcc $m OK"; done
[ "$(gcc -print-multi-directory)" = m68020-60 ] && echo "gcc default OK"
printf 'static int sum(int n)\n{\n\tint i, s = 0;\n\tfor (i = 1; i <= n; i++)\n\t\ts += i;\n\treturn s;\n}\nint main(void)\n{\n\treturn sum(4) - 10;\n}\n' > dbg.c
gcc -g dbg.c -o dbg && gdb -q -batch -ex 'break 6' -ex run -ex bt -ex 'print s' -ex 'set var s=52' -ex continue ./dbg > dbg.log 2>&1; grep -q '^#1 .* main () at .*dbg.c:10' dbg.log && grep -q '^\$1 = 10' dbg.log && grep -q 'exited with code 052' dbg.log && echo "gdb OK" || cat dbg.log
mkdir cmk; printf 'cmake_minimum_required(VERSION 3.10)\nproject(t C)\ninclude(CheckFunctionExists)\ncheck_function_exists(strdup A)\ncheck_function_exists(nosuchfunction B)\nfile(WRITE ${CMAKE_BINARY_DIR}/r "${A}${B}")\nadd_library(l STATIC l.c)\nadd_executable(t t.c)\ntarget_link_libraries(t l)\nenable_testing()\nadd_test(t t)\n' > cmk/CMakeLists.txt
echo 'int f(void){return 0;}' > cmk/l.c; echo 'int f(void);int main(void){return f();}' > cmk/t.c
timeout 300 cmake -S cmk -B cmk/b > cmk.log 2>&1 && timeout 100 cmake --build cmk/b >> cmk.log 2>&1 && [ "$(cat cmk/b/r)" = 1 ] && (cd cmk/b && ctest) >> cmk.log 2>&1 && echo "cmake OK" || tail -20 cmk.log
n=0; for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do timeout 10 cmake -E env sh -c 'exit 0' || n=$((n+1)); done; [ $n = 0 ] && echo "cmake 20 programs OK"
gcc -O2 -c cmk/t.c -o cc1.o; for i in 1 2; do rm -f cc2.o; CCACHE_DIR=$PWD/cch ccache gcc -O2 -c cmk/t.c -o cc2.o; done; cmp cc1.o cc2.o && CCACHE_DIR=$PWD/cch ccache -s | grep -q 'hit (direct) *1$' && echo "ccache OK"
printf 'puts [expr {2**100}]; puts [exec echo hi]; puts [string length [zlib decompress [zlib compress [string repeat abc 1000]]]]; puts [clock format 1798529000 -timezone :Europe/Helsinki -format %%H:%%M]\nset srv [socket -server {apply {{c a p} {puts $c hello; close $c}}} -myaddr 127.0.0.1 0]; set c [socket 127.0.0.1 [lindex [fconfigure $srv -sockname] 2]]; fileevent $c readable {gets $c l; set got 1}; vwait got; puts $l\n' > t.tcl
[ "$(timeout 20 tclsh t.tcl | tr '\n' ' ')" = "1267650600228229401496703205376 hi 3000 09:23 hello " ] && echo "tcl OK"
printf 'log_user 0; set timeout 20\nspawn sh -c {stty -echo; read -p "secret: " s; stty echo erase ^H; r=$?; echo; echo "len ${#s} $r"; stty -a; exit 7}\nexpect "secret: "; send "abcd\\r"; expect eof\nputs "[string match *abcd* $expect_out(buffer)] [regexp {len 4 0} $expect_out(buffer)] [regexp {erase = \\^H} $expect_out(buffer)] [lindex [wait] 3]"\n' > t.exp
[ "$(timeout 60 expect t.exp)" = "0 1 1 7" ] && echo "expect and stty OK" || timeout 60 expect t.exp
printf '<title>a</title><p>one<p>two <b>x<i>y</b></i>' | tidy -q -asxhtml 2>/dev/null | grep -q '<p>two <b>x<i>y</i></b></p>' && echo "tidy OK"
chmod go-w .; umask 022 # procmail refuses rules that others may change
mkdir pmd; printf 'MAILDIR=%s/pmd\nDEFAULT=$MAILDIR/rest\n:0:\n* ^Subject:.*mint\nmint\n' $PWD > pmrc; for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do printf 'From: a@b\nSubject: mint %s\nMessage-ID: <%s@x>\n\nbody %s\n' $i $i $i | procmail $PWD/pmrc 2>/dev/null & done; wait
printf 'From: a@b\nSubject: other\n\nx\n' | procmail $PWD/pmrc 2>/dev/null; [ "$(grep -c '^body' pmd/mint) $(grep -c '^Subject' pmd/rest) $(formail -s cat < pmd/mint | grep -c '^Message-ID')" = "20 1 20" ] && echo "procmail OK"
cat > pop.tcl <<'Q'
proc serve {c a p} { fconfigure $c -translation crlf -buffering line; puts $c "+OK"
  while {[gets $c l] >= 0} { set n [lindex $l 1]
    switch -- [string toupper [lindex $l 0]] {
      CAPA { puts $c "+OK\nUSER\n." } STAT { puts $c "+OK 3 90" }
      LIST { if {$n eq ""} { puts $c "+OK\n1 30\n2 30\n3 30\n." } else { puts $c "+OK $n 30" } }
      UIDL { puts $c "+OK\n1 a\n2 b\n3 c\n." } TOP - RETR { puts $c "+OK\nFrom: a@b\nSubject: m$n\n\nbody $n\n." }
      QUIT { puts $c "+OK"; break } default { puts $c "+OK" } } }
  close $c }
socket -server serve -myaddr 127.0.0.1 1100; vwait forever
Q
tclsh pop.tcl & p=$!; sleep 2; mkdir fm; printf 'DEFAULT=%s/fm/box\n' $PWD > fm/rc; printf 'poll localhost protocol pop3 port 1100 user joe password x sslproto "" mda "procmail %s/fm/rc"\n' $PWD > fm/conf; chmod 600 fm/conf
timeout 100 fetchmail -N -f fm/conf > fm/log 2>&1; [ "$(grep -c '^body' fm/box)" = 3 ] && echo "fetchmail OK" || tail -5 fm/log; kill $p; wait $p 2>/dev/null
mkdir -p www/cgi www/s; seq 200000 > www/big; echo secret > www/s/index.html; printf 'x\nx\n' | htpasswd -c www/s/.htpasswd joe > /dev/null
printf '#!/bin/sh\necho "Content-type: text/plain"; echo; echo "hello $QUERY_STRING"\n' > www/cgi/h; chmod 755 www/cgi/h; chmod -R go+rX www
thttpd -p 8081 -d $PWD/www -c '/cgi/*' -nor -u nobody -i $PWD/th.pid; sleep 2; U=http://127.0.0.1:8081; n=0
for i in 1 2 3 4 5; do [ "$(curl -s -m 60 "$U/cgi/h?$i")" = "hello $i" ] && n=$((n+1)); done; curl -s $U/big | cmp - www/big && [ $n = 5 ] && echo "thttpd OK"
[ "$(curl -s -u joe:x $U/s/)" = secret ] && [ "$(curl -s -u joe:y -o /dev/null -w '%{http_code}' $U/s/)" = 401 ] && echo "thttpd password OK"; kill $(cat th.pid)
timeout 60 tcpdump -i lo0 -n -c 4 -w cap.pcap tcp > /dev/null 2>&1 & p=$!; sleep 3; tcpdump -i lo0 -c 1 2>&1 | grep -q "once at a time" && r=1 || r=; tclsh << 'Q'
socket -server {apply {{c a p} {close $c}}} -myaddr 127.0.0.1 1177; set s [socket -async 127.0.0.1 1177]; after 2000 {set x 1}; vwait x
Q
wait $p; [ "$r" = 1 ] && tcpdump -n -r cap.pcap 2>/dev/null | grep -q '127.0.0.1.1177: Flags .S.' && echo "tcpdump OK"
{ echo '%!PS-Adobe-3.0'; echo '%%Pages: 4'; echo '%%EndComments'; for i in 1 2 3 4; do printf '%%%%Page: %s %s\n(P%s) pop showpage\n' $i $i $i; done; echo '%%Trailer'; echo '%%EOF'; } > b.ps; [ "$(psbook -q b.ps | grep -o '(P[1-4])' | tr -d '\n()P')" = 4123 ] && [ "$(psnup -q -2 b.ps | grep -c '^%%Page:')" = 2 ] && echo "psutils OK"
[ "$(printf 'h\303\244\303\237\n' | recode utf8..atarist | od -An -tx1 | tr -d ' ')" = 68849e0a ] && echo "recode OK"
[ "$(printf 'teh house\ncolour\n' | ispell -l | tr '\n' ' ')" = 'teh colour ' ] && [ -s /usr/lib/ispell/american.hash ] && echo "ispell OK"
(PATH=/usr/games:$PATH; [ "$(primes 1 20 | tr '\n' ' ')" = '2 3 5 7 11 13 17 19 ' ] && [ -n "$(fortune)" ] && printf 'no\nin\nquit\nyes\n' | timeout 60 adventure | grep -q 'shiny brass lamp' && echo "games OK")
[ "$(echo aBc | sed 's/b/x/I; s/(c)/-\1/Ig' -E)" = 'ax-c' ] && [ "$(printf 'a\nb\nc\n' > /tmp/tl; timeout 20 sh -c 'tail -f /tmp/tl | head -n2' | tr -d '\n')" = ab ] && echo "sed ignoring case, tail and head OK"
for b in bash:5.3 sh:5.3 bash44:4.4; do [ "$(${b%:*} -c 'a=(1 2 3); for i in "${a[@]}"; do ((s+=i)); done; (sleep 1 & wait); x=$(cat <<X
$(seq 3000)
X
); echo "${BASH_VERSION%.*} $s ${#x} $( (exit 5) || echo $?)"')" = "${b#*:} 6 13892 5" ] && echo "${b%:*} OK"; done; grep -q '^/bin/bash44$' /etc/shells && grep -q '^/bin/bash$' /etc/shells && echo "login shells OK"
for b in bash sh; do [ "$(timeout -k 2 20 $b -c 'read -t 1 a < /dev/tty; echo $?; (sleep 1; echo x) | { read -t 4 a; echo $a; }; (sleep 1; echo y) | { read -t 4 a; echo $a; }' < /dev/null 2>/dev/null | tr '\n' ' ')" = '142 x y ' ] && echo "$b: read with a time limit OK"; done
[ "$(ifconfig lo0 | sed -n 's/.*inet \([0-9.]*\) .*/\1/p')" = 127.0.0.1 ] && route | grep -q '^127.0.0.1 .* lo0' && netstat | grep -q 'TCP connections' && mount_nfs3 2>&1 | grep -q '^mount_nfs3 usage' && echo "network tools OK"
(mkdir mf; cd mf; seq 400 | gawk '{print $1 > ("f" $1)} END {for (i = 1; i <= 400; i++) print "b" > ("f" i)}'; [ $(cat f* | wc -l) = 800 ] && [ "$(cat f7 | tr '\n' ' ')" = '7 b ' ] && echo "gawk many files OK")
(mkdir cu; cd cu; echo x > a; timeout 20 cat a >> a 2>/dev/null; [ $? = 1 ] && [ $(stat -c %s a) = 2 ] && truncate -s 5000 a && [ $(stat -c %s a) = 5000 ] && echo n | rm -i a 2>&1 | grep -q "remove regular file 'a'" && [ -f a ] && [ "$(seq 0xF 0x10 | tr '\n' ' ')" = '15 16 ' ] && timeout 60 sh -c 'sleep 3 | tee -p b | true' && echo "coreutils files OK")
(mkdir ti; cd ti; touch -d @1000000001 a; touch -d @61 b; cp -p a c; tar cf t.tar a b; ls a b | cpio -o -H newc > t.cpio 2>/dev/null; gzip -k a; mkdir x y; tar xf t.tar -C x; (cd y; cpio -im < ../t.cpio 2>/dev/null); rm a; gunzip a.gz; [ "$(stat -c %Y a b c x/a x/b y/a y/b | tr '\n' ' ')" = '1000000001 61 1000000001 1000000001 61 1000000001 61 ' ] && echo "file times OK" || stat -c '%Y %n' a b c x/* y/*)
cat > names.py <<'Q'
import tarfile,zipfile,io
N=['..\\evil','u:/tmp/evil','n\\in','good']
with tarfile.open('n.tar','w') as t:
    for n in N: i=tarfile.TarInfo(n); i.size=2; t.addfile(i,io.BytesIO(b'x\n'))
with zipfile.ZipFile('n.zip','w') as z:
    for n in N: i=zipfile.ZipInfo('x'); i.filename=n; i.create_system=3; i.external_attr=0o100644<<16; z.writestr(i,'x\n')
Q
python3 names.py; r=; for c in 'tar xf ../../n.tar' 'bsdtar xf ../../n.tar' 'unzip -oq ../../n.zip' '7za x -y ../../n.zip' 'bsdunzip -q ../../n.zip'; do rm -f /tmp/evil; mkdir -p nm/x; (cd nm/x; $c > /dev/null 2>&1); [ -e nm/evil ] || [ -e /tmp/evil ] || [ ! -f nm/x/good ] && r="$r ${c%% *}"; rm -f nm/evil; mv nm nm-${c%% *}-$RANDOM; done; [ -z "$r" ] && echo "names outside the folder OK" || echo "names: $r"
python3 -c "
import socket,time
l=socket.socket(); l.bind(('127.0.0.1',8124)); l.listen(1); t=time.time(); s=socket.socket(); s.settimeout(9); s.connect(('127.0.0.1',8124)); assert time.time()-t<4; print('python connection OK')"
(export HOME=$PWD GIT_AUTHOR_NAME=x GIT_AUTHOR_EMAIL=x@x GIT_COMMITTER_NAME=x GIT_COMMITTER_EMAIL=x@x; git config --global protocol.file.allow always; git init -q gs; cd gs; echo a > f; git add f; git commit -qm c; cd ..; git init -q gt; cd gt; git submodule add -q ../gs m1; git submodule add -q ../gs m2; git commit -qm c; cd ..; git clone --recurse-submodules -j2 gt gc 2>&1 | grep -c "Cloning into" | grep -q 3 && [ -f gc/m1/f ] && [ -f gc/m2/f ] && echo "git submodules OK")
cat > nfs.py <<'Q'
import socket,struct,random,sys
u=lambda *n: struct.pack('>%dI'%len(n),*n); o=lambda b: u(len(b))+b+b'\0'*(-len(b)%4)
def call(port,prog,proc,args,vers=3):
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.bind(('',random.randrange(600,1000))); s.connect(('127.0.0.1',port))
    g=range(20,36); c=u(0)+o(b'x')+u(1000,100,16,*g); s.send(u(7,0,2,prog,vers,proc,1)+o(c)+u(0,0)+args); r=s.recv(9000); s.close(); return r[24:]
def h(r,p=4): n=struct.unpack_from('>I',r,p)[0]; return r[p+4:p+4+n]
st=lambda r: struct.unpack('>I',r[:4])[0]
np,mp=[st(call(111,100000,3,u(p,3,17,0),2)) for p in (100003,100005)]
root=h(call(mp,100005,1,o(sys.argv[1].encode())))
f=call(np,100003,3,o(root)+o(b'hello')); r=call(np,100003,6,o(h(f))+u(0,0,100)); assert st(r)==0 and r.endswith(o(b'by nfs\n')),r
for n in (b'..\\..\\etc\\passwd',b'a'*255): assert st(call(np,100003,3,o(root)+o(n))) in (13,63)
assert st(call(np,100003,8,o(root)+o(b'new')+u(0,0,0,0,0,0,0)))==13; print('client ok')
Q
mkdir share; chmod 755 share; echo 'by nfs' > share/hello; cp /etc/exports exports.old; echo "$PWD/share 127.0.0.1(rw)" > /etc/exports; sh /etc/rc.d/portmap start; sleep 1; sh /etc/rc.d/unfsd start; sleep 2
[ "$(timeout 100 python3 nfs.py $PWD/share)" = 'client ok' ] && echo "unfsd OK"; pmap_dump | grep -q mountd && sh /etc/rc.d/unfsd stop && sleep 2; [ "$(pmap_dump | wc -l)" = 2 ] && echo "portmap OK"; sh /etc/rc.d/portmap stop; mv exports.old /etc/exports
{ echo '<table border=1><tr><th>CPU<th>x</tr>'; i=0; while [ $i -lt 1500 ]; do echo "<tr><td>row $i<td><a href=x>$((i*i))</a></tr>"; i=$((i+1)); done; echo '</table>'; } > w.html; [ "$(w3m -dump w.html | sed -n '4p;$='| tr '\n' ' ')" = "|row 0    |0      | 3003 " ] && echo "w3m OK" || w3m -dump w.html | sed -n '1,6p;$='
printf 'int f(int x){return x*2;}\n' > sub/b.c; printf 'int f(int);int main(void){return f(21)!=42;}\n' > m.c
printf 'all:\n\t@if (exit 1); then :; fi; (cd sub && $(MAKE) -f ../sub.mk) || exit 1\n\tgcc m.c sub/libb.a -o m\n' > Makefile
printf 'libb.a: b.o\n\tar rcs libb.a b.o\nb.o: b.c\n\tgcc -c b.c\n' > sub.mk
make > /dev/null && ./m && echo "make and ar OK"
if [ $(($(sed -n 's/^MemFree:[^0-9]*\([0-9]*\).*/\1/p' /kern/meminfo))) -gt 80000 ]; then
	printf '#include <iostream>\nint main(){try{throw 1;}catch(int i){std::cout<<"C++ "<<i<<"\\n";}}\n' > c.cc
	g++ c.cc -o c && [ "$(./c)" = "C++ 1" ] && echo "g++ OK"
else echo "g++ not tested: needs 80 MB"; fi
cd /root/rpms; rm -rf /tmp/cc
echo "== manuals, services, other tools"
[ "$(man -w ls)" = /usr/share/man/man1/ls.1.gz ] && man ls > /tmp/ls.txt && grep -q 'list directory' /tmp/ls.txt && echo "man ls OK"
info -o - coreutils 'ls invocation' 2>/dev/null | grep -q 'List directory' && echo "info OK"
[ "$(perl -e 'print scalar(getservbyname("ssh","tcp")), (getprotobyname("icmp"))[2]')" = 221 ] && echo "services and protocols OK"
mkdir /tmp/to; cd /tmp/to; mkdir d x1 x2 x3 x4 x5; head -c 50000 /bin/bash > d/a; echo text > d/b
zip -qr a.zip d && unzip -q a.zip -d x1 && diff -r d x1/d && echo "zip and unzip OK"
lha aq a.lzh d > /dev/null && (cd x2; lha xq ../a.lzh > /dev/null); diff -r d x2/d && echo "lha OK"
cp d/a d/b .; zoo a a.zoo a b > /dev/null && (cd x3; zoo x ../a.zoo > /dev/null); cmp a x3/a && echo "zoo OK"
arc a a.arc a b > /dev/null && (cd x4; arc x ../a.arc > /dev/null); cmp a x4/a && echo "arc OK"
7za a a.7z d > /dev/null && (cd x5; 7za x ../a.7z > /dev/null); diff -r d x5/d && echo "7za OK"
[ "$(lua5.3 -e 'print(6*7)')" = 42 ] && echo "lua OK"
printf 'msgid ""\nmsgstr "Content-Type: text/plain; charset=UTF-8\\n"\n\nmsgid "a"\nmsgstr "b"\n' > a.po; msgfmt a.po -o a.mo && msgunfmt a.mo | grep -q '"b"' && echo "msgfmt OK"
printf 'rule c\n  command = cat $in > $out\nbuild o: c b\n' > build.ninja; ninja > /dev/null && cmp b o && echo "ninja OK"
printf '.TH A 1\n.SH NAME\na\n' > a.1; groff -Tps -man a.1 | head -c 4 | grep -q '%!PS' && echo "groff OK"
printf 'camera{location<0,1,-4>look_at 0}light_source{<2,4,-3>rgb 1}sphere{0,1 pigment{rgb<1,0,0>}}\n' > s.pov
povray +Is.pov +Os.png +FN +W20 +H15 -D > /dev/null 2>&1; [ $(stat -c %s s.png) -gt 100 ] && echo "povray OK"
printf '%%%%\n[0-9]+ printf("N");\n%%%%\nint yywrap(void){return 1;}\nint main(void){yylex();return 0;}\n' > l.l; flex l.l && gcc lex.yy.c -o l && [ "$(echo a12 | ./l)" = aN ] && echo "flex OK"
printf '       IDENTIFICATION DIVISION.\n       PROGRAM-ID. HI.\n       PROCEDURE DIVISION.\n           DISPLAY "COBOL".\n           STOP RUN.\n' > hi.cob; cobc -x hi.cob && [ "$(./hi)" = COBOL ] && echo "cobol OK"
printf '#include <ncursesw/ncurses.h>\nint main(void){return !curses_version();}\n' > w.c; gcc w.c -o w $(pkg-config --libs ncursesw) && ./w && echo "ncursesw OK"
sleep 30 & P=$!
[ "$(ps -o comm= -p $P)" = sleep ] && ps -ef | grep -q '[s]leep 30' && echo "ps OK"
[ "$(pgrep -x sleep)" = $P ] && pkill -x sleep && ! wait $P 2>/dev/null && echo "pgrep and pkill OK"
[ $(free -k | awk '/^Mem/ {print $2}') = $(awk '/^MemTotal/ {print $2}' /kern/meminfo) ] && echo "free OK"
# it reads a file, because a program that only computes can freeze the whole
# machine (docs/mint-gaps.md)
bash -c 'while :; do read x < /etc/passwd; done' & P=$!
top -b -n 2 -d 3 -p $P | grep . | tail -1 | awk '{exit !($9 > 60)}' && echo "top OK"
kill $P; wait $P 2>/dev/null
# a process with number 999, the highest: the kernel's list of /kern has no end then
last() { /bin/true & L=$!; wait $L; }; last
while [ $L -gt 990 ]; do last; done; while [ $L -lt 985 ]; do /bin/true; last; done; while [ $L -lt 998 ]; do last; done
sleep 60 & P=$!; [ $P = 999 ] || echo "BAD: number $P, not 999"
timeout 20 ps -e | grep -q '^ *999 .*sleep' && timeout 20 pgrep -x sleep | grep -q 999 && timeout 20 pstree -p | grep -q 'sleep(999)' && timeout 20 killall sleep && ! wait $P 2>/dev/null && echo "process 999 OK"
timeout 5 watch -g -n 1 date < /dev/console > /dev/null 2>&1 && echo "watch OK"
ping -c 1 127.0.0.1 | grep -q '1 packets received\|1 received' && echo "ping OK"
grep -q '^tester:' /etc/passwd || useradd -m tester
su tester -c 'ping -c 1 127.0.0.1' | grep -q '1 packets received\|1 received' && echo "ping as a user OK"
echo "== tcsh"
printf 'set n = 0\nforeach i ( a b c )\n@ n++\nend\nif ( $n == 3 ) echo "tcsh $n OK"\n' > /tmp/t.csh; tcsh -f /tmp/t.csh
[ "$(makeinfo --version 2>/dev/null | head -1 | grep -c texi2any)" = 1 ] && echo "makeinfo OK"
/bin/dash /sbin/bootcheck; echo "bootcheck rc=$? (0)"
echo "== everyday commands"
umask 022; rm -rf /tmp/ev; mkdir -p /tmp/ev; cd /tmp/ev
[ "$(which ls)" = /bin/ls -o "$(which ls)" = /usr/bin/ls ] && ! which nonesuch > /dev/null 2>&1 && echo "which OK"
/usr/bin/time -f '%e %x' -o t sleep 2 && awk '{exit !($1 >= 1.9 && $1 < 8 && $2 == 0)}' t && echo "time OK"
[ "$(echo '2^100; scale=5; 1/7' | bc | tr '\n' ' ')" = "1267650600228229401496703205376 .14285 " ] && [ "$(echo '2 3 + p' | dc)" = 5 ] && echo "bc and dc OK"
printf 'one\ntwo\n' > e; printf '2s/two/three/\nw\nq\n' | ed -s e && [ "$(tail -1 e)" = three ] && echo "ed OK"
units -t '1 mile' m | grep -q '^1609.344$' && echo "units OK"
cal 12 2026 | grep -q '^20 21 22 23 24 25 26' && echo "cal OK"
[ "$(printf 'a bb\nccc d\n' | column -t | tail -1)" = "ccc  d" ] && [ "$(echo abc | rev)" = cba ] && echo "column and rev OK"
[ "$(getopt -o ab: --long long: -- -a --long x -b y z)" = " -a --long 'x' -b 'y' -- 'z'" ] && echo "getopt OK"
printf 'ABC' | hexdump -C | grep -q '41 42 43' && echo "hexdump OK"
whereis bash | grep -q /bin/bash && echo "whereis OK"
printf 'x\ny\n' > v; printf ':%%s/x/changed/\n:wq\n' | TERM=vt100 vi -e -s v; [ "$(head -1 v)" = changed ] && echo "vi OK"
TERM=vt100 timeout 60 vim -e -s -c 'syntax on' -c '%s/changed/again/' -c 'wq' v < /dev/null; [ "$(head -1 v)" = again ] && echo "vim OK"
TERM=vt100 timeout 60 vim -e -s -c 'help usr_01' -c 'w! h.txt' -c 'qa!' < /dev/null; grep -q 'USER MANUAL' h.txt && echo "vim help OK"
echo hello | xxd | grep -q '6865 6c6c 6f0a' && echo "xxd OK"
echo page | more | grep -q page && [ -L /usr/bin/more ] && echo "more OK"
h=$(hostname) && [ -n "$h" ] && [ "$h" = "$(uname -n)" ] && echo "hostname OK"
printf '<html><title>T</title><body>Hello <a href="x">link</a></body></html>' > p.html
lynx -dump p.html | grep -q 'Hello \[1\]link' && echo "lynx OK"
TERM=vt100 dialog --print-version 2>&1 | grep -q 'Version: 1.3' && TERM=vt52 dialog --infobox hi 5 20 < /dev/console > /dev/console && echo "dialog OK"
echo "== log daemon, cron, logrotate, inetd"
/etc/rc.d/syslogd start > /dev/null; sleep 1
useradd -m logger1 2> u; [ ! -s u ] && echo "useradd without warnings OK"
logger -t spmtest -p user.notice "a message"; sleep 2
grep -q 'spmtest: a message' /var/log/messages && grep -q 'new user: name=logger1' /var/log/secure && echo "syslogd and logger OK"
for i in $(seq 100); do echo "<13>Dec 23 01:02:03 burst: line $i"; done > /pipe/log; sleep 2
[ $(grep -c 'burst: line' /var/log/messages) = 100 ] && echo "syslogd many messages OK"
logrotate -f /etc/logrotate.conf && grep -q 'burst: line 100' /var/log/messages.1 && [ $(grep -c burst /var/log/messages) = 0 ] && logger after && sleep 1 && grep -q after /var/log/messages && echo "logrotate OK"
printf '* * * * * root echo from cron.d >> /tmp/ev/cron1; id -un >> /tmp/ev/cron1\n' > /etc/cron.d/spmtest
echo '* * * * * id -un > /tmp/cron2' > c; chmod 755 /tmp/ev; cp c /tmp/cronfile; chmod 644 /tmp/cronfile
su logger1 -c 'crontab /tmp/cronfile && crontab -l' | grep -q cron2 && echo "crontab OK"
/etc/rc.d/crond start > /dev/null; sleep 125
grep -q 'from cron.d' cron1 && grep -q '^root$' cron1 && [ "$(cat /tmp/cron2)" = logger1 ] && echo "crond OK"
[ $(ps -e | grep -c defunct) = 0 ] && echo "crond leaves no zombies OK"
printf '#!/bin/sh\necho runs\n' > noexec; [ ! -x noexec ] && chmod 755 noexec && [ -x noexec ] && echo "test -x as root OK"
dash-as-sh on > /dev/null && [ "$(sh -c 'echo "[$BASH_VERSION]"')" = "[]" ] && dash-as-sh again && dash-as-sh status | grep -q "sh is dash" && dash-as-sh off > /dev/null && [ "$(sh -c 'echo ${BASH_VERSION%%.*}')" = 5 ] && [ ! -e /bin/sh.bash ] && rpm -V bash && echo "dash-as-sh OK"
rm -rf /tmp/mm; mkdir -p /tmp/mm/man1; cp /usr/share/man/man1/ls.1.gz /usr/share/man/man1/cp.1.gz /tmp/mm/man1/; makewhatis /tmp/mm; (export MANPATH=/tmp/mm; whatis ls | grep -qi "list directory" && apropos "directory contents" | grep -q "^ls") && echo "makewhatis, whatis and apropos OK"
sleep 2; printf '.SH NAME\nzznew \\- a new page\n' | gzip > /tmp/mm/man1/zznew.1.gz; makewhatis -u /tmp/mm; grep -q '^zznew (1)' /tmp/mm/whatis && [ $(grep -c '^ls' /tmp/mm/whatis) = 1 ] && echo "makewhatis adds new pages OK"
mkdir -p /tmp/lr; echo old line > /tmp/lr/log; printf '/tmp/lr/log {\n copytruncate\n rotate 1\n}\n' > /tmp/lr/conf; chmod 644 /tmp/lr/conf; (sleep 6; echo new line) >> /tmp/lr/log & sleep 2; logrotate -f -s /tmp/lr/state /tmp/lr/conf; wait $!; [ "$(cat /tmp/lr/log.1 /tmp/lr/log | od -An -c | tr -d ' \n')" = 'oldline\nnewline\n' ] && echo "logrotate copytruncate OK"
if command -v make > /dev/null; then printf 'all: a b\na: ; @echo one; echo two\nb: ; @echo three\n' > /tmp/mf; [ "$(make -O -j4 -f /tmp/mf | od -An -tx1 | tr -d ' \n')" = 6f6e650a74776f0a74687265650a ] && echo "make -O OK"; fi
[ "$(cd /; (find nix; ls nix; sed -n p nix; grep x nix; cmp nix nix2; cp nix nix2) 2>&1 | LC_ALL=C tr -d '\000-\177' | wc -c)" = 0 ] && echo "plain quotes in messages OK"
run-parts /etc/cron.daily; locate -d /var/lib/locatedb syslog.conf | grep -q etc/syslog.conf && echo "run-parts, updatedb and locate OK"
/etc/rc.d/crond stop; rm -f /etc/cron.d/spmtest; su logger1 -c 'crontab -r'
sed -i 's/^#ftp/ftp/' /etc/inetd.conf; /etc/rc.d/inetd start > /dev/null; sleep 1
echo 'logger1:secret1' | chpasswd; echo contents > /home/logger1/f1; chown logger1 /home/logger1/f1
printf 'machine 127.0.0.1 login logger1 password secret1\n' > ~/.netrc; chmod 600 ~/.netrc
echo "get f1 got1" | ftp 127.0.0.1 > f.log 2>&1; [ "$(cat got1)" = contents ] && echo "ftp and ftpd OK"; rm -f ~/.netrc
(sleep 2; echo quit; sleep 2) | timeout 30 telnet 127.0.0.1 21 > to 2>&1; grep -q '^220' to && echo "telnet OK"
/etc/rc.d/inetd stop; sed -i 's/^ftp/#ftp/' /etc/inetd.conf; /etc/rc.d/syslogd stop
echo "== screen, ctags, indent, gnupg, figlet, lrzsz"
rm -rf /tmp/e2; mkdir -p /tmp/e2; cd /tmp/e2
figlet Atari | grep -q '|_|' && [ $(figlet Atari | wc -l) -ge 5 ] && echo "figlet OK"
printf 'int add(int a,int b){return a+b;}\nint main(void){return add(1,2);}\n' > a.c
ctags a.c && grep -q '^add	a.c	' tags && echo "ctags OK"
indent -kr -o b.c a.c && grep -q '^int add(int a, int b)$' b.c && echo "indent OK"
mkdir -m 700 gh; export GNUPGHOME=/tmp/e2/gh
printf 'Key-Type: RSA\nKey-Length: 1024\nName-Real: Test\nName-Email: test@example.org\nExpire-Date: 0\n%%commit\n' > k
gpg --batch --quick-random --gen-key k > g.log 2>&1
gpg --batch --detach-sign a.c >> g.log 2>&1 && gpg --batch --verify a.c.sig a.c >> g.log 2>&1 && echo x >> a.c && ! gpg --batch --verify a.c.sig a.c >> g.log 2>&1 && echo "gpg sign and verify OK"
echo secret | gpg --batch --passphrase pw -c > s.gpg 2>> g.log && [ "$(gpg --batch --passphrase pw -d s.gpg 2>> g.log)" = secret ] && echo "gpg encrypt OK"
unset GNUPGHOME; mkdir in; cp b.c send.c
coproc RZ { cd in; exec timeout 60 rz -b -y 2> ../rz.log; }
timeout 60 sz -b send.c <&${RZ[0]} >&${RZ[1]} 2> sz.log; sleep 2
cmp send.c in/send.c && echo "sz and rz OK"
TERM=vt100 screen -d -m -S t1 sh -c 'echo $STY > /tmp/e2/sty; sleep 20'; sleep 4
screen -ls | grep -q 't1.*Detached' && grep -q t1 sty && echo "screen OK"
screen -S t1 -X quit; sleep 1; ! screen -ls | grep -q 't1' && echo "screen quit OK"
key() { screen -S sh -p 0 -X stuff "$1"; sleep ${2:-4}; }
for b in bash sh dash; do rm -f shell.out; screen -d -m -S sh $b; sleep 6; key $'echo $((6*7)) > /tmp/e2/shell.out; echo tty > /dev/tty\r'
[ "$(cat shell.out)" = 42 ] && echo "$b in screen OK"; screen -S sh -X quit; sleep 1; done
# the loop makes system calls: one that only computes can freeze the machine (docs/mint-gaps.md)
printf 'trap - INT\nwhile :; do echo x > /dev/null; done\n' > loop.sh; rm -f alive; screen -d -m -S sh bash; sleep 6; key $'. /tmp/e2/loop.sh\r'; key $'\003'; key $'echo yes > /tmp/e2/alive\r'
[ "$(cat alive)" = yes ] && echo "Ctrl-C in a sourced file OK"; screen -S sh -X quit; sleep 1
screen -d -m -S sh bc -q; sleep 4; key 6; key $'*7\r'; key $'\020\r'; screen -S sh -p 0 -X hardcopy /tmp/e2/bc.out; sleep 1; [ "$(grep -c '^42' bc.out)" = 2 ] && echo "bc line editing OK"; screen -S sh -X quit
echo "== here-documents of all sizes"
for b in bash sh dash; do r=; for n in 100 4097 8193 65536 65537; do r="$r $(timeout 60 $b -c "x=\$(head -c $((n-1)) /dev/zero | tr '\\0' a); cat <<X
\$x
X" | wc -c | tr -d ' ')"; done; [ "$r" = " 100 4097 8193 65536 65537" ] && echo "$b here-documents OK"; done
echo "== dash: subshells, a function of 5000 commands"
[ "$(dash -c 'i=0; while [ $i -lt 5 ]; do (/bin/true; expr a : "\(a\)"); i=$((i+1)); done' 2>&1 | tr -d '\n')" = aaaaa ] && echo "dash subshells OK"
[ "$(dash -c 'x=$(seq 3000); (sleep 1; :) & cat <<X
$x
X' | wc -c)" = $(($(seq 3000 | wc -c))) ] && echo "dash here-document OK"
[ "$({ echo 'f() {'; i=0; while [ $i -lt 5000 ]; do echo "if test \"x\$a$i\" = x; then b=$i; fi"; i=$((i+1)); done; echo '}; f; echo $b'; } | dash)" = 4999 ] && echo "dash OK"
echo "== zsh, joe, hexedit, diffstat, gperf, dos2unix"
rm -rf /tmp/e3; mkdir -p /tmp/e3/sub; cd /tmp/e3; touch sub/x.c y.c
[ "$(zsh -c 'print -l **/*.c(N) | wc -l; a=(c b a); print ${(o)a}' | tr -d ' ' | tr '\n' ' ')" = "2 abc " ] && grep -qx /usr/bin/zsh /etc/shells && echo "zsh OK"
printf 'one\r\ntwo\r\n' > d.txt; dos2unix -q d.txt && [ $(wc -c < d.txt) = 8 ] && unix2dos -q d.txt && [ $(wc -c < d.txt) = 10 ] && echo "dos2unix OK"
printf 'a\nb\nc\n' > o; printf 'a\nx\nc\nd\n' > n; diff -u o n | diffstat | grep -q '1 file changed, 2 insertions(+), 1 deletion(-)' && echo "diffstat OK"
printf 'one\ntwo\nthree\n' | gperf | grep -q 'in_word_set' && echo "gperf OK"
# editors, with keys sent through screen
export TERM=vt100
key() { screen -S ed -X stuff "$1"; sleep 2; }
printf 'hello\n' > j.txt; screen -d -m -S ed joe j.txt; sleep 4; key 'Atari '; key $'\013x'; sleep 2; grep -q '^Atari hello$' j.txt && echo "joe OK"
printf 'ABC' > h.bin; screen -d -m -S ed hexedit h.bin; sleep 4; key 58; key $'\030'; key y; sleep 1; [ "$(cat h.bin)" = XBC ] && echo "hexedit OK"
printf 'hello\n' > n.txt; screen -d -m -S ed nano n.txt; sleep 4; key 'Falcon '; key $'\017'; key $'\r'; key $'\030'; sleep 2; grep -q '^Falcon hello$' n.txt && echo "nano typing OK"
printf 'hello\n' > v.txt; screen -d -m -S ed vim v.txt; sleep 8; key 'iMiNT '; key $'\033'; key ':wq'; key $'\r'; sleep 2; grep -q '^MiNT hello$' v.txt && echo "vim typing OK"
screen -ls | grep -q "No Sockets" && echo "screen ends with its program OK"
echo "== links and addresses"
ln -sfn /bin/ls /tmp/lnk1; cp -a /tmp/lnk1 /tmp/lnk2 && [ "$(readlink /tmp/lnk2)" = /bin/ls ] && echo "cp -a link OK"; rm -f /tmp/lnk1 /tmp/lnk2
[ "$(head -c 40 /bin/ls | hexdump -C | tail -1)" = 00000028 ] && echo "hexdump OK"
perl -e 'use Encode; exit(length(decode("iso-8859-15", "\xa4")) != 1 || ord(decode("iso-8859-15", "\xa4")) != 0x20ac)' && echo "perl encodings OK"
echo "== mutt, libtool"
rm -rf /tmp/e4; mkdir -p /tmp/e4; cd /tmp/e4
printf 'From joe Wed Dec 23 01:02:03 2026\nFrom: joe@example.org\nTo: root@example.org\nSubject: first\nDate: Wed, 23 Dec 2026 01:02:03 +0200\n\nHello from joe\n\nFrom ann Wed Dec 23 02:02:03 2026\nFrom: ann@example.org\nTo: root@example.org\nSubject: second\nContent-Type: text/enriched\nDate: Wed, 23 Dec 2026 02:02:03 +0200\n\n<bold>Hello</bold> from ann\n\n' > box
echo 'set print_command="cat >> /tmp/e4/printed" print=yes wait_key=no print_decode=yes folder=/tmp/e4' > rc; echo 'push "<last-entry><display-message><print-message><exit><exit>"' >> rc
screen -d -m -S ed mutt -F rc -R -f box; sleep 12
tr -d '\b' < printed | grep -q 'ello.* from ann' && echo "mutt OK"
mkdir lt; cd lt; printf 'AC_INIT([t],[1])\nAC_CONFIG_AUX_DIR([.])\nAC_CONFIG_MACRO_DIRS([m4])\nAM_INIT_AUTOMAKE([foreign])\nAC_PROG_CC\nAM_PROG_AR\nLT_INIT\nAC_CONFIG_FILES([Makefile])\nAC_OUTPUT\n' > configure.ac
printf 'ACLOCAL_AMFLAGS = -I m4\nlib_LTLIBRARIES = libt.la\nlibt_la_SOURCES = l.c\nbin_PROGRAMS = p\np_SOURCES = p.c\np_LDADD = libt.la\n' > Makefile.am; mkdir m4
echo 'int seven(void){return 7;}' > l.c; echo 'int seven(void); int main(void){return seven();}' > p.c
autoreconf -fi > log 2>&1 && ./configure >> log 2>&1 && make >> log 2>&1; ./p; [ $? = 7 ] && echo "autoconf, automake and libtool OK"; cd ..
echo "== pcre2, cflow, cproto, netcat, sharutils, sox, lzip"
rm -rf /tmp/e5; mkdir -p /tmp/e5/in; cd /tmp/e5
[ "$(printf 'foo1\nbar\nfoo22\n' | pcre2grep -o '(?<=foo)\d{2}')" = 22 ] && echo "pcre2grep OK"
printf 'int a(int x){return x;}\nint main(void){return a(1);}\n' > f.c; cflow f.c | grep -q '^    a()' && echo "cflow OK"
printf 'int k(x, y) int x; char *y; { return x; }\n' > k.c; cproto k.c | grep -q 'int k(int x, char \*y);' && echo "cproto OK"
printf 'some text\n' > t.txt; lzip -k t.txt && lzip -dc t.txt.lz | cmp - t.txt && lzip -t t.txt.lz && echo "lzip OK"
uuencode t.txt u.txt > t.uu && rm -f u.txt && uudecode t.uu && cmp t.txt u.txt && echo "uuencode OK"
shar t.txt f.c > s.sh 2> /dev/null; (cd in; sh ../s.sh > /dev/null 2>&1); cmp f.c in/f.c && echo "shar OK"
netcat -l -p 4000 > got < /dev/null & sleep 2; (cat t.txt; sleep 2) | timeout 20 netcat 127.0.0.1 4000; sleep 1; cmp got t.txt && echo "netcat OK"
sox -n -r 22050 -c 1 a.wav synth 1 sine 440 && sox a.wav -r 11025 b.avr && [ "$(soxi -r b.avr)" = 11025 ] && sox a.wav a.flac && sox a.flac c.wav && [ $(soxi -s c.wav) = 22050 ] && echo "sox OK"
sox a.wav -n stat 2>&1 | grep -q 'Rough.*frequency: *4[34][0-9]' && cat a.wav | sox - -n stat 2>&1 | grep -q 'Rough.*4[34][0-9]' && echo "sox pipes OK"
cd /root/rpms; rm -rf /tmp/to
echo "== mc"
rm -rf /tmp/mc1; mkdir -p /tmp/mc1/a /tmp/mc1/b; cd /tmp/mc1; printf 'hello\n' > a/file1; export TERM=vt100
mc --version | head -2
key() { screen -S ed -X stuff "$1"; sleep 2; }
# F5 (Esc 5) copies the file under the cursor to the other panel; F10 ends mc
screen -d -m -S ed mc -d a b; sleep 12; screen -S ed -X hardcopy /tmp/mc1/shot1; key $'\016'; key $'\0335'; sleep 1; key $'\r'; sleep 3; screen -S ed -X hardcopy /tmp/mc1/shot2; key $'\0330'; sleep 1; key $'\r'; sleep 3
cmp a/file1 b/file1 && echo "mc OK"
printf 'hello\n' > e.txt; screen -d -m -S ed mcedit e.txt; sleep 8; key 'Raven '; key $'\0332'; sleep 1; key $'\r'; sleep 1; key $'\0330'; sleep 3; grep -q '^Raven hello$' e.txt && echo "mcedit OK"
ps -ef | grep -q "[b]ash -rcfile" || echo "mc ends its shell OK"
cd /; rm -rf /tmp/mc1
echo "== python"
rm -rf /tmp/py; mkdir -p /tmp/py; cd /tmp/py
[ "$(python3 -c 'print(sum(range(101)), 2**100)')" = "5050 1267650600228229401496703205376" ] && echo "python OK"
python3 - <<'E2'
import importlib
bad = 0
for m in "json re math cmath decimal sqlite3 zlib bz2 lzma hashlib ssl socket subprocess datetime struct csv curses readline select xml.etree.ElementTree unicodedata pyexpat asyncio dbm.gnu urllib.request tarfile zipfile email smtplib ftplib".split():
    try: importlib.import_module(m)
    except Exception as e: print("python module", m, "missing:", e); bad = 1
if not bad: print("python modules OK")
E2
python3 - <<'E2' && echo "python library OK"
import json, re, math, decimal, zlib, bz2, lzma, hashlib, struct, datetime, os, gc
assert json.loads('{"a":[1,2.5,"x"]}')["a"][1] == 2.5
assert abs(math.sqrt(2)**2 - 2) < 1e-12 and str(decimal.Decimal(1)/3).startswith("0.3333")
for z in zlib, bz2, lzma: assert z.decompress(z.compress(b"abc"*1000)) == b"abc"*1000
assert hashlib.sha256(b"abc").hexdigest().startswith("ba7816bf")
assert struct.pack(">I", 1) == b"\0\0\0\1" and re.sub("a+", "b", "caat") == "cbt"
assert datetime.date(2026, 12, 23).weekday() == 2
open("t.txt", "w").write("one\ntwo\n"); assert os.path.getsize("t.txt") == 8
for i in range(20):                             # work for the garbage collector
    a = [{} for _ in range(2000)]; a[0]["x"] = a; del a
assert gc.collect() >= 0
E2
[ "$(python3 -c 'import subprocess; print(subprocess.run(["sh", "-c", "echo hi; exit 3"], capture_output=True))' | grep -c "returncode=3, stdout=b'hi")" = 1 ] && echo "python subprocess OK"
python3 -c 'import sqlite3; c = sqlite3.connect("p.db"); c.execute("create table t(a)"); c.execute("insert into t values(42)"); c.commit(); print("python sqlite OK" if c.execute("select a from t").fetchone()[0] == 42 else "bad")'
python3 -c 'import http.server as h; h.HTTPServer(("127.0.0.1", 8099), h.SimpleHTTPRequestHandler).handle_request()' 2>/dev/null & sleep 4
python3 -c 'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:8099/t.txt").read().decode(), end="")' | cmp - t.txt && echo "python http OK"; wait
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout k.pem -out c.pem -days 30 -subj /CN=localhost -addext subjectAltName=DNS:localhost 2>/dev/null
openssl s_server -accept 8443 -cert c.pem -key k.pem -HTTP </dev/null >/dev/null 2>&1 & p=$!; sleep 3
python3 -c 'import ssl, socket; c = ssl.create_default_context(cafile="c.pem"); s = c.wrap_socket(socket.create_connection(("127.0.0.1", 8443)), server_hostname="localhost"); s.sendall(b"GET /t.txt HTTP/1.0\r\n\r\n"); d = b""
while True:
    x = s.recv(999)
    if not x: break
    d += x
print("python https OK" if d.endswith(b"one\ntwo\n") else d)'
kill $p; wait $p 2>/dev/null; cd /; rm -rf /tmp/py
echo "== rcs, ncftp, gifsicle, byacc"
mkdir /tmp/rc; cd /tmp/rc; echo one > f; ci -q -u -t-test f && co -q -l f && echo two >> f && ci -q -u -mmore f && [ "$(rcsdiff -q -r1.1 -r1.2 f | grep -c '^> two')" = 1 ] && co -q -p1.1 f | grep -qx one && echo "rcs OK"
printf 'P3\n2 2\n255\n255 0 0 0 255 0\n0 0 255 9 9 9\n' > a.ppm
PATH=$PATH:/usr/X11R6/bin; convert a.ppm a.gif && convert a.ppm -rotate 90 b.gif && gifsicle -d 5 -l a.gif b.gif -o c.gif && gifsicle -I c.gif | grep -q "2 images" && echo "gifsicle OK"
printf '%%token N\n%%%%\ns: N ;\n%%%%\n' > g.y && byacc -d g.y && grep -q yyparse y.tab.c && echo "byacc OK"
cd /; rm -rf /tmp/rc
echo "== cvs, tin, mtools, ncdu, links, antiword, ghostscript"
rm -rf /tmp/e9; mkdir -p /tmp/e9/src; cd /tmp/e9; export CVSROOT=/tmp/e9/repo TERM=vt100
cvs init && (cd src; echo one > f; cvs -Q import -m first proj v r) && cvs -Q checkout proj && (cd proj; echo two >> f; cvs -Q commit -m second f) && [ "$(cvs -Q log proj/f 2>/dev/null | grep -c '^revision')" -ge 2 ] && cvs -Q update -p -r1.1 proj/f | grep -qx one && echo "cvs OK"; unset CVSROOT
mformat -C -i d.img -f 720 :: && printf 'hello\n' > t.txt && mcopy -i d.img t.txt ::T.TXT && mdir -i d.img :: | grep -q 'T *TXT' && mcopy -n -i d.img ::T.TXT u.txt && cmp t.txt u.txt && echo "mtools OK"
ncdu -0 -o n.json /tmp/e9/src && grep -q '"name":"f"' n.json && echo "ncdu OK"
printf '<html><head><title>T</title></head><body><h1>Atari</h1><table><tr><td>one<td>two</table></body></html>' > p.html; links -dump p.html | grep -q 'one *two' && echo "links OK"
cat > s.py <<'X'
import socket, ssl
s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("127.0.0.1", 8443)); s.listen(5)
c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain("c.pem", "k.pem"); b = open("p.html", "rb").read()
a = c.wrap_socket(s.accept()[0], server_side=True); a.recv(4000)
a.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % len(b) + b); a.close()
X
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout k.pem -out c.pem -days 30 -subj /CN=localhost 2>/dev/null
timeout 90 python3 s.py > /dev/null 2>&1 & sleep 10; timeout 60 links -ssl.certificates 0 -dump https://127.0.0.1:8443/p.html | grep -q Atari && echo "links https OK"; wait
tin -h 2>&1 | grep -q "A Usenet reader" && echo "tin starts OK"; antiword 2>&1 | grep -q 'Version' && echo "antiword starts OK"
printf '%%!PS\n/Helvetica findfont 40 scalefont setfont 20 100 moveto (Atari) show showpage\n' > a.ps
gs -q -dBATCH -dNOPAUSE -sDEVICE=pbmraw -r72 -sOutputFile=a.pbm a.ps && [ "$(head -c 2 a.pbm)" = P4 ] && [ "$(tail -c +12 a.pbm | tr -d '\0' | wc -c)" -gt 100 ] && echo "ghostscript OK"
gs -q -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sOutputFile=a.pdf a.ps && gs -q -dBATCH -dNOPAUSE -sDEVICE=txtwrite -sOutputFile=- a.pdf | grep -q Atari && echo "ghostscript PDF OK"
cd /; rm -rf /tmp/e9
echo "== timezone"
[ "$(TZ=Europe/Helsinki date -d @1782993600 '+%H:%M %Z')" = "15:00 EEST" ] && echo "timezone summer OK"
[ "$(TZ=Europe/Helsinki date -d @1766491200 '+%H:%M %Z')" = "14:00 EET" ] && echo "timezone winter OK"
zdump America/New_York | grep -q 'E[SD]T' && echo "zdump OK"
echo "== arj, minicom"
rm -rf /tmp/aj && mkdir -p /tmp/aj/in/sub /tmp/aj/out && cd /tmp/aj && cp /bin/sh in/sub/sh.bin && echo text > in/text
arj a -r -y t.arj in > /dev/null; echo "arj rc=$?"; arj t t.arj | tail -1
cd out && arj x -y ../t.arj > /dev/null; diff -r in ../in && echo "arj OK"; cd /; rm -rf /tmp/aj
minicom --version 2>&1 | head -1
printf '(sleep 5; printf "\\001x"; sleep 1; printf "\\r") | TERM=vt100 timeout 40 minicom -o -D /dev/modem1 >/dev/null 2>&1; echo "minicom rc=$? (0)"\n' > /tmp/mc.sh
ssh -tt $SO root@127.0.0.1 'sh /tmp/mc.sh' 2>/dev/null | tr -d '\r'; rm -f /tmp/mc.sh
echo "== line endings over ssh"
[ "$(ssh $SO root@127.0.0.1 'gawk "BEGIN{print 1 > \"/tmp/le\"}"; wc -c < /tmp/le')" -eq 2 ] && echo "ssh UNIXMODE OK"
rm -f /tmp/le
echo "== curl"
# SFTP through libssh2, with the key made above
curl -s --key /root/.ssh/id_ed25519 --pubkey /root/.ssh/id_ed25519.pub \
	-o /tmp/bash.curl sftp://root@127.0.0.1/bin/bash -k &&
	[ "$(md5sum < /bin/bash)" = "$(md5sum < /tmp/bash.curl)" ] && echo "curl sftp OK"
# HTTPS: openssl s_server with a throwaway certificate, checked against it
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes \
	-keyout /tmp/srv.key -out /tmp/srv.crt -days 2 -subj /CN=localhost \
	-addext subjectAltName=DNS:localhost 2>/dev/null
# -HTTP serves files that hold a whole HTTP response; with Content-Length,
# curl 8 accepts the end of the connection (-WWW sends none and closes
# without close_notify, which curl reports as a truncated transfer)
cp /etc/ssl/ca-bundle.pem /tmp/www.txt
{ printf 'HTTP/1.0 200 OK\r\nContent-Length: %d\r\n\r\n' $(wc -c < /tmp/www.txt); cat /tmp/www.txt; } > /tmp/www.http
cd /tmp   # files are served from the current folder
openssl s_server -accept 4433 -cert /tmp/srv.crt -key /tmp/srv.key -HTTP </dev/null >/dev/null 2>&1 &
SRV=$!; cd - >/dev/null; sleep 3
curl -s --cacert /tmp/srv.crt --resolve localhost:4433:127.0.0.1 \
	-o /tmp/www.got https://localhost:4433/www.http &&
	[ "$(md5sum < /tmp/www.txt)" = "$(md5sum < /tmp/www.got)" ] && echo "curl https OK"
curl -s -o /dev/null -w "curl https verify against the CA bundle: %{ssl_verify_result}\n" \
	--resolve localhost:4433:127.0.0.1 https://localhost:4433/www.http; echo "(rc=$? expected 60)"
# the same certificate added to /etc/ssl/certs: every program finds it there
H=/etc/ssl/certs/$(openssl x509 -noout -subject_hash -in /tmp/srv.crt).0; cp /tmp/srv.crt $H
https() { type "$1" >/dev/null 2>&1 || { rm -f /tmp/www.got; return; }; [ "$(md5sum < /tmp/www.txt)" = "$(md5sum < /tmp/www.got)" ] && echo "$1 https by /etc/ssl/certs OK" || echo "$1 https by /etc/ssl/certs FAILED"; rm -f /tmp/www.got; }
U=https://localhost:4433/www.http
curl -s -o /tmp/www.got $U; https curl
wget -q -O /tmp/www.got $U; https wget
lynx -source $U > /tmp/www.got 2>/dev/null; https lynx
python3 -c 'import sys, urllib.request; sys.stdout.buffer.write(urllib.request.urlopen(sys.argv[1]).read())' $U > /tmp/www.got 2>/dev/null; https python3
rm -f $H
# stopping a background job and waiting for it hung bash before bash
# 4.4.23-2 (docs/findings.md, bash)
kill $SRV; wait $SRV; echo "s_server stopped (rc=$? expected 143)"
sync
echo "== pty login"
ssh -tt $SO root@127.0.0.1 'tty; echo PTY-OK'; echo "pty rc=$?"
echo DONE
/bin/touch /h/spmtest.done
