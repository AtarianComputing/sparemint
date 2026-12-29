%define pkgname psutils

%rpmint_header

Summary:        Rearranges the pages of PostScript files
Name:           %{pkgname}
Version:        1.17
Release:        1
License:        psutils
Group:          Productivity/Publishing/PS
URL:            https://packages.debian.org/source/sid/psutils

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: http://deb.debian.org/debian/pool/main/p/psutils/psutils_%{version}.dfsg.orig.tar.gz
Patch0: patches/psutils/01-remove-fixmacps.patch
Patch1: patches/psutils/02-gnome-printing.patch
Patch2: patches/psutils/03-misc.patch
Patch3: patches/psutils/04-psmerge-manpage.patch
Patch4: patches/psutils/05-bboxesandsizes.patch
Patch5: patches/psutils/06-psmerge.patch
Patch6: patches/psutils/07-showchar-manpage.patch
Patch7: patches/psutils/08-off_t.patch
Patch8: patches/psutils/09-psutils-flip.patch
Patch9: patches/psutils/10-psjoin.patch
Patch10: patches/psutils/11-psnup1-fix-manpage-syntax-error.patch
Patch11: patches/psutils/12-psmerge-use-ps2write.patch
Patch12: patches/psutils/13-pstops1-remove-unneeded-backslash.patch
Patch13: patches/psutils/14-psnup1-remove-a-confusing-and-unnecessar.patch

BuildRequires:  make
Recommends:     perl

%rpmint_build_arch

%description
Tools for the pages of PostScript files, for example before printing:

  psbook      puts pages in the order of a booklet
  psnup       several pages on one sheet: psnup -2 in.ps out.ps
  psselect    takes some of the pages: psselect -p1-4,8
  psresize    another paper size
  pstops      any arrangement
  epsffit     fits a picture into a given size
  psjoin, psmerge, extractres, includeres   (need perl)

Ghostscript turns the result into PDF: ps2pdf out.ps

%prep
%setup -q -n psutils-%{version}.orig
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

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
D=%{buildroot}%{_rpmint_sysroot}
sed 's,^CC = .*,CC = '"${TARGET}"'-gcc,; s,^PERL = .*,PERL = /usr/bin/perl,' Makefile.unix > Makefile
for p in psbook psselect pstops epsffit psnup psresize; do
	make $p CC=${TARGET}-gcc CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS -std=gnu89 -DPAPER=\\\"a4\\\" -DUNIX" CCFLAGS="$CPU_CFLAGS $COMMON_CFLAGS -s -Wl,-stack,128k" LDLIBS=-lm
done
mkdir -p $D/usr/bin $D/usr/share/man/man1
install -m 755 psbook psselect pstops epsffit psnup psresize $D/usr/bin/
for p in psmerge extractres includeres; do
	perl maketext OS=UNIX PERL=/usr/bin/perl $p.pl > $D/usr/bin/$p; chmod 755 $D/usr/bin/$p
done
install -m 755 psjoin $D/usr/bin/psjoin 2>/dev/null || install -m 755 psjoin.pl $D/usr/bin/psjoin
for p in psbook psselect pstops epsffit psnup psresize psmerge extractres includeres; do
	perl maketext MAN="\"psbook(1), psselect(1), pstops(1), epsffit(1), psnup(1), psresize(1), psmerge(1)\"" $p.man > $D/usr/share/man/man1/$p.1
done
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
%license LICENSE
%doc README
%{_rpmint_target_prefix}/bin/*
%{_rpmint_target_prefix}/share/man/man1/*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 1.17
