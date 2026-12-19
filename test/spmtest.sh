# Test 7: the SpareMiNT 2 base set built from our specs (build/spm-buildall.sh)
# plus Thorsten Otto's perl, rpm and timezone, all with dependency checks
# (no --nodeps). Bootstrap: rpm, bash, coreutils unpacked. One package per rpm
# run, repeated passes until nothing more installs.
exec >/h/spmtest.log 2>&1
cd /root/rpms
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
printf 'ab\n' > /tmp/t.txt && (cd /tmp && zip -q t.zip t.txt && unzip -l t.zip | tail -1)
cat /kern/meminfo | head -2
echo DONE
/bin/touch /h/spmtest.done
