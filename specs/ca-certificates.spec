Summary:        Mozilla's CA certificate bundle for OpenSSL, curl and wget
Name:           ca-certificates
Version:        2026.12.03
Release:        1
License:        MPL-2.0
Group:          Productivity/Networking/Security
URL:            https://curl.se/docs/caextract.html
Packager:       %{packager}
Vendor:         SpareMiNT
BuildArch:      noarch
BuildRoot:      %{_tmppath}/%{name}-root

Source0:        https://curl.se/ca/cacert-2026-12-03.pem

%define _os mint
%global _binary_payload %{spm_payload}

%description
The root certificates trusted by Mozilla, as extracted by the curl project
from Mozilla's certdata.txt. Programs that verify TLS servers (OpenSSL,
curl, wget) read them from /etc/ssl/cert.pem, OpenSSL's default CA file for --openssldir=/etc/ssl.
/etc/ssl/certs/ca-bundle.crt and /etc/ssl/ca-bundle.pem point to the same
file for programs that look there.

RPMint's ca-certificates spec installs openSUSE's update-ca-certificates,
which needs p11-kit to fill the bundle; this package ships the bundle
itself instead.

%prep

%build

%install
rm -rf %{buildroot}
install -D -m 644 %{SOURCE0} %{buildroot}/etc/ssl/cert.pem
mkdir -p %{buildroot}/etc/ssl/certs
ln -s ../cert.pem %{buildroot}/etc/ssl/certs/ca-bundle.crt
ln -s cert.pem %{buildroot}/etc/ssl/ca-bundle.pem

%files
%defattr(-,root,root)
%dir /etc/ssl
%dir /etc/ssl/certs
/etc/ssl/cert.pem
/etc/ssl/certs/ca-bundle.crt
/etc/ssl/ca-bundle.pem

%changelog
* Sat Dec 19 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- SpareMiNT 2: Mozilla bundle 2026-12-03 from curl.se
