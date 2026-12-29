%define pkgname tcl
%define tclver 8.6.17
%define expver 5.45.4

%rpmint_header

Summary:        Small programming language, also used inside other programs
Name:           %{pkgname}
Version:        %{tclver}
Release:        1
License:        TCL
Group:          Development/Languages
URL:            https://www.tcl-lang.org/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://downloads.sourceforge.net/project/tcl/Tcl/%{tclver}/tcl%{tclver}-src.tar.gz
Source1: https://downloads.sourceforge.net/project/expect/Expect/%{expver}/expect%{expver}.tar.gz
Source2: patches/automake/mintelf-config.sub
Patch0: patches/tcl/tcl-8.6.17-mint.patch
Patch1: patches/tcl/expect-5.45.4-mint-configure.patch

BuildRequires:  make
BuildRequires:  %{crossmint}zlib

%rpmint_build_arch

%description
Tcl is a small language for scripts ("tclsh script.tcl"), with files, sockets,
regular expressions, dates and large numbers. The static library and the
headers are included, for programs that have Tcl built in.

%package -n expect
Version:        %{expver}
Summary:        Operates programs that ask questions
Group:          Development/Languages
License:        Public Domain
Requires:       tcl = %{tclver}

%description -n expect
expect starts another program, waits for its questions and types the answers,
as a script says: for telnet, ftp, ssh, passwd or anything else that wants
a person at the keyboard.

%prep
%setup -q -n tcl%{tclver} -a 1
%patch -P 0 -p1
cd expect%{expver}
%patch -P 1 -p1
for f in $(find . -name config.sub); do cp %{S:2} $f; done

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
export CC=${TARGET}-gcc AR=${TARGET}-ar RANLIB=${TARGET}-ranlib
export CFLAGS="$CPU_CFLAGS -O2 -fomit-frame-pointer" LDFLAGS="$CPU_CFLAGS -Wl,-stack,256k"
# set for the build machine's tclsh, configure would use them
unset TCL_LIBRARY TCL8_6_TM_PATH
# the kernel's vfork() is not safe for a program that goes on running
export ac_cv_func_vfork=no
D="%{buildroot}%{_rpmint_sysroot}"
top=$PWD
cd unix
./configure --build=x86_64-pc-linux-gnu --host=${TARGET} --prefix=%{_rpmint_target_prefix} \
	--mandir=%{_rpmint_target_prefix}/share/man --enable-man-symlinks \
	--disable-shared --disable-threads --disable-load
make %{?_smp_mflags} binaries libraries
make INSTALL_ROOT="$D" install-binaries install-libraries install-msgs install-tzdata install-headers
make INSTALL_ROOT="$D" install-doc
cd ../expect%{expver}
export ac_cv_func_setpgrp_void=yes
CFLAGS="$CFLAGS -fcommon" ./configure --build=x86_64-pc-linux-gnu --host=${TARGET} \
	--prefix=%{_rpmint_target_prefix} --disable-shared --disable-threads \
	--with-tcl=$top/unix --with-tclinclude=$top/generic
# expect with Tcl built in, instead of a library that tclsh would load
sed -i "s,-DUSE_TCL_STUBS=1,,g; s,-ltcl8.6,& -lz,g; s,-Wl\,--export-dynamic,," Makefile
make %{?_smp_mflags}
cd "$D%{_rpmint_target_prefix}"
install -m 755 $top/expect%{expver}/expect bin/expect
install -m 644 $top/expect%{expver}/expect.man share/man/man1/expect.1
ln -s tclsh8.6 bin/tclsh
chmod 644 lib/*.a
# where the package was built doesn't matter to anybody
sed -i "s,$top/unix,%{_rpmint_target_prefix}/lib,g; s,$top,%{_rpmint_target_prefix}/include,g; s,$D,,g" lib/*.sh lib/pkgconfig/*.pc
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
%license license.terms
%{_rpmint_target_prefix}/bin/tclsh*
%{_rpmint_target_prefix}/lib/tcl8*
%{_rpmint_target_prefix}/lib/lib*.a
%{_rpmint_target_prefix}/lib/*.sh
%{_rpmint_target_prefix}/lib/pkgconfig/*
%{_rpmint_target_prefix}/include/*
%{_rpmint_target_prefix}/share/man/man3/*
%{_rpmint_target_prefix}/share/man/mann/*
%{_rpmint_target_prefix}/share/man/man1/tclsh*

%files -n expect
%defattr(-,root,root)
%{_rpmint_target_prefix}/bin/expect
%{_rpmint_target_prefix}/share/man/man1/expect*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: Tcl 8.6.17 and expect 5.45.4
