%define pkgname ispell

%rpmint_header

Summary:        Finds spelling mistakes in English texts
Name:           %{pkgname}
Version:        3.4.06
Release:        1
License:        BSD-3-Clause
Group:          Productivity/Text/Spell
URL:            https://www.cs.hmc.edu/~geoff/ispell.html

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://www.cs.hmc.edu/~geoff/tars/ispell-%{version}.tar.gz

BuildRequires:  make
BuildRequires:  bison
BuildRequires:  cross-mint-ncurses
Requires(post):  coreutils

%rpmint_build_arch

%description
ispell goes through a text and asks about each word that it doesn't know,
with suggestions: "ispell letter.txt". "ispell -l < letter.txt" only lists
the words. mutt, tin, nano and other programs can use it, too.

The dictionary is made on the Atari when the package is installed, which
takes a moment. It is American English; for British English:

  ispell-dict british
  ispell -d british letter.txt

(For always: export DICTIONARY=british)

%prep
%setup -q -n ispell-%{version}

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
D=%{buildroot}%{_rpmint_sysroot}
cat > local.h <<EOF
#ifndef LOCAL_H_INCLUDED
#define LOCAL_H_INCLUDED
#define MINIMENU
#undef USG
#define TERMIOS 1
#define CC	"${TARGET}-gcc"
#define CFLAGS	"$CPU_CFLAGS $COMMON_CFLAGS -std=gnu89 -fno-strict-aliasing -DPC=ispell_PC -DBC=ispell_BC -DUP=ispell_UP"
#define YACC	"bison -y"
#define TERMLIB	"-lncurses -s -Wl,-stack,128k"
#define BINDIR	"/usr/bin"
#define LIBDIR	"/usr/lib/ispell"
#define MAN1DIR	"/usr/share/man/man1"
#define MAN45DIR "/usr/share/man/man5"
#define MASTERHASH "american.hash"
#define LANGUAGES "{american,MASTERDICTS=american.med,HASHFILES=american.hash,EXTRADICT=}"
#endif
EOF
make config.sh defhash.h
make buildhash ispell findaffix tryaffix munchlist icombine ijoin subset zapdups
mkdir -p $D/usr/bin $D/usr/sbin $D/usr/lib/ispell $D/usr/share/man/man1 $D/usr/share/man/man5
install -m 755 ispell buildhash icombine ijoin munchlist findaffix tryaffix $D/usr/bin/
E=languages/english
for v in american british; do cat $E/english.0 $E/english.1 $E/$v.0 $E/$v.1 | LC_ALL=C sort -u > $D/usr/lib/ispell/$v.words; done
install -m 644 $E/english.aff $D/usr/lib/ispell/
cat > $D/usr/sbin/ispell-dict <<'EOF'
#!/bin/sh
# ispell-dict NAME: makes the dictionary NAME.hash from NAME.words and
# english.aff (or NAME.aff) in /usr/lib/ispell
cd /usr/lib/ispell || exit 1
[ -f "$1.words" ] || { echo "usage: ispell-dict NAME, one of:" *.words >&2; exit 1; }
a=english.aff; [ -f "$1.aff" ] && a=$1.aff
rm -f "$1.new"
m=$(/usr/bin/buildhash -s "$1.words" "$a" "$1.new" 2>&1); r=$?
rm -f "$1.words.stat" "$1.words.cnt" "$1.stat" "$1.cnt"
[ $r = 0 ] && [ -s "$1.new" ] || { rm -f "$1.new"; echo "$m" >&2; echo "ispell-dict: could not make $1.hash" >&2; exit 1; }
mv "$1.new" "$1.hash"
# the default
[ -f english.hash ] || ln -s "$1.hash" english.hash
EOF
chmod 755 $D/usr/sbin/ispell-dict
for f in ispell.1 ispell.5 ijoin.1; do [ -f $f ] || continue; install -m 644 $f $D/usr/share/man/man${f##*.}/; done
if ! [ -f ispell.1 ]; then
	. ./config.sh
	sed -e "s@!!LIBDIR!!@/usr/lib/ispell@g; s@!!DEFDICT!!@words@g; s@!!DEFHASH!!@american.hash@g; s@!!DEFLANG!!@english.aff@g; s@!!MAN45SECT!!@5@g; s@!!LOOK_XREF!!@.IR look (1),@; s@!!SPELL_XREF!!@.IR egrep (1),@; s@!!TIB_XREF!!@.\\\\\"@; s@!!WORDS!!@/usr/share/dict/words@g" ispell.1X > $D/usr/share/man/man1/ispell.1
	sed -e "s@!!LIBDIR!!@/usr/lib/ispell@g; s@!!DEFHASH!!@american.hash@g; s@!!DEFLANG!!@english.aff@g; s@!!MAN45SECT!!@5@g" ispell.5X > $D/usr/share/man/man5/ispell.5
fi
! grep '!![A-Z0-9_]*!!' $D/usr/share/man/man1/ispell.1 $D/usr/bin/munchlist $D/usr/bin/findaffix
%rpmint_gzip_docs
%rpmint_make_bin_archive %{buildtype}

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%post
[ -x /usr/bin/buildhash ] && { /usr/sbin/ispell-dict american || :; }

%preun
[ "$1" = 0 ] && rm -f /usr/lib/ispell/*.hash
:

%files
%defattr(-,root,root)
%license Contributors
%doc CHANGES README WISHES
%{_rpmint_target_prefix}/bin/*
%{_rpmint_target_prefix}/sbin/ispell-dict
%{_rpmint_target_prefix}/lib/ispell
%{_rpmint_target_prefix}/share/man/man*/*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 3.4.06
