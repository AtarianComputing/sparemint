%define pkgname bsd-games

%rpmint_header

Summary:        The classic games of BSD Unix, for the terminal
Name:           %{pkgname}
Version:        2.17
Release:        1
License:        BSD-3-Clause
Group:          Amusements/Games/Other
URL:            http://www.ibiblio.org/pub/Linux/games/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: http://www.ibiblio.org/pub/Linux/games/bsd-games-%{version}.tar.gz
Patch0: patches/bsd-games/0001-Replace-getline-with-get_line.patch
Patch1: patches/bsd-games/0002-robots-Refresh-screen.patch
Patch2: patches/bsd-games/0003-quiz-Update-presidents-capitals-fix-typos-in-murders.patch
Patch3: patches/bsd-games/0004-Define-__dead-for-GNU-GCC.patch
Patch4: patches/bsd-games/0005-rain-Update-default-delay.-Closes-579062.patch
Patch5: patches/bsd-games/0006-Custom-configuration-of-Debian-package-build.patch
Patch6: patches/bsd-games/0007-Unsorted-Debian-patches.patch
Patch7: patches/bsd-games/0008-quiz-Add-answers-to-adults-babies.-Closes-659528.patch
Patch8: patches/bsd-games/0009-hangman-Error-out-on-1000-unsuitable-words.-Closes-6.patch
Patch9: patches/bsd-games/0010-Fix-typos-spotted-by-Lintian.patch
Patch10: patches/bsd-games/0011-Fix-format-security-compiling-errors.patch
Patch11: patches/bsd-games/0012-Fix-include-stdio.h-C-incompatibility.patch
Patch12: patches/bsd-games/0013-Update-acronyms.patch
Patch13: patches/bsd-games/0014-Add-Debian-acronyms.patch
Patch14: patches/bsd-games/0015-primes-Update-to-NetBSD-CVS-2018-02-03.patch
Patch15: patches/bsd-games/0016-Better-explanation-how-to-read-the-documentation.patch
Patch16: patches/bsd-games/0017-hack-Fix-segv-when-i-inventory-done-after-load-from-.patch
Patch17: patches/bsd-games/0018-Add-missing-format-strings.patch
Patch18: patches/bsd-games/0019-trek-Fix-error-that-prevents-visual-command-from-wor.patch
Patch19: patches/bsd-games/0020-Update-README-and-remove-games-which-are-not-install.patch
Patch20: patches/bsd-games/0021-Sync-countmail-with-NetBSD-HEAD.patch
Patch21: patches/bsd-games/0022-atc-Won-t-allocate-26th-plane-if-it-was-the-most-rec.patch

BuildRequires:  make
BuildRequires:  bison
BuildRequires:  flex
BuildRequires:  cross-mint-ncurses
# getopt, for wtf
Recommends:     util-linux

%rpmint_build_arch

%description
Games for the terminal, most of them older than the ST:

  adventure    the first text adventure (Colossal Cave)
  battlestar   another one
  hack         a dungeon, the ancestor of NetHack
  trek         Star Trek
  wump         hunt the wumpus
  atc          air traffic control
  tetris, robots, snake, worm
  backgammon (and teachgammon), canfield, cribbage, fish, gomoku, mille, monop, dab
  quiz, arithmetic
  fortune      a saying at each login

and small programs: banner, bcd, caesar, morse, number, pig, pom, ppt, primes,
rain, random, rot13, wargames, worms, wtf.

They are in /usr/games. The manual of each is in "man 6 NAME", the scores are
in /var/games. Without the games for several computers (hunt, sail).

%prep
%setup -q -n bsd-games-%{version}
%patch0 -p1
%patch1 -p1
%patch2 -p1
%patch3 -p1
%patch4 -p1
%patch5 -p1
%patch6 -p1
%patch7 -p1
%patch8 -p1
%patch9 -p1
%patch10 -p1
%patch11 -p1
%patch12 -p1
%patch13 -p1
%patch14 -p1
%patch15 -p1
%patch16 -p1
%patch17 -p1
%patch18 -p1
%patch19 -p1
%patch20 -p1
%patch21 -p1

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
D=%{buildroot}%{_rpmint_sysroot}
S=/usr/share/games V=/var/games
mkdir -p $D/usr/games $D/usr/bin $D/usr/share/man/man6 $D/usr/share/man/man8 $D$S/{atc,fortune,quiz,hack} $D$V/hack
# the paths; their configure would run test programs
for f in $(cat substfiles substfiles2 | grep -v '^#'); do
	[ -f $f.in ] || continue
	sed -e "s,@atc_dir@,$S/atc,g; s,@atc_scorefile@,$V/atc_score,g; s,@battlestar_scorefile@,$V/battlestar.log,g
		s,@canfield_scorefile@,$V/cfscores,g; s,@cribbage_instrfile@,$S/cribbage.instr,g; s,@cribbage_scorefile@,$V/criblog,g
		s,@pager@,/usr/bin/less,g; s,@fish_instrfile@,$S/fish.instr,g; s,@fortune_dir@,$S/fortune,g
		s,@hack_dir@,$V/hack,g; s,@monop_cardsfile@,$S/monop-cards.pck,g; s,@gamesdir@,/usr/games,g
		s,@quiz_dir@,$S/quiz,g; s,@robots_scorefile@,$V/robots_roll,g; s,@snake_rawscorefile@,$V/snakerawscores,g
		s,@snake_scorefile@,$V/snake.log,g; s,@tetris_scorefile@,$V/tetris-bsd.scores,g; s,@wump_infofile@,$S/wump.info,g
		s,@man6dir@,/usr/share/man/man6,g; s,@usrbindir@,/usr/bin,g; s,@wtf_acronymfile@,$S/acronyms,g" $f.in > $f
done
printf '%s\n' '#ifndef LINUX_BSD_GAMES_H' '#define LINUX_BSD_GAMES_H 1' '#include <stddef.h>' '#endif' > include/bsd-games.h
# programs that make data files, for this machine
H="gcc -std=gnu89 -w -D_GNU_SOURCE -Iinclude"
# adventure's texts are encoded with random(), which is another one on MiNT
cat > adventure/advrand.c <<'EOF'
static unsigned long seed;
void adv_srandom(unsigned s) { seed = s; }
long adv_random(void) { seed = (seed * 1103515245UL + 12345UL) & 0xffffffffUL; return (seed >> 16) & 0x7fff; }
EOF
sed -i 's/\bsrandom(/adv_srandom(/; s/\brandom()/adv_random()/; 1i void adv_srandom(unsigned); long adv_random(void);' adventure/setup.c adventure/io.c
$H -Iadventure -o h-setup adventure/setup.c adventure/advrand.c && ./h-setup adventure/glorkz > adventure/data.c
$H -Imonop -o h-deck monop/initdeck.c lib/getprogname.c && ./h-deck monop/cards.inp $D$S/monop-cards.pck
$H -Ihack -o h-defs hack/makedefs.c && ./h-defs hack/def.objects.h > hack/hack.onames.h
$H -Ifortune/strfile -o h-str fortune/strfile/strfile.c
for f in farber fortunes fortunes2 limerick startrek zippy; do
	cp fortune/datfiles/$f $D$S/fortune/; ./h-str -rs fortune/datfiles/$f $D$S/fortune/$f.dat
done
(cd atc; bison -y -d grammar.y && mv y.tab.c grammar.c && mv y.tab.h grammar.h; flex -t lex.l > lex.c)

C="${TARGET}-gcc $CPU_CFLAGS $COMMON_CFLAGS -std=gnu89 -fno-strict-aliasing -w -Iinclude -D_GNU_SOURCE -I%{_rpmint_sysroot}/usr/include/ncurses5/ncurses"
for f in fgetln getloadavg getprogname strlcpy; do $C -c lib/$f.c -o lib/$f.o; done
bad=
# game NAME FOLDER [-I...] [libraries]
game() {
	n=$1 d=$2; shift 2; src=
	for f in $d/*.c; do case $f in adventure/setup.c|monop/initdeck.c|monop/malloc.c|mille/table.c|hack/makedefs.c) ;; *) src="$src $f";; esac; done
	inc=; lib=; for a; do case $a in -[ID]*) inc="$inc $a";; *.c) src="$src $a";; *) lib="$lib $a";; esac; done
	echo "const char *__progname = \"$n\";" > pn.c
	$C -I$d $inc -o $D/usr/games/$n pn.c $src lib/*.o -s -Wl,-stack,128k $lib -lm || { echo "FAILED: $n"; bad=1; }
	for m in $d/*.6; do [ -f "$m" ] && install -m 644 $m $D/usr/share/man/man6/; done; :
}
N="-lncurses5"
game adventure adventure
game arithmetic arithmetic
echo "int yywrap(void) { return 1; }" > atc/wrap.c
game atc atc -DBSD -DYY_NO_UNPUT $N
game backgammon backgammon/backgammon -DV7 -DXTABS=0 -DEXEC_PATH=\"/usr/games/backgammon\" -DTEACH_PATH=\"/usr/games/teachgammon\" -Ibackgammon/common_source backgammon/common_source/*.c $N
game teachgammon backgammon/teachgammon -DV7 -DXTABS=0 -DEXEC_PATH=\"/usr/games/backgammon\" -DTEACH_PATH=\"/usr/games/teachgammon\" -Ibackgammon/common_source backgammon/common_source/*.c $N
game banner banner
game battlestar battlestar $N
game bcd bcd
game caesar caesar
game canfield canfield/canfield $N
game cfscores canfield/cfscores -Icanfield/canfield
game cribbage cribbage $N
game fish fish
game fortune fortune/fortune -DHAVE_REGCOMP -Ifortune/strfile
game gomoku gomoku $N
sed -i 's/\bgetdate\b/hack_date/' hack/*.[ch]
# these names are also in the static ncurses
game hack hack -DXTABS=0 -DPC=hack_PC -DBC=hack_BC -DUP=hack_UP -Ddelay_output=hack_delay $N
game mille mille $N
# a saved game is a copy of the memory, which only fits at the same address
sed -i '/^save()/,/^}/s/^	printf("Which file.*/	printf("Games cannot be saved on this system.\\n"); return;\n&/
	/^restore()/,/^}/s/^	printf("Which file.*/	printf("Games cannot be saved on this system.\\n"); return;\n&/
	/^rest_f(file)/,/^}/s/^	if ((inf=open.*/	return FALSE;\n&/' monop/execute.c
[ $(grep -c 'cannot be saved' monop/execute.c) = 2 ]
game monop monop
game morse morse
game number number
game pig pig
game pom pom
game ppt ppt
game primes primes
game quiz quiz
game rain rain $N
game random random
game robots robots -DFANCY -DMAX_PER_UID=5 $N
game snake snake/snake $N
game snscore snake/snscore -Isnake/snake
game tetris-bsd tetris $N
game trek trek
# the timer signal interrupts getch() on MiNT, and ncurses then says ERR twice:
# only several in a row are the end of the input
sed -i 's/^	signal(SIGALRM, wake);$/	errs = 0;\n&/
	s/^		    process(getch());/		    { int c = getch(); if (c != ERR) errs = 0; if (c != ERR || ++errs > 9) process(c); }/
	0,/^int running/s/^int running/static volatile int errs;\n&/' worm/worm.c
[ $(grep -c errs worm/worm.c) -ge 4 ]
game worm worm $N
game worms worms $N
game wump wump
[ -z "$bad" ]
for p in $(g++ --version > /dev/null 2>&1 && echo dab); do
	${TARGET}-g++ $CPU_CFLAGS $COMMON_CFLAGS -w -DHAVE_getloadavg -Iinclude -I%{_rpmint_sysroot}/usr/include/ncurses5/ncurses -o $D/usr/games/dab $(ls dab/*.cc | grep -v test.cc) lib/getprogname.o -s -Wl,-stack,128k -lncurses5
	install -m 644 dab/dab.6 $D/usr/share/man/man6/
done
install -m 755 caesar/rot13 wargames/wargames wtf/wtf $D/usr/games/
install -m 644 wtf/acronyms wtf/acronyms.comp $D$S/; install -m 644 wtf/wtf.6 wargames/wargames.6 $D/usr/share/man/man6/
mv $D/usr/share/man/man6/tetris.6 $D/usr/share/man/man6/tetris-bsd.6; ln -s tetris-bsd $D/usr/games/tetris
install -m 644 atc/games/* $D$S/atc/
install -m 644 quiz/datfiles/* $D$S/quiz/; rm -f $D$S/quiz/*.in $D$S/{quiz,atc}/Makefrag
install -m 644 cribbage/cribbage.n $D$S/cribbage.instr; install -m 644 fish/fish.instr wump/wump.info $D$S/
install -m 644 hack/{data,help,hh,rumors} $D$V/hack/; rmdir $D$S/hack
for f in atc_score battlestar.log cfscores criblog robots_roll snakerawscores snake.log tetris-bsd.scores hack/perm hack/record; do : > $D$V/$f; done
! grep -l '@[a-z_0-9]*@' $D/usr/share/man/man6/*.6 $D$S/quiz/index $D/usr/games/rot13
%rpmint_gzip_docs
%rpmint_make_bin_archive %{buildtype}

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%license COPYING
%doc AUTHORS NEWS README THANKS
/usr/games
/usr/share/games
%{_rpmint_target_prefix}/share/man/man6/*
%dir /var/games
%attr(1777,root,root) %dir /var/games/hack
/var/games/hack/data
/var/games/hack/help
/var/games/hack/hh
/var/games/hack/rumors
%attr(0666,root,root) %config(noreplace) %verify(not md5 size mtime) /var/games/hack/perm
%attr(0666,root,root) %config(noreplace) %verify(not md5 size mtime) /var/games/hack/record
%attr(0666,root,root) %config(noreplace) %verify(not md5 size mtime) /var/games/atc_score
%attr(0666,root,root) %config(noreplace) %verify(not md5 size mtime) /var/games/battlestar.log
%attr(0666,root,root) %config(noreplace) %verify(not md5 size mtime) /var/games/cfscores
%attr(0666,root,root) %config(noreplace) %verify(not md5 size mtime) /var/games/criblog
%attr(0666,root,root) %config(noreplace) %verify(not md5 size mtime) /var/games/robots_roll
%attr(0666,root,root) %config(noreplace) %verify(not md5 size mtime) /var/games/snakerawscores
%attr(0666,root,root) %config(noreplace) %verify(not md5 size mtime) /var/games/snake.log
%attr(0666,root,root) %config(noreplace) %verify(not md5 size mtime) /var/games/tetris-bsd.scores

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 2.17, with the corrections of Debian
