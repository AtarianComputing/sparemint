%define pkgname sqlite3

%rpmint_header

Summary:        Embeddable SQL Database Engine
Name:           %{crossmint}%{pkgname}
Version:        3.55.0
Release:        4
License:        Public-Domain
Group:          Productivity/Databases/Servers

Packager:       %{packager}
URL:            https://www.sqlite.org/
VCS:            https://github.com/sqlite/sqlite

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root


Source0: https://github.com/sqlite/sqlite/archive/refs/tags/version-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub

Patch0: patches/sqlite3/sqlite3-mint.patch

%rpmint_essential
BuildRequires:  autoconf
BuildRequires:  libtool
BuildRequires:  pkgconfig
BuildRequires:  make
BuildRequires:  %{crossmint}zlib-devel >= 1.2.15
Provides:       %{crossmint}sqlite3-devel = %{version}

%rpmint_build_arch

%description
SQLite is a C library that implements an embeddable SQL database
engine. Programs that link with the SQLite library can have SQL
database access without running a separate RDBMS process.

SQLite is not a client library used to connect to a big database
server. SQLite is a server and the SQLite library reads and writes
directly to and from the database files on disk.

SQLite can be used via the sqlite command line tool or via any
application that supports the Qt database plug-ins.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n sqlite-version-%{version}
%patch0 -p1


cp %{S:1} autosetup/autosetup-config.sub
# there are no shared libraries, and gcc refuses the option
sed -i 's/^\(define SH[A-Z]*_CFLAGS\) -fPIC/\1 {}/' autosetup/cc-shared.tcl

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--disable-shared
	--enable-static
	--enable-fts3
	--enable-fts4
	--enable-fts5
	--enable-update-limit
	--disable-amalgamation
	--disable-load-extension
	--disable-threadsafe
	--disable-largefile
	--disable-tcl
"

for CPU in ${ALL_CPUS}; do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	CXXFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	"./configure" ${CONFIGURE_FLAGS} \
		--with-readline-ldflags='-lreadline -lncurses' \
		--with-readline-cflags="-I%{_rpmint_sysroot}/usr/include/readline" \
		--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR="%{buildroot}%{_rpmint_sysroot}" install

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
%license LICENSE.md
%doc README* VERSION
%{_isysroot}%{_rpmint_target_prefix}/include
%{_isysroot}%{_rpmint_target_prefix}/lib
%{_isysroot}%{_rpmint_target_prefix}/bin
%{_isysroot}%{_rpmint_target_prefix}/share
%if "%{buildtype}" == "cross"
%{_rpmint_cross_pkgconfigdir}
%endif



%changelog
* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with readline 8.3-2: input could end at once at the first prompt

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack for the programs (256 KB)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 3.55.0 (was 3.44.2)

* Mon Dec 04 2023 Thorsten Otto <admin@tho-otto.de>
- RPMint spec file for version 3.44.2
