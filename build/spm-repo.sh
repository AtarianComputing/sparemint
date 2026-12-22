#!/bin/bash
# Assemble the SpareMiNT package repository (the GitHub Pages site):
#   SITE/m68020/*.rpm, SITE/noarch/*.rpm   packages for the Atari
#   SITE/SPMINDEX                          package index (tools/rpmtool.py index)
#   SITE/index.html                        the same as a web page
#   SITE/logo.svg                          docs/logo/sparemint2.svg
#   SITE/toolchain-sources.txt             commits of mintlib, GCC etc.
#   SRC/*.src.rpm, SRC/SRPMINDEX           source rpms of all packages in SITE
# Usage: WORK=~/atari-work spm-repo.sh SITE [SRC]      (SRC: default SITE-src)
# The source rpms go to the GitHub release "source-rpms"
# (build/spm-publish-src.sh); every package must have one.
# Takes the target packages from $WORK/spm-build/RPMS (not the cross-mint*
# packages, which are for the build host) plus build/thirdparty.txt.
set -euo pipefail
: "${WORK:?set WORK}"
SITE=${1:?usage: spm-repo.sh SITE [SRC]}
SRC=${2:-$SITE-src}
SRCURL=https://github.com/AtarianComputing/sparemint/releases/download/source-rpms
REPO=$(cd "$(dirname "$0")/.." && pwd)
RPMS=$WORK/spm-build/RPMS
TP=$WORK/thirdparty
export RPMTOOL_BIN=${RPMTOOL_BIN:-$WORK/hosttools/root/usr/bin}
rm -rf "$SITE" "$SRC" && mkdir -p "$SITE/m68020" "$SITE/noarch" "$SRC" "$TP"
cp "$RPMS"/m68020/*.rpm "$SITE/m68020/"
cp "$REPO/docs/logo/sparemint2.svg" "$SITE/logo.svg"
for f in "$RPMS"/noarch/*.rpm; do
	case ${f##*/} in cross-*) ;; *) cp "$f" "$SITE/noarch/";; esac
done
# (the list may be empty: grep then fails)
{ grep -v '^#' "$REPO/build/thirdparty.txt" || :; } | while read -r f sum url; do
	[ -n "$f" ] || continue
	src=
	[ "$f" = src ] && { src=1; f=$sum; sum=${url%% *}; url=${url#* }; }
	[ -f "$TP/$f" ] || curl -fsSL --retry 2 -o "$TP/$f" "$url"
	echo "$sum  $TP/$f" | sha256sum -c --quiet
	[ -n "$src" ] && { cp "$TP/$f" "$SRC/"; continue; }
	python3 "$REPO/tools/rpmtool.py" repack "$TP/$f" "$SITE/m68020"
done
python3 "$REPO/tools/rpmtool.py" index "$SITE"
# the source rpm of every package: a missing one stops the build
sed -n 's/^Source: //p' "$SITE/SPMINDEX" | sort -u | while read -r s; do
	[ -f "$SRC/$s" ] && continue
	cp "$WORK/spm-build/SRPMS/$s" "$SRC/" || { echo "no source rpm: $s" >&2; exit 1; }
done
python3 "$REPO/tools/rpmtool.py" srcindex "$SRC"
cp "$WORK/cross-spm/SOURCES.txt" "$SITE/toolchain-sources.txt"
touch "$SITE/.nojekyll"
python3 - "$SITE" "$SRCURL" <<'PY'
import html, sys, os
from urllib.parse import quote
site, srcurl = sys.argv[1:3]
recs, r = [], {}
for line in open(os.path.join(site, 'SPMINDEX'), encoding='utf-8'):
    line = line.rstrip('\n')
    if not line:
        if r: recs.append(r)
        r = {}
    elif not line.startswith('#'):
        k, v = line.split(': ', 1) if ': ' in line else (line.rstrip(':'), '')
        r.setdefault(k, v)
if r: recs.append(r)
e = html.escape
rows = ''.join('<tr><td><a href="%s">%s</a></td><td>%s</td><td>%s</td><td class="n">%d&nbsp;KB</td><td><a href="%s">source</a></td><td>%s</td></tr>\n'
               % (e(p['File']), e(p['Package']), e(p['Version']), e(p['Arch']),
                  (int(p['Size']) + 1023) // 1024,
                  e(srcurl + '/' + quote(p['Source'])), e(p['Summary'])) for p in recs)
open(os.path.join(site, 'index.html'), 'w', encoding='utf-8').write('''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>SpareMiNT 2 packages</title>
<link rel="icon" href="logo.svg" type="image/svg+xml">
<style>body{font-family:sans-serif;margin:2em;color:#222}table{border-collapse:collapse}
td,th{padding:3px 10px;border-bottom:1px solid #ddd;text-align:left}.n{text-align:right}
code{background:#f2f2f2;padding:1px 4px}</style></head><body>
<img src="logo.svg" alt="SpareMiNT 2 logo" width="160" style="float:right">
<h1>SpareMiNT 2 packages</h1>
<p>RPM packages for FreeMiNT on 68020 to 68060 Ataris, built from
<a href="https://github.com/AtarianComputing/sparemint">github.com/AtarianComputing/sparemint</a>.
Machine-readable index: <a href="SPMINDEX"><code>SPMINDEX</code></a>.
Not yet signed: check downloads against the SHA256 sums in the index.</p>
<p>Each package links to its source rpm: the original source code, all patches
and the spec file. The programs are linked with the FreeMiNT C library and GCC's
libraries, built from the commits in
<a href="toolchain-sources.txt">toolchain-sources.txt</a>.</p>
<table><tr><th>Package</th><th>Version</th><th>Arch</th><th class="n">Size</th><th>Source</th><th>Summary</th></tr>
%s</table></body></html>
''' % rows)
print('%s/index.html: %d packages' % (site, len(recs)))
PY
