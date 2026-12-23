%define pkgname mingetty

%rpmint_header

Summary:        A compact getty for the console
Name:           %{pkgname}
Version:        0.9.4
Release:        3
License:        GPL-2.0-or-later
Group:          System/Base

Packager:       %{packager}
URL:            https://src.fedoraproject.org/rpms/mingetty

Prefix:         %{_rpmint_target_prefix}
BuildRoot:      %{_tmppath}/%{name}-root

# the original site (jurix.jura.uni-sb.de) is gone; build/sources.txt
# names Fedora's copy (same MD5 as Sparemint's source RPM)
Source0: mingetty-%{version}.tar.gz
Patch0:  patches/mingetty/mingetty-0.9.4-make.patch
Patch1:  patches/mingetty/mingetty-0.9.4-glibc.patch
Patch2:  patches/mingetty/mingetty-0.9.4-isprint.patch
Patch3:  patches/mingetty/mingetty-0.9.4-wtmplock.patch
Patch4:  patches/mingetty/mingetty-mint.patch

%rpmint_build_arch

%description
mingetty is a minimal getty: it opens the terminal, prints /etc/issue
and a login prompt, reads the user name and runs /bin/login. init(8)
starts it for each terminal in /etc/ttytab.

MiNT port by Guido Flohr (Sparemint, 1999).

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n %{pkgname}-%{version}
%patch0 -p0
%patch1 -p1
%patch2 -p1
%patch3 -p1
%patch4 -p1
# sys_errlist is gone from mintlib
sed -i 's/sys_errlist\[errno\]/strerror(errno)/' mingetty.c

%build
%rpmint_cflags

for CPU in %{buildtype}
do
	eval CPU_CFLAGS=\${CPU_CFLAGS_$CPU}
	${TARGET}-gcc $CPU_CFLAGS $COMMON_CFLAGS -D_GNU_SOURCE -o mingetty mingetty.c
done

%install
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
mkdir -p %{buildroot}/sbin %{buildroot}%{_rpmint_target_prefix}/share/man/man8
install -m 755 mingetty %{buildroot}/sbin/mingetty
install -m 644 mingetty.8 %{buildroot}%{_rpmint_target_prefix}/share/man/man8/
gzip -9nf %{buildroot}%{_rpmint_target_prefix}/share/man/man8/mingetty.8

%clean
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

%files
%defattr(-,root,root)
%license COPYING
%doc ANNOUNCE TODO
/sbin/mingetty
%{_rpmint_target_prefix}/share/man/man8/mingetty.8.gz

%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Tue Dec 22 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Larger stack for the programs (256 KB)

* Sun Dec 20 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- SpareMiNT 2: from Sparemint's mingetty-0.9.4-1 (Guido Flohr), built
  with GCC 13; strerror() for sys_errlist.
