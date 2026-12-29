%define pkgname git

%rpmint_header

Summary:        Version control: track changes to files and share them
Name:           %{crossmint}%{pkgname}
Version:        2.56.1
Release:        7
License:        GPL-2.0-only
Group:          Development/Tools/Version Control

Packager:       %{packager}
URL:            https://git-scm.com/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://www.kernel.org/pub/software/scm/git/%{pkgname}-%{version}.tar.xz
Source1: https://www.kernel.org/pub/software/scm/git/%{pkgname}-manpages-%{version}.tar.xz
Patch0: patches/git/git-2.56-mint.patch
Patch90: patches/git/git-mint-names.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}curl
BuildRequires:  %{crossmint}openssl
BuildRequires:  %{crossmint}zlib
BuildRequires:  %{crossmint}libiconv
Requires:       openssh
Requires:       less

%rpmint_build_arch

%description
git keeps the history of a folder of files: what changed, when, by whom and
why. It copies whole projects with their history from servers such as GitHub
(over https and ssh) and sends your changes back.

Not included, because they need programs MiNT doesn't have: gitk and git gui
(Tcl/Tk), and git p4 (Python). gitweb, git svn and git send-email are left
out too, and so are the server programs for http and git:// (a server for
ssh works).

git 2.x is the last version for MiNT for now: git 3 needs Rust.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch90 -p1
# poll() on MiNT ignores a descriptor when more than reading and writing is
# asked for (docs/mint-gaps.md); POLLHUP is reported anyway
sed -i 's/events = POLLIN | POLLHUP;/events = POLLIN;/' run-command.c
! grep -q 'events = .*POLLHUP' run-command.c

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

cat > config.mak.base <<EOF
prefix = %{_rpmint_target_prefix}
gitexecdir = %{_rpmint_target_prefix}/libexec/git-core
sysconfdir = /etc
CC = %{_rpmint_target_gcc}
AR = %{_rpmint_target_ar}
HOST_CPU = m68k
DEFAULT_EDITOR = nano
DEFAULT_PAGER = less
SHELL_PATH = /bin/sh
COMPAT_CFLAGS += -DSA_RESTART=0 -D_BSD_SOURCE=1
NEEDS_MODE_TRANSLATION = YesPlease
NO_MMAP = YesPlease
NO_NSEC = YesPlease
NO_REGEX = YesPlease
NO_IPV6 = YesPlease
NO_PTHREADS = YesPlease
NO_UNIX_SOCKETS = YesPlease
NO_MEMMEM = YesPlease
NO_MKDTEMP = YesPlease
NO_LIBGEN_H = YesPlease
NO_D_TYPE_IN_DIRENT = YesPlease
NO_GETTEXT = YesPlease
NO_RUST = YesPlease
NO_PERL = YesPlease
NO_PYTHON = YesPlease
NO_TCLTK = YesPlease
NO_GITWEB = YesPlease
NO_EXPAT = YesPlease
NEEDS_LIBICONV = YesPlease
NEEDS_CRYPTO_WITH_SSL = YesPlease
HAVE_PATHS_H = YesPlease
HAVE_STRINGS_H = YesPlease
HAVE_GETDELIM = YesPlease
HAVE_DEV_TTY = YesPlease
FREAD_READS_DIRECTORIES = UnfortunatelyYes
NO_INSTALL_HARDLINKS = YesPlease
INSTALL_SYMLINKS = YesPlease
SKIP_DASHED_BUILT_INS = YesPlease
EOF
STACKSIZE="-Wl,-stack,512k"
# config.mak.uname would use the build machine's settings
UN="uname_S=FreeMiNT uname_M=m68k uname_O= uname_R= uname_P= uname_V="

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

	{
		cat config.mak.base
		echo "CFLAGS = $CPU_CFLAGS $COMMON_CFLAGS"
		echo "LDFLAGS = $CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s"
		echo "CURL_CFLAGS ="
		echo "CURL_LDFLAGS = $(pkg-config --static --libs libcurl)"
	} > config.mak
	make %{?_smp_mflags} V=1 $UN
	make V=1 $UN DESTDIR=%{buildroot}%{_rpmint_sysroot} install
	# every program is linked statically (3 to 6 MB each): leave out the
	# server side for http, git://, mail upload and very large repositories
	pushd %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
	rm -f libexec/git-core/git-{http-backend,daemon,imap-send} libexec/git-core/scalar bin/scalar bin/git-shell libexec/git-core/git-shell
	# an example hook, the only file that needs perl
	rm -f share/git-core/templates/hooks/fsmonitor-watchman.sample
	popd
	mkdir -p %{buildroot}%{_rpmint_mandir}
	tar -C %{buildroot}%{_rpmint_mandir} -xf %{S:1}
	# manuals of what is not in the package
	rm -f %{buildroot}%{_rpmint_mandir}/man1/{gitk,git-gui,git-citool,git-p4,git-svn,git-send-email,git-instaweb,gitweb,git-archimport,git-http-backend,git-daemon,git-imap-send,git-shell,scalar}.1 \
		%{buildroot}%{_rpmint_mandir}/man1/git-cvs*.1 \
		%{buildroot}%{_rpmint_mandir}/man5/gitweb.conf.5
	install -D -m 644 contrib/completion/git-completion.bash %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/share/bash-completion/completions/git

	# compress manpages
	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	make V=1 $UN clean >/dev/null
done


%install

%if "%{buildtype}" != "cross"
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}


%files
%defattr(-,root,root)
%license COPYING LGPL-2.1
%doc README.md
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/libexec/git-core
%{_isysroot}%{_rpmint_target_prefix}/share/git-core
%{_isysroot}%{_rpmint_target_prefix}/share/bash-completion
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Several jobs at once (submodules): the output of the jobs is read again
- git submodule: some messages were missing (git-sh-i18n--envsubst)
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with openssl

* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with curl

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with curl, libiconv

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with OpenSSL 3.5 and curl 8.24.0

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New spec, git 2.56.1 (the RPMint spec had 2.21.0)
- Manual pages from git's own archive, so asciidoc and xmlto aren't needed
- Without gitk, git gui, gitweb, git p4, git svn and git send-email

* Fri Apr 07 2023 Thorsten Otto <admin@tho-otto.de>
- RPMint spec file
