#!/bin/bash
# Run make's own tests with the installed make on MiNT, as root, about 3 minutes.
#   run.sh make-4.4.1.tar.gz RESULTS     (a new folder)
# Needs perl, gcc, binutils and diffutils.
[ -f "$1" ] && [ -n "$2" ] && [ ! -e "$2" ] || { sed -n 2,4p "$0"; exit 1; }
mkdir -p "$2" && R=$(cd "$2" && pwd) || exit 1
T=$(mktemp -d) && tar xzf "$1" -C "$T" && cd "$T"/make-*/tests && M=$(cd .. && pwd) || exit 1
cp "$(type -P make)" "$M/make"
sed 's/@CC@/gcc/; s/@USE_SYSTEM_GLOB@/no/; s/@[A-Za-z_]*@//' config-flags.pm.in > config-flags.pm
# the tests clear the environment; without UNIXMODE, MiNT writes text with TOS line ends
sed -i "215a\\  \$makeENV{UNIXMODE} = \$ENV{UNIXMODE} || '/brUs';" test_driver.pl
LC_ALL=C perl run_make_tests.pl -srcdir "$M" -make "$M/make" > "$R/out" 2>&1
cp -r work "$R/"; cd /; rm -rf "$T"
grep -v 'ok     (\|N/A' "$R/out"; echo "$(grep -c 'ok     (' "$R/out") files passed, $(grep -c 'N/A' "$R/out") not for this system"
