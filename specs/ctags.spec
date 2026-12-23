%define pkgname ctags

%rpmint_header

Summary:        Makes a list of the functions in source files, for editors
Name:           %{crossmint}%{pkgname}
Version:        6.2.1
Release:        2
License:        GPL-2.0-or-later
Group:          Development/Tools

Packager:       %{packager}
URL:            https://ctags.io/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/universal-ctags/ctags/releases/download/v%{version}/universal-ctags-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub

%rpmint_essential
BuildRequires:  make

%rpmint_build_arch

%description
ctags lists where each function, type and variable of a program is defined.
With that list, vi and vim jump there: Ctrl-] on a name. It knows more than
a hundred languages.

%prep
[ "%{buildroot}" == "/" -o "%{buildroot}" == "" ] && exit 1
%setup -q -n universal-ctags-%{version}
for f in $(find . -name config.sub); do cp %{S:1} $f; done

%build

%rpmint_cflags

[ "%{buildroot}" != "/" ] && rm -rf %{buildroot}

CONFIGURE_FLAGS="--host=${TARGET} --prefix=%{_rpmint_target_prefix} ${CONFIGURE_FLAGS_AMIGAOS}
	--sysconfdir=/etc
	--disable-pcre2
	--disable-xml
	--disable-json
	--disable-yaml
	--disable-seccomp
	--disable-iconv
"
STACKSIZE="-Wl,-stack,256k"
COMMON_CFLAGS+=" -D__environ=environ"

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


	# its Makefile only installs the manuals if rst2man made them
	mkdir -p %{buildroot}%{_rpmint_mandir}/man1 %{buildroot}%{_rpmint_mandir}/man5
	for f in ctags.1 tags.5; do
		sed 's/@CTAGS_NAME_EXECUTABLE@/ctags/g; s/@ETAGS_NAME_EXECUTABLE@/etags/g; s/@VERSION@/%{version}/g' \
			man/$f.in > %{buildroot}%{_rpmint_mandir}/man${f##*.}/$f
	done
	! grep -r '@[A-Z_]*@' %{buildroot}%{_rpmint_mandir} || exit 1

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
%license COPYING
%doc README.md
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man*/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, Universal Ctags 6.2.1 (the old SpareMiNT had Exuberant Ctags)
