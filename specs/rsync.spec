%define pkgname rsync

%rpmint_header

Summary:        Fast file copying and synchronizing, locally or over a network
Name:           %{crossmint}%{pkgname}
Version:        3.5.2
Release:        5
License:        GPL-3.0-or-later
Group:          Productivity/Networking/Other

Packager:       %{packager}
URL:            https://rsync.samba.org/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://download.samba.org/pub/rsync/src/%{pkgname}-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/rsync/rsync-no-openat.patch
Patch1: patches/rsync/rsync-waitpid.patch
Patch90: patches/rsync/rsync-mint-names.patch

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
rsync copies files and folders and keeps two copies the same, on one
machine or over a network (usually through ssh). It only sends the parts
of files that changed, so repeated copies and backups are fast.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch1 -p1
%patch90 -p1
cp %{S:1} config.sub

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-openssl
	--disable-xxhash
	--disable-zstd
	--disable-lz4
	--disable-idn
	--with-included-popt=yes
	--with-included-zlib=yes
"
STACKSIZE="-Wl,-stack,64k"

# mintlib's nanosleep() can wait forever when a signal ends it early: rsync hung
# at the end of a copy over ssh, about once in 15 times. With usleep() it doesn't.
export ac_cv_func_nanosleep=no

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
%doc NEWS.md README.md tech_report.tex
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Fix copies over ssh that sometimes never ended (nanosleep in mintlib)

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack for the programs (256 KB)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, rsync 3.5.2 (SpareMiNT had 2.5.4)
