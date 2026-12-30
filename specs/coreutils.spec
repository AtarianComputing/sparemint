%define pkgname coreutils

%rpmint_header

Summary:        GNU Core Utilities
Name:           %{crossmint}%{pkgname}
Version:        9.7
Release:        10
License:        GPL-3.0-or-later
Group:          System/Base

Packager:       %{packager}
URL:            http://www.gnu.org/software/coreutils/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://ftp.gnu.org/gnu/%{pkgname}/%{pkgname}-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub
Source2: patches/%{pkgname}/%{pkgname}-DIR_COLORS

Patch0:  patches/coreutils/coreutils-i18n.patch
Patch1:  patches/coreutils/coreutils-sysinfo.patch
Patch2:  patches/coreutils/coreutils-getaddrinfo.patch
Patch3:  patches/coreutils/coreutils-misc.patch
Patch4:  patches/coreutils/coreutils-skip-some-sort-tests-on-ppc.patch
Patch5:  patches/coreutils/coreutils-skip-gnulib-test-tls.patch
Patch6:  patches/coreutils/coreutils-tests-shorten-extreme-factor-tests.patch
Patch7:  patches/coreutils/coreutils-disable_tests.patch
Patch8:  patches/coreutils/coreutils-test_without_valgrind.patch
Patch9:  patches/coreutils/coreutils-mint-uptime.patch
Patch10: patches/coreutils/coreutils-mint-physmem.patch
Patch11: patches/coreutils/coreutils-mint-mountlist.patch
Patch12: patches/coreutils/coreutils-mint-procfile.patch
Patch13: patches/coreutils/coreutils-mint-thread.patch
Patch14: patches/coreutils/coreutils-9.7-sort-CVE-2025-5278.patch
Patch15: patches/coreutils/coreutils-mint-df.patch
Patch16: patches/coreutils/coreutils-mint-symlink-times.patch
Patch17: patches/coreutils/coreutils-mint-stty.patch
Patch18: patches/coreutils/coreutils-mint-files.patch


%rpmint_essential
BuildRequires:  %{crossmint}gmp
BuildRequires:  %{crossmint}openssl
BuildRequires:  autoconf
BuildRequires:  libtool
BuildRequires:  make
%if "%{buildtype}" != "cross"
Obsoletes:      sh-utils < 3.0
Obsoletes:      textutils < 3.0
Obsoletes:      fileutils < 5.0
Obsoletes:      mktemp < 2.0
%endif
Provides:       %{crossmint}mktemp = %{version}

%rpmint_build_arch

%description
These are the GNU core utilities.  This package is the union of
the GNU fileutils, sh-utils, and textutils packages.

  [ arch b2sum base32 base64 basename cat chcon chgrp chmod chown chroot cksum
  comm cp csplit cut date dd df dir dircolors dirname du echo env expand expr
  factor false fmt fold groups head hostid id install join
  link ln logname ls md5sum mkdir mkfifo mknod mktemp mv nice nl nohup
  nproc numfmt od paste pathchk pinky pr printenv printf ptx pwd readlink
  realpath rm rmdir runcon seq sha1sum sha224sum sha256sum sha384sum sha512sum
  shred shuf sleep sort split stat stdbuf stty sum sync tac tail tee test
  timeout touch tr true truncate tsort tty uname unexpand uniq unlink
  uptime users vdir wc who whoami yes ]

This package does not provide man pages, since those are generated automatically
by running the tools and parsing the --help message, which does not work when
cross-compiling. However that also means that those man pages do not
provide any useful information beyond what is available by just running
<tool> --help.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}

%patch -P 0 -p1
%patch -P 1 -p1
%patch -P 2 -p1
%patch -P 3 -p1
%patch -P 4 -p1
%patch -P 5 -p1
%patch -P 6 -p1
%patch -P 7 -p1
%patch -P 8 -p1
%patch -P 9 -p1
%patch -P 10 -p1
%patch -P 11 -p1
%patch -P 12 -p1
%patch -P 13 -p1
%patch -P 14 -p1
%patch -P 15 -p1
%patch -P 16 -p1
%patch -P 17 -p1
%patch -P 18 -p1

# wc has a buffer of this size on the stack
sed -i 's/IO_BUFSIZE = 256 \* 1024/IO_BUFSIZE = 64 * 1024/' src/ioblksize.h
grep -q 'IO_BUFSIZE = 64 ' src/ioblksize.h
# the manual pages are in the archive; building them would run the programs
cp -a man man-ready
aclocal -I m4 || exit 1
autoconf || exit 1
autoheader || exit 1
automake --force --copy --add-missing || exit 1
rm -rf autom4te.cache config.h.in.orig

cp %{S:1} build-aux/config.sub

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
	--enable-install-program=arch,kill
	--localstatedir=/var/run
	DEFAULT_POSIX2_VERSION=200112
	alternative=199209
	--config-cache
"
# 64-bit time_t (year 2038) only where mintlib provides it
# (from Thorsten Otto's coreutils-9.7-build.sh)
if echo '#include <time.h>' | ${TARGET}-gcc -D_TIME_BITS=64 -E - | grep -q 'typedef __time64_t'; then
	:
else
	CONFIGURE_FLAGS="$CONFIGURE_FLAGS --disable-year2038"
fi
STACKSIZE="-Wl,-stack,256k"

create_config_cache()
{
cat <<EOF >config.cache
ac_cv_header_pthread_h=no
gl_have_pthread_h=no
EOF
	%rpmint_append_gnulib_cache
}

build_dir=`pwd`

#
# there are no libraries in this package, so we
# have to build for the target CPU only
#
%if "%{buildtype}" == "cross"
for CPU in 000
%else
for CPU in %{buildtype}
%endif
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}
	cd "$build_dir"

	create_config_cache

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	# GCC 13 with 68060 tuning at -O2 emits an invalid sub.l in dd.c (the
	# assembler rejects it; freemint/m68k-atari-mint-gcc#54): build that
	# one object at -O1, through a make target-specific variable added to
	# the generated Makefile (so the recursive makes see it too). The first
	# make reruns automake and config.status, so let that happen first.
	make Makefile
	printf '\nsrc/dd.o: CFLAGS += -O1\n' >> Makefile
	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# remove obsolete pkg config files for multilibs
	%rpmint_remove_pkg_configs

	mkdir -p %{buildroot}%{_rpmint_sysroot}/bin
	cd %{buildroot}%{_rpmint_sysroot}/bin
	for i in arch kill basename cat chgrp chmod chown cp date dd df echo \
	  false ln ls mkdir mknod mktemp mv pwd rm rmdir sleep sort stat \
	  stty sync touch true uname readlink md5sum
	do
	  rm -f $i
	  $LN_S ../%{_rpmint_target_prefix}/bin/$i $i
	done

	# don't supply chroot under MiNT
	cd ../%{_rpmint_target_prefix}/bin
	rm -f chroot

	# rename hostname so it don't conflict with the hostname rpm
	test ! -x hostname || mv hostname hostname.gnu
	
	# don't ship su; it's in shadow-utils
	rm -f su

	mkdir -p %{buildroot}%{_rpmint_sysroot}/etc/profile.d
	install -m 644 %{S:2} %{buildroot}%{_rpmint_sysroot}/etc/DIR_COLORS

	# the manual pages of the archive, for the programs in this package
	M=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/share/man/man1
	rm -rf $M && mkdir -p $M
	for f in $build_dir/man-ready/*.1; do
		p=${f##*/}; p=${p%.1}
		[ -e %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/bin/$p ] && install -m 644 $f $M/
	done

	# compress manpages
	%rpmint_gzip_docs
	rm -f %{buildroot}%{_rpmint_libdir}$multilibdir/charset.alias

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	cd "$build_dir"
	make clean >/dev/null
done


%install

%rpmint_cflags

%rpmint_strip_archives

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
%doc ABOUT-NLS AUTHORS COPYING ChangeLog NEWS README THANKS TODO
%config %{_isysroot}/etc/DIR_COLORS
%{_isysroot}/etc/profile.d
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share



%changelog
* Wed Dec 30 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- timeout doesn't warn about core dumps, which MiNT doesn't have

* Wed Dec 30 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- rm -i names the right kind of file and sees write protection
- cat file >> file ends with an error instead of filling the disk
- truncate, cp and dd can make a file longer
- touch, cp -p and install -p set odd seconds and times before 1980
- tee -p doesn't stop when the program behind it ends
- seq and printf understand hexadecimal numbers
- chown --from and chgrp --from work

* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- stty can change settings again, it refused all of them on MiNT

* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with openssl

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out
- cp -a no longer reports an error for each symbolic link

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- wc crashed with files larger than 256 KB, or smaller ones: its buffer was as
  large as its stack. All programs read 64 KB at once now, which also saves
  memory

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- With the manual pages (ls, cp, mv and 100 others)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Fix df, which crashed (patches/coreutils/coreutils-mint-mountlist.patch)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with openssl

* Sat Dec 19 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 9.7 with the patches of Thorsten Otto's coreutils-9.7-build.sh
  (crossmint downloads), including the sort fix for CVE-2025-5278
- Build dd.c at -O1 to avoid a GCC 13 m68k code generation bug

* Wed Apr 05 2023 Thorsten Otto <admin@tho-otto.de>
- Rewritten as RPMint spec file
- Update to version 8.32
- replaces sh-utils, textutils and fileutils

* Fri Jun 27 2003 Frank Naumann <fnaumann@freemint.de>
- special physmem detection for FreeMiNT/TOS; don't
  default to 64 MB memory

* Fri Sep 28 2001 Frank Naumann <fnaumann@freemint.de>
- added missing df tool
- compiled against MiNTLib 0.57.1

* Wed Sep 19 2001 Frank Naumann <fnaumann@freemint.de>
- recompiled against bugfixed MiNTLib without PATHMAX problems

* Mon Sep 17 2001 Frank Naumann <fnaumann@freemint.de>
- updated to 2.0.11

* Thu Sep 13 2001 Frank Naumann <fnaumann@freemint.de>
- updated to textutils 4.1

* Mon Nov 27 2000 Frank Naumann <fnaumann@freemint.de>
- rebuild against bugfixed MiNTLib 0.55 that solve wrong
  error code emulation (rm problems)

* Sun Jul 16 2000 Marc-Anton Kehr <m.kehr@ndh.net>
- rebuild against MiNTLib 0.55, this fixes some problems

* Mon Apr 10 2000 Guido Flohr <guido@freemint.de>
- upgrade to 2.0
- install sort and cat in /bin, not in/usr/bin
- built against MiNTLib 0.55.2
- work around a bug in MiNTLib 0.55.2 that defines unix to an empty string
- added credits

* Wed Aug 25 1999 Frank Naumann <fnaumann@cs.uni-magdeburg.de>
- compressed manpages
- correct Packager and Vendor

* Thu Aug 12 1999 Guido Flohr <guido@freemint.de>
- changed vendor to Sparemint

* Sun Jul 18 1999 Guido Flohr <guido@freemint.de>
- built against MiNTLib 0.52.3a
- increased stack size for sort from 10k to 64k, for wc from default
  to 64k
