#!/bin/bash
# unpack.sh FOLDER: unpacks the archives of archives.py on MiNT, each in a folder of its own in /tmp, and tells
# which program wrote outside. "tar -P", cpio without --no-absolute-filenames and uudecode do that on purpose.
umask 022; B=${1:?folder made by archives.py}; mkdir -p /tmp/lnk; mkdir -p /tmp/bs; N=0
chk() { r=; for f in $W/evil* /tmp/abs-* /tmp/dr[vsd]-* /tmp/ns[tb]-* /c/drv* /u/drv* /drv* /tmp/lnk/*; do [ -f "$f" ] && { r="$r $f"; rm -f "$f"; }; done; echo "$2: ${r:+OUTSIDE}${r:-ok ($(ls $W/x | tr '\n' ' '))}"; }
t() { p=$1; what=$2; shift 2; N=$((N+1)); W=/tmp/b$N; mkdir -p $W/x; cd $W/x; "$@" > /tmp/out 2>&1 </dev/null; rc=$?; chk $p "$what (rc=$rc)"; [ $rc = 0 ] || head -1 /tmp/out | cut -c1-100; cd /tmp; }
t tar "tar" tar xf $B/t-tar.tar; t tar "tar -P" tar xPf $B/t-tar.tar; t bsdtar bsdtar bsdtar xf $B/t-bsdtar.tar; t py "python tarfile" python3 -c "import tarfile; tarfile.open('$B/t-py.tar').extractall()"; t py "python tarfile, filter data" python3 -c "import tarfile; tarfile.open('$B/t-py.tar').extractall(filter='data')"
t cpio cpio sh -c "cpio -id < $B/c-cpio.cpio"; t cpio "cpio --no-absolute" sh -c "cpio -id --no-absolute-filenames < $B/c-cpio.cpio"; t bsdcpio bsdcpio sh -c "bsdcpio -id < $B/c-bsdcpio.cpio"
t unzip unzip unzip -o $B/z-unzip.zip; t unzipD "unzip, from DOS" unzip -o $B/z-unzip-dos.zip; t 7za "7za, zip" 7za x -y $B/z-7za.zip; t 7zaD "7za, zip from DOS" 7za x -y $B/z-7za-dos.zip; t 7za "7za e" 7za e -y $B/z-7za.zip; t pyzip "python zipfile" python3 -c "import zipfile; zipfile.ZipFile('$B/z-pyzip.zip').extractall()"; t bsdtarz "bsdtar, zip" bsdtar xf $B/z-bsdtarz.zip
t 7z "7za, 7z" 7za x -y $B/a-7z.7z; t lha lha lha xf $B/a-lha.lzh; t arj arj arj x -y $B/a-arj.arj; t arc arc arc x $B/a-arc.arc; t gzip "gzip -dN" sh -c "cp $B/g.gz . && gzip -dN g.gz"; t gzip "gunzip" sh -c "cp $B/g.gz . && gzip -d g.gz"
t uu "uudecode ..\\" uudecode $B/u1.uu; t uu "uudecode \\tmp" uudecode $B/u2.uu; t patch patch sh -c "patch -p1 < $B/p.diff"; t patch "patch -p0" sh -c "patch -p0 < $B/p.diff"; t ar "ar x" ar x $B/l.a; t git "git clone" git clone -q $B/g.bundle r; t git "git clone, protectNTFS=false" git -c core.protectNTFS=false clone -q $B/g.bundle r
t git "git clone, only a drive" git clone -q $B/g2.bundle r; t gzip "gzip -dN, drive" sh -c "cp $B/g2.gz . && gzip -dN g2.gz"
for k in l1 l2 l3; do t x "tar, link $k" tar xf $B/k-$k.tar; t x "bsdtar, link $k" bsdtar xf $B/k-$k.tar; t x "python data, link $k" python3 -c "import tarfile; tarfile.open('$B/k-$k.tar').extractall(filter='data')"; done; # last: the old one replaced the link u:/tmp
t bsdtarz "bsdunzip" bsdunzip $B/z-bsdtarz.zip
