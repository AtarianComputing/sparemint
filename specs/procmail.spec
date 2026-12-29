%define pkgname procmail

%rpmint_header

Summary:        Sorts incoming mail by rules
Name:           %{pkgname}
Version:        3.24
Release:        1
License:        GPL-2.0-or-later OR Artistic-1.0-Perl
Group:          Productivity/Networking/Email/Utilities
URL:            https://github.com/BuGlessRB/procmail

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/BuGlessRB/procmail/archive/refs/tags/v%{version}.tar.gz#/procmail-%{version}.tar.gz
Source1: patches/procmail/autoconf.h

BuildRequires:  make

%rpmint_build_arch

%description
procmail puts each mail into the right mailbox, by the rules in ~/.procmailrc:
mailing lists into their own files, spam away, and so on. fetchmail can give
it the mail it gets: "fetchmail --mda procmail". formail takes mails and
mailboxes apart, and lockfile protects a file from two scripts at a time.

%prep
%setup -q -n procmail-%{version}
sed -i 's/^LOCKINGTEST=__defaults__/LOCKINGTEST=111/' Makefile

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
make init
# newer than what it depends on, so that nothing is examined here
sleep 1; cp %{S:1} autoconf.h; touch autoconf.h config.check
make -C src CC=${TARGET}-gcc CFLAGS="$CPU_CFLAGS -std=gnu89 -O2 -fomit-frame-pointer" \
	LDFLAGS="$CPU_CFLAGS -s -Wl,-stack,128k -lm" procmail formail lockfile
make -C src CC=gcc CFLAGS="-std=gnu89 -w" LDFLAGS= ../man/man.sed
make -C man procmail.1 formail.1 lockfile.1 mailstat.1 procmailrc.5 procmailsc.5 procmailex.5
D=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
mkdir -p $D/bin $D/share/man/man1 $D/share/man/man5
install -m 755 src/procmail src/formail src/lockfile $D/bin/
install -m 755 examples/mailstat $D/bin/
install -m 644 man/procmail.1 man/formail.1 man/lockfile.1 man/mailstat.1 $D/share/man/man1/
install -m 644 man/*.5 $D/share/man/man5/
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
%license COPYING Artistic
%doc FAQ FEATURES HISTORY examples
%{_rpmint_target_prefix}/bin/*
%{_rpmint_target_prefix}/share/man/man1/*
%{_rpmint_target_prefix}/share/man/man5/*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 3.24
