Summary:        Mozilla's CA certificate bundle for OpenSSL, curl and wget
Name:           ca-certificates
Version:        2026.12.03
Release:        2
License:        MPL-2.0
Group:          Productivity/Networking/Security
URL:            https://curl.se/docs/caextract.html
Packager:       %{packager}
Vendor:         SpareMiNT
BuildArch:      noarch
BuildRoot:      %{_tmppath}/%{name}-root
BuildRequires:  openssl

Source0:        https://curl.se/ca/cacert-2026-12-03.pem

%define _os mint
%global _binary_payload %{spm_payload}

%description
The root certificates trusted by Mozilla, as extracted by the curl project
from Mozilla's certdata.txt. Each one is a file of its own in /etc/ssl/certs,
under the name OpenSSL looks for (openssl rehash). So a program that checks a
server (curl, wget, git, Python and others) reads the one certificate it
needs. A Falcon with 16 MHz takes 22 seconds to read all of them, and
servers hang up before that.

/etc/ssl/ca-bundle.pem has all of them in one file, for programs that are told to
use it. It must not be called /etc/ssl/cert.pem: OpenSSL would then read it
completely each time.

To add a certificate of your own: copy it to /etc/ssl/certs/NAME.pem and run
"openssl rehash /etc/ssl/certs".

RPMint's ca-certificates spec installs openSUSE's update-ca-certificates,
which needs p11-kit to fill the bundle; this package ships the bundle
itself instead.

%prep

%build

%install
rm -rf %{buildroot}
install -D -m 644 %{SOURCE0} %{buildroot}/etc/ssl/ca-bundle.pem
mkdir -p %{buildroot}/etc/ssl/certs
cd %{buildroot}/etc/ssl/certs
# one file each, with its name in the first line
awk '/^$/ { next }
	/^=+$/ { name = last; next }
	/BEGIN CERT/ { f = sprintf("c%%03d.pem", ++n); print "# " name > f }
	/BEGIN CERT/, /END CERT/ { print > f }
	/END CERT/ { close(f) }
	{ last = $0 }' ../ca-bundle.pem
n=$(grep -c "BEGIN CERT" ../ca-bundle.pem)
# rehash makes links called HASH.0 to them; the files take their place
openssl rehash .
for l in *.[0-9]; do mv -f "$(readlink "$l")" "$l"; done
[ $(ls | wc -l) = $n ] && [ $(ls *.[0-9] | wc -l) = $n ] || exit 1
chmod 644 *
ln -s ../ca-bundle.pem ca-bundle.crt

%files
%defattr(-,root,root)
%dir /etc/ssl
%dir /etc/ssl/certs
/etc/ssl/certs/*
/etc/ssl/ca-bundle.pem

%changelog
* Fri Dec 25 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- One file for each certificate instead of /etc/ssl/cert.pem: HTTPS connections
  start 22 seconds sooner on a Falcon with 16 MHz

* Sat Dec 19 2026 AtarianComputing <AtarianComputing@users.noreply.github.com>
- SpareMiNT 2: Mozilla bundle 2026-12-03 from curl.se
