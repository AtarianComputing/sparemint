%define pkgname giflib

%rpmint_header

Summary:        A Library for Working with GIF Images
Name:           %{crossmint}%{pkgname}
Version:        5.2.2
Release:        3
License:        MIT
Group:          Development/Libraries/C and C++

Packager:       %{packager}
URL:            http://giflib.sf.net/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://downloads.sourceforge.net/giflib/giflib-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  autoconf
BuildRequires:  libtool
BuildRequires:  make
Provides:       %{crossmint}libgif-devel
%if "%{buildtype}" != "cross"
Obsoletes:      libungif < 5.0.0
Obsoletes:      libungif-devel < 5.0.0
Obsoletes:      libungif-progs < 5.0.0
%endif

%rpmint_build_arch

%description
This Library allows manipulating GIF Image files. Since the LZW patents
have expired, giflib can again be used instead of libungif.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
# "make clean" deletes them; making them again needs xsltproc
mkdir man && cp doc/*.1 man


%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


for CPU in ${ALL_CPUS}; do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}

	# only a Makefile since 5.2, and it wants a shared library, too
	P="gif2rgb gifbuild giffix giftext giftool gifclrmp"
	make %{?_smp_mflags} CC=${TARGET}-gcc AR=${TARGET}-ar \
		CFLAGS="-std=gnu99 $CPU_CFLAGS $COMMON_CFLAGS" \
		LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
		libgif.a libutil.a $P
	D=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
	mkdir -p $D/bin $D/include $D/lib$multilibdir $D/share/man/man1
	install -m 755 $P $D/bin
	install -m 644 gif_lib.h $D/include
	install -m 644 libgif.a $D/lib$multilibdir
	for p in $P; do install -m 644 man/$p.1 $D/share/man/man1; done

	# remove obsolete pkg config files for multilibs
	%rpmint_remove_pkg_configs

	# compress manpages
	%rpmint_gzip_docs
	rm -f %{buildroot}%{_rpmint_libdir}$multilibdir/charset.alias

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	make clean
done


%install

%rpmint_cflags

%rpmint_strip_archives
mkdir -p %{buildroot}%{_isysroot}%{_rpmint_target_prefix}/share

%if "%{buildtype}" == "cross"
configured_prefix="%{_rpmint_target_prefix}"
%rpmint_copy_pkg_configs
%else
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


%files
%defattr(-,root,root)
%license COPYING
%doc README NEWS ChangeLog
%doc doc/*
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/include/*
%{_isysroot}%{_rpmint_target_prefix}/lib
%{_isysroot}%{_rpmint_target_prefix}/share



%changelog
* Fri Dec 25 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- The manuals are those of the source archive: builds on the Atari as well

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 5.2.2 (was 5.1.4)

* Mon Dec 21 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Build without xmlto (no manuals)

* Wed Mar 29 2023 Thorsten Otto <admin@tho-otto.de>
- Rewritten as RPMint spec file
- replaces libungif
- Update to version 5.1.4

* Sun Dec 24 2000 Frank Naumann <fnaumann@freemint.de>
- first release for Sparemint
