%define pkgname python3
%global python_version 3.11
%define         python_pkg_name python311

%rpmint_header

Summary:        Python Interpreter
Name:           %{crossmint}%{pkgname}
Version:        3.11.8
Release:        6
License:        Python-2.0
Group:          Development/Languages/Python

URL:            http://www.python.org/
Packager:       %{packager}

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0:        https://www.python.org/ftp/python/%{version}/Python-%{version}.tar.xz
Source1:        patches/automake/mintelf-config.sub
Source2:        patches/python3/python3-macros.python3
Source3:        patches/python3/Setup.local

Patch0:         patches/python3/python3-F00251-change-user-install-location.patch
Patch1:         patches/python3/python3-distutils-reproducible-compile.patch
Patch2:         patches/python3/python3-3.3.0b1-localpath.patch
Patch3:         patches/python3/python3-3.3.0b1-fix_date_time_compiler.patch
Patch4:         patches/python3/python3-3.3.0b1-test-posix_fadvise.patch
Patch5:         patches/python3/python3-subprocess-raise-timeout.patch
Patch6:         patches/python3/python3-bpo-31046_ensurepip_honours_prefix.patch
Patch7:         patches/python3/python3-no-skipif-doctests.patch
Patch8:         patches/python3/python3-skip-test_pyobject_freed_is_freed.patch
Patch9:         patches/python3/python3-fix_configure_rst.patch
Patch10:        patches/python3/python3-support-expat-CVE-2022-25236-patched.patch
Patch11:        patches/python3/python3-skip_if_buildbot-extend.patch
Patch12:        patches/python3/python3-CVE-2023-27043-email-parsing-errors.patch
Patch13:        patches/python3/python3-libexpat260.patch
Patch14:        patches/python3/python3-CVE-2023-6597-TempDir-cleaning-symlink.patch
Patch15:        patches/python3/python3-bsc1221260-test_asyncio-ResourceWarning.patch
Patch16:        patches/python3/python3-bluez-devel.patch
Patch17:        patches/python3/python3-Fix-shebangs.patch
Patch18:        patches/python3/python3-cross-config.patch
Patch19:        patches/python3/python3-mintnosharedmod.patch
Patch20:        patches/python3/python3-mintsetupdist.patch
Patch21:        patches/python3/python3-mint.patch
Patch22:        patches/python3/python3-gc-align.patch
Patch90: patches/python3/python3-mint-names.patch

%rpmint_essential
BuildRequires:  %{crossmint}bzip2-devel
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  pkgconfig
BuildRequires:  %{crossmint}gcc-c++
BuildRequires:  %{crossmint}gmp-devel
BuildRequires:  %{crossmint}lzma-devel
BuildRequires:  %{crossmint}bzip2
BuildRequires:  %{crossmint}expat
BuildRequires:  %{crossmint}zlib
BuildRequires:  %{crossmint}ncurses
BuildRequires:  %{crossmint}readline
BuildRequires:  %{crossmint}openssl
BuildRequires:  %{crossmint}sqlite3
BuildRequires:  %{crossmint}gdbm
Provides:       %{crossmint}%{python_pkg_name}-base = %{version}
Provides:       %{crossmint}%{python_pkg_name}-readline
Provides:       %{crossmint}%{python_pkg_name}-sqlite3
Provides:       %{crossmint}%{python_pkg_name}-curses
Provides:       %{crossmint}%{python_pkg_name}-dbm
Provides:       %{crossmint}python3 = %{python_version}
Provides:       %{crossmint}python3-base = %{python_version}
Provides:       %{crossmint}python3-readline = %{python_version}
Provides:       %{crossmint}python3-sqlite3 = %{python_version}

%rpmint_build_arch

%description
Python is a programming language that is easy to read and comes with a large
library: for text, dates, files, HTTPS, SQLite databases and much more.

Not possible on MiNT: threads (the threading module and everything that needs
it, such as http.server), and modules written in C that are installed later.

%package devel
Summary:        Python as a library for C programs
Requires:       python3 = %{version}
Group:          Development/Languages/Python

%description devel
The header files and the library to use Python inside a program of your own.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n Python-%{version}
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
%patch22 -p1
%patch90 -p1
# poll() on MiNT ignores a descriptor when more than reading and writing is
# asked for (docs/mint-gaps.md); errors are reported anyway
sed -i '/pollfd.events |= POLLERR;/d' Modules/socketmodule.c
! grep -q 'events |= POLLERR' Modules/socketmodule.c

# drop Autoconf version requirement
sed -i 's/^AC_PREREQ/dnl AC_PREREQ/' configure.ac

autoreconf -fiv
rm -f config.sub
cp %{S:1} config.sub

# prevent make from trying to rebuild asdl stuff, which requires existing
# python installation
touch Parser/asdl* Python/Python-ast.c Include/Python-ast.h

# drop in-tree libffi and expat
rm -rf Modules/_ctypes/libffi* Modules/_ctypes/darwin
# Cannot remove it because of gh#python/cpython#92875
# rm -rf Modules/expat

# drop duplicate README from site-packages
rm -f Lib/site-packages/README.txt

# Don't fail on warnings when building documentation
sed -i -e '/^SPHINXERRORHANDLING/s/-W//' Doc/Makefile

cp %{S:3} Modules/Setup.local

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

# the build uses a Python of the same version for this computer
if [ ! -x hostpython/inst/bin/python3 ]; then
	mkdir hostpython
	tar xf %{S:0} -C hostpython --strip-components=1
	(cd hostpython
	unset CFLAGS LDFLAGS LIBS PKG_CONFIG_LIBDIR PKG_CONFIG_PATH
	./configure --prefix=$PWD/inst --without-ensurepip
	make %{?_smp_mflags}
	make install) > hostpython.log 2>&1 || { tail -30 hostpython.log; exit 1; }
fi
export PATH=$PWD/hostpython/inst/bin:$PATH

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--build=`./config.guess`
	--with-platlibdir=lib
	--docdir=%{_rpmint_target_prefix}/share/doc/packages/python
	--disable-ipv6
	--disable-shared --enable-static
	--enable-unicode=ucs4
	--with-system-expat
	--without-thread
	--without-ensurepip
	--with-build-python=python3
	--config-cache
"
COMMON_CFLAGS+=" -fwrapv -DOPENSSL_LOAD_CONF"
STACKSIZE="-Wl,-stack,512k"

CPU_ARCHNAME_000=-000
CPU_ARCHNAME_020=-020
CPU_ARCHNAME_v4e=-v4e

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
	eval archname=\${CPU_ARCHNAME_$CPU}

cat << EOF > config.cache
ac_cv_file__dev_ptmx=no
ac_cv_file__dev_ptc=no
ac_cv_lib_intl_textdomain=yes
ac_cv_func_pthread_condattr_setclock=no
ac_cv_have_pthread_t=no
ac_cv_func_pthread_kill=no
ac_cv_func_pthread_sigmask=no
ac_cv_header_pthread_h=no
EOF

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS $STACKSIZE -s" \
	AR="%{_rpmint_target_ar}" \
	RANLIB="%{_rpmint_target_ranlib}" \
	STRIP="%{_rpmint_target_strip}" \
	PYTHON_FOR_BUILD=python3 \
	LIBS=-liconv \
	sh ./configure ${CONFIGURE_FLAGS}

	make %{?_smp_mflags}
	buildroot="%{buildroot}%{_rpmint_sysroot}"
	make DESTDIR="${buildroot}" TARGET=${TARGET} SYSROOT=%{_rpmint_sysroot} install

	# RPM macros
	mkdir -p ${buildroot}/etc/rpm
	install -m 644 %{S:2} ${buildroot}/etc/rpm/macros.python3

	# scripts
	rm -f ${buildroot}%{_rpmint_target_prefix}/bin/pydoc3*
	install -m 755 Tools/scripts/pydoc3 ${buildroot}%{_rpmint_target_prefix}/bin/pydoc%{python_version}
	ln -s pydoc%{python_version} ${buildroot}%{_rpmint_target_prefix}/bin/pydoc3
	install -m 755 Tools/scripts/2to3 ${buildroot}%{_rpmint_target_prefix}/bin/2to3-%{python_version}
	install -m 755 Tools/scripts/pyvenv ${buildroot}%{_rpmint_target_prefix}/bin/pyvenv-%{python_version} || :

	make clean > /dev/null

	rm -f %{buildroot}%{_rpmint_libdir}$multilibdir/charset.alias	
	rm -f %{buildroot}%{_rpmint_bindir}/*-config

	# not usable here (no Tk, no pip without threads), or only for developers of
	# Python itself; and the second and third set of compiled files
	(cd ${buildroot}%{_rpmint_target_prefix}/lib/python%{python_version}
	rm -rf test idlelib tkinter turtledemo turtle.py ensurepip lib2to3/tests */test */tests config-*
	find . -name '*.opt-[12].pyc' -delete)

	# compress manpages
	%rpmint_gzip_docs
	# remove obsolete pkg config files
	%rpmint_remove_pkg_configs

	chmod u+w %{buildroot}%{_rpmint_libdir}/*.a
	rm -f %{buildroot}%{_rpmint_libdir}/pkgconfig/*-embed.pc
	if test "$multilibdir" != ""; then
		mkdir -p %{buildroot}%{_rpmint_libdir}$multilibdir
		mv %{buildroot}%{_rpmint_libdir}/*.a %{buildroot}%{_rpmint_libdir}$multilibdir
	fi
	
	# remove hard links and replace them with symlinks
	# keeping python2.7 the default
	for dir in bin include lib ; do
	    rm -f ${buildroot}%{_rpmint_target_prefix}/$dir/python
	done
	rm -f ${buildroot}%{_rpmint_target_prefix}/lib/pkgconfig/python.pc

	# remove wrapper scripts for packages not built
	rm -f ${buildroot}%{_rpmint_target_prefix}/bin/idle*

	# the directory for modules must exist; getpath.c depends on it
	mkdir -p ${buildroot}%{_rpmint_target_prefix}/lib/python%{python_version}/lib-dynload
	
	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif
done

%install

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
%license LICENSE
%doc README.rst
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/lib/python%{python_version}
%{_isysroot}%{_rpmint_target_prefix}/share/man/*/*

%files devel
%defattr(-,root,root)
%{_isysroot}/etc/rpm/macros.python3
%{_isysroot}%{_rpmint_target_prefix}/include/python%{python_version}
%if "%{buildtype}" == "000"
%{_isysroot}%{_rpmint_target_prefix}/lib/*.a
%else
%{_isysroot}%{_rpmint_target_prefix}/lib/*/*.a
%endif
%{_isysroot}%{_rpmint_target_prefix}/lib/pkgconfig/*.pc
%if "%{buildtype}" == "cross"
%{_rpmint_cross_pkgconfigdir}
%endif


%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- A connection with a time limit no longer waits until the limit
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with openssl

* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with readline 8.3-2: input could end at once at the first prompt

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Fix a crash at the start: the garbage collector needs addresses that are a
  multiple of 4
- Build in ssl, hashlib, sqlite3, lzma, gdbm, asyncio, the fast decimal and cmath
- Leave out the test suite, idle, tkinter, ensurepip and the documentation's
  source text

* Mon Apr 15 2024 Thorsten Otto <admin@tho-otto.de>
- Update to version 3.11.8

* Mon Apr 10 2023 Thorsten Otto <admin@tho-otto.de>
- Rewritten as RPMint spec file
- Update to version 3.6.4

* Tue Sep 14 2004 Mark Duckworth <mduckworth@atari-source.com>
- Updated to the latest version

* Mon Aug 30 2004 Mark Duckworth <mduckworth@atari-source.com>
- Built against latest gemlib
- Fixed stacksize issues
- Fixed lack of stripped binary

* Sat Mar 20 2004 Mark Duckworth <mduckworth@atari-source.com>
- Changed packager due to new maintainer
- gdbm, zlib and sockets all work fine as far as I can tell.
- Bittorrent client tested works (curses one fails, headless works)

* Tue Sep 19 2000 John Blakeley <johnnie@ligotage.demon.co.uk>
- 1st release for Sparemint.
- Removed gdbm and zlib support until such time as I can get
  them to work with Python. These two modules, plus the socket module
	fail, although sockets only fail because of MiNTNet's limitations.
- Removed the tkinter package, as it doesn't really make sense for MiNT.

* Thu Sep 14 2000 John Blakeley <johnnie@ligotage.demon.co.uk>
- 1st built for Sparemint
