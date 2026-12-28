%define pkgname mutt
# converts between all character sets, East Asian ones included
%define full_iconv 1

%rpmint_header

Summary:        A mail program for the text screen
Name:           %{crossmint}%{pkgname}
Version:        2.5.0
Release:        3
License:        GPL-2.0-or-later
Group:          Productivity/Networking/Email/Clients

Packager:       %{packager}
URL:            http://www.mutt.org/

Prereq:         /sbin/install-info
Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: http://ftp.mutt.org/pub/mutt/mutt-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/mutt/mutt-mint.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses
BuildRequires:  %{crossmint}openssl
BuildRequires:  %{crossmint}zlib-devel
Requires:       ncurses
Requires:       ca-certificates
Requires:       vim-minimal

%rpmint_build_arch

%description
mutt reads and writes mail on a text screen. It collects mail from a server
with IMAP or POP3 and sends it with SMTP, all encrypted if the server wants
that. The settings go in ~/.muttrc; see "man muttrc".

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-nls
	--with-ssl
	--enable-imap
	--enable-pop
	--enable-smtp
	--enable-hcache=no
	--with-mailpath=/var/mail
	--without-idn
	--without-idn2
	--disable-doc
	--with-curses
	--with-docdir=/usr/share/doc/packages/mutt
"
STACKSIZE="-Wl,-stack,256k"
COMMON_CFLAGS+=" -D_SC_HOST_NAME_MAX=-1"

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

	rm -f %{buildroot}%{_rpmint_infodir}/dir
	# bug reports go to SpareMiNT first
	rm -rf %{buildroot}%{_rpmint_bindir}/{flea,muttbug} %{buildroot}%{_rpmint_mandir}/man1/{flea,muttbug}* \
		%{buildroot}%{_rpmint_sysroot}/etc/*.dist \
		%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/share/doc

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


%post
%rpmint_install_info %{pkgname}

%preun
%rpmint_uninstall_info %{pkgname}

%files
%defattr(-,root,root)
%license COPYRIGHT GPL
%doc ChangeLog NEWS README
%{_isysroot}%{_rpmint_target_prefix}/bin/mutt
%{_isysroot}%{_rpmint_target_prefix}/bin/pgpewrap
%{_isysroot}%{_rpmint_target_prefix}/bin/mutt_pgpring
%{_isysroot}%{_rpmint_target_prefix}/bin/smime_keys
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*
%{_isysroot}%{_rpmint_target_prefix}/share/info/*
%config(noreplace) %{_isysroot}/etc/Muttrc*
%config(noreplace) %{_isysroot}/etc/mime.types


%changelog
* Sun Dec 27 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Rebuild with openssl

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, mutt 2.5.0 (the old SpareMiNT had 1.3.23)
