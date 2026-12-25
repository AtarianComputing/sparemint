# Findings

Measured in ARAnyM (FreeMiNT 1.19, 68040) in December 2026, with Thorsten
Otto's `m68020` packages and rpm 4.15.1.1, then with SpareMiNT 2 packages.

## rpm and the CPU

rpm 4.15.1.1 for MiNT detects the machine as `m68k` even on a 68040, and its
platform macros exist only for `m68k-mint` while it guesses the OS as
`freemint`, so `%{_arch}` ends up empty. Every `m68020` package then fails
with "intended for a different architecture".

Fix (in `rpm-config/`):

- `/etc/rpm/platform`: `m68020-RPMint-mint`
- `/usr/lib/rpm/platform/m68020-mint/macros`: Thorsten's m68k-mint macros
  with `%_arch m68020`

With these, `rpm --showrc` reports install arch m68020 and compatible archs
`m68020 m68k noarch`.

## Memory

| Payload | Packages (of 44) | Unpacks with 64 MB RAM |
| --- | --- | --- |
| zstd -19 (8 MB window) | 30 | yes |
| xz -9 | 14 | no: `cpio: Bad magic` |
| gzip -9 (SpareMiNT 2) | all | yes |

The xz packages install with 256 MB. gzip makes packages slightly larger
(tree: 119 KB instead of 111 KB) and works on any machine.

Measured on a 44 MB test machine (14 MB ST RAM, 30 MB Fast RAM, console
only): 42.3 MB free after boot; installing all 62 packages one per rpm run,
free memory never fell below 31.7 MB, and the dependency check of the whole
set (`rpm -ivh --test`, the largest transaction) below 31.3 MB. rpm needs at
most about 11 MB.

## Transactions

At 256 MB, one `rpm -i` of 26 packages grew until rpm failed with
"Couldn't fork %post: Cannot allocate memory" and then crashed. One package
per rpm run installed all 26 (169 s in ARAnyM; perl 49 s, openssl 43 s).

## The root folder

MiNT's root (`U:\`) holds only drives and the links made with `sln` in
`mint.cnf`; rpm can't create real folders there. The installer therefore
creates the top-level folders (`bin sbin etc home mnt opt root tmp usr var`)
on the ext2 root partition and links them; the `filesystem` package owns
them. Drive C: stays FAT, because TOS can't boot from ext2.

## Broken binaries

- coreutils 8.32 `df`: bus error.
- xz 5.4.4 `xz`: bus error. The SpareMiNT 2 rebuild works.

## Missing packages

- `/sbin/install-info` (texinfo), required by findutils, gawk, grep, gzip,
  make: SpareMiNT's `info` package.
- `/usr/bin/pkg-config`, required by packages that ship `.pc` files (curl,
  ncurses, openssl, xz): SpareMiNT's `pkgconf` package.
- No package owned the base folders: SpareMiNT's `filesystem` package.

## Building with rpm 4.18

- `rpmbuild --target` rereads the macro path and drops `--load` files, so the
  build links the rpmint macros into rpm's `macros.d`.
- rpm 4.18 looks up Source and Patch files by basename only; the build links
  them flat into `SOURCES`.
- Some rpmint specs are older than their patches (zlib: spec 1.3, patches for
  1.3.1). Corrected copies live in `specs/`.

## OpenSSH

- No `mmap`: `lib_contains_symbol()` in `misc.c` can't check libraries, and
  reports that (`patches/openssh/`).
- mintlib has `sys/statvfs.h`; OpenSSH's compat header must not redefine it.
- mintlib's `st_mtim` holds only nanoseconds: configure with
  `ac_cv_member_struct_stat_st_mtim=no`.
- MiNT sockets can't pass file descriptors (SCM_RIGHTS), so the privileged
  monitor can't hand a pty to the session: `-DDISABLE_FD_PASSING` lets the
  session open it itself, as on Cygwin. Without it, `ssh -t` logins close at
  once (`mm_pty_allocate: receive fds failed`).
- sshd logs `setsid: Bad file descriptor` for each connection: mintlib's
  `setsid()` gives up when `/dev/tty` can't be opened, before calling
  `Psetpgrp`. Logins work regardless.
- mintlib's `getaddrinfo()` wrote the canonical name (`AI_CANONNAME`) 32
  bytes past the end of its allocation, over the next heap block
  (`patches/mintlib/0005-*`). ssh asks for it; when the block after the
  addrinfo was an Ed25519 key, `"127.0.0.1"` landed on the key's private-key
  pointer and ssh crashed freeing it (a write to 0x3100003C in `bzero`). Which
  block came next depended on the heap layout, so it showed only with some
  argument lists: every `scp -q` or `scp -v`, never plain `scp` or `ssh`.
  Found by catching the bad `explicit_bzero()` call, then dumping the key and
  the memory before it from `ssh_ed25519_cleanup()`.

## Init

The boot set is MiNTOS 1.4.1 init (Stephen Usher), mingetty and shadow
(login, su, passwd), from Sparemint's source RPMs.

- init builds with today's mintlib after small changes (`patches/mintos/`):
  mintlib's `logwtmp()` and `logout()` for wtmp and utmp, `struct dirent`
  without `d_namlen`, `Fxattr()` for the hidden-process check,
  `setpgid(0, 0)`.
- FreeMiNT reboots whenever init exits, so "halt" (init's `exit(0)`) came
  back up as a reboot. init now ends with `Shutdown()`: halt on SIGTERM,
  reboot on SIGUSR1 (`/sbin/halt`, `/sbin/reboot`).
- On shutdown init skipped the `update` process only if its pid was lower
  than init's. On FreeMiNT `update` is a kernel thread, started after init,
  that ignores SIGKILL, so init waited for it and warned that some processes
  would not die. It now skips `update` by name.
- The first port of init's `u:/proc` scan (no `d_namlen` in mintlib) let
  "." and ".." through: init counted them as processes that would not die,
  and ".." even passed the `update` name test. Every halt waited for init's
  30 s alarm. With them skipped, shutdown takes about 2 s: `/etc/rc.shutdown`
  stops the services, then SIGTERM twice and SIGKILL, one second apart
  (the original sent SIGHUP first, which makes sshd restart, and waited
  five seconds per round).
- init, login and last append only to wtmp and lastlog files that exist:
  the mintos package ships empty ones.
- mintlib's `gethostname()` reads `/etc/hostname`; without it the console
  prompt said "unknown login:". setup now ships one ("atari").
- shadow 4.1.4.3's config.sub predates `m68k-atari-mintelf`: configure with
  `--host=m68k-atari-mint` and name the tools. crypt() is in libc.

## OpenSSL 3

OpenSSL 3.5.10 (LTS) cross-compiles for MiNT without source patches: a
ten-line target (`-m68020-60`, `-DB_ENDIAN`, `-DOPENSSL_NO_SECURE_MEMORY`,
no threads, no asm) passed to `Configure --config=`. Measured against
1.1.1p in December 2026, static binaries, stripped, built with GCC 13.5:

| Binary | 1.1.1p | 3.5 | 3.5 lean | no OpenSSL |
| --- | ---: | ---: | ---: | ---: |
| ssh | 2.39 MB | 3.53 MB | 3.16 MB | 1.07 MB |
| sshd-session | 2.47 MB | 3.61 MB | 3.24 MB | 1.15 MB |
| ssh-keygen | 2.05 MB | 3.14 MB | 2.77 MB | 0.64 MB |
| openssl | 2.58 MB | 4.43 MB | 3.50 MB | |

"Lean" drops legacy ciphers, engines, DTLS, QUIC, SRP, CT, OCSP, TS, CMP and
binary-field curves. "No OpenSSL" is OpenSSH's `--without-openssl`, which
keeps Ed25519 keys, ChaCha20-Poly1305 and the post-quantum key exchanges
but drops RSA and ECDSA keys and AES.

Speed in ARAnyM (relative; real hardware is slower):

- TLS 1.3 handshakes (ECDSA P-256 certificate, loopback): 5.9 per second
  with 1.1.1p on both ends, 5.4 to 5.5 with 3.5: about 8% slower. The
  X25519+ML-KEM hybrid that 3.5 offers by default took no measurable extra
  time for one connection.
- Bulk AES-128-GCM and SHA-256 are the same speed at 1 KB and larger; for
  16-byte blocks 3.5 is about five times slower (per-call overhead of its
  provider layer), which matters little for file transfers.
- ECDSA P-256: 3.5 signs about 10% faster (0.114 s against 0.127 s) and
  verifies at the same speed.
- ssh logins (5 in a row to the same sshd): 3 s with the 1.1.1p client,
  4 s with 3.5, 3 s without OpenSSL.

## curl

- curl 8.18.0 and later need OpenSSL 3; 8.17.0 is the last release that
  builds with 1.1.1. It needs none of the 7.56.0 patches: the release
  tarball builds with config.sub replaced, and static libpsl gets its
  libraries through `LIBS`.
- `openssl s_server -WWW` sends no Content-Length and closes without a TLS
  close_notify, which curl 8 reports as a truncated transfer (error 56) even
  though the data arrived; the test uses `-HTTP` with a complete response.
- When `openssl s_server` ended after a large transfer, the test machine
  seemed to stop. It did not: bash hung in `wait` (see bash, below).

## bash

- bash 4.4 hung at 100% CPU as soon as a background job it started had
  ended and been reaped (`cmd & ... kill $!; wait $!`, or a background
  server exiting): the machine kept running, but the script never went on.
  MiNT's `sysconf(_SC_CHILD_MAX)` returns 0x7fffffff (unlimited), and bash
  4.4 has its 8192 cap disabled (`#if 0` in `jobs.c`), so `bgp_resize()`
  doubles its table size until the int overflows to 0, and loops forever.
  bash 4.4.23-2 re-enables the cap (`patches/bash/bash-4.4-childmax.patch`).
  Found with traces in inet4.xdd first (the TCP teardown was clean) and
  then in bash itself; the kernel needs no change.
- Not the cause, but noticed on the way: mintlib's `waitpid()` returns 0
  instead of -1/ECHILD when called with WNOHANG and there are no children
  (a "work-around for kernel bug" in `unix/wait4.c`; current kernels report
  the error correctly).

## Thorsten's other specs

- rpmint has about 200 specs ported to rpm 4 (`www/rpm/SPECS`) and 215 old
  SpareMiNT specs that were never ported (`todo/s`: less, nano, rsync, sudo,
  e2fsprogs, psmisc and more).
- Of the ported specs, 95 build (`EXTRA` in `build/spm-buildall.sh`), most
  as they are, and install together with the other sets in ARAnyM (169
  packages, `rpm -Va` clean apart from `/etc/shells`).
- 29 of them need archives that exist only in Thorsten's source rpms (his
  git snapshots, or the original URL is dead). They are mirrored as the
  `sources` release of this repository (checked byte for byte against his
  `.src.rpm`), so the build doesn't depend on tho-otto.m68k.eu staying online.
  `spm-rpmbuild.sh` can also take an archive straight out of a `.src.rpm`.
- Fixed in `specs/`: jpeg installs a `libjpeg.pc` and provides `libjpeg`
  (tiff-devel and ImageMagick asked for them); ImageMagick doesn't require
  the statically linked jpeg and tiff at run time; groff builds without X11,
  gdiffmk runs `/bin/bash`, and groff requires plain `perl` (the generated
  `perl >= 1:5.6` has an epoch that Thorsten's perl 5.26.1 lacks); man's
  program paths point to `/usr/bin` (configure found them in the build
  host's `/bin`, so man couldn't find gunzip and showed no compressed page);
  help2man drops perl-gettext (built with `--disable-nls`, it isn't used).
- Six packages built locally but failed on GitHub, whose build machine has
  fewer host packages: isl and ImageMagick (dead download sites; the local
  copies hid it), libffi and mpg123 (libtool's ltdl macros need
  `libltdl-dev`), groff (no ghostscript, so no PDF manuals and no pdf
  directory for its symlink) and newt (whiptail needs `-liconv` after
  `-lintl`). A package only counts as done once it builds on GitHub.
- It happened again with the next 35 (21 December 2026): 20 failed on
  GitHub. A local build folder hides three kinds of problems:
  - archives already downloaded: 13 had no working URL (dead sites, or a
    bare file name that only Thorsten's source rpm has). They are mirrored
    now, or point at the official file where it is identical.
  - the build script read Source lines as the cross build sees them too,
    where some URLs are wrong (`gnu/cross-mint-m4/`), and one failed URL
    failed the package. Now a file fails only if no URL gives it.
  - packages installed earlier: pixman found pth's threads locally, and
    aalib didn't find ncurses locally but did on GitHub.

  `SPM_FETCH_ONLY=1 spm-rpmbuild.sh NAME` downloads a package's sources and
  stops: run it with an empty `SOURCES` folder before pushing new packages.
- less is a new rpm 4 spec (710; the old SpareMiNT spec was 458).
- coreutils ships no man pages: they are made by running the programs,
  which a cross build can't do.
- Built but held back until X11 is packaged: xpdf, chkfontpath, urw-fonts and
  gdos-X-fonts.
- Of the 75 that failed, 35 build now (21 December 2026). What it took:
  - Build script (`spm-rpmbuild.sh`): Source and Patch lines are read as both
    the 020 and the cross build see them, in any case (`patch2:`), and
    `sources.txt` also covers patches; the cross pkg-config directory is set
    for `%prep` too (the SDL_* specs check for `sdl.pc` there); aclocal also
    finds macros installed into the sys-root (`sdl.m4`), but only those the
    host lacks; Thorsten's cmake platform file `cmake-mintelf-cross.cmake` is
    generated with our paths (`%{_spm_cmake_toolchain}`; his cmake package put
    it in the host's `/usr/share/cmake`); stand-ins for `freetype-config`,
    `gpg-error-config` and `m68k-atari-mintelf-pkg-config` ask pkg-config;
    library packages are installed into the sys-root only (aalib's cross
    package also has docs for the host's `/usr`).
  - Host tools: cmake, unzip, dos2unix.
  - Macros: `%ext_man` and `%ext_info` (`.gz`), SUSE macros the rpmint
    macros never defined. Without them install-info in `%post` was given
    `foo.info%{ext_info}` and did nothing, in every package with info pages
    built so far. The 20 affected packages are rebuilt with a higher
    release (`build/release-bumps.txt` for unchanged rpmint specs), and the
    install test now lists scriptlets with unexpanded macros.
  - GCC 13 and newer binutils: `-fcommon` (arc, dhcp, gdbm), `-Wno-narrowing`
    (p7zip), `-Wno-error` (elfutils); CPU flags for the linker (pth) and for
    C++ (fdk-aac, openh264), since binutils now refuses to link ColdFire and
    68000 objects together.
  - mintlib: no stack protector (mksh), no thread-local storage (pixman).
  - SDL 1.2: three audio variables kept their a.out underscore in Thorsten's
    asm patch, so no program using SDL audio linked (new
    `sdl-1.2.16-elf-symbols.patch`).
  - Spec bugs: config.sub without mintelf (autoconf, automake), the old a.out
    strip name (chkconfig), the host's `/usr/include` as a makefile
    dependency (zoo), new headers not packaged (libwebp), curl 8 (git's
    http.h), XFree86 required for an X11 driver that is never built (aalib),
    update-alternatives (mksh: ksh is a plain link to lksh now), the host's X11
    headers picked up by the FreeType demos (freetype2), no doxygen or xmlto
    for manuals (opus, giflib, empty manual directories).
- Still failing (40):
  - X11 and GTK (13): XFree86, XServer, Xaw3d, xpaint, xpuzzles, xskat,
    xswarm, xv, gimp, gtk+, xchat, netpbm, fltk, x3270 (the X11 terminal).
  - Threads (6): libvpx, libde265, zita-resampler, x265, libheif (needs
    libde265), ffmpeg (needs libvpx and x265). mintlib has no pthreads; pth
    builds now and might stand in.
  - The toolchain itself (about 15): binutils, gcc2 to gcc13, mintlib,
    mintlib-headers, mintbin, cmake for MiNT, cross-mint-essential,
    rpm-macros, test. Native compilers need their own plan.
  - Python (python2, python3, meson): python3 needs a build python of the
    same version (3.11).
  - Work of their own: git (its manuals need asciidoc and xmlto), cairo
    (needs meson and a meson cross file), libsolv (needs rpm's library),
    source-highlight (needs Boost), gemma (links without libc, and GCC 13
    calls memcpy), windom1
    (WF_XAAES is gone from gemlib; windom 2 builds).
  - Not worth chasing: pml and fdlibm-headers (replaced by fdlibm), Hermes,
    wolfssl (OpenSSL is there), yum (no use on MiNT): their archives exist
    nowhere official.

## New ports to consider

Packages that neither Thorsten's ported specs nor the old SpareMiNT specs
have, suggested by users:

- **BusyBox 1.38.0** (suggested on atari-forum): built and measured on 22
  December 2026, not packaged. 68020 builds in ARAnyM; the times are the
  average of 200 starts and only good for comparing.

  | | Size | Per start |
  | --- | ---: | ---: |
  | dash without line editing, -Os | 184 KB | 5.8 ms |
  | BusyBox, shell only | 226 KB | 6.0 ms |
  | mksh (our package) | 322 KB | 10.8 ms |
  | dash (our package, with libedit) | 462 KB | 7.1 ms |
  | `/bin/sh` (our minimal bash) | 586 KB | 10.0 ms |
  | BusyBox, 276 commands | 925 KB | 10.0 ms |
  | BusyBox, awk only | 279 KB | 6.0 ms |
  | gawk | 2.4 MB | 18.5 ms |
  | `/bin/true`, for comparison | | 4.9 ms |

  Eero Tamminen pointed out that Hatari is better for timing. 23 December
  2026, Hatari 2.5.0 with exact cycles and an FPU, plain EmuTOS without MiNT,
  files loaded from the PC (so without the time a real disk needs). Start is
  the average of 20; the loop counts to 1000 in the shell, or for awk joins
  3000 strings:

  | | Falcon, 16 MHz: start | loop | TT, 32 MHz: start | loop |
  | --- | ---: | ---: | ---: | ---: |
  | dash without line editing, -Os | 10.5 ms | 5.5 s | 3.5 ms | 1.7 s |
  | BusyBox, shell only | 16.5 ms | 6.1 s | 5.7 ms | 1.9 s |
  | dash (our package, with libedit) | 10.5 ms | 7.1 s | 3.7 ms | 2.1 s |
  | mksh (our package) | 122 ms | 11.8 s | 37 ms | 3.6 s |
  | `/bin/sh` (our minimal bash) | 122 ms | 13.1 s | 40 ms | 4.0 s |
  | BusyBox, awk only | 13.5 ms | 17.8 s | 4.7 ms | 5.0 s |
  | gawk | 135 ms | 3.5 s | 41 ms | 1.1 s |

  - Bash and mksh need more than ten times as long to start as dash, which
    ARAnyM did not show. gawk starts slowly, but calculates five times faster
    than BusyBox's awk.
  - As `/bin/sh`, a plain dash is smaller and as fast, and needs no patches.
    All 53 install scripts pass a syntax check with both; they have not been
    run with either yet.
  - BusyBox's awk is worth a package of its own; its compatibility is untested.
  - Left out: what doesn't build, mostly Linux-only tools (mount, ifconfig,
    fdisk, module tools). Most of the 276 commands have not been run.
  - It needs a stand-in for `sys/mman.h`, some missing functions, and MiNT's
    file type numbers in `ls`. `rpm2cpio` also needs a real `mmap()`: 258 bytes
    of library code that read the mapped part into memory (it maps only the
    package's headers). It then hung on mintlib's `waitpid()`, like rsync. With
    both fixed, its output equals rpm's for tree, zlib and perl.

## Machines without an FPU

23 December 2026, plain dash in Hatari (Falcon, 16 MHz, exact cycles):

| Built for | Size | Without FPU | Counting to 1000 |
| --- | ---: | --- | ---: |
| 68000 | 200 KB | runs | 6.7 s |
| 68020, no FPU instructions (`-msoft-float`) | 188 KB | refuses to start | 5.6 s |
| 68020-60 (our packages) | 184 KB | refuses to start | 5.6 s |

The refusal comes from mintlib: its 68020-60 version is built with FPU
instructions and checks for one at the start. The libraries in our packages are
also there for the 68000, so a set of programs for the 68000 is possible: about
20 % slower here, but it runs on every Atari.

**The 68000 set** is the base system built that way, from the same specs:

- Every program in it was started once in Hatari as a Mega STE (68000, no FPU,
  14 MB, plain TOS): none asks for an FPU or uses an instruction of a later CPU.
  rpm and curl do not start with 4 MB.
- rpm needs no configuration there: by itself it takes every Atari for `m68k`.
  It then refuses the `m68020` packages, which would not run without an FPU. The
  other way round it can't help: with `rpm-config/` it accepts both.
- Package names and versions are the same in both sets, so each has its own
  index.

## HTTPS on a 16 MHz Falcon

25 December 2026, Hatari as a Falcon 030 (68882, 14 MB, exact cycles). A real one
is slower still, because of its disk. Seconds:

| Part | Time |
| --- | ---: |
| start curl (`curl --version`) | 6.3 |
| read all 113 root certificates | 22.1 |
| find one of them in a folder | 0.3 |
| X25519: make a key / shared secret | 1.5 / 4.7 |
| X25519MLKEM768: make a key | 2.7 |
| P-256: make a key / shared secret | 17.2 / 17.3 |
| check a signature: RSA 2048 / ECDSA P-256 | 3.2 / 12.8 |
| encrypt 64 KB: ChaCha20 / AES-128-GCM / AES-256-GCM | 2.8 / 5.2 / 6.6 |

- **The certificates** were the largest part, and curl reads them after it has
  connected and before it says a word. The server sees a silent connection.
  ca-certificates has one file for each now, and OpenSSL reads only the one it needs.
- What remains depends on the server: with an ECDSA certificate the signatures take
  much longer than with RSA.
- Most of these numbers contain a program that wakes up every second, because MiNT can stand
  still while a program only computes. Without it they are a bit lower.
- Tried without much success: a 64-bit multiplication with the instruction that the 68030 has and
  the 68060 doesn't. 10 to 20 % faster.
- To look at: 4 seconds in `curl_global_init()`, 3 in `SSL_CTX_new()`, 1.3 for loading error texts.

## Building on the Atari itself

23 December 2026, with our gcc 13.5, binutils and make in ARAnyM (256 MB of
Fast RAM), from the original sources with `./configure && make`:

| Program | configure | make |
| --- | ---: | ---: |
| gzip 1.15 | 249 s | 184 s |
| sed 4.10 | 561 s | 479 s |
| make 4.4.1 | 108 s | 256 s |

All three work. Before, make crashed with sed's makefile, because of a fault in
mintlib's `strndup()` ([mint-gaps.md](mint-gaps.md)). Programs that need a patch
in our packages need it here as well: tree stops at `langinfo.h`.

With the package rpm-build-sparemint, rpm builds our source packages the same
way (25 December 2026, times for the whole package):

| Package | Time | Package | Time |
| --- | ---: | --- | ---: |
| dos2unix 7.5.7 | 41 s | m4 1.4.21 | 1478 s |
| zlib 1.4 | 431 s | grep 3.12 | 1496 s |
| popt 1.19 | 609 s | file 5.48 | 1646 s |
| rsync 3.5.2 | 796 s | tar 1.35 | 1808 s |
| expat 2.11.0 | 910 s | findutils | 1917 s |
| nano 9.4 | 1227 s | gawk 5.4.2 | 1977 s |
| diffutils | 1341 s | xz 5.8.5 | 2017 s |

Packages with libraries (zlib, popt, expat, file, xz) are built three times, for
the 68000, the 68020 to 68060 and the ColdFire.

## Python

Python 3.11.8 is built from Thorsten's spec, with these changes:

- `PyGC_Head` aligned to 4 bytes (`patches/python3/python3-gc-align.patch`):
  without it Python writes to wrong addresses (journal, 23 December 2026)
- modules are built into the program, as MiNT has no shared libraries:
  ssl, hashlib, sqlite3, lzma, gdbm, asyncio, decimal and cmath are new
- the package is 12 MB instead of 55: no test suite, idle, tkinter or
  ensurepip, and only one set of compiled files
- the build makes a Python of the same version for the build computer first

Threads don't work, so `python3 -m http.server` doesn't either (`HTTPServer`
instead of `ThreadingHTTPServer` does), and neither do modules written in C
that are not part of Python.

## Building rpm

SpareMiNT 2 builds rpm 4.15.1.1 itself (`specs/rpm.spec`, from Thorsten's
spec) instead of using his package. It needed four changes:

- the official `rpm-4.15.1.1.tar.bz2`; Thorsten's spec names an `.xz` he
  recompressed himself
- libmagic's compression libraries on the link line (our `file` is built
  with zstd, xz and bzip2; his older one wasn't)
- no `find-lang.sh`: SUSE's version asks the build machine's rpm which
  languages its `filesystem` package has and deletes the rest, which on
  Ubuntu is all of them
- the system named `mint`, not `mintelf`: configure takes the name from the
  toolchain (`m68k-atari-mintelf`), but rpm on MiNT looks for
  `platform/m68k-mint`, so without the rename it found no platform macros.
  The compiler names (`m68k-atari-mintelf-gcc`) stay, as they are ours.

rpm-build ships rpm's Python dependency scripts; it no longer requires
`/usr/bin/python`, which MiNT doesn't have. Its file list matches Thorsten's
package, plus three translations his build lost to `find-lang.sh`. perl and
timezone still come from Thorsten.

## nano, rsync, sudo, e2fsprogs, psmisc, git, perl

New specs for current versions; the old SpareMiNT specs were from about 2001.
All were run in ARAnyM (`test/spmtest.sh`), which found what the build
could not:

- **rsync 3.5.2** built without a complaint, then failed on its first copy:
  `flist.c` looks files up relative to the open directory, although rsync
  otherwise handles a missing `openat()`. After that fix it copied everything
  and never ended: its SIGCHLD handler had already collected the child, and
  mintlib's `waitpid(WNOHANG)` said "still running" for ever.
  libiconv's tables make up 1 MB of its 1.7 MB; kept, because
  `--iconv=ATARIST,UTF-8` converts file names between an Atari and a PC.
- **sudo 1.9.17p2**: no `mmap()` (it only wants zeroed memory) and no signal
  senders. Without /dev/urandom it fails instead of using its weak fallback.
  Password and permission code is unchanged. Tested: right and wrong password,
  NOPASSWD, a command that is not allowed, a user who is not listed.
  On a terminal it first failed: sudo then runs the command through a pty,
  which needs `MSG_WAITALL`, and its `poll()` hit a kernel bug (mint-gaps.md).
  The first tests had no terminal and passed. Test programs the way people
  use them.
- **git 2.56.1**: new spec without asciidoc (manuals from git's own archive),
  Perl, Python and Tcl. Repositories made on MiNT and on Linux were read by
  the other one, with links and permissions right. 2.x is the last line without
  Rust. https is built in but untested: the test machine has no internet.
- **perl 5.26.1** is our own build now. `perl-cross-mint.tar.gz`, which we
  thought was never published, is in Thorsten's source rpm. Same files as his
  package, plus a small `DynaLoader.pm`: without it, twelve modules with
  compiled code (Digest::SHA, Compress::Raw::Zlib, Time::HiRes, DB_File ...)
  were built into perl but could not be used. 5.26 is from 2017; an update
  needs a newer perl-cross.
- **minicom 2.11.1** (was 2.00 from 2001): keeps the screen size in its own
  variables, since our ncurses is built reentrant. It refuses a speed the port
  doesn't take, so the default is 19200 on /dev/modem1, the ST chip's limit.
- **arj 3.10.22**: the cross build gets the same output folder as the native
  tools it needs.
- nano, less, info and minicom now require ncurses, which has the terminal
  descriptions; alone they did not start. The tests always install everything,
  so they can't show a missing requirement.
- **Line endings over ssh**: every program run through our sshd wrote files
  with DOS line endings since OpenSSH 10.6p2-1, because Thorsten's patch that
  passes `UNIXMODE` on was lost in the update. Found because git over ssh
  failed ("bad revision"). Fixed in 10.6p2-3.
- `tools/rpmtool.py x` left files with several names (hard links) empty,
  except for the last name. rpm itself was never affected, nor were the
  libraries in the toolchain.
- **e2fsprogs 1.47.4** is FreeMiNT's branch, maintained by Miro Kropacek,
  with disk access through libIO. Tested on an image file: create, write and
  read back, damage, repair. It refuses a partition that is in use.
- **psmisc 23.7**: only pstree and killall; MiNT does not say which files a
  program has open (fuser). `/kern/PID/stat` has Linux's format, so the port is
  mostly the path. pstree starts at process 0, the kernel. pidof is not part of
  psmisc any more.
- **nano 9.4** only starts in the test; editing needs a person.

A quick way to test a few packages: unpack them straight into the test
machine's disk instead of installing the whole set with rpm (minutes instead
of 13). Files then belong to the build host's user, so give them to root
first; sudo and sshd check that.

## dash as /bin/sh

22 December 2026: all 177 packages were installed with a plain dash (184 KB,
no line editing) as `/bin/sh`, and the 24 packages with removal scripts were
removed and installed again. Every script works with dash. The run found
three mistakes that have nothing to do with the shell:

- chkconfig had ksh's scripts, copied by accident: it could not be removed
  (update-alternatives does not exist here), and would have rewritten
  `/etc/shells`.
- install-info unpacks manuals with gzip. Packages installed before gzip did
  not get into the info menu; info requires gzip now.
- findutils registered `findutils.info`, but its manual is `find.info`.

## OpenSSL 3.5

3.5.10 replaces 1.1.1p. Each program that uses it grows by about 1.1 MB (ssh
2.3 to 3.4 MB, curl 4.5 to 5.7 MB). Tested in ARAnyM: ssh with RSA, ECDSA and
Ed25519 keys and three ciphers, curl and wget over https, git over ssh. curl
8.24 only accepts certificates with a subjectAltName.
