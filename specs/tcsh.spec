%define pkgname tcsh

%rpmint_header

Summary:        The C shell with command line editing
Name:           %{crossmint}%{pkgname}
Version:        6.24.16
Release:        1
License:        BSD-3-Clause
Group:          System/Shells

Packager:       %{packager}
URL:            https://www.tcsh.org/

Requires:       ncurses
Prereq:         grep
Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://astron.com/pub/tcsh/%{pkgname}-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses-devel

%rpmint_build_arch

%description
tcsh is an extended C shell (csh): with a command line that can be edited,
completion of file names and commands, a history, spelling correction and
job control. Its scripts look more like C than those of sh.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
for f in $(find . -name config.sub); do cp %{S:1} $f; done
# tcsh doesn't know MiNT any more: a POSIX system like Linux, without NIS+
sed -i 's/\*-\*-linux\* |/*-*-mint* | &/' configure
grep -q -- '-mint\* | ' configure
sed -i '/^#if !defined(NISPLUS)/,/^#endif/d' system/linux

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--bindir=/bin
	--sysconfdir=/etc
	--disable-nls
"
STACKSIZE="-Wl,-stack,512k"

%if "%{buildtype}" == "cross"
for CPU in 000
%else
for CPU in %{buildtype}
%endif
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	CC_FOR_GETHOST="gcc" \
	"./configure" ${CONFIGURE_FLAGS}

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install install.man

	ln -sf tcsh %{buildroot}%{_rpmint_sysroot}/bin/csh
	ln -sf tcsh.1 %{buildroot}%{_rpmint_mandir}/man1/csh.1

	# compress manpages
	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	%rpmint_make_bin_archive $CPU
	%endif
done

mkdir -p %{buildroot}/etc
cat > %{buildroot}/etc/csh.cshrc <<'EOF'
# /etc/csh.cshrc: read by every tcsh
if ( $?prompt ) then
	set prompt = "%n@%m:%~%# "
	set history = 200
	set autolist
	set nonomatch
	foreach f ( /etc/profile.d/*.csh )
		if ( -r $f ) source $f
	end
	unset f nonomatch
endif
EOF
cat > %{buildroot}/etc/csh.login <<'EOF'
# /etc/csh.login: read by a login tcsh, after csh.cshrc
if ( ! $?PATH ) setenv PATH /bin:/usr/bin
if ( $uid == 0 ) setenv PATH /bin:/usr/bin:/sbin:/usr/sbin
EOF

%install
%if "%{buildtype}" != "cross"
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%post
for s in /bin/tcsh /bin/csh; do
	grep -qx $s /etc/shells 2>/dev/null || echo $s >> /etc/shells
done

%files
%defattr(-,root,root)
%license Copyright
%doc FAQ README.md
%{_isysroot}/bin/tcsh
%{_isysroot}/bin/csh
%config(noreplace) /etc/csh.cshrc
%config(noreplace) /etc/csh.login
%{_isysroot}%{_rpmint_target_prefix}/share/man/man1/*

%changelog
* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version for SpareMiNT 2
