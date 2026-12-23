%define pkgname e2fsprogs
# FreeMiNT's version (branch mint-1.47), maintained by Miro Kropacek: 1.47.4
# with disk access through libIO
%define commit 56a474b9f283cbd4590b3a4a7360a7d6223fc42d
%define libio 7a832b08ed76423dba212c9abc1acb449c4af19f

%rpmint_header

Summary:        Tools to create, check and repair ext2 file systems
Name:           %{crossmint}%{pkgname}
Version:        1.47.4
Release:        3
License:        GPL-2.0-only AND LGPL-2.0-only AND BSD-3-Clause AND MIT
Group:          System/Filesystems

Packager:       %{packager}
URL:            https://github.com/freemint/e2fsprogs

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/freemint/e2fsprogs/archive/%{commit}/e2fsprogs-%{commit}.tar.gz
Source1: patches/automake/mintelf-config.sub
Source2: https://github.com/freemint/libIO/archive/%{libio}/libIO-%{libio}.tar.gz

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
The programs for ext2 file systems, such as SpareMiNT's root partition:
mke2fs creates one, e2fsck checks and repairs it, tune2fs changes its
settings, dumpe2fs and debugfs look inside, resize2fs changes its size.

This is FreeMiNT's version, which reaches the disks through XHDI.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{commit}
rmdir lib/ext2fs/libIO 2>/dev/null || :
tar xf %{S:2}
mv libIO-%{libio} lib/ext2fs/libIO
cp %{S:1} config/config.sub

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--sbindir=/sbin
	--mandir=%{_rpmint_target_prefix}/share/man
	--disable-nls
	--without-pthread
	--disable-tls
	--without-libarchive
	--disable-fuse2fs
	--disable-uuidd
	--with-udev-rules-dir=no
	--with-crond-dir=no
	--with-systemd-unit-dir=no
"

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
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS -s" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# programs only: no library is needed by another package so far
	pushd %{buildroot}%{_rpmint_sysroot}
	rm -rf usr/lib usr/include usr/share/info usr/share/ss usr/share/et
	rm -f usr/bin/compile_et usr/bin/mk_cmds usr/share/man/man1/compile_et.1* usr/share/man/man1/mk_cmds.1*
	rm -rf usr/share/man/man3
	# one file for each program, the other names as links
	ln -sf tune2fs sbin/e2label
	ln -sf tune2fs sbin/findfs
	ln -sf dumpe2fs sbin/e2mmpstatus
	for fs in ext2 ext3 ext4; do
		ln -sf mke2fs sbin/mkfs.$fs
		ln -sf e2fsck sbin/fsck.$fs
		ln -sf mke2fs.8 usr/share/man/man8/mkfs.$fs.8
		ln -sf e2fsck.8 usr/share/man/man8/fsck.$fs.8
	done
	ln -sf tune2fs.8 usr/share/man/man8/e2label.8
	ln -sf ext2.5 usr/share/man/man5/ext3.5
	ln -sf ext2.5 usr/share/man/man5/ext4.5
	[ -f usr/share/man/man5/ext2.5 ] || exit 1
	popd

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
%license NOTICE
%doc README
%config(noreplace) %{_isysroot}/etc/*.conf
%{_isysroot}/sbin/*
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack for the programs (256 KB)

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, FreeMiNT's e2fsprogs 1.47.4 (SpareMiNT had 1.27)
