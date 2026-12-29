%define pkgname mc

%rpmint_header

# optional: a few of the archive formats use perl or python scripts
%global __requires_exclude ^/usr/bin/(python3?|perl|env)$|^perl\\(

Summary:        Midnight Commander, a file manager with two panels
Name:           %{crossmint}%{pkgname}
Version:        4.8.33
Release:        4
License:        GPL-3.0-or-later
Group:          System/Base

Packager:       %{packager}
URL:            https://midnight-commander.org/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: http://ftp.midnight-commander.org/mc-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub
Source2: patches/mc/langinfo.h
Patch0: patches/mc/mc-mint.patch
Patch90: patches/mc/mc-mint-names.patch

%rpmint_essential
BuildRequires:  unzip
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses
BuildRequires:  %{crossmint}glib2-devel
Requires:       ncurses

%rpmint_build_arch

%description
Midnight Commander shows two folders side by side, to copy, move, view and
edit files with the function keys. It also opens archives like folders and
has an editor of its own, mcedit.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch90 -p1
# "compare directories" has two buffers of this size on the stack
sed -i 's/IO_BUFSIZE = 256 \* 1024/IO_BUFSIZE = 32 * 1024/' src/filemanager/ioblksize.h
grep -q 'IO_BUFSIZE = 32 ' src/filemanager/ioblksize.h
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
	--with-screen=ncurses
	--without-x
	--without-gpm-mouse
	--disable-vfs-sftp
	--disable-vfs-undelfs
	--disable-aspell
	--disable-background
	--disable-shared
	--enable-static
"
STACKSIZE="-Wl,-stack,256k"
mkdir -p compat; cp %{S:2} compat/langinfo.h
export CPPFLAGS="-I$PWD/compat -Dblksize_t=long" LIBS="-lcharset" ac_cv_search_stdscr="none required"
# configure writes the build machine's paths into mc's helpers, and asks its unzip
export ac_cv_path_ZIP=/usr/bin/zip ac_cv_path_UNZIP=/usr/bin/unzip ac_cv_path_PYTHON=/usr/bin/python3 ac_cv_path_RUBY=/usr/bin/ruby
sed -i 's@if $UNZIP -Z </dev/null@if true </dev/null@' configure
grep -q 'if true </dev/null' configure || exit 1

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

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	rm -rf %{buildroot}%{_rpmint_mandir}/{es,hu,it,pl,ru,sr}

	# compress manpages
	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	if test "%{buildtype}" != "$CPU"; then
		rm -f %{buildroot}%{_rpmint_bindir}/*
	fi
	%rpmint_make_bin_archive $CPU
	%endif

	make clean >/dev/null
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
%license COPYING
%doc AUTHORS NEWS README
%config(noreplace) %{_isysroot}/etc/mc
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/libexec/mc
%{_isysroot}%{_rpmint_target_prefix}/share/mc
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Open zip files again: the helper called unzip with a path of the build machine

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New package, mc 4.8.33 (the old SpareMiNT had 4.5)
