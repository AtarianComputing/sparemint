%define pkgname shadow

%rpmint_header

Summary:        login, su, passwd and user account tools
Name:           %{pkgname}
Version:        4.1.4.3
Release:        4
License:        BSD-3-Clause
Group:          System/Base

Packager:       %{packager}
URL:            https://github.com/shadow-maint/shadow

Prefix:         %{_rpmint_target_prefix}
BuildRoot:      %{_tmppath}/%{name}-root

# build/sources.txt names Fedora's copy (same MD5 as Sparemint's source RPM)
Source0: shadow-%{version}.tar.bz2
Patch0:  patches/shadow/shadow-4.1.4.3-mint-copydir.patch
Patch1:  patches/shadow/shadow-4.1.4.3-mint-utmp.patch
Patch2:  patches/shadow/shadow-4.1.4.3-mint-putgrent.patch
Patch3:  patches/shadow/shadow-4.1.4.3-mint-ruman2.patch
Patch4:  patches/shadow/shadow-4.1.4.3-mint-nopam.patch
Patch5: patches/shadow/shadow-4.1.4.3-mint-emptygroup.patch

Requires:       setup

%rpmint_build_arch

%description
login (run by getty), su, passwd, chsh and chfn, and the tools to manage
accounts: useradd, usermod, userdel, groupadd, groupmod, groupdel, pwck,
grpck, and pwconv/pwunconv to switch to and from /etc/shadow.

MiNT patches by Mark Duckworth (Sparemint, 2015). Built without PAM and
without NLS.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p1
%patch1 -p1
%patch2 -p1
%patch3 -p1
%patch4 -p1
%patch5 -p1

%build
%rpmint_cflags

# crypt() is in mintlib's libc: no libcrypt. The 2010 config.sub knows
# m68k-atari-mint but not -mintelf, so name the tools.
export ac_cv_func_setpgrp_void=yes
export ac_cv_lib_crypt_crypt=yes

for CPU in %{buildtype}
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS -D_GNU_SOURCE" \
	./configure --host=m68k-atari-mint --prefix=%{_rpmint_target_prefix} \
		--sysconfdir=/etc \
		CC=${TARGET}-gcc AR=${TARGET}-ar RANLIB=${TARGET}-ranlib \
		--disable-shared --disable-nls \
		--without-nscd --without-libpam --without-audit --without-selinux \
		--without-acl --without-attr --without-libcrack
	make %{?_smp_mflags} LIBCRYPT=
done

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
make install DESTDIR=%{buildroot} LIBCRYPT=
# useradd makes a group for each user; the "GROUP=1000" here doesn't exist and
# gave a warning every time. No mail system, so no mailbox either.
sed -i -e '/^GROUP=/d' -e 's/^CREATE_MAIL_SPOOL=.*/CREATE_MAIL_SPOOL=no/' %{buildroot}/etc/default/useradd
# groups comes with coreutils
rm -f %{buildroot}/bin/groups %{buildroot}%{_rpmint_target_prefix}/share/man/man1/groups.1
rm -rf %{buildroot}%{_rpmint_target_prefix}/share/man/man3
gzip -9nf %{buildroot}%{_rpmint_target_prefix}/share/man/man*/*

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%license COPYING
%doc NEWS README
%config(noreplace) /etc/login.defs
%config(noreplace) /etc/login.access
%config(noreplace) /etc/limits
%dir /etc/default
%config(noreplace) /etc/default/useradd
/bin/login
%attr(4755,root,root) /bin/su
/sbin/nologin
%attr(4755,root,root) %{_rpmint_target_prefix}/bin/passwd
%attr(4755,root,root) %{_rpmint_target_prefix}/bin/chsh
%attr(4755,root,root) %{_rpmint_target_prefix}/bin/chfn
%attr(4755,root,root) %{_rpmint_target_prefix}/bin/chage
%attr(4755,root,root) %{_rpmint_target_prefix}/bin/expiry
%attr(4755,root,root) %{_rpmint_target_prefix}/bin/gpasswd
%attr(4755,root,root) %{_rpmint_target_prefix}/bin/newgrp
%{_rpmint_target_prefix}/bin/sg
%{_rpmint_target_prefix}/bin/faillog
%{_rpmint_target_prefix}/bin/lastlog
%{_rpmint_target_prefix}/sbin/*
%{_rpmint_target_prefix}/share/man/man*/*

%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack for the programs (256 KB)
- useradd without warnings about a missing group and mailbox

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- userdel removes the user's own group again, so the name can be reused

* Sun Dec 20 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- SpareMiNT 2: from Sparemint's shadow-4.1.4.3-1 (Mark Duckworth), built
  with GCC 13, /etc as sysconfdir, no NLS.
