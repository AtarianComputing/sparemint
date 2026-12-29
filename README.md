# SpareMiNT 2

<p align="center"><img src="docs/logo/sparemint2.svg" alt="SpareMiNT 2 logo: a mint green shipping box" width="240"></p>

SpareMiNT is the RPM-based software distribution for
[FreeMiNT](https://github.com/freemint/freemint) on Atari computers.
SpareMiNT 2 brings it up to date: current packages built with GCC 13,
rpm 4, a package repository on the web, and (in a separate project,
[EasyMiNT 2](https://github.com/AtarianComputing/easymint), planned, not started
yet) a new installer and online updater. As piku proposed for RPMint, the distribution covers only
what lives on the ext2 partition; the kernel, XaAES and the installer are not
packages here.

> **SpareMiNT 2 is at an early stage.** 240 packages build from source and
> install with dependency checks in ARAnyM: a base system with bash and rpm,
> an init that starts the services and a login, ssh and curl, a system log and
> cron, everyday tools (vim, nano, Midnight Commander, rsync, sudo, git, perl, Python, lynx, man pages,
> minicom), [a C and C++
> compiler](#compiling-on-the-atari), and 95 more of Thorsten Otto's ported
> packages (GEM, image, audio and video libraries, SDL 1.2).
> Logins and copies over ssh, sudo, git, perl, the compiler, image and sound
> conversion and file system repair are tested by running them
> ([findings](docs/findings.md)); every other program has been started once. Installing them one at a time, rpm needs at most
> about 11 MB of free RAM; the test machine had 44 MB. There is no installer
> yet. On real hardware there has been one first test, by Petr on two Falcons
> ([results](docs/testing.md#results-so-far)).

**The main packages need a 68020 or better with an FPU** (68881, 68882, or the
one inside a 68040 or 68060): without one, the programs stop with "This program
requires a 68881 or higher". A TT has one, a Falcon only with the optional 68882.

**For machines without an FPU there is a second set** at
<https://atariancomputing.github.io/sparemint/68000/>: so far the base system, built
for the 68000. It runs on every CPU, but slower, so
use it only without an FPU. Don't mix the two sets.

**Testers are very welcome.** There is a [test for real hardware](docs/testing.md)
that installs nothing. Please also report
[what doesn't work, and what does](https://github.com/AtarianComputing/sparemint/issues/new/choose):
the forms ask for the few things that make a report useful.

## Why SpareMiNT 2

The original SpareMiNT (rpm 3, about 400 packages) was last updated in 2013.
In 2018 piku announced RPMint, a continuation of SpareMiNT under a new name
([announcement](https://www.atari-source.org/blog/announcing-rpmint/)), with
the same packages built for 68000, 68020-60 and ColdFire, automatic rebuilds
and a GEM/CLI updater. Under the RPMint name, Thorsten Otto converted many of
SpareMiNT's spec files to rpm 4 and built new packages
([th-otto/rpmint](https://github.com/th-otto/rpmint)). Those packages are
hard to install on a real Atari. Testing in ARAnyM showed why:

1. **rpm doesn't know the CPU.** rpm 4.15 on MiNT decides the machine is plain
   `m68k` and refuses `m68020` packages ("intended for a different
   architecture"). `rpm-config/` fixes that: `/etc/rpm/platform` says
   `m68020-RPMint-mint`.
2. **xz -9 needs a lot of memory.** Many of those packages are compressed with
   `xz -9`, which needs about 65 MB of free RAM to unpack. With less, rpm
   reports the misleading error `cpio: Bad magic`. SpareMiNT 2 packages use
   gzip, which unpacks in a few kilobytes.
3. **Large transactions run out of memory.** Installing many packages in one
   `rpm -i` grows until rpm can't start the install scripts. Installing one
   package per rpm run works; the planned updater will do that.
4. **Missing pieces.** `install-info`, `pkg-config` and a package owning the
   base folders were never packaged. SpareMiNT 2 adds them.

More detail: [docs/findings.md](docs/findings.md).

## History

- **MiNTOS** (1993 to 1995, Stephen Usher) made MiNT a Unix-like system: the
  BSD utilities ported to MiNT, and an init with rc boot scripts modelled on
  SunOS 4.1.x. Its `/sbin/init`, `shutdown` and `reboot` are still what
  SpareMiNT and EasyMiNT systems boot with.
- **SpareMiNT** was announced by Frank Naumann and Guido Flohr on the MiNT
  mailing list in September 1999
  ([announcement](https://groups.google.com/g/muc.lists.mint/c/wxZuRtik76U/m/zkXMtJ-3jqcJ)):
  one rpm archive of current packages, about 70 at first, because the KGMD
  distribution most MiNT users ran never got its promised updates. It grew to
  about 400 packages (rpm 3, last updated 2013), carrying that system on as
  RPM packages, and **EasyMiNT** installed it.
- **RPMint** was discussed in the atari-forum thread
  ["RPMint Distribution"](https://www.atari-forum.com/viewtopic.php?t=33105)
  from 2018 to 2023: piku's plans, Thorsten Otto's rpm 4 work, and debates
  about build methods, package formats and library layout. The project
  stalled on unreliable hardware, slow native builds and lack of time, not
  on a technical wall.

## Decisions taken from that discussion

- **Cross-compile on Linux, test in ARAnyM.** Building natively on real
  hardware cost RPMint years (piku); Thorsten Otto showed that RPMs can be
  cross-built with his RPMint macros, and piku agreed that was the best way.
- **Keep RPM and spec files.** Debian packages, opkg (Eero Tamminen,
  ragnar76, mikro) and OpenEmbedded (piku) were proposed. wongck and stormy
  asked to keep RPM, which MiNT users know, and Thorsten pointed out that
  about 170 RPMint spec files already existed.
- **Keep RPMint's library layout:** 68000 libraries in `/usr/lib`,
  `m68020-60/` and `m5475/` beside them. Thorsten argued for it in 2023 and
  piku accepted it.
- **Only the ext2 partition** is packaged, as piku planned in 2018; the
  kernel, XaAES and the installer belong to the planned EasyMiNT 2.
- **Exact build dependencies,** so that a fix in a library can rebuild
  everything that links it statically (piku). The CI builds everything from
  scratch, so a missing dependency fails the build.
- **A full Unix-like system with init and rc scripts.** Boot speed concerns
  (neanderthal, wongck, joska) are met by keeping the rc scripts lean, not
  by dropping init.
- **Low memory first:** gzip payloads and one package per rpm run, since
  rpm 4 is heavier than rpm 3 (paulwratt).
- **What users need comes first:** stormy's 2023 list (an installer that
  detects the CPU, AES and desktop choice, driver and network setup, a
  simple updater) is the plan for EasyMiNT 2.
- **Known limits are accepted:** MiNT has no shared libraries, so Python and
  Perl modules that load compiled code at run time can't work (Thorsten).
  Cross-development setups for programmers, such as mikro's Docker idea, are
  a separate need; SpareMiNT 2 is for the Atari itself.
- **Ship first, announce when usable,** as mikro advised the thread in 2020.

## Layout

| Folder | Contents |
| --- | --- |
| `specs/` | SpareMiNT's own spec files, and corrected or newer copies of RPMint specs |
| `patches/` | Patches newer than RPMint's, from Thorsten Otto's crossmint downloads |
| `build/` | Build scripts, build macros, replacement source URLs |
| `rpm-config/` | rpm configuration for the Atari (platform m68020) |
| `test/` | ARAnyM test machine: boots FreeMiNT and installs packages with rpm |
| `tools/` | `rpmtool.py`: inspect, unpack, repack and index RPMs without rpm |
| `docs/` | [Journal](docs/journal.md), [findings](docs/findings.md), and [what MiNT lacks](docs/mint-gaps.md) with our workarounds, [file names](docs/file-names.md) that lead out of a folder |
| `.github/` | GitHub Actions: build the packages and publish the repository |

## Package versions

The baseline is the newest version Thorsten Otto or Vincent Rivière
published for each package: usually the RPMint spec, sometimes a newer build
from Thorsten's crossmint downloads (coreutils 9.7, libiconv 1.18). Updates
to current upstream versions have started with the network and security
libraries (OpenSSL 3.5, curl) and the tools that unpack files.

To update an installed system, download the packages and run
`rpm -Fvh *.rpm`: it takes only those that are newer than yours, and keeps
files in `/etc` that you have changed. More than 100 packages at once worked with 64 MB
of FastRAM; with less, update a few at a time. If rpm says that a package needs
another one that you don't have yet, install that first (`rpm -ivh`).

`tools/check-updates.py` lists the packages that have a newer version
upstream, using [release-monitoring.org](https://release-monitoring.org), and
`build/update-notes.txt` says why some stay where they are. After updating a
library, `tools/rebuild-bumps.py SPMINDEX --apply` raises the release of every
package that contains it, so that rpm offers those as updates too.

**rpm stays at version 4.** SpareMiNT 2 builds its own rpm 4.15.1.1 from the
official sources with Thorsten Otto's MiNT patch. rpm 6 (2025) mainly brings a
new package format and enforced signatures for large Linux distributions, and
rpm's signature checking now relies on Sequoia, written in Rust, which has no
MiNT target. Nothing is lost by waiting: rpm 6 still installs rpm 4 packages
and builds rpm 4 spec files, and an rpm database can be converted with
`rpm --rebuilddb`. A newer rpm 4 release may come first.

## Checking the disk at boot

`bootcheck` (package `mintos`) checks ext2 partitions while the computer
starts. In `MINT.CNF`, after the `sln` lines and before anything else is
started:

```
exec u:/bin/dash u:/sbin/bootcheck d
```

After a normal halt this takes a moment. After a crash the partition is
checked in full and repaired. If the damage needs a decision, it stops and
asks. The partition may be the one with the system; its type must be LNX or
RAW.

## Compiling on the Atari

`gcc`, `gcc-c++`, `gdb`, `binutils`, `mintlib` and `fdlibm` are the compiler and
libraries the packages themselves are built with (GCC 13.5, built from the same
commits as our cross toolchain), here to run on the Atari. With make, m4,
autoconf, automake, bison, flex and pkg-config, the usual
`./configure && make` works, and with cmake `cmake -B build && cmake --build build`.

- Without an option, gcc compiles for the 68020 to 68060 with FPU. `-m68000`
  is for the ST, `-mcpu=5475` for the FireBee; the libraries for all three are
  included, also those of the other packages (zlib, OpenSSL, gemlib, SDL ...).
- C needs about 40 MB of free memory. C++ with iostreams needs about 75 MB,
  large templates more.
- A program gets 64 KB of stack unless told otherwise. Programs written for
  Linux often need more: link with `-Wl,-stack,256k`, or change a finished
  program with `stack -S 256k PROGRAM` (package `mintbin`).

With the package `rpm-build-sparemint`, rpm can also build our source rpms on
the Atari. It contains the build rules of this repository:

```
rpmbuild --rebuild --target m68020-atari-mint which-2.26-2.src.rpm
```

The result is in `/usr/src/packages/RPMS`. In ARAnyM with 256 MB, `which`
takes one minute, gzip 7 and sed 28; a real Atari needs longer. Only small
packages have been tried so far.

## Package repository

GitHub Actions (`.github/workflows/packages.yml`) builds the whole set when
specs or build scripts change, and publishes it with GitHub Pages:
<https://atariancomputing.github.io/sparemint/>

| Path | Contents |
| --- | --- |
| `index.html` | asks which processor the computer has |
| `68020/` | the packages for a 68020 to 68060 with an FPU: `m68020/`, `noarch/`, `SPMINDEX` and a web page |
| `68000/` | the base system for computers without an FPU: the same with `m68k/` |
| `toolchain-sources.txt` | the commits of mintlib, GCC etc. the programs are linked with |

`SPMINDEX` is the package index, for EasyMiNT and scripts: plain text in the
style of Debian's `Packages` file, one
record per package, one `Field: value` per line, records separated by an
empty line. Fields: `Package`, `Version`, `Arch`, `File` (path in the
set), `Size`, `Installed-Size`, `SHA256`, `Summary`, `License`,
`Vendor`, `Source` (the source rpm), `Depends` (the packages in the repository that provide what this
one requires, space-separated), and one line per `Provides` and `Requires`.
The build fails if a requirement is not provided within the repository.

**Source code:** every package has a source rpm with the original source,
all patches and the spec file. They are in the GitHub release
[source-rpms](https://github.com/AtarianComputing/sparemint/releases/tag/source-rpms),
linked from each package on the web page; the build stops if one is missing.
Older versions stay available there.

Packages are not signed yet: check downloads against the SHA256 sums.
Every package is built from source here.

`build/spm-repo.sh SITE [SRC]` assembles the repository locally, with the
source rpms in `SRC`; `build/spm-publish-src.sh SRC` uploads them.

## Building packages

Packages are cross-compiled on Linux (tested on Ubuntu 24.04 under WSL) from
the RPMint spec files ([th-otto/rpmint](https://github.com/th-otto/rpmint)); a spec
of the same name in `specs/` takes precedence.

You need:

- the `m68k-atari-mintelf` GCC 13 toolchain with C++ in `$WORK/cross-spm`,
  built by `build/build-toolchain.sh` from the FreeMiNT GitHub sources
- rpm 4.18 (`rpmbuild`); `build/spm-rpmbuild.sh` uses Ubuntu's packages
  unpacked into `$WORK/hosttools/root`, so no root access is needed
- a clone of RPMint (th-otto/rpmint) in `$WORK/src/rpmint`

```
WORK=~/atari-work build/spm-rpmbuild.sh tree          # one package, 68020
WORK=~/atari-work build/spm-rpmbuild.sh zlib cross 020 # a library: cross + native
WORK=~/atari-work build/spm-rpmbuild.sh tree 000      # the same for the 68000
WORK=~/atari-work build/spm-buildall.sh               # everything
WORK=~/atari-work build/spm-buildall.sh tree@68000    # some of it (@68000: for the 68000)
```

Results go to `$WORK/spm-build/RPMS/` and `$WORK/spm-build/SRPMS/`. `build/macros.sparemint` holds the
differences from RPMint's macros: gzip payload, vendor, and which CPUs
libraries are built for (68020-60, ColdFire and 68000).

## Test machine

`test/spm-machine.sh` builds an ARAnyM machine laid out like a real install:

- **C:** FAT16 boot partition (TOS can't boot from ext2) with `\MINT\1-19-CUR`
- **D:** ext2 root partition, unpacked from RPMs and linked to `/bin`, `/usr`,
  `/etc` ... with `sln` in `mint.cnf`
- **H:** a host folder with the test script (`test/spmtest.sh`) and its log

```
WORK=~/atari-work test/spm-machine.sh RPM...      # build $WORK/spm
WORK=~/atari-work test/spm-machine.sh --run 300   # boot it, print the log
SPM_INIT=1 WORK=~/atari-work test/spm-machine.sh --run 120   # boot through init
```

The first boot runs `test/spmtest.sh`, which installs every package with rpm.
With `SPM_INIT=1` the machine boots the installed system through `/sbin/init`
(`test/mint-init.cnf`), and `test/inittest.sh` checks it.

`test/falcon060.sh SITE/68020` starts the programs in Hatari, set up as a
Falcon with a 68060. ARAnyM is a 68040 and can't show what fails only on a
68060.

The ARAnyM machine needs ARAnyM, EmuTOS, a FreeMiNT 1.19 kernel and sys-root in
`$WORK/aranym`, and a FreeMiNT source tree with a built `ext2.xfs` in
`$WORK/src/freemint`.

## Reusing finished packages

A build of the whole set takes over two hours. GitHub therefore keeps the
finished packages between runs and builds only what changed, plus every
package that contains something that changed (`tools/reuse.py`, switched on
with `SPM_REUSE=FOLDER`). What a package uses is recorded while it is built,
not only taken from its `BuildRequires`. A change to the toolchain or to
`build/spm-rpmbuild.sh` still builds everything.

Every Sunday night, and on request ("Run workflow", "Build every package
again"), GitHub builds the whole set from scratch.

## Before pushing

A long-used local build folder hides problems that GitHub's fresh build
runs into: libraries in the sys-root from earlier builds make a package find
a dependency that the build order doesn't provide yet. So before pushing a
change to specs, patches or build scripts:

```
WORK=~/atari-work tools/check-order.py           # seconds: build order vs dependencies
WORK=~/atari-work build/spm-cleanbuild.sh        # hours: everything from scratch
```

- `tools/check-order.py` compares each spec's cross `BuildRequires` with what
  the packages before it provide (from the build logs).
- `build/spm-cleanbuild.sh` builds the whole set the way GitHub does, in a
  fresh `$WORK/clean/work` with an untouched toolchain, and writes
  `$WORK/clean/summary.txt`: failed packages, the order check, and
  `tools/cmp-configure.py`'s list of configure results that differ from the
  local build. A difference there usually means a dependency that is built
  too late or isn't declared; many are just the local build being older.
- When a package's behaviour changes, also run the install test
  (`test/spm-machine.sh`) with the clean build's packages.
- `tools/check-sources.sh NAME...` checks that the archives of new or updated
  packages can be downloaded, starting from an empty folder. The clean build
  can't: it uses the archives that are already there.

## Credits

- **Stephen Usher**, for MiNTOS and the init, shutdown and reboot that MiNT
  systems still boot with.
- **Frank Naumann** and **Guido Flohr**, who started SpareMiNT in 1999, and
  the maintainers and packagers who carried it on, who built the
  distribution this continues.
- **Thorsten Otto** (died 2026), whose RPMint spec files, patches and rpm 4
  port SpareMiNT 2 is built on.
- **Vincent Rivière**, for the m68k-atari-mint cross tools (GCC, binutils
  and their MiNT ports) that the SpareMiNT toolchain is built from.
- **piku**, who announced RPMint in 2018 and planned much of what SpareMiNT 2
  does (current packages for every CPU, a package site, an online updater),
  and the atari-forum RPMint thread, for keeping the effort alive.
- **stormy**, for the idea of an online updater and the list of what users
  need.
- Everyone in the RPMint thread whose advice shaped the decisions above,
  among them mikro, joska, wongck, neanderthal, paulwratt, Eero Tamminen,
  ragnar76, PeterS and Stephen Usher.

## Licence

SpareMiNT's own files (build scripts, macros, tools, test machine, and specs
written for SpareMiNT) are released under the GNU General Public License
version 3; see [LICENSE](LICENSE). Spec files and patches from RPMint (th-otto/rpmint)
come from a repository without a licence file and are used here with credit,
as is usual for distribution packaging. Each package keeps the licence of the
software it contains.
