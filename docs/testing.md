# Testing on real hardware

SpareMiNT 2 is tested in emulators (ARAnyM and Hatari) before each update. A
real Atari differs in its processor, FPU, memory and speed, so every test on
one helps. This test installs nothing and needs no
knowledge of rpm: the programs run from their own folder, and you delete it
afterwards.

## What you need

- An Atari with FreeMiNT running, and a command line (TosWin2, or a login)
- An ext2 partition with 90 MB free. The archive contains links and long
  file names, so a FAT partition won't do
- 14 MB of memory. With so little, bzip2, xz and zstd are tested with smaller
  settings, and a graphical desktop may leave too little for the big programs
- Some patience: a Falcon with a 68060 needs 3 minutes, one with 16 MHz about half
  an hour

## The test

1. Download the archive for your computer from the
   [package site](https://atariancomputing.github.io/sparemint/) and copy it to
   the ext2 partition:
   - 68020 to 68060 **with an FPU**: `sparemint2-test-68020.tar.gz`
   - 68000, or **no FPU**: `sparemint2-test-68000.tar.gz`
2. Go to the folder with the archive and unpack it:

   ```
   gunzip -c sparemint2-test-68020.tar.gz | tar xf -
   cd sparemint2-test-68020
   ```

3. Start the test. If the Atari is connected to the internet, add `net`:

   ```
   sh run.sh
   sh run.sh net
   ```

You see one line per test, with `OK`, `FAILED` or `NO MEMORY` and the time it took.
`NO MEMORY` is not a wrong result: the program said that it needs more than was free.

```
wc, 20 times                       OK      0.160s
awk and sort                       OK      0.130s
```

The last lines say how many tests passed and where the report is:
`result.txt`, in the same folder.

**If the computer stops or a test never ends:** restart it. `result.txt` ends
with the name of the test that was running. That is just as useful, please send
it too. If it stopped under "Does every program start?", the name of the
program is in `work/now`.

## Send the result

Open a report with one of the
[forms on GitHub](https://github.com/AtarianComputing/sparemint/issues/new/choose),
"It works on my machine" or "Something doesn't work", and drag `result.txt`
into it. It contains the FreeMiNT version, the processor, the amount of memory,
the names of the running programs and the test results; no personal names and no
addresses.

Please add what the file can't know: the computer, accelerator cards, and clock
speed.

Without a GitHub account you can post the file in the SpareMiNT 2 thread on
atari-forum.com.

## Afterwards

Delete the folder: `cd ..; rm -r sparemint2-test-68020`. Nothing else was
changed.

## Installing the packages

Please don't install the packages over an existing EasyMiNT system yet: its
rpm 3 can't read them, and there is no installer that could bring you back.
EasyMiNT 2 will do that. If you know rpm and have a spare partition or memory
card, tell us in an issue what you'd like to try.

## Results so far

| Computer | Tested by | Result |
|---|---|---|
| Falcon 030, 7.3 MB free | Petr | 153 of 158 programs start. curl, gawk, openssl and sqlite need more memory. 12 checks passed, 9 failed, 2 were skipped |
| Falcon 060 (CT63) | Petr | All 158 programs start and all 22 checks without a network pass. wget works. curl froze the computer |
| Falcon 060 (CT63, 89 MHz), second archive | Petr | curl is fixed: local HTTP and public HTTPS (TLS 1.3, certificate verified, HTTP/2) work |
| Falcon 030 (16 MHz, 14 MB), second archive | Petr | curl starts now. HTTP works (14 s), HTTPS with a local server too (TLS 1.2: 46 s, TLS 1.3: 52 s). Public HTTPS servers close the connection after 80 to 150 s |
| Falcon 060 (CT63e, 88.8 MHz), second archive, all tests | Petr | All 158 programs start and all 23 checks pass, HTTPS included; 175 s |
| Falcon 030 (15.6 MHz, 14 MB), second archive, all tests | Petr | 157 of 158 programs start, 18 checks pass. curl (together with bash) and bzip2 (blocks of 900 KB) ran out of memory, xz and zstd were skipped; 29 minutes |

The first two with the test of 23 December 2026, the third and fourth on 25, the last two
on 26 December. curl
used an instruction (`cas`) that a 68060 only has for addresses that are a multiple of 4
([issue 3](https://github.com/AtarianComputing/sparemint/issues/3)).
The programs in the second archive are smaller, too, so that more of them fit into
14 MB.
