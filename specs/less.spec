%define pkgname less

%rpmint_header

Summary:        A text file browser similar to more, but better
Name:           %{crossmint}%{pkgname}
Version:        710
Release:        4
License:        GPL-3.0-or-later OR BSD-2-Clause
Group:          Productivity/Text/Utilities

Packager:       %{packager}
URL:            https://www.greenwoodsoftware.com/less/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://www.greenwoodsoftware.com/less/%{pkgname}-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Source2: patches/less/lesspipe.sh
Source3: patches/less/less.sh
Source4: patches/less/less.csh

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses
Requires:       ncurses

%rpmint_build_arch

%description
The less utility is a text file browser that resembles more, but has
more capabilities.  Less allows you to move backwards in the file as
well as forwards.  Since less doesn't have to read the entire input file
before it starts, less starts up more quickly than text editors (for
example, vi).

/etc/profile.d/less.sh sets LESSOPEN to lesspipe.sh, so less shows the
contents of archives, compressed files and rpm packages.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
cp %{S:1} config.sub

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--with-regex=posix
"
STACKSIZE="-Wl,-stack,64k"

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
	# called "more", it behaves like more
	ln -s less %{buildroot}%{_rpmint_bindir}/more

	install -m 755 %{S:2} %{buildroot}%{_rpmint_bindir}/lesspipe.sh
	mkdir -p %{buildroot}%{_rpmint_sysroot}/etc/profile.d
	install -m 644 %{S:3} %{S:4} %{buildroot}%{_rpmint_sysroot}/etc/profile.d/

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
%license COPYING LICENSE
%doc NEWS README
%config %{_isysroot}/etc/profile.d/less.*
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/libexec/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack for the programs (256 KB)
- more: less under that name works like more

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Require ncurses for the terminal descriptions: without them the program
  does not start

* Sun Dec 20 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rewritten as an rpm 4 spec, update to less 710
- lesspipe.sh: quote file names, show .xz files

* Wed Dec 18 2013 P Slegg <mint@lists.fishpool.fi>
- new version 458

* Tue Jul 30 2002 Edgar Aichinger <eaiching@t0.or.at>
- new version 376

* Fri Apr 21 2000 Edgar Aichinger <eaiching@t0.or.at>
- build against mintlibs 0.55.2

* Wed Aug 25 1999 Frank Naumann <fnaumann@cs.uni-magdeburg.de>
- compressed manpages
- correct Packager and Vendor
