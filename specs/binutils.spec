%define pkgname binutils
# the commit our cross toolchain is built from (toolchain-sources.txt on the site)
%define commit d60f917679fd2acdd0de0baed39801a79dabf5a7

%rpmint_header

Summary:        GNU assembler, linker and other binary tools
Name:           %{pkgname}
Version:        2.42
Release:        3
License:        GPL-3.0-or-later
Group:          Development/Tools/Building
URL:            https://github.com/freemint/m68k-atari-mint-binutils-gdb

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/freemint/m68k-atari-mint-binutils-gdb/archive/%{commit}.tar.gz#/mint-binutils-%{commit}.tar.gz
Patch90: patches/binutils/binutils-mint-names.patch

%rpmint_build_arch

%description
as, ld, ar, nm, objdump, objcopy, strip and other tools for programs in the
ELF format, from FreeMiNT's version of the GNU binutils. gcc needs them.

%prep
%setup -q -n m68k-atari-mint-binutils-gdb-%{commit}
%patch90 -p1

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
# the toolchain has no thread-local storage
export ac_cv_tls=
export CFLAGS="$CPU_CFLAGS -O2 -fomit-frame-pointer" CXXFLAGS="$CPU_CFLAGS -O2 -fomit-frame-pointer"
export LDFLAGS="$CPU_CFLAGS -Wl,-stack,512k -s"
mkdir b && cd b
../configure --build=x86_64-pc-linux-gnu --host=${TARGET} --target=${TARGET} \
	--prefix=%{_rpmint_target_prefix} --with-sysroot=/ \
	--disable-nls --disable-werror --disable-shared --disable-plugins \
	--disable-gdb --disable-gdbserver --disable-sim --disable-gprofng
make %{?_smp_mflags}
make DESTDIR=%{buildroot}%{_rpmint_sysroot} install
cd %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
# the libraries for programs that read object files are not included
rm -rf include lib/*.a lib/*.la lib/bfd-plugins share/locale
# %{_rpmint_target}/bin has the same programs once more: links instead
for f in %{_rpmint_target}/bin/*; do ln -sf ../../bin/${f##*/} $f; done
rm -f share/man/man1/{dlltool,windres,windmc}.1
cd - >/dev/null
%rpmint_gzip_docs
%rpmint_make_bin_archive %{buildtype}

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
rmdir %{buildroot}%{_rpmint_installdir} || :
rmdir %{buildroot}%{_prefix} 2>/dev/null || :

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%license COPYING COPYING3
%{_rpmint_target_prefix}/bin/*
%{_rpmint_target_prefix}/%{_rpmint_target}
%{_rpmint_target_prefix}/share/info/*
%{_rpmint_target_prefix}/share/man/man1/*

%post
for i in as bfd binutils ctf-spec gprof ld sframe-spec; do
	[ -f %{_rpmint_target_prefix}/share/info/$i.info.gz ] && /sbin/install-info %{_rpmint_target_prefix}/share/info/$i.info.gz %{_rpmint_target_prefix}/share/info/dir || :
done

%preun
[ "$1" = 0 ] || exit 0
for i in as bfd binutils ctf-spec gprof ld sframe-spec; do
	[ -f %{_rpmint_target_prefix}/share/info/$i.info.gz ] && /sbin/install-info --delete %{_rpmint_target_prefix}/share/info/$i.info.gz %{_rpmint_target_prefix}/share/info/dir || :
done

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Security: file names with a backslash or a drive (..\file, c:/file) no longer
  lead out of the folder

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 2.42, from the sources of our cross toolchain
