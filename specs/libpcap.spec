%define pkgname libpcap

%rpmint_header

Summary:        Library for reading network packets
Name:           %{crossmint}%{pkgname}
Version:        1.11.1
Release:        1
License:        BSD-3-Clause
Group:          Development/Libraries/C and C++

Packager:       %{packager}
URL:            https://www.tcpdump.org/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://www.tcpdump.org/release/libpcap-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub
Source2: patches/libpcap/pcap-mint.c

%rpmint_essential
BuildRequires:  bison
BuildRequires:  flex
BuildRequires:  make
Provides:       %{crossmint}libpcap-devel = %{version}

%rpmint_build_arch

%description
libpcap reads the packets of a network interface, filters them, and writes
them to files. tcpdump needs it. On MiNT it uses the packet filter of
inet4.xdd (u:\dev\bpf0), so only root can read packets, and only those that
are for this machine or for all.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
# the module for MiNT takes the place of the one for BSD
cp %{S:2} pcap-bpf.c
# no variables for each thread: the compiler would want __m68k_read_tp()
printf '%s\n' '#ifndef thread_local_h' '#define thread_local_h' '#define thread_local' '#endif' > thread-local.h

for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags
COMMON_CFLAGS+=" -fno-strict-aliasing"

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

STACKSIZE="-Wl,-stack,256k"
CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--disable-shared
	--with-pcap=bpf
	--disable-usb
	--disable-bluetooth
	--disable-dbus
	--disable-rdma
	--disable-remote
	--without-libnl
"

for CPU in ${ALL_CPUS}; do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	eval multilibdir=\${CPU_LIBDIR_$CPU}
	eval multilibexecdir=\${CPU_LIBEXECDIR_$CPU}

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE}" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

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

	make clean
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
%license LICENSE
%doc CHANGES CREDITS README.md
%if "%{buildtype}" != "cross"
%{_rpmint_target_prefix}/bin/pcap-config
%else
%exclude %{_isysroot}%{_rpmint_target_prefix}/bin/pcap-config
%endif
%{_isysroot}%{_rpmint_target_prefix}/include/*
%{_isysroot}%{_rpmint_target_prefix}/lib/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*
%if "%{buildtype}" == "cross"
%{_rpmint_cross_pkgconfigdir}
%endif



%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 1.11.1, with a module for FreeMiNT
