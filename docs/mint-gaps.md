# What MiNT and mintlib lack

Things Unix programs expect and MiNT, mintlib or the toolchain don't have or
do differently, and how SpareMiNT 2's packages get around them. Use it when
porting a package (is this error known?), and when something is fixed upstream
(which workarounds can go?).

This is not a complaint list: much of it can't be done on a machine without
paging, and most programs work without it.

## Bugs with a workaround here

| What | Effect | Packages and workaround | Upstream |
| --- | --- | --- | --- |
| `waitpid(WNOHANG)` returns 0 ("still running") for a child that is already gone, instead of -1/`ECHILD`. On purpose, in `unix/wait4.c`: Guido Flohr expected 0 there (MiNT list, 25 April 1998), but POSIX says `ECHILD`. | Programs that wait in a loop wait forever | rsync: looks for a remembered status (`patches/rsync/rsync-waitpid.patch`). Also hangs BusyBox's rpm2cpio (not packaged) | not reported yet |
| `nanosleep()` calculates a wrong time left when a signal ends it: after a pause that ran over, across a full second, it returns -1 second and a valid nanosecond part. Called again with that, it waits forever. With `NULL` as the second argument (allowed) it writes to address 0 | Programs hang now and then, or stop with "Bus Error" when a signal arrives | rsync over ssh hung in about one of 15 copies: uses `usleep()` now (`ac_cv_func_nanosleep=no` in the spec). 15 other packages contain the function, not known to hang | not reported yet |
| `getaddrinfo()` with `AI_CANONNAME` writes past the end of its memory | Crashes; `scp -q` always failed | Toolchain: `patches/mintlib/0005` | not reported yet |
| `sysconf(_SC_CHILD_MAX)` returns 0x7fffffff (unlimited) | bash 4.4 loops forever once a background job has ended | bash: limit switched back on (`patches/bash/bash-4.4-childmax.patch`) | bash's side; 5.3 needs no patch |
| GCC 13 with 68060 tuning at -O2 writes an invalid `sub.l` | The assembler stops | coreutils: `dd.c` built at -O1 | m68k-atari-mint-gcc#54, duplicate of GCC bug 115010 |
| Kernel: a file name of 255 characters or more overwrites a byte behind its buffer (`PATH_MAX` is 255, `relpath2cookie()` writes 255 characters and a zero). `sys/filesys.c`, `do_open()` | The program that opens or creates such a name is ended in the kernel, "MEMORY VIOLATION" | unfs3 and thttpd refuse names over 254 | not reported yet |
| Kernel: `\` separates folders like `/`, and `c:` at the start of a name is a drive | A program that only checks for `/` and `..` lets `..\file` and `c:/file` out of its folder | 25 packages check for it: [file-names.md](file-names.md) | how MiNT works |
| Kernel: `Fsync()` writes back all file systems, also mounted NFS ones (`sys_fsync()` calls `sys_s_ync()`) | An NFS server whose own share is mounted on the same machine waits for itself until the time limit | unfs3's description says not to do that | not reported yet |
| Kernel, inet4: `bpf_release()` walks its list with `&bpf->link` instead of `&bpf2->link`. `sys/sockets/inet4/bpf.c` | When a packet capture ends while a newer one runs, the machine stops: "bpf not in global list" | our libpcap allows one capture at a time | not reported yet |
| Kernel: a process can have 8 groups (`NGROUPS_MAX`), Linux clients send up to 16 | `setgroups()` fails | unfs3 uses the first 8 | how MiNT works |
| Kernel: packets from a network card are only looked at when a process switches | An idle machine answers a ping after 0.4 seconds on average (ARAnyM, no desktop) | unfs3 wakes up 50 times a second while it is used | not reported yet |
| mintlib `getrpcent()`: splits a line at the first space, only without one at tabs, and never finds the other names | Names from `/etc/rpc` are missing | portmap's `/etc/rpc` has only spaces | not reported yet |
| mintlib: `lutimes()` is declared but doesn't exist | Doesn't link | unfs3 leaves the date of links alone | not reported yet |
| Kernel `Fpoll()`: a request with `POLLERR` or `POLLHUP` in `events` is taken as invalid, and the descriptor is ignored until the time limit. POSIX: these are ignored in `events`. `sys/dosfile.c`, `LEGAL_INPUT_FLAGS` | Python waited the whole time limit for every connection; git didn't see the output of parallel jobs | both ask only for reading and writing | not reported yet |
| Kernel `Fpoll()`: when a signal interrupts it, each closed descriptor in the list is still counted on top of `EINTR` (-128), so `poll()` fails with -127, `ECHRNG`. It also waits instead of reporting them at once. `sys/dosfile.c`, `sys_f_poll()` | Programs using poll or select and signals fail at random. mintlib's `select()` is a `poll()` in which every number that isn't watched is descriptor 0, so a daemon that closed its standard input gets -128 plus the number of those: any error at all | sudo: `--disable-poll` (uses select, standard input stays open); thttpd: descriptor 0 stays open on /dev/null | not reported yet |
| `getgrnam()`, `getgrent()`: a group without members gets one member with an empty name (`pwdgrp/grp.c`: the line's end counts as a name) | Programs think the group is in use | shadow: userdel kept the user's group, so the name could not be used again (`shadow-4.1.4.3-mint-emptygroup.patch`) | not reported yet |
| Kernel `_mint_bzero()`: asked to clear 1 or 2 bytes at an address that isn't a multiple of 4, it can clear everything up to the end of the memory (`size -= cruft` goes below zero) | "Bus Error" when a program reads one or two bytes from `/dev/zero`, or from the end of a file whose last block was left out (a hole). `mke2fs -d` leaves out blocks of zeros, so disk images made with it have such files; rpm then crashed on a package | Packages: none needed. Test machine: those files are copied in again (`test/spm-machine.sh`) | not reported yet |
| Kernel, `bios_getdev()` in `biosfs.c`: `open()` on the folder `/dev` itself follows a null pointer | The program dies with "Bus Error": `df /dev`, `find /dev` | findutils: reads folders with `opendir()`. coreutils: df uses `stat()` only (`patches/coreutils/coreutils-mint-df.patch`) | not reported yet |
| Kernel: a program calls `vfork()` (also through `system()`) while a copy of it made with `fork()` is running: a child does it while its parent waits, or a parent while its child still works | One of the two continues with a wrong stack and dies with "Bus Error". Not if the child sleeps for a second first. The cause in the kernel is not known yet | procps-ng: `watch` starts the shell itself instead of using `system()`. dash: always `fork()` (`patches/dash/dash-0.5.13-mint-vfork.patch`); before, `(true; true)` and here-documents longer than a pipe holds crashed | To be reported, with a test program |
| Kernel: right after `fork()`, also with `exec()`, a child that only computes (no system calls) sometimes keeps the processor for good. Seen in ARAnyM in about half of the tries, not checked on real hardware | The whole machine freezes: `while :; do :; done &` | Builds on MiNT skip a speed test in gnulib's configure (`patches/rpm-build-sparemint/native.sed`) | not reported yet |
| `fcntl(F_GETFL)` reports "append" as 0x08, the kernel's own bit; `O_APPEND` is 0x1000 in mintlib | A program can't see that a file was opened for appending: `cat file >> file` went on until the disk was full | coreutils: `cat` knows the other bit | not reported yet |
| Kernel: `fchown()` refuses a file that was opened for reading (`EPERM`) | `chown --from=OLD NEW file` never worked | coreutils: by name instead | not reported yet |
| `st_atim.tv_nsec` in `struct stat` is unsigned (POSIX: `long`) | Programs that mark a time with -1 never see their mark: `rm -i` never looked at the file and named a random type | coreutils: a cast | not reported yet |
| `regcomp()` and `re_compile_pattern()` are from 1998 and don't know `RE_ICASE` | `sed 's/A/x/I'` changed nothing: sed was built with a newer header for them | sed and m4 use their own copy. It is faster in scripts like configure (9.8 instead of 16.7 seconds) and slower with many back references | not reported yet |
| `printf()` takes memory for the whole width from the stack | `printf '%1000000s'` in bash (256 KB of stack) writes over the program: it crashes later | None: rare | not reported yet |
| `strtod()`, `strtold()` read "0x10" as 1: of a hexadecimal number only the exponent after the `p` counts | `seq 0x1 0x10`, `printf %f 0x10` | coreutils reads them itself; `printf` inside bash is still wrong | freemint/mintlib#69 (a new `strtod()`) is open |
| Kernel: a signal handler doesn't interrupt a `read()` from a terminal, it goes on waiting | `read -t` in bash 5.3 as sh: waits for ever | bash: waits with `select()` first (`patches/bash/bash-5.3-read-timeout.patch`) | not reported yet |
| Kernel: a program can open about 250 files, then `open()` says `ENOMEM`. `getrlimit()` and `sysconf()` say 1024, and programs expect `EMFILE` | gawk stopped with "Cannot allocate memory" when a script writes to many files | gawk treats both the same and closes the file it hasn't used for longest (`patches/gawk/gawk-mint-files.patch`) | not reported yet |
| `rmdir()` overwrites the name it was given, and the bytes behind it, when the folder can't be removed | On a FAT drive a folder that isn't empty, on ext2 the current folder of another program. `rmdir` and `rm` show an empty name in their message | None yet | not reported yet |
| ext2: after `ftruncate()` a file keeps its old length for everyone who has it open: `read()` and the end of the file, not `stat()` | Programs that truncate a file and go on with it read zero bytes, or write behind them. Opening the file once more corrects it | make: a new temporary file instead of an empty one (`patches/make`). logrotate, `copytruncate`: opens the log once more (`patches/logrotate`) | not reported yet |
| Opening a named pipe for reading doesn't wait for a writer: the first `read()` returns 0, end of file | `mkfifo p; cat p & echo hi > p` prints nothing | None: open the writing side first | |
| Kernel, `Tsetitimer()`: an interval of 0, which means "once", becomes 10 ms | A timer from `setitimer()` that should fire once goes on every 10 ms (48 signals in 2 seconds in ARAnyM), and interrupts pauses and reads | No package known to suffer; switch the timer off in the signal handler | not reported yet |
| Kernel, `kern_readdir()` in `kernfs.c`: while a process has the number 999, the list of `/kern` never ends (a 16 bit counter goes past 32767 and starts again) | `ps`, `top`, `pgrep`, `killall`, `ls /kern` run forever | procps-ng and psmisc stop after 999. `ls /kern` and `find /kern` still don't | not reported yet |
| `read()` from `/dev/null` with `O_NONBLOCK` gives -1/`EWOULDBLOCK` instead of 0 (end of file) | `xz -dc < /dev/null` waits forever | None: rare | |
| `ftruncate()` can't make a file longer: `EACCES` on ext2, `EBADARG` on FAT | `truncate -s` failed, and `cp` of a file with a hole at its end: "failed to extend" | coreutils writes the last byte itself (`patches/coreutils/coreutils-mint-files.patch`) | not reported yet |
| No file dates before 1980: a file of 1 January 1970 shows up as one of November 1961 | Source archives with only such dates (which 2.26): `make` runs configure again and again, without an end | rpmbuild on the Atari raises them to 1980 after unpacking (`patches/rpm-build-sparemint/macros.native`) | not reported yet |
| `mbsinit()` always says that no character is half received (since August 2025 it tests another field of `mbstate_t` than `mbrtowc()` sets) | GNU patch, built on MiNT: configure notices it and the program doesn't link (`mbtowc_with_lock`) | Building on the Atari uses the answer of the cross build (`patches/rpm-build-sparemint/native.sed`) | not reported yet |
| A 68060 has the `cas` instruction only for addresses that are a multiple of 4, but variables are aligned to 2. GCC uses it for atomic variables, also in programs for "68020-60". It then needs emulation by software | curl stops FreeMiNT with "Panic: Exception number 61" in Hatari as a Falcon 060, and froze a real one ([issue 3](https://github.com/AtarianComputing/sparemint/issues/3)); 43 programs had such an address | curl: `ac_cv_header_stdatomic_h=no`; `patches/openssl`, `patches/glib2`: plain operations, as MiNT has no threads. `tools/check-060.py` finds others | known for GCC since 2004 (bug 17627) |
| `strndup(s, n)` looks for the end of the whole text first, also far behind `n` bytes | "Bus Error" if the text has no end in the program's memory, and very slow with long texts. make crashed with large makefiles, such as sed's | Toolchain: `patches/mintlib/0008-*`; make also uses its own version | not reported yet |
| `access(file, X_OK)` says yes to root for every file | `[ -x FILE ]` is always true; `chmod -x` on a script in `/etc/rc.d` had no effect | Toolchain: `patches/mintlib/0006` | not reported yet |
| `getaddrinfo()` refuses `AI_IDN`, which `netdb.h` defines | telnet: "Invalid value for ai_flags" | inetutils: flag not used (`patches/inetutils`) | not reported yet |
| `read()` from the master side of a pseudo terminal can fail with `EIO`: mintlib takes the terminal for the program's own and sees another process group in the foreground | screen closed the window as soon as a program in it changed the terminal mode | screen: `Fread()` instead (`patches/screen`) | not reported yet |
| `MB_LEN_MAX` in `limits.h` is 1, but `wcrtomb()` writes up to 4 bytes (UTF-8) | A program that makes room for `MB_LEN_MAX` bytes writes past the end; mutt showed bold text as garbage | mutt: 6 instead (`patches/mutt`). Toolchain: `patches/mintlib/0007` | not reported yet |
| `setsid()` fails when `/dev/tty` can't be opened, and the program stays in its old process group | A shell in screen didn't own its terminal, so MiNT stopped it at once. sshd logs "setsid: Bad file descriptor", but logins work | screen: `setpgid(0, 0)` if `setsid()` fails (`patches/screen`) | not reported yet |
| Memory protection on: when the kernel frees memory, `free_region()` can go on with an entry of its own list that was freed in between, because `kmr_free()` calls `free_region()` again for an empty page of such entries. The kernel then reads a blocked page while a process ends and ends that process a second time: "In changedrv() called from terminate, invalid fd/cwd. FATAL ERROR", and the machine stops. `sys/memory.c`, `sys/kmemory.c` | Seen twice after 7 hours of building ncurses on MiNT, in `cp`. A script that copies files while short programs end in the background does it within a minute | None in a package: rare, and it doesn't happen without memory protection | the message was reported on the mailing list in November 2023, the cause not yet |
| Programs linked with GNU pth (its `pthread_*` functions) can miss a `SIGCHLD` | cmake waited forever for a program that had ended, about once in five times | cmake: no pth, `patches/cmake` has the few functions a program without threads needs | not looked into further |
| `CMSG_NXTHDR()` needs `__cmsg_nxthdr()`, which mintlib has only as an inline function | "undefined reference" with `-Os` | cmake: C files with `-O2` | not reported yet |
| MiNT's terminals have fewer switches than termios: one for `ICRNL`, `ONLCR` and `OPOST`, one for `ECHO`, `ECHOE` and `ECHOK`; `BRKINT`, `ISTRIP` and `IEXTEN` don't exist. What `tcgetattr()` returns often differs from what `tcsetattr()` got | `stty` took that for a failure | coreutils: stty checks only what was asked for (`patches/coreutils`) | |
| `speed_t` has 16 bits | `stty` compared it with -1 and refused every change | coreutils: compares it with `(speed_t) -1` (`patches/coreutils`) | coreutils' side, fixed there in October 2026 |
| `ptrace(PT_DETACH)` leaves the trace bit of the last single step set | A program dies with "Trace Trap" when gdb lets go of it after single steps | gdb: clears the bit first (`patches/gdb`) | not reported yet |
| `/kern/PID/exe` is a link to a number (`[0007]:3398043712`), not to a path | gdb can't find the file of a running program that way | gdb: reads `/kern/PID/fname` instead (`patches/gdb`) | |
| `select()` without a timeout can wake up early and return 0, as if the time had run out | readline 8.3 took it for a timeout: bash ended at its first prompt in screen | readline: wait again (`patches/readline`). bash 5.3: `read -t` looks at the clock (`patches/bash`). coreutils: tee, tail | not reported yet |
| `printf("%F")` prints like `%G`: `1.2E+06` instead of `1234567.89` for `%.2F`. `%f` is right | `printf` in bash and dash gives wrong numbers with `%F` | None: use `%f`. mksh, coreutils, awk and perl are right | not reported yet |
| When the master side of a pseudo terminal is closed, the programs on it get no `SIGHUP`. bash also doesn't react to `SIGHUP` or `SIGTERM` while it waits for a key | A shell without a terminal stays in memory | mc: `SIGHUP`, then `SIGKILL` (`patches/mc`) | not reported yet |

## Missing functions

| What | Packages and workaround | Notes |
| --- | --- | --- |
| `mmap()`, `munmap()`, `mprotect()` | openssh: check left out. sudo: `calloc()` instead, and no read-only memory (`patches/sudo`) | Needs loading on demand in the kernel. FreeMiNT reserves the call numbers 0x17e and 0x17f. 41 packages check for mmap and build without it. |
| `openat()`, `fstatat()`, `readlinkat()`, `unlinkat()` | cflow and pkgconf: use full paths (`patches/cflow`, `patches/pkgconf`). rsync: two places that assumed them (`patches/rsync/rsync-no-openat.patch`). Its protection against swapped links is weaker without them. psmisc: killall opens files by their full path (`patches/psmisc`) | |
| `SA_SIGINFO` (who sent a signal), `SA_RESTART`, `SA_ONSTACK` | sudo: ordinary signal handler, "no information available" (`patches/sudo`). rcs: the same (`patches/rcs`). diffutils, findutils, libedit: do without the others | Ctrl-C and stop signals work; `sudo reboot` still to be tested |
| Sending open files over a socket (`SCM_RIGHTS`) | openssh: `-DDISABLE_FD_PASSING`, else `ssh -t` closes at once | |
| `_SC_NPROCESSORS_CONF`, `_SC_NPROCESSORS_ONLN` | libgcrypt: `--disable-jent-support` | freemint/mintlib#99, closed: the answer would always be 1 |
| `langinfo.h`, `__progname` | psmisc: pstree assumes ASCII and takes its name from `argv[0]` (`patches/psmisc`). mc, mtools: small header that asks libiconv (`patches/mc`). tree, dosfstools, gawk: assume ASCII | |
| Threads | glib2: GNU pth, which has no `pthread_condattr_setclock()`, so it waits by the ordinary clock (`patches/glib2`). Python: built without | pth switches only when a thread waits; programs that call the system directly stop all threads |
| `posix_fadvise()`, `getservbyport_r()` are declared, but missing | rhash: call left out. c-ares: told so | |
| `fgetwc()`, `ungetwc()`, `fputwc()`... (wide characters to and from files) | util-linux: built without them. mutt: own versions (`patches/mutt`) | |
| `utimensat()`, `fstatfs()`, `blksize_t` | flac: `utime()` instead. gdbm: `long` | |
| `futimes()` sets even seconds only, from 1980 on; `utime()` is exact | coreutils, tar, cpio, gzip: the time is set by name (`*-mint-times.patch`, `coreutils-mint-files.patch`) | Before that, `rpm -V` showed changed times after unpacking with tar |
| `/etc/mtab` | coreutils and findutils make the list of drives themselves, from Thorsten Otto's code | `df` crashed until coreutils 9.7-3, because a part of that list was empty |
| `open()` on `/kern` and `/pipe` (`EACCES`; `opendir()` works) | findutils, coreutils: see `/dev` above | |
| `/kern/PID/stat` differs from Linux: no terminal number, system time before user time, times in milliseconds, sizes in bytes, one wrong start time for all. `/kern/stat` has an idle time that is not usable | procps-ng: start time from the date of `/kern/PID`, terminal from the link `/kern/PID/fd/-1`, total processor time from `/kern/uptime` | |
| `MSG_WAITALL` is defined, but the kernel refuses it on local sockets (`EOPNOTSUPP`) | sudo: not used (`patches/sudo`) | sudo could not start a command on a terminal |
| `RLIMIT_CORE` | sudo: not set | No core dumps on MiNT |
| `TIOCMSET`: setting RTS by hand | minicom: left out | DTR (hang up) works, and hardware flow control handles RTS |
| Rust | git stays at 2.x: git 3 requires it. rpm stays at 4 | |
| POSIX threads | Packages are built without; GNU pth is available | |
| `dlopen()`, shared libraries | sudo: plugins linked in. perl: all its own compiled modules are built in (`patches/perl/DynaLoader.pm`); others can't be added. The same goes for Python | |

## Different from other systems

| What | Packages and workaround |
| --- | --- |
| `int` is aligned to 2 bytes, not 4, so structures have other sizes than on most systems (Linux on 68k too) | vim: its compiled `while` loops never ended (`patches/vim`) |
| With memory protection on, a program can still reach the memory of the one that started it, if that used `vfork()` and `exec()`. `KERN_MPFLAGS=1` in `mint.cnf` closes this; it is off by default because N.AES and Atari's AES 4 relied on it (Thomas Binder, MiNT list, 3 January 2001) | none needed; we use strict mode for testing |
| `syslog()` writes to the pipe `/pipe/log`, not to a socket | sysklogd reads the pipe, util-linux's logger writes to it (`patches/sysklogd`, after Guido Flohr's port of 1.3) |
| `st_mtim`, `st_atim`, `st_ctim` hold only the nanoseconds; the seconds are in `st_mtime` etc. | nano: `patches/nano`. openssh, sudo: `ac_cv_member_struct_stat_st_mtim=no`. libarchive: bsdunzip uses `st_mtime` |
| The toolchain has no thread-local storage | pixman: `PIXMAN_NO_TLS`. e2fsprogs: `--disable-tls`. libgcrypt, gdbm: ordinary variables |
| The toolchain has no stack protector library | sudo, lame: `--disable-hardening`. flac: `--disable-stack-smash-protection`. mksh: built without it |
| `malloc()` is simple: one list of free pieces, the first that fits is used. Texts that grow bit by bit leave pieces that are too small, and the program grows | bash uses its own allocator (`--with-bash-malloc`): 5.5 MB instead of 41 MB for a long configure. bash 5.3 needs only 3.1 MB without it |
| A program's stack has a fixed size, 64 KB unless it asks for more, and going over it overwrites other memory. Linux gives 8 MB | Every program with the default gets 256 KB (`build/macros.sparemint`); lame and pkgconf need 512 KB. dash: long lists of commands in a loop instead of deeper and deeper calls (`patches/dash/dash-0.5.13-long-lists.patch`). 1 MB or more needs a higher `TPA_INITIALMEM` in mint.cnf |
| `readdir()` does not tell file types (`d_type`) | dash: looks at every entry |
| bash without job control (`--enable-minimal-config`) mixes up exit statuses of subshells. Not a MiNT problem, but only we shipped it as `/bin/sh` | bash: `sh` is built with job control |
| The time of a symbolic link can't be set | cpio: no message about it |
| Text files get DOS line endings unless `UNIXMODE` contains `b`. The kernel sets `/brUs` for everything it starts, but programs that clear the environment lose it | cronie: passes it on. openssh: set for each session. sudo: kept |
| File types in `st_mode` have their own numbers | git: `NEEDS_MODE_TRANSLATION` and `patches/git`, or other systems can't read links in its repositories. libarchive: `patches/libarchive`, or bsdtar can't store links |
| Processes are listed in `/kern`, not `/proc`. The format of `stat`, `status` and `cmdline` is Linux's, but `exe` and `fd` are empty: `fname` holds the program file, and nothing lists open files. The kernel is process 0 and has no entry | psmisc: `patches/psmisc`; fuser and the other tools that need open files are left out |
| FreeMiNT restarts the machine when init exits | mintos: init ends with `Shutdown()` |
| Every running copy of a program loads all of it (no shared text, no loading on demand) | Keep programs that start often small: sh, awk, sed, grep |
| rpm takes every Atari for a plain `m68k` | `rpm-config/`: platform `m68020` |

## Fixed upstream

| What | Where |
| --- | --- |
| `__noreturn__` in mintlib's headers | freemint/mintlib#96, merged 20 December 2026 |
| `strcpy` as a macro broke C++ | freemint/mintlib#97, fixed by mikro in 3c66ef3 |
| `_SC_PHYS_PAGES` and `_SC_AVPHYS_PAGES` | freemint/mintlib#98, fixed by mikro in 5add630 |
