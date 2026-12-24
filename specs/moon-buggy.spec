%define pkgname moon-buggy

%rpmint_header

Summary:        Drive a car across the surface of the moon
Name:           %{crossmint}%{pkgname}
Version:        1.1.0
Release:        1
License:        GPL-3.0-or-later
Group:          Amusements/Games/Action/Arcade

Packager:       %{packager}
URL:            https://github.com/seehuhn/moon-buggy

Requires:       ncurses
Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/seehuhn/moon-buggy/archive/refs/tags/v%{version}.tar.gz#/moon-buggy-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses-devel

%rpmint_build_arch

%description
A game for the terminal: drive a car across the moon and jump over the craters.
With a table of high scores.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n moon-buggy-%{version}
[ -f configure ] || autoreconf -fi
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

STACKSIZE="-Wl,-stack,256k"

%if "%{buildtype}" == "cross"
for CPU in 000
%else
for CPU in %{buildtype}
%endif
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}

	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	./configure --host=${TARGET} --prefix=%{_rpmint_target_prefix} --with-curses-libs=-lncurses \
		--localstatedir=/var --sharedstatedir=/var/games
	make %{?_smp_mflags}
	# the file for the high scores is made in %%post, not on the build machine
	sed -i '/^	$(DESTDIR)$(bindir)\/moon-buggy -c/d' Makefile
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install
	mkdir -p %{buildroot}/var/games/moon-buggy
	rm -f %{buildroot}%{_rpmint_infodir}/dir

	# compress manpages
	%rpmint_gzip_docs

	%if "%{buildtype}" != "cross"
	%rpmint_make_bin_archive $CPU
	%endif
done

%install
%if "%{buildtype}" != "cross"
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}%{_rpmint_sysroot}
%endif

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%post
%{_rpmint_target_prefix}/bin/moon-buggy -c || :
[ ! -f /var/games/moon-buggy/mbscore ] || chmod 666 /var/games/moon-buggy/mbscore

%files
%defattr(-,root,root)
%license COPYING
%doc README*
%{_isysroot}%{_rpmint_target_prefix}/bin/moon-buggy
%{_isysroot}%{_rpmint_target_prefix}/share/man/man6/*
%{_isysroot}%{_rpmint_target_prefix}/share/info/moon-buggy.info*
%dir /var/games/moon-buggy
%ghost %attr(0666,root,root) /var/games/moon-buggy/mbscore

%changelog
* Thu Dec 24 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version for SpareMiNT 2
