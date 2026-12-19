# Test 6: SpareMiNT 2 packages (filesystem, pkgconf, info, xz, tree) plus
# Thorsten's base set, all with dependency checks (no --nodeps).
# Bootstrap: rpm, bash, coreutils unpacked. One package per rpm run, repeated
# passes until nothing more installs.
exec >/h/spmtest.log 2>&1
cd /root/rpms
LIBS="zlib popt db lua53 libarchive sqlite3 libbeecrypt libgcrypt libgpg-error libmetalink c-ares nghttp2 libssh2 expat libiconv libunistring libidn2 libpsl"
ALL=$(for f in *.rpm; do n=${f%-*-*}; case " $LIBS " in *" $n "*) ;; *) echo $f;; esac; done)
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
rpm -qa | wc -l
echo "== tools"
for c in "xz --version" "pkg-config --version" "install-info --version" "tree --version"; do $c 2>&1 | head -1; done
echo hello sparemint | xz -c | xz -dc
cat /kern/meminfo | head -2
echo DONE
/bin/touch /h/spmtest.done
