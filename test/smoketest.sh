# Start every program of the installed packages once, without input: with
# --version, and without arguments. Lists those that crash (rc 132 to 139), can't be
# started (126, 127) or don't end within 8 seconds (124: usually interactive).
# Run it on the test machine with everything installed, as H:\spmtest.sh.
exec >/h/spmtest.log 2>&1; trap "sync; /bin/touch /h/spmtest.done" 0
export HOME=/root TERM=vt100 PATH=/bin:/usr/bin:/sbin:/usr/sbin:/usr/games; mkdir -p /tmp/smk; cd /tmp/smk; n=0
for p in $(for d in /bin /sbin /usr/bin /usr/sbin /usr/games /usr/lib/rpm /usr/libexec/* /usr/lib/ssh /usr/lib/git-core; do [ -d $d ] && find $d -maxdepth 1 \( -type f -o -type l \) -perm -100 2>/dev/null; done); do
 b=${p##*/}; case $b in init|shutdown|halt|reboot|poweroff|telinit|login|getty|mingetty|agetty|bash|spmtest*|sulogin|git-*) continue;; esac
 [ "$(head -c 2 $p 2>/dev/null)" = "#!" ] && continue
 n=$((n+1))
 for a in --version ""; do [ "$a" = "" ] && case $b in rm*|mkfs*|mke2fs|dd|yes|kill*|sshd|dhc*|cat|fdisk|passwd) continue;; esac
 timeout -k 2 8 $p $a </dev/null >out 2>&1; r=$?; case $r in 132|134|135|136|137|138|139|140|124) echo "$p '$a' rc=$r";; 126|127) echo "$p '$a' rc=$r $(head -1 out | cut -c1-60)";; esac; done
done; echo "programs: $n"; echo end
