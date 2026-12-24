%define pkgname info

# makeinfo's own Perl modules are not in Perl's folders; and rpm reads
# "perl >= 5.00405" as 5.405, newer than any Perl
%global __requires_exclude ^perl(\\(| >=).*$
%global __provides_exclude ^perl\\(.*$

%rpmint_header

Summary:        install-info: maintain the Info directory (from GNU Texinfo)
Name:           %{crossmint}%{pkgname}
Version:        7.3
Release:        5
License:        GPL-3.0-or-later
Group:          Productivity/Publishing/Texinfo

URL:            https://www.gnu.org/software/texinfo/
Packager:       %{packager}

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc
BuildRoot:      %{_tmppath}/%{name}-root

Source0:        https://ftp.gnu.org/gnu/texinfo/texinfo-%{version}.tar.xz
Source1:        patches/automake/mintelf-config.sub

Provides:       /sbin/install-info

%rpmint_essential
BuildRequires:  make
Requires:       ncurses
Requires:       gzip

%rpmint_build_arch

%description
install-info adds and removes entries in the Info directory file
(/usr/share/info/dir). Packages with Info manuals run it when they are
installed or removed. info is the reader for the manuals. The tools that make
manuals are in the package texinfo.

%package -n %{crossmint}texinfo
Summary:        GNU Texinfo: makes manuals (makeinfo)
Group:          Productivity/Publishing/Texinfo
Requires:       perl
Requires:       %{crossmint}info

%description -n %{crossmint}texinfo
makeinfo turns the source of a GNU manual (.texi) into an Info file, plain
text, HTML or DocBook. Many packages need it when they are built.
pod2texi converts Perl's documentation to Texinfo.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n texinfo-%{version}
find . -name config.sub -exec cp %{S:1} '{}' \;

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

# makedoc runs on the build host
mkdir host
(cd host && env -u CC -u CXX ../configure --disable-nls --disable-perl-xs >/dev/null &&
	make -C gnulib/lib >/dev/null && make -C info makedoc)

STACKSIZE="-Wl,-stack,256k"

%if "%{buildtype}" == "cross"
for CPU in 000
%else
for CPU in %{buildtype}
%endif
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}

	# with libiconv present, gnulib wants to run an iconv test (impossible when
	# cross-compiling); libiconv converts fine
	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	texinfo_cv_sys_iconv_converts_euc_cn=yes \
	./configure --host=${TARGET} --prefix=%{_rpmint_target_prefix} \
		--disable-nls --disable-perl-xs --disable-threads

	make %{?_smp_mflags} -C gnulib/lib
	make %{?_smp_mflags} -C install-info
	mkdir -p tools/info && cp host/info/makedoc tools/info/
	make -C info
	make -C install-info DESTDIR=%{buildroot}%{_rpmint_sysroot} install
	make -C info DESTDIR=%{buildroot}%{_rpmint_sysroot} install
	make -C man DESTDIR=%{buildroot}%{_rpmint_sysroot} man_MANS="install-info.1 info.1" install-man1

	# makeinfo is written in Perl
	make -C tta
	make -C tta DESTDIR=%{buildroot}%{_rpmint_sysroot} install
	make -C Pod-Simple-Texinfo
	make -C Pod-Simple-Texinfo DESTDIR=%{buildroot}%{_rpmint_sysroot} install
	make -C util DESTDIR=%{buildroot}%{_rpmint_sysroot} install-nobase_dist_pkgdataDATA
	make -C man DESTDIR=%{buildroot}%{_rpmint_sysroot} man_MANS="makeinfo.1 texi2any.1 pod2texi.1" install-man1

	# Thorsten's packages require /sbin/install-info
	mkdir -p %{buildroot}%{_rpmint_sysroot}/sbin
	ln -sf ..%{_rpmint_target_prefix}/bin/install-info %{buildroot}%{_rpmint_sysroot}/sbin/install-info
	mkdir -p %{buildroot}%{_rpmint_infodir}

	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	%rpmint_make_bin_archive $CPU
	%endif
done

%install
%if "%{buildtype}" != "cross"
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%post
# manuals of packages that were installed before install-info (gzip, bash, tar ...)
if [ "$1" = 1 ]; then
	for f in %{_rpmint_target_prefix}/share/info/*.info.gz; do
		[ ! -f "$f" ] || /sbin/install-info --quiet --info-dir=%{_rpmint_target_prefix}/share/info "$f" || :
	done
fi


%files
%defattr(-,root,root)
%license COPYING
%doc NEWS README
%{_isysroot}%{_rpmint_target_prefix}/bin/install-info
%{_isysroot}%{_rpmint_target_prefix}/bin/info
%{_isysroot}/sbin/install-info
%dir %{_isysroot}%{_rpmint_target_prefix}/share/info
%{_isysroot}%{_rpmint_target_prefix}/share/man/man1/info.1*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man1/install-info.1*
%{_isysroot}%{_rpmint_target_prefix}/share/texinfo/info-hooks

%files -n %{crossmint}texinfo
%defattr(-,root,root)
%license COPYING
%{_isysroot}%{_rpmint_target_prefix}/bin/makeinfo
%{_isysroot}%{_rpmint_target_prefix}/bin/texi2any
%{_isysroot}%{_rpmint_target_prefix}/bin/pod2texi
%{_isysroot}%{_rpmint_target_prefix}/share/man/man1/makeinfo.1*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man1/texi2any.1*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man1/pod2texi.1*
%{_isysroot}%{_rpmint_target_prefix}/share/texi2any
%{_isysroot}%{_rpmint_target_prefix}/share/texinfo/htmlxref.d
%{_isysroot}%{_rpmint_target_prefix}/share/texinfo/texinfo.dtd

%changelog
* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- The first install adds all manuals that are already there to the Info menu

* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New package texinfo: makeinfo

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- With the info reader, not only install-info

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 7.3 (was 7.1)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Require gzip: without it, manuals were not added to the menu

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Require ncurses for the terminal descriptions: without them the program
  does not start

* Sat Dec 19 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Cache texinfo_cv_sys_iconv_converts_euc_cn=yes (iconv test cannot run when cross-compiling)
- First version for SpareMiNT 2: install-info only, also as /sbin/install-info
