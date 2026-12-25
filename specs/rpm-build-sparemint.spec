%define pkgname rpm-build-sparemint

%rpmint_header

Summary:        Build SpareMiNT 2 packages on the Atari
Name:           %{crossmint}%{pkgname}
Version:        2.0
Release:        3
License:        GPL-3.0-or-later
Group:          System/Packages

Packager:       %{packager}
URL:            https://github.com/AtarianComputing/sparemint

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0:        patches/rpm/rpm-macros.rpmint
Source1:        build/macros.sparemint
Source2:        patches/rpm-build-sparemint/macros.native
Source3:        patches/rpm-build-sparemint/native.sed
Source4:        patches/rpm-build-sparemint/config-shim

Requires:       rpm-build
Requires:       gcc
Requires:       binutils
Requires:       mintbin
Requires:       mintlib
Requires:       make
Requires:       patch
Requires:       tar
Requires:       gzip
Requires:       bzip2
Requires:       xz
Requires:       lzip
Requires:       diffutils
Requires:       findutils
Requires:       gawk
Requires:       grep
Requires:       sed
Requires:       file
Requires:       texinfo
# the basic tools and libraries that many packages need and few of them name
# (tools/check-buildreqs.py)
Requires:       autoconf
Requires:       automake
Requires:       libtool
Requires:       bison
Requires:       flex
Requires:       gettext
Requires:       libiconv
Requires:       pkgconf
Recommends:     gcc-c++
Provides:       mintelf-devel-essential

%rpmint_build_arch

%description
With this package, rpmbuild on the Atari can build the source rpms of
SpareMiNT 2:

    rpmbuild --rebuild --target m68020-atari-mint sed-4.10-2.src.rpm

It contains the build rules of SpareMiNT 2 and the names under which the
specs call the compiler's tools. The programs are for this computer's set of
packages only (68020 to 68060 with FPU, or 68000), libraries for all CPUs.

%prep

%build

%install
D=%{buildroot}/usr/lib/rpm/macros.d
mkdir -p $D %{buildroot}/usr/bin
cp %{S:0} $D/macros.rpmint
cp %{S:1} $D/macros.sparemint
chmod 644 $D/macros.*
sed -i -f %{S:3} $D/macros.rpmint $D/macros.sparemint
if grep 'expr:.*?' $D/*; then echo "an expression is left" >&2; exit 1; fi
sed 's/@BUILDTYPE@/%{buildtype}/' %{S:2} > $D/macros.sparemint-native
for t in addr2line ar as c++filt ld nm objcopy objdump ranlib readelf size strings strip stack flags cpp; do
	ln -s $t %{buildroot}/usr/bin/m68k-atari-mintelf-$t
done
mkdir %{buildroot}/usr/lib/rpm/sparemint
for t in freetype-config gpg-error-config; do
	install -m 755 %{S:4} %{buildroot}/usr/lib/rpm/sparemint/$t
done

%files
%defattr(-,root,root)
/usr/lib/rpm/macros.d/*
/usr/lib/rpm/sparemint
/usr/bin/*

%changelog
* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Brings autoconf, automake, libtool, bison, flex, gettext and libiconv along:
  gawk, grep and tar didn't build without them
- autoreconf does without autopoint, which wants a newer gettext
- Libraries are built for all three CPUs, as in the published packages
- gpg-error-config and freetype-config for the packages that look for them

* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- No speed test of strcasestr(): MiNT sometimes stood still in it

* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New package: the build rules for rpmbuild on the Atari
