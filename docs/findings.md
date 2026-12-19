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
