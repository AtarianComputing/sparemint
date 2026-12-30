%define pkgname bash

%define baseversion 5.3
%define patchlevel .20

%rpmint_header

Summary:        The GNU Bourne-Again Shell
Name:           %{crossmint}%{pkgname}
Version:        %{baseversion}%{patchlevel}
Release:        1
License:        GPL-3.0-or-later
Group:          System/Shells

URL:            http://www.gnu.org/software/bash/bash.html
Packager:       %{packager}

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc
BuildRoot:      %{_tmppath}/%{name}-root

Source0:        https://ftp.gnu.org/gnu/%{pkgname}/%{pkgname}-%{baseversion}.tar.gz
Source1:        patches/automake/mintelf-config.sub
Source2:        patches/bash/bash-dot.bashrc
Source3:        patches/bash/bash-dot.profile

Patch0:         patches/bash/bash-5.3-patches/bash53-001
Patch1:         patches/bash/bash-5.3-patches/bash53-002
Patch2:         patches/bash/bash-5.3-patches/bash53-003
Patch3:         patches/bash/bash-5.3-patches/bash53-004
Patch4:         patches/bash/bash-5.3-patches/bash53-005
Patch5:         patches/bash/bash-5.3-patches/bash53-006
Patch6:         patches/bash/bash-5.3-patches/bash53-007
Patch7:         patches/bash/bash-5.3-patches/bash53-008
Patch8:         patches/bash/bash-5.3-patches/bash53-009
Patch9:         patches/bash/bash-5.3-patches/bash53-010
Patch10:        patches/bash/bash-5.3-patches/bash53-011
Patch11:        patches/bash/bash-5.3-patches/bash53-012
Patch12:        patches/bash/bash-5.3-patches/bash53-013
Patch13:        patches/bash/bash-5.3-patches/bash53-014
Patch14:        patches/bash/bash-5.3-patches/bash53-015
Patch15:        patches/bash/bash-5.3-patches/bash53-016
Patch16:        patches/bash/bash-5.3-patches/bash53-017
Patch17:        patches/bash/bash-5.3-patches/bash53-018
Patch18:        patches/bash/bash-5.3-patches/bash53-019
Patch19:        patches/bash/bash-5.3-patches/bash53-020
Patch20:        patches/bash/bash-5.3-mint.patch
# SpareMiNT: system rc files and paths as in bash 4.4
Patch21:        patches/bash/bash-5.3-config.patch
Patch22:        patches/bash/bash-5.3-read-timeout.patch

%rpmint_essential
BuildRequires:  %{crossmint}readline
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  make
BuildRequires:  bison
BuildRequires:  %{crossmint}ncurses

%rpmint_build_arch

%description
Bash is an sh-compatible command interpreter that executes commands
read from standard input or from a file.  Bash incorporates useful
features from the Korn and C shells (ksh and csh).  Bash is intended to
be a conformant implementation of the IEEE Posix Shell and Tools
specification (IEEE Working Group 1003.2).

Note: /bin/sh is now a bash compiled
with minimal configuration (ie. no line editing features)

%package doc
Group         : Documentation
Summary       : Documentation for the GNU Bourne Again shell (bash).

%description doc
This is a separate documentation package for the GNU Bourne
Again shell.


%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{baseversion}
%patch -P 0 -p0
%patch -P 1 -p0
%patch -P 2 -p0
%patch -P 3 -p0
%patch -P 4 -p0
%patch -P 5 -p0
%patch -P 6 -p0
%patch -P 7 -p0
%patch -P 8 -p0
%patch -P 9 -p0
%patch -P 10 -p0
%patch -P 11 -p0
%patch -P 12 -p0
%patch -P 13 -p0
%patch -P 14 -p0
%patch -P 15 -p0
%patch -P 16 -p0
%patch -P 17 -p0
%patch -P 18 -p0
%patch -P 19 -p0
%patch -P 20 -p1
%patch -P 21 -p1
%patch -P 22 -p1

autoconf
rm -rf autom4te.cache config.h.in.orig

rm -f support/config.sub
cp %{S:1} support/config.sub


%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

COMMON_CFLAGS+=" -DIMPORT_FUNCTIONS_DEF=0"
# readline declares PC, BC and UP without extern, as libtinfo does: GCC 10+
# (-fno-common) rejects the duplicates
COMMON_CFLAGS+=" -fcommon"
STACKSIZE="-Wl,-stack,256k"

# mintlib's allocator: bash 4.4 wasted a lot of memory with it, 5.3 doesn't.
# configure of libunistring: 452 seconds and 3.1 MB, with bash's own 499
# seconds and 5.9 MB
SYSMALLOC="--without-gnu-malloc --without-bash-malloc"
READLINE="--with-installed-readline"

COMMON_CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
	--with-curses
	--with-afs
	$SYSMALLOC
	$READLINE
	--enable-separate-helpfiles=%{_rpmint_target_prefix}/share/%{pkgname}/helpfiles
	--disable-strict-posix-default
	--config-cache
"

CONFIGURE_FLAGS="$COMMON_CONFIGURE_FLAGS
	--enable-job-control
	--enable-alias
	--enable-readline
	--enable-history
	--enable-bang-history
	--enable-directory-stack
	--enable-process-substitution
	--enable-prompt-string-decoding
	--enable-select
	--enable-help-builtin
	--enable-array-variables
	--enable-brace-expansion
	--enable-command-timing
	--enable-disabled-builtins
"

# /bin/sh. With job control: the code for shells without it has a bug, the
# first command in ( ) can get the exit status of an earlier ( ):
#   if (exit 1); then :; fi; (true && echo ok) || echo wrong
MINSH_CONFIGURE_FLAGS="$COMMON_CONFIGURE_FLAGS
	--enable-minimal-config
	--enable-job-control
	--enable-arith-for-command
	--disable-readline
	--without-installed-readline
	--disable-history
	--enable-array-variables
	--enable-brace-expansion
	--enable-casemod-attributes
	--enable-casemod-expansion
	--enable-cond-command
	--enable-cond-regexp
	--enable-directory-stack
	--enable-dparen-arithmetic
	--enable-extended-glob
"

# set to true if /bin/sh should be a minimal shell
minsh=true


create_config_cache()
{
cat <<EOF >config.cache
ac_cv_header_pthread_h=no
gl_have_pthread_h=no
ac_cv_func_chown_works=yes
ac_cv_func_strcoll_works=yes
ac_cv_func_working_mktime=yes
bash_cv_func_sigsetjmp=present
bash_cv_getcwd_malloc=yes
bash_cv_job_control_missing=present
bash_cv_sys_named_pipes=present
bash_cv_sys_siglist=yes
bash_cv_under_sys_siglist=yes
bash_cv_unusable_rtsigs=no
bash_cv_wcontinued_broken=yes
bash_cv_wexitstatus_offset=8
gt_cv_int_divbyzero_sigfpe=yes
EOF
	%rpmint_append_gnulib_cache
}


disable_iconv()
{
	# even if we have iconv, we don't want to use it,
	# because mintlib does not support locales, and it
	# just bloats the binary
	sed -i 's/^D\["HAVE_ICONV"\]="[ ]*[01]"$/D\["HAVE_ICONV="\]=" 0"/
s/^S\["LIBICONV"\]="\([^"]*\)"$/S\["LIBICONV"\]=""/
s/^S\["LTLIBICONV"\]="\([^"]*\)"$/S\["LTLIBICONV"\]=""/' config.status
	./config.status
}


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
	create_config_cache
	
	build_dir=`pwd`

	if $minsh; then
		CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
		LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE}" \
		"./configure" ${MINSH_CONFIGURE_FLAGS} \
		--libdir='${exec_prefix}/lib'$multilibdir \
		--libexecdir='${exec_prefix}/libexec/bash'$multilibexecdir
		: hack_lto_cflags
		disable_iconv

		make %{?_smp_mflags} Program=sh sh
		make clean
	fi

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE}" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir \
	--libexecdir='${exec_prefix}/libexec/bash'$multilibexecdir

	sed -i 's/^install:.*/install:/' examples/loadables/Makefile
	disable_iconv

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# compress manpages
	%rpmint_gzip_docs
	# remove obsolete pkg config files
	%rpmint_remove_pkg_configs
	rm -f %{buildroot}%{_rpmint_libdir}$multilibdir/charset.alias

	# If /bin/sh is not the POSIX compatible shell command itself, it must be a hard or symbolic link to the
	# real shell command.
	mkdir -p %{buildroot}%{_rpmint_sysroot}/bin

	mv %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/bin/bash %{buildroot}%{_rpmint_sysroot}/bin
	
	if $minsh; then
		cd %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/bin
		install ${build_dir}/sh %{buildroot}%{_rpmint_sysroot}/bin/sh
		rm -fv sh
		$LN_S ../../bin/sh sh
	else
		cd %{buildroot}%{_rpmint_sysroot}/bin
		rm -fv sh
		$LN_S bash sh
		cd %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/bin
		rm -fv sh
		$LN_S ../../bin/bash sh
	fi
	cd %{buildroot}%{_rpmint_sysroot}/bin
	rm -fv rbash
	$LN_S bash rbash
	cd %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/bin
	rm -fv rbash
	$LN_S ../../bin/bash rbash

	cd "$build_dir"
	make clean >/dev/null

	rm -f %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/lib$multilibdir/charset.alias	

	mkdir -p %{buildroot}%{_rpmint_sysroot}/etc/skel
	install -m 644 %{S:2}   %{buildroot}%{_rpmint_sysroot}/etc/skel/.bashrc
	install -m 644 %{S:3}   %{buildroot}%{_rpmint_sysroot}/etc/skel/.profile
	touch -t 199605181720.50 %{buildroot}%{_rpmint_sysroot}/etc/skel/.bash_history
	chmod 600 %{buildroot}%{_rpmint_sysroot}/etc/skel/.bash_history
	chmod 755 %{buildroot}%{_rpmint_bindir}/bashbug
    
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
%rpmint_install_info %{pkgname}
%if "%{buildtype}" != "cross"
if [ ! -f /etc/shells ]; then
        echo "/bin/sh" > /etc/shells
        echo "/bin/bash" >> /etc/shells
        echo "/bin/rbash" >> /etc/shells
else
        if ! grep '^/bin/bash$' /etc/shells > /dev/null; then
                echo "/bin/bash" >> /etc/shells
                echo "/bin/rbash" >> /etc/shells
		chmod 644 /etc/shells
        fi
fi
%endif

%preun
%rpmint_uninstall_info %{pkgname}
%if "%{buildtype}" != "cross"
if [ "$1" = 0 ]; then
        grep -v '^/bin/bash$' /etc/shells | grep -v '^/bin/rbash' > /etc/shells.new
        mv /etc/shells.new /etc/shells
	chmod 644 /etc/shells
fi
%endif

%files
%defattr(-,root,root)
%license COPYING
%doc ABOUT-NLS AUTHORS CHANGES COMPAT NEWS NOTES POSIX RBASH README Y2K
%doc doc/FAQ doc/INTRO doc/article.ms
%config %{_isysroot}/etc/skel/.bashrc
%config %{_isysroot}/etc/skel/.profile
%config %{_isysroot}/etc/skel/.bash_history
%{_isysroot}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man1/*
%{_isysroot}%{_rpmint_target_prefix}/share/info/*
%{_isysroot}%{_rpmint_target_prefix}/share/%{pkgname}/*


%files doc
%defattr(-,root,root)
%doc doc/*.ps doc/*.0 doc/*.html doc/article.txt
%doc examples


%changelog
* Wed Dec 30 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- bash 5.3 with the official patches 1 to 20. bash 4.4 is in the package bash44, as /bin/bash44
- The MiNT patch comes from 4.4; the endless loop after a background job is solved upstream now

* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Official patch 23 was missing: Ctrl-C while a file is being sourced no longer ends the shell

* Sat Dec 26 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Uses its own memory allocator: much less memory, long scripts are up to three times faster

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- [ -x FILE ] is no longer true for every file when you are root (mintlib)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- /bin/sh with job control: without it, the first command in ( ) could get the exit status of an earlier subshell, and make stopped

* Mon Dec 21 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild: register the info pages (install-info)

* Sun Dec 20 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Cap CHILD_MAX at 8192: MiNT reports it as unlimited, and bash looped
  forever in bgp_resize() after reaping a background job

* Sat Dec 19 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Build with -fcommon, so bash links with the ncurses 6.4 libtinfo

* Tue Apr 04 2023 Thorsten Otto <admin@tho-otto.de>
- Rewritten as RPMint spec file
- Update to version 4.4.23

* Mon Jan 26 2004 Mark Duckworth <mduckworth@atari-source.com>
- Originally packaged by Guido Flohr
- Rebuilt against latest mintlib, no other changes whatsoever
- incremented release

* Wed Apr 03 2002 Frank Naumann <fnaumann@freemint.de>
- recompiled against newest MiNTLib from CVS

* Tue Mar 05 2002 Frank Naumann <fnaumann@freemint.de>
- updated to 2.05a

* Thu Sep 27 2001 Frank Naumann <fnaumann@freemint.de>
- removed /etc/bashrc and /etc/profile, belongs to new base
  package

* Mon Sep 17 2001 Frank Naumann <fnaumann@freemint.de>
- fixed new bug in read builtin method

* Thu Sep 13 2001 Frank Naumann <fnaumann@freemint.de>
- updated to 2.05

* Fri Nov 24 2000 Frank Naumann <fnaumann@freemint.de>
- rebuild against new MiNTLib 0.55

* Sun Aug 22 1999 Guido Flohr <guido@freemint.de> 
- Job control works now.
- Fixed the reason for the ugly termios hack.
- Don't compile with mbaserel, which will go into separate bash-mbaserel.

* Sat Jul 31 1999 Guido Flohr <guido@freemint.de> 
- Updated German translations.
- Built against shared-text library (-mbaserel).
- Included Y2k in docs.
- Gzipped manpages.
