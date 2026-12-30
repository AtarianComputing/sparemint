#!/bin/bash
# Run the own tests of the installed sed, grep, diffutils and gzip on MiNT, as root, about 10 minutes.
#   run.sh RESULTS     (a new folder)          P="sed" run.sh RESULTS: only sed
# Needs perl, gawk, findutils, procps-ng, util-linux, bc and less.
[ -n "$1" ] && [ ! -e "$1" ] || { sed -n 2,4p "$0"; exit 1; }
R=$1; H=$(cd "$(dirname "$0")" && pwd); mkdir -p $R
for p in ${P:-sed grep diffutils gzip}; do C=/tmp/gt-$p; rm -rf $C; cp -r $H/$p $C; cd $C; d=$(cat dir); V=$(cat version); mkdir -p $R/$p; : > $R/$p/results
for b in sed grep egrep fgrep cmp diff diff3 sdiff gzip gunzip zcat zgrep zdiff zcmp zdiff zegrep zfgrep zforce zless zmore znew gzexe uncompress; do q=$(type -P $b) && { ln -s $q src/$b; [ $p = gzip ] && ln -s $q $C/$b; }; done; ln -s /bin/sed sed/sed 2>/dev/null
cat > $C/$d/get-mb-cur-max <<'Q'
#!/bin/sh
case $1 in C|POSIX) echo 1;; *) echo "locale $1 not found" >&2; exit 1;; esac
Q
chmod 755 $C/$d/get-mb-cur-max; case $p in sed) b=sed; cd $C; sd=.; td=.;; *) cd $C/$d; sd=.; td=..;; esac
case $p in grep) b='grep egrep fgrep';; diffutils) b='cmp diff diff3 sdiff';; gzip) b='gunzip gzexe gzip zcat zcmp zdiff zegrep zfgrep zforce zgrep zless zmore znew';; esac
while read t; do n=$(basename $t); f=$t; [ $p = sed ] || f=$n; s=$SECONDS
(export VERSION=$V PACKAGE_VERSION=$V LOCALE_FR=none LOCALE_FR_UTF8=none LOCALE_JA=none AWK=awk LC_ALL=C abs_top_builddir=$C abs_top_srcdir=$C abs_srcdir=$(pwd) built_programs="$b" srcdir=$sd top_srcdir=$td CC=gcc CONFIG_HEADER=$C/config.h GREP=grep MAKE=make PERL=perl SHELL=/bin/bash PREFERABLY_POSIX_SHELL=/bin/bash TMPDIR=/tmp host_os=mint host_triplet=m68k-atari-mintelf PCRE_WORKS=1 PATH=$C/src:$C/sed:$PATH tst=$n SED_TEST_NAME=$n GREP_TEST_NAME=$n DIFFUTILS_TEST_NAME=$n GZIP_TEST_NAME=$n
case $t in *.pl) timeout -k 5 150 perl -w -I$C/$d -MCuSkip -MCoreutils -M"CuTmpdir qw($n)" $f;; *) timeout -k 5 150 bash $f;; esac) > /tmp/o.$p 2>&1 9>&2 < /dev/null; r=$?
case $r in 0) w=pass;; 77) w=skip;; 124|137) w=TIMEOUT;; *) w=FAIL;; esac; echo "$w $n rc=$r $((SECONDS-s))s" >> $R/$p/results; [ $w = pass ] || tail -40 /tmp/o.$p > $R/$p/$n.log
done < $C/list; echo "$p: $(cut -d' ' -f1 $R/$p/results | sort | uniq -c | tr '\n' ' ')"; cd /; done
