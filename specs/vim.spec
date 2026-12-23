%define pkgname vim
# converts between all character sets, East Asian ones included
%define full_iconv 1

%rpmint_header

Summary:        The vi editor, improved
Name:           %{crossmint}%{pkgname}
Version:        9.2.1571
Release:        2
License:        Vim
Group:          Productivity/Text/Editors

Packager:       %{packager}
URL:            https://www.vim.org/

Prefix:         %{_rpmint_target_prefix}
Docdir:         %{_isysroot}%{_rpmint_target_prefix}/share/doc/packages
BuildRoot:      %{_tmppath}/%{name}-root

Source0: https://github.com/vim/vim/archive/refs/tags/v%{version}.tar.gz
Source1: patches/automake/mintelf-config.sub
Patch0: patches/vim/vim-mint.patch

%rpmint_essential
BuildRequires:  make
BuildRequires:  %{crossmint}ncurses
Requires:       ncurses
Requires:       vim-minimal

%rpmint_build_arch

%description
vim is an improved vi: syntax colours for hundreds of languages, several
windows, undo and a built-in manual (:help). "vimtutor" teaches it in half
an hour.

It needs about 5 MB of memory. For small machines there is vim-minimal,
which is just the vi command.

%package minimal
Summary:        The vi editor
Group:          Productivity/Text/Editors
Requires:       ncurses

%description minimal
vi, the standard Unix editor: a small vim without colours or manual. ESC
followed by :q! leaves it without saving, :wq saves and leaves.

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
	--without-x
	--disable-gui
	--with-tlib=ncurses
	--without-wayland
	--disable-netbeans
	--disable-channel
	--disable-gpm
	--disable-sysmouse
	--disable-acl
	--disable-selinux
	--disable-canberra
	--disable-libsodium
	--disable-terminal
	--with-compiledby=SpareMiNT
"
# answers configure can't find when cross-compiling
export vim_cv_toupper_broken=no vim_cv_terminfo=yes vim_cv_tgetent=zero \
	vim_cv_getcwd_broken=no vim_cv_stat_ignores_slash=no \
	vim_cv_memmove_handles_overlap=yes vim_cv_bcopy_handles_overlap=yes \
	vim_cv_memcpy_handles_overlap=no vim_cv_tty_group=root \
	vim_cv_tty_mode=0620 vim_cv_timer_create=no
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

	for size in tiny normal; do
	make distclean >/dev/null 2>&1 || :
	CFLAGS="$CPU_CFLAGS $COMMON_CFLAGS" \
	LDFLAGS="$CPU_CFLAGS $COMMON_CFLAGS ${STACKSIZE} -s" \
	"./configure" ${CONFIGURE_FLAGS} \
	--with-features=$size

	make %{?_smp_mflags}
	[ $size = normal ] || cp src/vim vi.tiny
	done
	make DESTDIR=%{buildroot}%{_rpmint_sysroot} STRIP=true install
	install -m 755 vi.tiny %{buildroot}%{_rpmint_bindir}/vi
	${TARGET}-strip %{buildroot}%{_rpmint_bindir}/{vim,vi,xxd} || exit 1
	# only for the graphical version, English text again in other languages,
	# and scripts for csh, perl and python
	d=%{buildroot}%{_rpmint_sysroot}%{_rpmint_target_prefix}/share
	rm -rf $d/applications $d/icons $d/vim/vim*/{lang,tools,gvimrc_example.vim,macmap.vim,mswin.vim,menu.vim,synmenu.vim,delmenu.vim}
	find $d/man -mindepth 1 -maxdepth 1 ! -name man1 -exec rm -rf {} +
	install -m 644 runtime/doc/{vim,vimtutor,vimdiff,xxd}.1 %{buildroot}%{_rpmint_mandir}/man1/
	echo ".so man1/vim.1" > %{buildroot}%{_rpmint_mandir}/man1/vi.1
	cat > $d/vim/vimrc <<'EOF'
" /usr/share/vim/vimrc: settings for everybody; your own go in ~/.vimrc
runtime! defaults.vim
set mouse=
EOF
	rm -f %{buildroot}%{_rpmint_infodir}/dir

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
%license LICENSE
%doc README.txt
%{_rpmint_target_prefix}/bin/[e-uw-x]*
%{_rpmint_target_prefix}/bin/vim*
%{_rpmint_target_prefix}/bin/view
%{_rpmint_target_prefix}/share/vim
%{_rpmint_target_prefix}/share/man/man1/[a-uw-z]*
%{_rpmint_target_prefix}/share/man/man1/view*
%{_rpmint_target_prefix}/share/man/man1/vim*

%files minimal
%defattr(-,root,root)
%license LICENSE
%{_rpmint_target_prefix}/bin/vi
%{_rpmint_target_prefix}/share/man/man1/vi.1*


%changelog
* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- Smaller programs: unused functions and tables are left out

* Wed Dec 23 2026 SpareMiNT <https://github.com/AtarianComputing/sparemint>
- New rpm 4 spec, vim 9.2.1571 (the old SpareMiNT had 5.5 and 6.0)
