%define pkgname fetchmail

%rpmint_header

Summary:        Gets mail from a provider's POP3 or IMAP server
Name:           %{pkgname}
Version:        6.6.10
Release:        1
License:        GPL-2.0-or-later
Group:          Productivity/Networking/Email/Utilities
URL:            https://www.fetchmail.info/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://downloads.sourceforge.net/project/fetchmail/branch_6.6/fetchmail-%{version}.tar.xz
Source1: patches/automake/mintelf-config.sub
Source2: patches/fetchmail/langinfo.h

BuildRequires:  make
BuildRequires:  %{crossmint}libiconv
BuildRequires:  %{crossmint}openssl
BuildRequires:  %{crossmint}zlib
Requires:       ca-certificates
Recommends:     procmail

%rpmint_build_arch

%description
fetchmail gets your mail from a provider, over an encrypted connection, and
gives it to a program that delivers it here, such as procmail. The servers and
users are in ~/.fetchmailrc: "poll pop.example.org protocol pop3 user joe ssl
mda procmail". Without an mda it wants a mail server on this machine.

%prep
%setup -q -n fetchmail-%{version}
for f in $(find . -name config.sub); do cp %{S:1} $f; done
cp %{S:2} .

%build
%rpmint_cflags
[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}
eval CPU_CFLAGS=\${CPU_CFLAGS_%{buildtype}}
CPPFLAGS="-I$PWD -DSA_RESTART=0" CFLAGS="$CPU_CFLAGS -O2 -fomit-frame-pointer" \
LDFLAGS="$CPU_CFLAGS -s -Wl,-stack,128k" LIBS="-liconv" \
./configure --build=x86_64-pc-linux-gnu --host=${TARGET} --prefix=%{_rpmint_target_prefix} \
	--mandir=%{_rpmint_target_prefix}/share/man --disable-nls \
	--with-ssl=%{_rpmint_sysroot}%{_rpmint_target_prefix}
make %{?_smp_mflags}
make DESTDIR=%{buildroot}%{_rpmint_sysroot} install
cd %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}
# fetchmailconf is a graphical program in Python with Tk
rm -rf bin/fetchmailconf share/man/man1/fetchmailconf.1 lib share/locale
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
%license COPYING
%doc FAQ FEATURES NEWS README README.SSL
%{_rpmint_target_prefix}/bin/fetchmail
%{_rpmint_target_prefix}/share/man/man1/fetchmail.1*

%changelog
* Tue Dec 29 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- First version: 6.6.10
