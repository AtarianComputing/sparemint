#!/bin/bash
# Run coreutils' own tests with the installed programs, on MiNT, as root.
#   run.sh RESULTS [LIST]
# RESULTS: a new folder for the results. LIST: a file with the tests to run (default: all, about 40 minutes)
# Needs perl, gawk, grep, diffutils, findutils, procps-ng, util-linux, bc.
H=$(cd "$(dirname "$0")" && pwd); R=$1; L=${2:-$H/list}
[ -n "$R" ] && [ ! -e "$R" ] || { sed -n 2,5p "$0"; exit 1; }
mkdir -p "$R/logs" || exit 1; R=$(cd "$R" && pwd); L=$(cd "$(dirname "$L")" && pwd)/$(basename "$L")
C=$(mktemp -d); W=$(mktemp -d); cp -r "$H/." "$C/"; chmod 755 "$C/src/getlimits"
P=; for p in $(rpm -ql coreutils | grep bin/ | sed 's,.*/,,'); do case $p in '['|coreutils) ;; *) [ -e "$C/src/$p" ] || ln -s "$(type -P $p)" "$C/src/$p"; P="$P $p";; esac; done
ln -s "$(type -P install)" "$C/src/ginstall"; P="$P ginstall"
V=$(cat "$C/version")
export VERSION=$V PACKAGE_VERSION=$V LOCALE_FR=none LOCALE_FR_UTF8=none abs_top_builddir=$C abs_top_srcdir=$C abs_srcdir=$C built_programs="$P" host_os=mint host_triplet=m68k-atari-mintelf srcdir=$C top_srcdir=$C CONFIG_HEADER=$C/lib/config.h CC=gcc AWK=awk EGREP='grep -E' EXEEXT= MAKE=make PERL=perl SHELL=/bin/bash TMPDIR=/tmp fail=0 PATH=$C/src:$PATH
cd "$W" || exit 1; . "$C/tests/lang-default"
while read -r t; do
	s=$SECONDS; export CU_TEST_NAME=coreutils,${t//\//-} tst=$t
	case $t in
	*.pl) timeout -k 5 ${LIM:-150} perl -w -I"$C/tests" -MCuSkip -MCoreutils -M"CuTmpdir qw($(basename $t))" "$C/$t" > "$C/out" 2>&1 9>&2 < /dev/null;;
	*) timeout -k 5 ${LIM:-150} bash "$C/$t" > "$C/out" 2>&1 9>&2 < /dev/null;;
	esac
	r=$?
	case $r in 0) w=pass;; 77) w=skip;; 124|137) w=TIMEOUT;; *) w=FAIL;; esac
	echo "$w $t rc=$r $((SECONDS-s))s" | tee -a "$R/results"
	[ $w = pass ] || tail -40 "$C/out" > "$R/logs/${t//\//-}"
done < "$L"
cd /; rm -rf "$C" "$W"; cut -d' ' -f1 "$R/results" | sort | uniq -c
