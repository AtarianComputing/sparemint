# SpareMiNT 2

SpareMiNT is the RPM-based software distribution for
[FreeMiNT](https://github.com/freemint/freemint) on Atari computers.
SpareMiNT 2 brings it up to date: current packages built with GCC 13,
rpm 4, a package repository on the web, and (in a separate project) a new
installer and online updater.

> **SpareMiNT 2 is at an early stage.** The base set of 50 packages builds,
> and installs with dependency checks on a 64 MB machine in ARAnyM. It has
> not been tested on real hardware yet. Follow the progress here.

## Why SpareMiNT 2

The original SpareMiNT (rpm 3, about 400 packages) was last updated in 2013.
Thorsten Otto later converted many of its spec files to rpm 4 and built new
packages ([th-otto/rpmint](https://github.com/th-otto/rpmint)), but those
packages are hard to install on a real Atari. Testing in ARAnyM showed why:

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
   package per rpm run works; the updater will do that.
4. **Missing pieces.** `install-info`, `pkg-config` and a package owning the
   base folders were never packaged. SpareMiNT 2 adds them.

More detail: [docs/findings.md](docs/findings.md).

## Layout

| Folder | Contents |
| --- | --- |
| `specs/` | SpareMiNT's own spec files, and corrected or newer copies of rpmint specs |
| `patches/` | Patches newer than rpmint's, from Thorsten Otto's crossmint downloads |
| `build/` | Build scripts, build macros, replacement source URLs |
| `rpm-config/` | rpm configuration for the Atari (platform m68020) |
| `test/` | ARAnyM test machine: boots FreeMiNT and installs packages with rpm |
| `tools/` | `rpmtool.py`: inspect, unpack, repack and index RPMs without rpm |
| `.github/` | GitHub Actions: build the packages and publish the repository |

## Package versions

The baseline is the newest version Thorsten Otto or Vincent Rivière
published for each package: usually the rpmint spec, sometimes a newer build
from Thorsten's crossmint downloads (coreutils 9.7, libiconv 1.18, zlib
1.3.1). Updates to current upstream versions come once the base system is
solid, starting with the network and security libraries.

## Package repository

GitHub Actions (`.github/workflows/packages.yml`) builds the whole set when
specs or build scripts change, and publishes it with GitHub Pages:
<https://atariancomputing.github.io/sparemint/>

| Path | Contents |
| --- | --- |
| `m68020/`, `noarch/` | the RPM packages |
| `SPMINDEX` | the package index, for EasyMiNT and scripts |
| `index.html` | the same as a web page |

`SPMINDEX` is plain text in the style of Debian's `Packages` file: one
record per package, one `Field: value` per line, records separated by an
empty line. Fields: `Package`, `Version`, `Arch`, `File` (path in the
repository), `Size`, `Installed-Size`, `SHA256`, `Summary`, `License`,
`Vendor`, `Depends` (the packages in the repository that provide what this
one requires, space-separated), and one line per `Provides` and `Requires`.
The build fails if a requirement is not provided within the repository.

Packages are not signed yet: check downloads against the SHA256 sums.
perl, rpm and timezone are Thorsten Otto's packages
(`build/thirdparty.txt`), recompressed with gzip so they install in 64 MB,
until SpareMiNT builds its own.

`build/spm-repo.sh SITE` assembles the repository locally.

## Building packages

Packages are cross-compiled on Linux (tested on Ubuntu 24.04 under WSL) from
the spec files in [th-otto/rpmint](https://github.com/th-otto/rpmint); a spec
of the same name in `specs/` takes precedence.

You need:

- the `m68k-atari-mintelf` GCC 13 toolchain with C++ in `$WORK/cross-spm`,
  built by `build/build-toolchain.sh` from the FreeMiNT GitHub sources
- rpm 4.18 (`rpmbuild`); `build/spm-rpmbuild.sh` uses Ubuntu's packages
  unpacked into `$WORK/hosttools/root`, so no root access is needed
- a clone of th-otto/rpmint in `$WORK/src/rpmint`

```
WORK=~/atari-work build/spm-rpmbuild.sh tree          # one package, 68020
WORK=~/atari-work build/spm-rpmbuild.sh zlib cross 020 # a library: cross + native
WORK=~/atari-work build/spm-buildall.sh               # the whole base set
```

Results go to `$WORK/spm-build/RPMS/`. `build/macros.sparemint` holds the
differences from rpmint's macros: gzip payload, vendor, and which CPUs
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
```

It needs ARAnyM, EmuTOS, a FreeMiNT 1.19 kernel and sys-root in
`$WORK/aranym`, and a FreeMiNT source tree with a built `ext2.xfs` in
`$WORK/src/freemint`.

## Credits

- The original SpareMiNT maintainers and packagers, who built the
  distribution this continues.
- **Thorsten Otto** (died 2026), whose rpmint spec files, patches and rpm 4
  port SpareMiNT 2 is built on.
- **piku** and the atari-forum RPMiNT thread, for keeping the effort alive.
- **stormy**, for the idea of an online updater.

## Licence

SpareMiNT's own files (build scripts, macros, tools, test machine, and specs
written for SpareMiNT) are released under the GNU General Public License
version 3; see [LICENSE](LICENSE). Spec files and patches from th-otto/rpmint
come from a repository without a licence file and are used here with credit,
as is usual for distribution packaging. Each package keeps the licence of the
software it contains.
