# coreutils' own tests on MiNT

GNU coreutils (`cp`, `ls`, `rm`, `sort` and about 100 more) comes with its own tests. They normally run
right after building; ours is built on Linux, so they never ran. On 30 December 2026 they ran on MiNT for the first
time, with the installed programs, in ARAnyM.

## Repeat it

On Linux, with the source archive of coreutils (`prepare.sh` puts about 4 MB into the new folder):

    test/coreutils/prepare.sh coreutils-9.7.tar.xz cutests

Copy that folder to the Atari. There, as root, with perl, gawk, grep, diffutils, findutils, procps-ng, util-linux and bc
installed:

    bash cutests/run.sh results

`results/results` has one line for each test, `results/logs` the output of those that didn't pass. All of them take about 40 minutes in
ARAnyM. A file with some lines of `cutests/list` as the second argument runs only those.

## Results

| | coreutils 9.7-8 | 9.7-10 |
| --- | --- | --- |
| passed | 363 | 386 |
| not for this system | 193 | 193 |
| failed | 70 | 42 |

The first column comes from two runs with 5 more tests and a setup that lacked a few programs, so the two can't be compared one to one.

**Corrected in 9.7-10** (details in [mint-gaps.md](mint-gaps.md)):

- `cat file >> file` filled the disk
- `rm -i` named a random file type, and write protection was not seen
- `truncate` couldn't make a file longer, nor `cp` one with a hole at its end
- `touch`, `cp -p`, `install -p` only set even seconds, and nothing before 1980
- `chown --from=OLD NEW file` and `chgrp --from` never worked
- `tee -p` stopped with an error when the program behind it ended first
- `seq` and `printf` read 0x10 as 1

**Still failing, known reasons:**

- Named pipes. MiNT keeps them in `/pipe`, with a link in the folder: `ls -F` and `stat` show a link, `mkfifo -m` can't
  set the permissions, and a reader that comes first gets the end of the file at once (`cat-buf`, `reblock`, `stats`, `file-type`,
  `classify`, `mknod`).
- Links that point nowhere: a file can't be created through them ("File exists": `thru-dangling`, `dangling-symlink`,
  `truncate-dangling-symlink`).
- `tail -c 4096 /dev/zero` never ends: MiNT can't seek there.
- `mv --exchange`, a lower limit of open files, core dumps: not in MiNT.
- Different texts: names of signals, the message for an unknown option, sorting by the rules of a language.
- Our setup has no `chroot`: tests that become another user (`setgid`, `special-bits`, `owned-by-other`...).

- `chgrp/from` needs a user with the number 1.

- `sort-NaN-infloop` has 60 seconds and needs 40 to 60 in ARAnyM.

Not looked into yet: `cp/special-f`, `md5sum-parallel`, `factor-parallel`, `split/r-chunk`, `timeout-parameters`,
`touch/trailing-slash`, `tail/pipe-f2`.

## sed, grep, diffutils and gzip

Their tests work in the same way: `test/gnutests/prepare.sh` and `run.sh`. On 30 December 2026:

| | passed | not for this system | failed |
| --- | --- | --- | --- |
| sed 4.10 | 54 | 18 | 1 |
| grep 3.12 | 63 | 63 | 1 |
| diffutils 3.12 | 25 | 6 | 2 |
| gzip 1.15 | 31 | 2 | 1 |

Most of those "not for this system" need languages with UTF-8 or Japanese characters.

- sed didn't replace while ignoring case (`s/A/x/I`). Corrected in 4.10-3, which uses sed's own search code. The one that
  still fails is a calculator written in sed: right, but too slow now (over 150 seconds, 5 before).
- grep, `triple-backref`: expected with this search code (glibc bug 11053).
- diffutils, `large-subopt`: expected to fail, the output is the same as on Linux. `colors`: bash crashes after a very wide
  `printf` ([mint-gaps.md](mint-gaps.md)).
- gzip, `reference`: our gzip writes "Atari" as the system into the file, the test wants "Unix".

## bash, gawk, tar and patch

Also on 30 December 2026, each with its own tests:

| | passed | not for this system | failed |
| --- | --- | --- | --- |
| bash 5.3.20 | 55 groups of 86 | | 31, see below |
| gawk 5.4.2 | nearly all of about 600 | | about 20, see below |
| tar 1.35 | 181 of 244 | 58 | 5 |
| patch 2.8.1 | 43 of 49 | 2 | 4 |

- **bash:** `read -t` was wrong in two ways and is corrected ([mint-gaps.md](mint-gaps.md)). The others: run as root, signals with
  other names, no languages with UTF-8, `printf %F` (mintlib), a limit of open files that can't be lowered.
- **gawk:** a script that writes to more than 250 files stopped. Corrected in 5.4.2-4. The others: no languages with UTF-8,
  hexadecimal numbers with a fraction or in the input (mintlib), no `/dev/pty*`.
- **tar:** no error that we have to correct. One name with a backslash, one message with other words, one where the file's time decides
  within a second, one that expects "File shrank" and gets "file changed". `incr08` (incremental backup, the same folder
  named in two ways) finds two folders, because `/tmp` is a link to the drive with the Unix part. With a link, tar does the same on Linux. The tests with files over 8 GB can't run on MiNT.
- **patch:** two are on the authors' own list of known failures and fail on Linux as well; the other two are named pipes and links
  that point nowhere, as above.

## findutils

On 1 January 2027, with `test/findutils/prepare.sh` and `run.sh`. Most of these tests are written for DejaGnu, which doesn't run on MiNT;
`dejagnu.tcl` replaces the part they need with plain Tcl.

| | files | passed | not for this system | failed |
| --- | --- | --- | --- | --- |
| find | 124 | 121 | 3 | 0 |
| xargs | 96 | 95 | | 1 |
| locate and updatedb | 17 | 17 | | 0 |
| newer tests | 28 | 21 | 5 | 2 |

- **find:** messages had quotes in UTF-8, which the console shows as strange letters, also when no language is set. Corrected in
  4.11.0-4. None of the other packages does that.
- The three that fail are right for MiNT: `xargs /` ends with 127 instead of 126 (the kernel says "not found"), a named pipe is a
  link to `/pipe` and a socket a normal file (`type_list`), and `/a` is drive A: (`mount-vs-xdev`).
- `rm` and `rmdir` showed an empty name in a message: an error in the C library's `rmdir()` ([mint-gaps.md](mint-gaps.md)).

## make

On 1 January 2027, with `test/make/run.sh` and the corrected package (4.4.1-4): 126 of 130 files passed, and 6 are for other systems. Before the
correction, 11 tests crashed and 9 got zero bytes.

- **Crashes:** make copies long names to its stack, which was 160 KB. It has 512 KB now.
- **`make -O -j`:** zero bytes after the output of each job. A file on ext2 seems to keep its old length after `ftruncate()` for the one
  who has it open, an error in the file system driver ([mint-gaps.md](mint-gaps.md)).
- The five tests in four files that still fail: two expect that a folder can't be written (the tests ran as root), two expect Linux's error
  numbers, and one clears `PATH`, for which MiNT's C library has no default.
