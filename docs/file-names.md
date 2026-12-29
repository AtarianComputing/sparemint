# File names from elsewhere

An archive or a server can contain a file with a name like `../../etc/passwd`. Unpackers and download programs know
that and refuse such names, or cut them. On MiNT two more kinds of names lead out of the folder, which programs from the
Unix world don't look for:

| Name | Why it leads out |
| --- | --- |
| `..\file`, `\etc\file` | `\` separates folders on MiNT like `/` does |
| `c:/auto/file`, `u:/etc/file` | a letter and `:` at the start is a drive |

In the same way a link in an archive can point to `u:/etc`, and the next file in the archive goes through that link.

So a file made for this purpose could write to any place where you may write. We found it on 29 December 2026 in our own
packages. The fixed ones replace `\` by `/` (then the program's own check works), or by `_`, or refuse the name. All use
`mint-names.h`, which is part of each patch `patches/NAME/NAME-mint-names.patch`.

## Results

Each program unpacked archives, or loaded files from a server, with the names above and links to outside.

| Program | Before | Now |
| --- | --- | --- |
| tar | wrote outside, also through links | inside |
| cpio with `--no-absolute-filenames` | wrote outside | inside |
| bsdtar, bsdcpio | wrote outside | inside |
| bsdunzip | replaced the link `u:/tmp` by a folder | skips the name |
| unzip, 7za | wrote outside | inside |
| arj, arc, lha | wrote outside | inside; lha stops |
| gzip -N | wrote outside | inside |
| patch, ar | wrote outside | patch refuses, ar changes the name |
| Python: `tarfile` with `filter='data'`, `zipfile` | wrote outside | inside; `tarfile` stops |
| wget (also ftp), ftp, tnftp | wrote outside | inside |
| rsync | removed the link `u:/tmp`, then hung | inside |
| git | refused `\`, but not drives | refuses both |
| curl, ncftp | nothing outside in the test | names with a drive are changed |
| scp, sftp | not tested | refuse the name |
| lrzsz, mc, zoo | not tested | changed in the same way, not tested |

`tar -P`, cpio without `--no-absolute-filenames`, Python's `tarfile` without a filter and `uudecode` write where the
archive says. That is how they work everywhere: use them only with files you trust.

mutt cleans the names of attachments itself. lynx, links and w3m show the name and ask.

## The test

[test/names](../test/names) has the scripts. Use a machine that you can throw away, such as ARAnyM with a copy of the
disk.

    test/names/archives.py FOLDER          on a PC: makes the archives
    test/names/unpack.sh FOLDER            on MiNT: unpacks them and lists what was written outside
    test/names/servers.py FOLDER ADDRESS   on a PC: servers for HTTP, FTP, rsync, scp and sftp
    test/names/download.sh ADDRESS         on MiNT: loads files from them

## For your own programs

A name from elsewhere is only safe on MiNT if it has no `\`, doesn't start with a letter and `:`, and has no `..` part.
Programs that open one folder after the other must check every part of the path.
