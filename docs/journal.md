# Journal

What happened on each working day: what got done, what broke, what was
decided, and where the project stood in the evening. Newest day first, times
in Finnish time. Details are in the commit messages and in
[findings.md](findings.md); what MiNT lacks is in [mint-gaps.md](mint-gaps.md).

## 1 January 2027

**Done**
- findutils' own tests ran on MiNT, 265 files ([coreutils-tests.md](coreutils-tests.md)). One error in our
  package: find's messages had quotes in UTF-8 on a console without a language. Corrected. They also
  led to an error in the C library: `rmdir()` overwrites the name it gets (mint-gaps.md).
- dash can be `/bin/sh` now: `dash-as-sh on`, and `off` to go back. An update of bash keeps the
  choice. Nothing changes unless you call it. The complete install test passes with dash
  as `/bin/sh` as well.
- openssl had 6400 manual pages for programmers on every computer. They are in the new package
  openssl-doc; with them, rpm couldn't install openssl with 14 MB of memory. Now it can.
- make's own tests: it crashed with very long names (stack too small), and `make -O -j` wrote zero bytes, because of
  an error in the ext2 driver (mint-gaps.md). Both corrected in make 4.4.1-4. logrotate's
  `copytruncate` left zero bytes in a log for the same reason; corrected too.
- `apropos` and `whatis` never found anything: `makewhatis` in the package man looked for `/bin/gawk`. Corrected.
  `tools/check-paths.py` now looks for such paths in the scripts of all packages; it was the only one.
- That correction stopped the complete install test. The daily cron job runs `makewhatis` too, and now
  it really read all 11,000 manual pages, with a shell and a gzip for each: more than ten minutes. Now
  one gzip unpacks 100 pages, and links are left out. A test machine with 8,800 pages needs 80 seconds.
- `makewhatis -u`, the daily run, skipped every folder that had a list already, so new pages waited
  for the weekly run. Corrected; it needs 15 seconds when nothing is new.
- rpm made a complete copy of itself in memory for every script of a package. It uses `vfork()` now. With
  14 MB, 48 packages were updated in one go (in the emulator); before, rpm stopped at bash.
- The updater for EasyMiNT 2 works in the emulator: signed index, download over HTTP, rpm one package
  at a time, and it goes on after a power cut. Not released yet.
- The set with all this passes everything: the 201 checks of the install test, the upgrade from the
  published set, the 68000 set, and the Falcon with a 68060 in Hatari (only awk's two known failures).
- Online at 22:28, compared with the tested packages: the same, except for cmake (the build folder). 264 packages for
  68020 and up, 77 for the 68000.

## 30 December 2026

**Done**
- The set with the corrected file names, thttpd, portmap and unfs3 is built from scratch and passes
  everything: all 184 checks of the install test in one run, the upgrade from the published set, the
  68000 set, and the Falcon with a 68060 in Hatari (only awk's two known failures). 254 packages
  for 68020 and up, 75 for the 68000. Pushed in the night.
- The reason for the corrected file names: on MiNT, a name like `..\file` or `c:/file` in an archive or
  from a server led out of the folder. 23 packages check for it now ([file-names.md](file-names.md)
  has the tests, and what is left as it is).
- Online at 03:00, compared with the tested packages: the same, except for the build folder's name inside
  cmake.
- coreutils' own tests, more than 600 of them, ran on MiNT for the first time
  ([coreutils-tests.md](coreutils-tests.md)). They found errors that installing and using the programs
  had not shown. Corrected in coreutils: `cat file >> file` filled the disk, `truncate` couldn't make a
  file longer, `rm -i` named a random file type and didn't see write protection, `chown --from` never
  worked, `tee -p` stopped with an error, `seq` and `printf` misread hexadecimal numbers, and `touch`,
  `cp -p` and `install -p` only set even seconds. For the next set.
- tar, cpio and gzip keep the exact time of a file, for the same reason.
- Then the tests of sed, grep, diffutils and gzip, 267 of them. One real error: sed didn't replace
  while ignoring case (`s/A/x/I`). It uses its own search code now, not the old one of the C library.
  bash crashed in three of these tests, because the C library's `printf()` can't do very wide output
  (mint-gaps.md).
- The set with these corrections, tcpdump, psutils, recode, ispell and the games passes everything: all
  192 checks of the install test in one run, the upgrade from the published set, the 68000 set, and the
  Falcon with a 68060 in Hatari (only awk's two known failures). 260 packages for 68020 and up, 75 for
  the 68000. Pushed in the morning.
- On a real Falcon 060 the last test archive passes 24 of 25 checks. The one for bash failed because the
  machine's own `BASH_ENV` file printed an empty line; the test clears that setting now.
- Online at 09:23, compared with the tested packages: the same, except for cmake (the build folder) and m4,
  which was built with threads here and without them on GitHub. The published one was tested afterwards.
- The package bash is 5.3.20 now, with /bin/sh. bash 4.4 stays available
  beside it, as /bin/bash44 in the package bash44. 5.3's own tests give the same results as four days
  ago. It uses the C library's allocator, 4.4 its own: each is the better one for that version.
  One test, left out last time, found two errors: `read -t` in sh waited for ever at a terminal, and in
  bash it could give up too early at a pipe. Both corrected and checked with 40 calls.
- SpareMiNT 2 had no `ifconfig`, `route` and `mount_nfs`: they are part of FreeMiNT, and the test machine
  only talks to itself. New package mintnet-tools, built from FreeMiNT's source. Noticed while
  preparing the first installation on a Raven.
- The set with bash 5.3, bash44, mintnet-tools and a new openssh passes everything: all 194 checks of the
  install test in one run, the upgrade from the published set, the 68000 set (67 checks), and the
  Falcon with a 68060 in Hatari (only awk's two known failures). 263 packages for 68020 and up, 76
  for the 68000. Pushed in the afternoon.
- Real Falcons with the archive of 29 December: 25 of 25 on a 68060. On a 68030 with 8 MB free 22, one
  without enough memory, one that was also a lack of memory but looked like a wrong result, and https,
  whose connection is still reset. The test reports missing memory properly now.
- Tried in ARAnyM: SpareMiNT 2 in a folder of its own beside an EasyMiNT 1.9 system, chosen by a second
  mint.cnf. It starts with init, ssh and XaAES, and the old system starts again afterwards, unchanged.
- gawk's own tests, nearly 600 of them. One real error: a script that writes to more than 250 files
  stopped, because FreeMiNT says "no memory" there and not "too many files". For the next set.
- The tests of tar (244) and patch (49) found nothing to correct.

**Decided**
- bash 5.3 becomes the default without asking around; the old version stays for those who need it.
- dash as /bin/sh becomes an option when installing with EasyMiNT 2.

**Broke, and why**
- The first correction of `tee -p` used `poll()`, which doesn't report on MiNT that the program behind a
  pipe has ended: `tail -f file | head` didn't stop any more. Its own tests found it before it was
  published. It waits with `select()` again.
- The first clean build of the next set lost bzip2 to a memory error of WSL while reading drive C:, and
  nine packages with it. The build reads from the Linux disk now.

## 29 December 2026

**Done**
- The set with the faster openssl and the 15 packages that contain it is built from
  scratch: 240 packages for 68020 and up and 75 for the 68000, none failed.
- It passes everything: all 168 checks of the install test, the upgrade from the published
  set, the 68000 set (67 checks) and the Falcon with a 68060 in Hatari (20, and the three
  known failures there). Pushed in the morning.
- Online at 06:44: 240 and 75 packages, the downloaded ones are the same as the tested ones.
- One of those known failures is the test that signs with openssl, so it couldn't show whether
  the new code works on a 68060. Its input comes from awk, which that test machine can't run
  fully, so the file was empty. A direct test there passes: signatures with Ed25519, RSA 2048 and
  4096, P-256 and P-384, X25519 and ML-KEM, each checked in both directions against a PC.
- That check signs a file that doesn't come from awk now, and a new one checks two real
  certificates. In Hatari as a Falcon with a 68060, only awk's two failures are left. For the next set.
- The kernel stop in `changedrv()` is explained, and not by two processes that end at the same
  moment, as we thought. While the kernel frees a process's memory, it uses an entry of its own list
  that was freed a moment earlier. With memory protection that is a crash inside the kernel, which
  then ends the same process a second time (mint-gaps.md). Read from the emulator's memory after the
  stop. A program of 50 lines stops an unchanged FreeMiNT in one to three minutes now.
- New packages, all tried on MiNT with real work: gdb 14.2 (Vincent Riviere's port; new are
  attaching to a running program and the FPU registers), cmake 3.31.12, Tcl 8.6.17, expect 5.45.4 and
  ccache 3.7.12. Five C++ files take 88 seconds to compile in ARAnyM and 0.7 seconds from ccache.
- expect showed that our stty refused every change, on every terminal, since we have coreutils 9.7.
  Scripts that hide a password with `stty -echo` showed it. Two reasons, both in mint-gaps.md. The
  tests had only started stty; they use it now.
- cmake hung about once in five times, waiting for a program that had ended: GNU pth, which
  imitates threads, lost the signal. It works without pth.
- For mail and the web: fetchmail 6.6.10, procmail 3.24, tidy 5.8.0 and w3m 0.5.3 with the garbage
  collector it needs (gc 8.2.12, which knows MiNT now). fetchmail got 25 mails over TLS from a small
  server in Tcl and procmail sorted them, all on MiNT.
- ncurses builds on MiNT itself now, in 7 hours and 14 minutes (ARAnyM, without memory protection,
  because of the kernel stop above). The same 3982 files as in our package, and all descriptions of
  terminals are identical. One difference in the code: configure can try poll() and nanosleep() on
  MiNT, so that build uses them where ours uses select().
- The set with the eleven new packages passes everything: all 178 checks of the install test in one
  run, the upgrade from the published set, the 68000 set and the Falcon with a 68060 in Hatari (only
  awk's two known failures). 251 packages for 68020 and up, 75 for the 68000. Pushed in the evening.
- Online at about 17:30, compared with the tested packages: the same, except for the build folder's
  name inside cmake and for shar, whose configure had found a compress program on this PC.
- For the next set: thttpd 2.29, a small web server. On MiNT it sent 30 visitors a file of 5 MB each
  at the same time, checks passwords and runs CGI programs. It doesn't start by itself.
- Also for the next set: portmap 6.0 and unfs3 0.9.23, an NFS server. The old nfs-server only has
  version 2, which current Linux systems don't use any more. 113 checks pass on MiNT over UDP and TCP,
  with a client written for them: rights, groups, links, large positions, ten visitors at once.
  FreeMiNT's own nfs3.xfs works with it, too: two Ataris in ARAnyM copied, compared, moved and deleted
  files over TCP and UDP. Only a share mounted on its own machine hangs while writing (mint-gaps.md).
- For the set after that: tcpdump 4.99.7 with libpcap 1.11.1, psutils 1.17, recode 3.7.17, ispell 3.4.06
  and bsd-games 2.17 (adventure, hack, trek, tetris and about 30 more), each used on MiNT. libpcap got
  a module for the packet filter of FreeMiNT. In bsd-games, adventure needed random numbers of its own
  (its texts are encoded with them), and worm took its own timer for the end of the input.

**Decided**
- The next packages: gdb, cmake, ccache, Tcl and expect; fetchmail, procmail, w3m and tidy; an NFS
  server with portmap, thttpd, tcpdump and ppp; ispell, recode, psutils and bsd-games.

**Broke, and why**
- The clean build found that cmake wants the number of processors from a constant that only the test
  toolchain here had. It uses 1 on MiNT now.
- The install test stopped at a check with a loop that only computes. That is the freeze in
  mint-gaps.md: the kernel's process list, read from the emulator, shows the loop running and everything
  else waiting for a timer. The packages that are already online do the same. The check uses a loop
  with system calls now.
- procmail and fetchmail passed alone, but not in the complete test: procmail refuses rules in a folder
  that everyone may write to, and the test had made such a folder.
- Unpackers and download programs wrote outside their folder when an archive or a server had names like
  `..\file` or `c:/file`, or links to `u:/`. Nearly all of ours did: tar, unzip, 7za, wget, rsync and more. 23
  packages are changed; what each did before and does now is in [file-names.md](file-names.md), the test in
  `test/names`.
- Python waited the whole time limit for every connection, and git didn't see the output of parallel jobs:
  `poll()` ignores a request that asks for errors, too (mint-gaps.md).
- thttpd ended after its first CGI program: another effect of the kernel's error numbers when a signal
  interrupts poll(). select() has it too, because mintlib builds it on poll() (mint-gaps.md).
- thttpd and unfs3 let visitors out of their folder with names like `..\..\etc`, because `\` separates
  folders on MiNT too. Found before either was online, and fixed.
- A file name of 255 characters ends the program inside the kernel (mint-gaps.md).
- A package can't create a new folder in /, because that is drive U: on MiNT. The web pages are in
  /var/www, not in /srv/www.
- When a packet capture ends while a newer one runs, inet4.xdd stops the machine (mint-gaps.md). Our
  libpcap allows one at a time.
- The check that all sources can be downloaded failed for rhash now and then. The clock of the
  Linux part of the PC was two days behind after all the sleeping, and one of GitHub's servers had
  a certificate newer than that. Nothing was wrong with the package.

## 28 December 2026

**Done**
- OpenSSL's own tests for the changed parts pass on MiNT in ARAnyM (68040): big
  numbers, RSA, elliptic curves, ML-KEM and the test files for keys. 720 comparisons with
  the plain C code give the same results on a 68030 and a 68060 in Hatari.
- The kernel stop in `changedrv()` can be repeated now: a script that copies many files while
  short programs end in the background stopped the machine in 7 of 7 tries, usually after about
  13 seconds. Simpler versions of it don't, so the exact condition is still open.

**Broke, and why**
- The PC that builds everything went to sleep again and again, so the build took 14 hours instead of 2.5.

## 27 December 2026

**Done**
- The install test of the next set stopped at "rsync over ssh", with nothing on the
  screen. It wasn't the set: rsync's copies over ssh have hung now and then since we
  added rsync, about one in 15 when repeated. mintlib's `nanosleep()` calculates a wrong time
  left when a signal ends it (mint-gaps.md), and rsync then waits forever. rsync uses
  `usleep()` now, and the install test copies 40 times instead of once.
- The rest of that set passed a complete run: all 167 checks.
- Built again with the fixed rsync: 283 packages, none failed. All 168 checks of the
  install test pass, the 40 copies included; so do the upgrade from the published set
  (240 packages), the 68000 set (67 checks) and the Falcon with a 68060 in Hatari (20,
  and the three known failures there). Pushed in the morning.
- Online at 06:25: 240 and 75 packages, the downloaded ones are the same as the tested ones.
- The native ncurses build stopped again after 7 hours with "In changedrv() called from
  terminate", like the day before and again in `cp`, while it copied the finished files.
  That copy alone, 15 times on the same disk, works. Not explained yet.
- Petr's Falcon 030 can't reach public HTTPS servers
  ([issue 4](https://github.com/AtarianComputing/sparemint/issues/4)). With TLS 1.2 it is
  the time: GitHub's server closes the connection 60 seconds after it was opened, and the
  Falcon needs about 75, 51 of them for the certificates. With TLS 1.3 the server
  resets after 12 seconds, and that isn't explained.
- A reason for the long times is on our side. OpenSSL multiplies 32-bit numbers to 64 bits
  all the time; a 68020 to 68040 has an instruction for it and a 68060 doesn't. GCC makes our
  programs for all of them and calls a function every time instead. openssl has its own
  inner loops now and chooses them by the processor. On a Falcon 030 in Hatari, an RSA 2048
  check takes 0.28 instead of 3.2 seconds, P-256 3.1 instead of 12.8, and X25519 1.9 instead
  of 3.1. Hatari counts the new instruction too short, so a real Falcon gains less.

**Decided**
- The faster multiplication goes into openssl only. The compiler's settings stay as they are.

## 26 December 2026

**Done**
- libunistring is built on MiNT, too, with the same files: 44 packages. It works
  only when the machine has just been started. bash grows to 37 MB while it runs
  that configure, and every process it starts needs a copy of that memory.
- dash crashed in functions with thousands of commands ("Bus Error"), because it
  needed more stack for every command. Found with the same configure. Such lists
  are handled in a loop now; 20000 commands work with the small stack.
- A second, worse bug in dash: every subshell that runs a program and then another
  command, such as `(true; true)`, crashed, and so did here-documents longer than a
  pipe holds. It is the kernel's `vfork()` bug from mint-gaps.md, which turned out to
  be wider than described there. dash always uses `fork()` now. bash, mksh, zsh and
  tcsh passed the same tests. The install test only ran one script with dash; it
  tests all of this now.
- libunistring's configure, 526 checks, on MiNT: bash 1193 seconds and 40 MB, dash 348
  seconds and 1.7 MB, with the same results. bash is slow because it uses mintlib's
  allocator, which wastes memory with growing texts. A test version with bash's own
  allocator needs 410 seconds and 5.5 MB. bash's own test suite gives the same results
  with both, so the next set has it.
- bash 5.3 on MiNT (branch `bash5`, not in the set). Its here-documents hung: newer
  versions of bash write them into a pipe when they fit, and the build measures the
  pipe size on the PC (65536 bytes; MiNT's `pipe()` holds 8191). Set to 4096 like on
  FreeBSD, and all sizes work. People building bash for the Hurd had the same. The
  same configure needs 452 seconds and 3.1 MB with mintlib's allocator, and 499 seconds
  and 5.9 MB with bash's own. So 5.3 doesn't have 4.4's memory problem.
- bash 5.3's own tests showed a fault in mintlib: `printf("%F")` prints like `%G`, a wrong
  number without a message. bash and dash are affected (mint-gaps.md). The other
  differences in those tests come from the test machine or from things MiNT doesn't have.
- Found on the way: our bash is called 4.4.23, but the last official patch, 23, is not
  applied. The spec was like that in RPMint. It comes with the set after this one.
- Shells didn't work inside screen at all, for two reasons. mintlib's `setsid()` gives
  up in a process without a terminal, so the shell didn't own its window and MiNT
  stopped it. And `select()` can wake up early, which readline 8.3 (new here since 22
  December) takes for a timeout: bash ended at its first prompt. The install test only
  ran `sleep` and editors in screen. Both are fixed for the next set, with a test.
- bc had no line editing: its configure couldn't link readline and left it out without
  a word. Fixed for the next set, too; the build stops if it happens again.
- Petr ran the whole second test archive on the Falcon 060: all 158 programs start
  and all 23 checks pass.
- The set with bash's own allocator, the dash fixes and libunistring was pushed at 20:00
  and online at 22:05: 240 packages for 68020 and up, 75 for the 68000, the same
  contents as the tested ones.
- The second ncurses build on MiNT ended after 6 hours 50 minutes with "FATAL ERROR. You must
  reboot the system": the kernel stops if two processes end at the same moment
  (mint-gaps.md). The memory log that ran beside it started many short programs and made
  that more likely. It runs again with a log that doesn't.
- Petr's final report (issue 3) has the Falcon 030, too: 157 of 158 programs start and 18
  tests pass (153 and 12 with the first archive). bzip2 and curl ran out of memory. The
  test script runs in dash instead of bash now, chooses settings that fit the free
  memory, tells missing memory from wrong results, and lists the running programs, as
  Petr suggested. In Hatari with 8 to 9 MB free, the old script fails with bzip2 and
  leaves out xz and zstd, and the new one passes all 23. curl's failure didn't show up there.
- [Issue 4](https://github.com/AtarianComputing/sparemint/issues/4) is about public
  HTTPS on the Falcon 030: what takes the time, and the new certificates folder.

## 25 December 2026

**Done**
- 43 packages are built on MiNT itself so far, with the same files as the
  cross-built ones. New since yesterday evening: dos2unix, diffutils, findutils,
  grep, gawk, m4, nano, rsync and tar, and the libraries zlib, expat, popt and
  file (libmagic), and in the evening flex, libassuan, libgcrypt, libksba, libpsl,
  ncurses (7 hours), newt, readline and xz.
- Libraries built on MiNT are for all three CPUs now, as in the published
  packages. Before, only the computer's own CPU was built: file stopped with an
  error, and zlib would have made an incomplete package.
- bzip2 and giflib made their manuals with xsltproc, which SpareMiNT doesn't
  have. They take the finished ones of their source archives now. xz and libpsl
  leave out translations on the Atari, too.
- Ten specs asked for packages by names that don't exist here.
- Built on MiNT overnight: bash, bison, bzip2, curl (3 hours 11 minutes, for
  all three CPUs), gdbm, giflib, jpeg, libidn2 and libpng. flex and libassuan failed and are
  corrected: flex linked a helper program without libintl, and libassuan looks for
  gpg-error-config, which is part of rpm-build-sparemint now.
- **The curl freeze is fixed on real hardware.** Petr tested the second archive on
  the Falcon 060 (10:03 and 10:13): local HTTP and public HTTPS with TLS 1.3 and a
  verified certificate work, nothing freezes. So the cause was the `cas`
  instruction (issue 3).
- On the Falcon 030 (16 MHz, 14 MB) curl starts now, and HTTPS with a local server
  works in 46 to 52 seconds (Petr). Public servers close the connection. Measured in
  Hatari: reading all 113 root certificates takes 22 seconds, in which the server
  hears nothing. ca-certificates stores each in a file of its own now: 0.3 seconds.
- lynx never could do https: its configure had left it out without a word. Fixed,
  and the build stops if it happens again. All other programs that need OpenSSL have it.
- For EasyMiNT 2: an EasyMiNT 1.9 system made from its original files was replaced
  by SpareMiNT 2 on the same partition while it was running, and brought back
  with every file the same. After a power cut in the middle of a move, e2fsck can
  put a folder into lost+found; the script finds it again by its number. A full
  disk and the old users with their passwords are tested as well.
- EasyMiNT 2 has a logo, drawn by AtarianComputing: a mint leaf with a check mark.
  Its repository has a new first page, and the design is up to date (12:40).
- libpsl was built with the list of domain endings of the build computer
  (October 2023) instead of its own (August 2026). Found because the build on MiNT
  has no such file. Fixed; curl, wget and the others that contain it follow.
- New in mint-gaps.md: `futimes()` of mintlib rounds times to even seconds.
- The set was built from scratch (283 packages, no failures) and pushed at 20:10
  after all tests: Falcon 060 in Hatari, every program compared with the last set,
  install test, upgrade from the published set, and the 68000 set. Updates in it:
  bzip2, ca-certificates, curl, giflib, libpsl, lynx, opkg, rpm-build-sparemint,
  tin and wget.
- Online at 23:10: 240 packages for 68020 and up, 75 for the 68000. The published
  packages have the same contents as the tested ones, and all links to the sources
  work.

**Open**
- libunistring didn't build on MiNT: at the end of its very long configure, bash
  couldn't start another process ("fork: Cannot allocate memory", at 256 MB), and
  configure carried on with wrong results. None of the other build logs has this
  message. (Solved on the 26th.)
- ncurses built on MiNT had two extra files, named after descriptions of terminals.
  Corrected for the next set.
- ncurses contains a link to a README on the build machine, which leads nowhere on
  an Atari. Corrected for the next set, and `tools/check-paths.py` finds such links.

## 24 December 2026

**Done**
- The set with the smaller programs was pushed at 00:49; GitHub had built it
  by 04:15: 235 packages for 68020 and up, 74 for the 68000, and the second
  test archive for real machines.
- `tools/check-live.py` compares the published packages with the ones that
  were tested, file by file, and `tools/check-paths.py` finds scripts and
  programs that refer to the build machine.
- New package texinfo with makeinfo. Packages with manuals need it when they
  are built on the Atari, and it makes Info, text and HTML files.
- New package rpm-build-sparemint: rpm builds our source rpms on MiNT. gzip and
  which came out the same as the cross-built ones, except that gzip had no
  zless, because its configure looks for less.
- Eight more packages built on MiNT itself (bc, cpio, diffstat, less, make,
  sed, time, tree), with the same files as the cross-built ones, then ed and
  patch.
- New package tcsh 6.24.16. Its line editing, completion and job control work
  on MiNT.
- New games: moon-buggy 1.1.0 and sl 5.02.
- `test/falcon060.sh`: the test in Hatari as a Falcon 060 is one script now. It
  takes 8 minutes and tells known failures from new ones.
- `bootcheck` checks ext2 partitions at boot. Tested on MiNT: a clean
  partition, one after a crash, one after a normal halt, and a damaged one,
  where it stops and asks. e2fsck can check the partition it was loaded from,
  because MiNT unmounts it as long as no file on it is open. The idea is from
  AtarianComputing's own mint.cnf; EasyMiNT keeps copies of the programs on C: for this.

- The set with the new packages was pushed at 14:36 and online at 15:09: 240
  packages. The published files are the ones that were tested, except lynx:
  its configure had looked at the build machine's own ncurses, telnet and
  brotli. Fixed for the next set.
- For the set after it: libarchive 3.8.12 and mp4v2 2.1.4 (both with security
  fixes), Ghostscript 10.08.1 (security fixes), lzip 1.26, cflow 1.8, dos2unix
  7.5.7, sharutils 4.15.2 and pkgconf 2.5.1. bsdtar writes 7-Zip and xz
  archives with less memory now instead of giving up. When info is installed, it
  adds the manuals of the packages that were there before it to its menu.
- That second set was pushed at 20:44 and online at 20:58.
- For native builds: rpm-build-sparemint brings the usual tools along, 30 specs
  name the libraries they need, and `tools/check-buildreqs.py` finds what is
  missing. findutils, grep and gawk were built on MiNT, which makes 17 packages.
- The install test checks now that memory protection is on and works: one
  program tries to read the memory of another and must be stopped.

**Broke, and why**
- mc can't open zip files: its helper calls `unzip` with a path of the build
  machine. glib-genmarshal, glib-mkenums and psl-make-dafsa call a `python`
  that no package has (it is `python3`), and Magick-config and libarchive.pc
  had paths of the build machine. All fixed for the next set.
- texinfo could not be installed: it asked for "perl >= 5.00405", which rpm
  reads as 5.405, newer than our Perl. The packages had only been tested with
  dependency checks off; the install test found it. `tools/check-deps.py` now
  compares the versions of the whole set, and a set with such an error is not
  published.
- findutils never finished building on MiNT: the system sometimes stands still
  while a program only computes, and one of configure's tests measures speed
  that way. Builds on MiNT leave that test out now.
- aalib had its text screen driver only in the published package: its
  configure looks for ncurses.h in the build machine's own /usr/include, and
  only GitHub's machine has one. Now it doesn't depend on that.
- groff had sample PDFs and fonts for PDF files only when the build machine
  had Ghostscript. Now it never uses it.
- rpm-build's Python scripts called `python`, too, and took Python 3.11 for 3.1.
- Building `which` on MiNT never ended: all files in its archive are from
  1970, MiNT has no dates before 1980, and make ran configure 27 times before
  the test was stopped. The rules for building on the Atari now raise such
  dates.

**Measured**
- The new test archive ran to its end in Hatari as a Falcon 060, and curl
  reports "Connection refused" as it should. Three tests fail there because
  that setup lacks the 68060's software for functions such as `fetox`; on a
  real Falcon 060 they passed with the first archive.

## 23 December 2026

**Done**
- Everyday commands that SpareMiNT 2 lacked: which, time, bc and dc, ed, units,
  dialog, lynx, vim (and vim-minimal, a small `vi`), the useful small programs
  of util-linux (cal, column, getopt, hexdump, logger, whereis...), and telnet,
  tftp, whois and hostname from inetutils. `more` is less under another name.
- Services: sysklogd (`syslogd`), cronie (`crond`), logrotate, and in
  inetutils-servers inetd with an ftp and a tftp server, switched off at first.
  Until now sshd, su and useradd complained about a missing `/pipe/log` each
  time, because there was no log daemon.
- Also screen, Universal Ctags, indent, gnupg 1.4, figlet, lrzsz (zmodem), zsh,
  joe, hexedit, diffstat, gperf, dos2unix, mutt and libtool. autoconf, automake
  and libtool build a small library on the Atari (in ARAnyM).
- With screen the test script can type into full-screen programs. joe, hexedit,
  nano and vim are now tested by editing a file with them.
- `locate` has a daily job that fits MiNT's folders.
- Eight more from the old SpareMiNT: pcre2, lzo, cflow, cproto, netcat, sharutils,
  sox and lzip.
- Python 3.11.8, Midnight Commander 4.8.33 with GLib 2, rcs, byacc, gifsicle and
  ncftp.
- Ghostscript 10.04, links, cvs, tin, mtools, ncdu and antiword.
- A test for real hardware ([testing.md](testing.md)): one archive to unpack and
  one command, nothing to install.
- Shells timed in Hatari (Eero Tamminen's advice): on a 16 MHz Falcon dash
  starts in 10 ms, our bash as `/bin/sh` in 122 ms (findings.md). The same test
  showed that every program needs an FPU, which the README did not say.
- A second set for machines without an FPU: the base system built for the
  68000. All its programs start on an emulated Mega STE.
- `ping` works for ordinary users too. The test machine had unpacked its files
  as user 1000, so that its "setuid root" programs were nothing of the kind.
- The build stops if a package contains a program for the PC. ed did: its
  configure script ignores `--host`.

**Broke, and why**
- The clean build found four packages that only built here: lame 4.1 came
  before mpg123, which it needs; ping's file was read-only when its stack was to
  be set; mksh's server was down; procps used a constant that only our older
  toolchain had.
- vim stopped for ever at `:syntax on`: a compiled `while` loop started again
  from the beginning. vim fills in the end of the loop through the wrong
  structure, which only works where structures are padded to 4 bytes.
- screen ended as soon as a program inside it changed the terminal mode, so vim
  or nano never started. mintlib's `read()` fails there (see mint-gaps.md).
- The full install test stopped in `pgrep`: it happened to be process 999, the
  highest number, and then the kernel's list of processes has no end. ps, top
  and killall stop there now.
- The upgrade test found that nobody with gnucobol could have updated: it asked
  for gcc, a new package, and rpm refuses the whole list then. It only
  recommends gcc now.
- Programs started by cron wrote DOS line endings, because cron gives them a
  fresh environment without `UNIXMODE`.
- Python crashed at the start on MiNT, but not under plain TOS. Its garbage
  collector keeps flags in the lowest two bits of addresses, so they must be
  multiples of 4; a 68k compiler only makes them even. It wrote to the wrong
  place, and MiNT's memory protection noticed.
- make crashed when sed was to be built on the Atari itself: mintlib's
  `strndup()` reads on behind the part it is to copy. With make's own version,
  gzip, sed and make build natively in ARAnyM.
- `wc` crashed with larger files: its buffer of 256 KB was on a stack of 256 KB.
  Petr reported it with tests on a Falcon 030 and 060, our first results from
  real hardware ([issue 1](https://github.com/AtarianComputing/sparemint/issues/1)).
  Our tests had only used small files.
  `tools/check-stack.py` found nine more programs that could need more stack
  than they have, crond and flac among them.
- libffi and ldg could not be linked with: their assembler parts still had the
  underscore of the old compiler before each name. No program in the set used
  them, so nothing had shown it. `tools/check-libs.py` now looks for this in
  all libraries.
- For root, `[ -x FILE ]` was true for every file, so `chmod -x` did not switch
  off a service. A fault in mintlib's `access()`, fixed in our toolchain.
- Petr ran the hardware test on a Falcon 030 and a Falcon 060. On the 030, with
  7.3 MB free, 153 of 158 programs start; curl, gawk, openssl and sqlite are
  too large for its memory. On the 060 all start, but curl freezes the machine.
  Hatari showed why, set up as a Falcon with a 68060: curl uses a `cas`
  instruction on an address that is not a multiple of 4, which a 68060 leaves to
  software. ARAnyM is a 68040 and can do it. curl, OpenSSL and GLib don't use it
  any more; `tools/check-060.py` looks for it in all programs.
- tin could not be installed next to mutt: both contained two of the same
  manual pages. The upgrade test found it, and `tools/check-conflicts.py` now
  looks for such files in the whole set.
- The first run of the new comparison test stopped the emulator, in `expiry`.
  Not the package's fault: our test disk had left out the file's last block,
  a single zero byte, and the kernel's `_mint_bzero()` fails there.

**Smaller programs**
- Two reasons for the size: functions that a program never calls, and libiconv's
  tables for the old Chinese, Japanese and Korean character sets, 850 KB in each
  of 48 programs.
- The linker option `--gc-sections` leaves out the unused functions. Markus
  Fröschle recommended it on the FreeMiNT list in 2024; since mikro's fix to the
  linker in September 2026 it has an effect.
- Our own programs get a libiconv without those tables, except where they are
  needed (mail, news, web, manuals, archives, translations, vim). The package
  for the Atari stays complete. `test/iconv/compare.c` found no difference in
  the other 159 character sets.
- On piku's advice: `test/compare.sh` runs the same commands with the old and
  the new programs and compares what they write.
- The comparison also found old faults: hexdump printed wrong addresses (fixed
  the way util-linux did it later), Perl lacked most character sets, and `cp -a`
  reported an error for every symbolic link.
- The full build stopped at three packages because of the new option. gnucobol's
  configure cuts "-g" out of `--gc-sections`, arj looks for a mark in its own
  program that the linker had removed, and libtheora wanted to build an example
  that cannot be linked. In SDL_sound, configure switched on FLAC and Vorbis
  without telling programs that use the library; it stays as it was. All 235
  packages were then searched for the same mistakes.
- rpm cut off macros longer than 2 KB. Found while preparing rpmbuild for use on
  the Atari itself, where sed now builds from its source package.

## 22 December 2026

**Done**
- The package site went from 64 to **169 packages**, with our own rpm 4.15.1.1
  and the logo (build of 06:37, live around 09:00).
- Checks to run before every push: the build order check, a clean build from
  scratch like GitHub's, and a comparison of configure results.
- Source rpms for every package (153 of them), linked from the site. The build
  stops if one is missing. Each one was unpacked and prepared on its own to
  prove it is complete.
- The toolchain follows the current mintlib (four of our five patches are gone),
  stops on any error, and tests C and C++ at the end. The commits it was built from are published.
- libsndfile with MP3 and Opus support.
- BusyBox built and measured (findings.md). As `/bin/sh` a plain dash is the
  better choice; its awk is a ninth of gawk's size.
- Forms for reporting bugs, and for reporting what works.
- A new logo: the box alone, in mint green. Nearly square, so it also works as
  a small icon.
- New ports with new specs: nano 9.4, rsync 3.5.2, sudo 1.9.17p2, psmisc 23.7
  (pstree and killall), and FreeMiNT's own e2fsprogs 1.47.4 (maintained by
  mikro). All were run in ARAnyM, not only built.
- git 2.56.1 (Thorsten's was 2.21): commits, merges, and clones and pushes over
  ssh. Repositories go back and forth between MiNT and Linux.
- minicom 2.11.1 and arj. nano, less and info now bring in the terminal
  descriptions they need.
- perl is our own build, and twelve modules work that never did. timezone is
  the last package that isn't built here.

- On the branch `next`, for the following push: OpenSSL 3.5.10 with curl 8.24,
  timezone 2026f as the last package that wasn't built here, newer expat,
  libidn2, libpsl, nghttp2 and wget, and a tool that lists which packages have
  a newer version upstream (104 of them).
- Also on `next`: zlib 1.4, xz, libpng, libxml2, tar, sed and tree, then gzip
  1.15, patch 2.8.1, grep 3.12, diffutils 3.12, sqlite 3.55, libarchive 3.8.11
  and libexif 0.6.26. `tools/rebuild-bumps.py` finds the packages that contain
  a changed library, so that rpm offers those as updates as well.
- All install scripts run with dash as `/bin/sh`.
- The set on `next` went through everything in the evening: all downloads from
  an empty folder, a clean build, an install of all 177 packages, and for the
  first time an upgrade from the published set (62 packages, with `rpm -F`;
  changed files in `/etc` are kept).

- Late evening: **a compiler for the Atari.** gcc and g++ 13.5, binutils 2.42 and
  mintlib as packages, from the same commits as our cross toolchain.
  `./configure && make` works in ARAnyM.
- 50 more packages updated, among them freetype 2.15, tiff 4.7.1, libwebp
  1.6.0, FLAC 1.5, lame 4.1, gawk 5.4.2, findutils 4.11, make 4.4.1 and readline
  8.3.
- GitHub's builds use finished packages again if nothing in them changed: 38
  seconds instead of 98 minutes for an unchanged set, with identical files.
- Manuals for `ls`, `cp` and 100 others of coreutils (they were never in our
  package), the info reader, `/etc/services` and `/etc/protocols`, and the
  wide character libraries of ncurses. GnuCOBOL works: it needs the compiler.
- procps-ng 4.0.8: `ps`, `top`, `free`, `pgrep`, `pkill`, `w`, `watch` and
  `tload`. SpareMiNT 2 had no `ps` at all. Mark Duckworth (piku) pointed to
  the first port, 3.3.2 from 2015, which showed that `/kern` has what they
  need. The patch for the current version is new.
- Found with `watch`: a FreeMiNT fault when a child calls `vfork()` right
  after `fork()` (see docs/mint-gaps.md).
- xz adapts to the memory. Its default level failed on Ataris with less than
  about 100 MB.
- A test that starts every program once (511 of them). Five crashed; all are
  fixed or gone.

**In the clean build of the afternoon:** 161 source packages, 177 packages, no
failures.

**Broke, and why**
- The first clean build stopped at once: our mintlib patches no longer applied
  to the current mintlib. GitHub's saved toolchain had hidden that.
- The second one lost C++: one step of the toolchain build failed, and the
  script carried on. 29 packages failed because of it.
- rsync built and installed, but its first real copy failed and then hung. The
  copy used functions MiNT doesn't have; the hang came from mintlib's
  `waitpid()`. Only running it in ARAnyM showed either.

- git over ssh failed, and that led to a bug on the site since 20 December:
  programs run through our sshd wrote files with DOS line endings. Fixed in
  OpenSSH 10.6p2-3.
- sudo passed its first tests and still failed on a real terminal. One of the
  reasons is a bug in the kernel's `Fpoll()`; sudo now uses select instead.

- GitHub's build of the 177 packages failed after two hours on the last but one
  package: arj's source had no address. The local builds had the archive lying
  around. `tools/check-sources.sh` now downloads everything into an empty
  folder before a push, and every archive has a checksum.
- ftp.gnu.org was unreachable in the evening; the build uses a GNU mirror then.
- rpm crashed with a bus error on one of the new packages. Not the package's
  fault and not rpm's: the kernel's `_mint_bzero()` clears far too much when
  asked for one or two bytes at certain addresses, and our test disk image had
  a file that led to it. Found, proven with a small program, and written down
  in mint-gaps.md.

- bsdtar never worked: the published 3.3.2 can't read a folder, and 3.8.11
  could, but failed on symbolic links, because MiNT numbers file types its own
  way. It had never been run, only built. Fixed on `next`, and part of the
  install test now.

- **`/bin/sh` had a bug that stopped every larger `make`.** It was a small bash
  without job control, and in that variant the first command in `( )` can get
  the exit status of an earlier subshell. Only compiling on the Atari itself
  showed it.
- `df` crashed on every call, `pkg-config --libs` and lame crashed for want of
  stack, ImageMagick's PNG files ended after 8 bytes, and find could not read
  `/dev` and `/kern`. All had been on the site for days: installed, never run.
  270 of 516 programs had the smallest stack; they get 256 KB now.
- libwebp's new library was missing a part, freetype's settings for other
  programs were wrong, FLAC and lcms2 asked for threads. Building everything
  that depends on them showed it before the clean build did.

- The clean build failed on libgcrypt after we dropped a mintlib patch as
  unneeded. libgcrypt was the reason for that patch, and its description said
  so. It is built without the part that needs it now.

**Decided**
- Nothing is pushed without a clean build, and an install test when behaviour
  changes.
- mmap: no emulation for all packages. If a package can't work without it, a
  small library for that package only.
- Kernel changes are a last resort, after discussion.
- This journal and the list of MiNT gaps.

## 21 December 2026

**Done**
- 35 more of Thorsten Otto's packages: SDL 1.2 and its libraries, image and
  video codecs, autoconf, automake and more. 169 packages installed in ARAnyM.
- rpm 4.15.1.1 built from the official source instead of using Thorsten's
  package.
- 20 packages rebuilt whose install scripts never registered their info pages.
- The logo: a mint sprout growing out of a shipping box.
- All 51 install scripts checked with dash and checkbashisms. One was wrong
  (dhcp) and is fixed.

**Broke, and why**
- 20 packages failed on GitHub that had built locally: archives without a
  working address, and libraries left over from earlier local builds.
- Then three builds in a row failed on rpm, each time because the local build
  folder had something GitHub's didn't (popt built with gettext, elfutils built
  before rpm). That led to the clean build the next morning.

**Decided**
- rpm stays at version 4 (the README says why).
- BusyBox is a port to consider, first as an optional package. Suggested on
  the forum.

**In the evening:** the site still served the 64 packages from before.

## 20 December 2026

**Done**
- 54 more of Thorsten's packages, then groff, less 710, man, tiff, ImageMagick
  and help2man: 130 packages installed in ARAnyM, and `man` shows pages.
- The system boots through a real init (MiNTOS by Stephen Usher), with
  mingetty, login and sshd started at boot. Shutdown takes 2 seconds.
- curl 8.17.0 and libssh2 1.11.1, replacing versions from 2016 and 2017 with
  many known security holes.
- 29 archives that existed only in Thorsten's source rpms are mirrored in this
  repository.

**Broke, and why**
- `scp -q` crashed: mintlib's `getaddrinfo()` wrote past the end of its memory
  and hit ssh's key. Fixed in our toolchain.
- The "machine freeze" was bash: MiNT reports an unlimited number of
  processes, and bash 4.4 looped forever over it. The kernel was fine.
- The evening's builds failed on GitHub: six packages needed things only the
  local machine had.

**Measured**
- OpenSSL 3.5 against 1.1.1: programs about 1.1 to 1.9 MB bigger, new
  connections about 8% slower.

**Decided**
- All packages come before work on EasyMiNT 2.
- bash 5.3 builds, but which version to ship is a question for the community.

## 19 December 2026

The first day in public.

**Done**
- Build system, GCC 13 toolchain and the ARAnyM test machine.
- The base set: 50 packages built, 54 installed together with Thorsten's perl,
  rpm and timezone.
- The package repository: GitHub builds the packages and publishes the site.
  First complete build in the evening.
- The network set: OpenSSH 10.6p2, tnftp and CA certificates. ssh, scp and
  sftp work in ARAnyM.
- The README's history and credits.

**Broke, and why**
- Thorsten's packages were hard to install on a real Atari: rpm didn't
  recognise the CPU, and unpacking them needed about 65 MB of memory. Ours use
  gzip and install on a 44 MB machine.
- The first two GitHub builds failed on toolchain paths, and three packages
  failed only on a fresh machine.

**Decided**
- The baseline is the newest version Thorsten Otto or Vincent Rivière
  published. Newer versions follow once the base is solid.
- Libraries for 68000, 68020-60 and ColdFire; programs for 68020-60.
- C: is always a FAT partition, since TOS can't boot from ext2.
- A full Unix-like system with init and rc scripts.
