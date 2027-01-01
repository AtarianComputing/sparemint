#!/bin/bash
# Run the own tests of the installed findutils on MiNT, as root.
#   run.sh RESULTS     (a new folder)     P="find xargs locate tests": only these
# Needs tcl, diffutils, perl and procps-ng. Each find test runs at the four levels of optimisation.
[ -n "$1" ] && [ ! -e "$1" ] || { sed -n 2,4p "$0"; exit 1; }
R=$1; H=$(cd "$(dirname "$0")" && pwd); mkdir -p "$R"; : > "$R/results"; : > "$R/details"
export LC_ALL=C TMPDIR=/tmp; unset POSIXLY_CORRECT
P=${P:-find xargs locate tests}
for t in "$H"/{find,xargs,locate}/testsuite/*/*.exp; do
	p=${t#"$H"/}; p=${p%%/*}; case "$t $P " in */config/*) continue;; *" $p "*) ;; *) continue;; esac; n=$(basename "$t"); W=/tmp/fu-$p; cd /; rm -rf $W; mkdir $W; cd $W || exit 1; s=$SECONDS
	timeout -k 5 400 tclsh "$H/dejagnu.tcl" $p "$t" > /tmp/fu.out 2>&1 < /dev/null; r=$?
	case $r in 0) w=pass; grep -q "^PASS" /tmp/fu.out || w=skip;; 124|137) w=TIMEOUT;; *) w=FAIL;; esac
	echo "$w $p/$(basename "$(dirname "$t")")/$n rc=$r $((SECONDS-s))s" >> "$R/results"
	[ $w = pass ] || { echo "## $n"; cat /tmp/fu.out; tail -30 dejagnu.log; } >> "$R/details"
done
cd /; rm -rf /tmp/fu-*; rm -rf /tmp/fu; mkdir /tmp/fu; cp -r "$H/tests" "$H"/init.cfg /tmp/fu/ 2>/dev/null; cd /tmp/fu || exit 1
[[ " $P " == *" tests "* ]] && for t in tests/{find,xargs,misc}/*.sh; do n=$(basename $t); s=$SECONDS
	(export srcdir=. abs_srcdir=/tmp/fu abs_top_srcdir=/tmp/fu top_srcdir=. abs_top_builddir=/tmp/fu built_programs="find xargs locate updatedb" VERSION=$(cat "$H/version") PACKAGE_VERSION=$(cat "$H/version") CC=gcc PERL=perl SHELL=/bin/bash PREFERABLY_POSIX_SHELL=/bin/bash PATH=$H/bin:$PATH host_os=mint host_triplet=m68k-atari-mintelf fail=0 LOCALE_FR=none LOCALE_FR_UTF8=none
	timeout -k 5 200 bash $t) > /tmp/fu.out 2>&1 9>&2 < /dev/null; r=$?
	case $r in 0) w=pass;; 77) w=skip;; 124|137) w=TIMEOUT;; *) w=FAIL;; esac
	echo "$w $t rc=$r $((SECONDS-s))s" >> "$R/results"; [ $w = pass ] || { echo "## $n"; tail -30 /tmp/fu.out; } >> "$R/details"
done
cut -d' ' -f1 "$R/results" | sort | uniq -c
