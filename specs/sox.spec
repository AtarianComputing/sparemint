%define pkgname sox

%rpmint_header

Summary:        Converts and changes sound files
Name:           %{crossmint}%{pkgname}
Version:        14.4.2
Release:        2
License:        GPL-2.0-or-later AND LGPL-2.1-or-later
Group:          Productivity/Multimedia/Sound/Editors and Convertors

Packager:       %{packager}
URL:            https://sourceforge.net/projects/sox/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://downloads.sourceforge.net/project/sox/sox/%{version}/sox-%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/sox/sox-mint.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}libmad
BuildRequires:  %{crossmint}lame
BuildRequires:  %{crossmint}mpg123-devel
BuildRequires:  %{crossmint}libvorbis
BuildRequires:  %{crossmint}flac
BuildRequires:  %{crossmint}libsndfile
BuildRequires:  %{crossmint}libpng
BuildRequires:  %{crossmint}zlib-devel

%rpmint_build_arch

%description
sox converts between sound formats (WAV, AVR, AIFF, FLAC, Ogg Vorbis, MP3...)
and can change the rate, mix, cut, and add effects.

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
	--disable-shared
	--enable-static
	--disable-openmp
	--without-libltdl
	--without-magic
	--without-ao
	--without-pulseaudio
	--without-alsa
	--disable-stack-protector
"
STACKSIZE="-Wl,-stack,256k"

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
	ac_cv_lib_mp3lame_lame_get_lametag_frame=yes LIBS="-lmp3lame -lmpg123 -lm" \
	"./configure" ${CONFIGURE_FLAGS} \
	--libdir='${exec_prefix}/lib'$multilibdir

	make %{?_smp_mflags}
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} install

	# the library is only for building sox itself
	rm -rf %{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/{lib,include,share/man/man3}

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
%license COPYING LICENSE.GPL LICENSE.LGPL
%doc AUTHORS NEWS README
%{_isysroot}%{_rpmint_target_prefix}/bin/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man1/*
%{_isysroot}%{_rpmint_target_prefix}/share/man/man7/*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, sox 14.4.2 (the old SpareMiNT had 12.17)
