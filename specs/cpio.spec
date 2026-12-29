%define pkgname cpio

%rpmint_header

Summary:        A Backup and Archiving Utility
%if "%{buildtype}" == "cross"
Name:           cross-mint-%{pkgname}
%else
Name:           %{pkgname}
%endif
Version:        2.15
Release:        4
License:        GPL-3.0-only
Group:          Productivity/Archiving/Backup

URL:            https://www.gnu.org/software/cpio/cpio.html
Packager:       Thorsten Otto <admin@tho-otto.de>

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc
BuildRoot:      %{_tmppath}/%{name}-root

Source0:        https://ftp.gnu.org/gnu/cpio/cpio-%{version}.tar.bz2
Source1:        patches/automake/mintelf-config.sub
Patch0: patches/cpio/cpio-2.15-mint.patch
Patch90: patches/cpio/cpio-mint-names.patch
Patch91: patches/cpio/cpio-mint-times.patch


#PATCH-FIX-UPSTREAM cpio-2.12 cpio-open_nonblock.patch bnc#94449,
#https://savannah.gnu.org/patch/?9263 -- open device with O_NONBLOCK option
# make possible to have device nodes with major number > 127
# Red Hat Bugzilla #450109
#PATCH-FIX-UPSTREAM cpio-2.10-close_files_after_copy.patch

%rpmint_essential
BuildRequires:  autoconf
BuildRequires:  automake
Recommends:     rmt

%rpmint_build_arch

%description
GNU cpio is a program to manage archives of files. Cpio copies files
into or out of a cpio or tar archive. An archive is a file that contains
other files plus information about them, such as their pathname, owner,
time stamps, and access permissions. The archive can be another file on
the disk, a magnetic tape, or a pipe.

%prep
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch90 -p1
%patch91 -p1
# MiNT can't set the time of a symbolic link: not worth a message
sed -i 's/atflag) < 0 \&\& errno != EROFS)/atflag) < 0 \&\& errno != EROFS\n      \&\& !(atflag \&\& errno == ENOSYS))/' src/util.c

cp %{S:1} build-aux/config.sub

%build

create_config_cache()
{
cat <<EOF >config.cache
EOF
	%rpmint_append_gnulib_cache
}


%rpmint_cflags

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--disable-shared
	--libexecdir=%{_rpmint_target_prefix}/lib \
	--disable-nls \
	--with-rmt=/usr/bin/rmt \
	--sbindir=/sbin
"
STACKSIZE="-Wl,-stack,256k"

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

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
	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS -fcommon" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS -s ${STACKSIZE}" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir || exit 1

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# compress manpages
	%rpmint_gzip_docs
	# remove obsolete pkg config files
	%rpmint_remove_pkg_configs
	rm -f %{buildroot}%{_rpmint_libdir}$multilibdir/charset.alias

	# according to FHS 3.0, cpio must be in /bin
	%if "%{buildtype}" != "cross"
	%rpmint_make_bin_archive $CPU
	mkdir -p %{buildroot}/bin
	rm -f %{buildroot}/bin/cpio
	ln %{buildroot}%{_rpmint_target_prefix}/bin/cpio %{buildroot}/bin
	%else
	mkdir -p %{buildroot}%{_rpmint_sysroot}/bin
	rm -f %{buildroot}%{_rpmint_sysroot}/bin/cpio
	ln %{buildroot}%{_rpmint_bindir}/cpio %{buildroot}%{_rpmint_sysroot}/bin
	%endif

	make distclean
done

%install

%if "%{buildtype}" != "cross"
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%post
%rpmint_install_info %{pkgname}

%preun
%rpmint_uninstall_info %{pkgname}

%files
%defattr(-,root,root)
%license COPYING
%doc NEWS ChangeLog
%if "%{buildtype}" == "cross"
%{_rpmint_sysroot}/bin/cpio
%{_rpmint_bindir}/cpio
%{_rpmint_datadir}
%else
/bin/cpio
%{_rpmint_target_prefix}/bin
%{_rpmint_target_prefix}/share
%endif


%changelog
* Wed Dec 30 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Files keep their exact time: odd seconds and times before 1980

* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Update to 2.15 (was 2.13)

* Mon Dec 21 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild: register the info pages (install-info)

* Sat Dec 19 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Build with -fcommon: cpio 2.13 defines program_name twice, which GCC 10+ rejects

* Fri Mar 03 2023 Thorsten Otto <admin@tho-otto.de>
- Update to version 2.13

* Tue Sep 22 2020 Thorsten Otto <admin@tho-otto.de>
- RPMint spec file
- Update to version 2.12

* Wed Aug 25 1999 Frank Naumann <fnaumann@cs.uni-magdeburg.de>
- compressed manpages
- correct Packager and Vendor
