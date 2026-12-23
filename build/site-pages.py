#!/usr/bin/env python3
"""site-pages.py SITE SRCURL: the web pages of the package repository

SITE/index.html asks which computer it is for; SITE/SET/index.html lists the
packages of a set from its SPMINDEX, with links to the source rpms at SRCURL.
Called by build/spm-repo.sh.
"""
import html
import os
import sys
from urllib.parse import quote

SETS = [
    ('68020', '68020 to 68060 with an FPU',
     'TT, Falcon with a 68882, accelerators with a 68040 or 68060, Hades, Milan, '
     'Raven, ARAnyM. The full set.',
     'For a 68020 to 68060 <b>with an FPU</b> (68881, 68882 or the one in a 68040 '
     'or 68060). Without one, the programs stop with "This program requires a '
     '68881 or higher": use the <a href="../68000/">68000 packages</a> then.'),
    ('68000', '68000, or any computer without an FPU',
     'Mega STE, Falcon without a 68882. The base system.',
     'The base system for computers <b>without an FPU</b> and for the 68000. '
     'With a 68020 or better and an FPU, use the <a href="../68020/">68020 '
     'packages</a>: they are faster, and there are more of them. Don\'t mix the '
     'two sets.'),
    ('coldfire', 'ColdFire', 'FireBee.', ''),
]
HEAD = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<meta name="viewport" content="width=device-width">
<link rel="icon" href="{up}logo.svg" type="image/svg+xml">
<style>body{{font-family:sans-serif;margin:2em;color:#222}}table{{border-collapse:collapse}}
td,th{{padding:3px 10px;border-bottom:1px solid #ddd;text-align:left}}.n{{text-align:right}}
code{{background:#f2f2f2;padding:1px 4px}}
.set{{display:block;max-width:34em;margin:1em 0;padding:.8em 1.2em;border:2px solid #7bbf9e;
border-radius:8px;color:#222;text-decoration:none}}a.set:hover{{background:#eef8f2}}
.set b{{font-size:1.2em}}.off{{border-color:#ccc;color:#666}}</style></head><body>
<img src="{up}logo.svg" alt="SpareMiNT 2 logo" width="160" style="float:right">
<h1>{title}</h1>
'''
SOURCE = '<a href="https://github.com/AtarianComputing/sparemint">github.com/AtarianComputing/sparemint</a>'
GUIDE = 'https://github.com/AtarianComputing/sparemint/blob/main/docs/testing.md'
e = html.escape


def records(path):
    recs, r = [], {}
    with open(path, encoding='utf-8') as f:
        for line in f.read().split('\n') + ['']:
            if not line:
                if r:
                    recs.append(r)
                r = {}
            elif not line.startswith('#'):
                k, _, v = line.partition(':')
                r.setdefault(k, v.strip())
    return recs


def write(path, text):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def main(site, srcurl):
    choice = ''
    for name, title, machines, intro in SETS:
        folder = os.path.join(site, name)
        if not os.path.exists(os.path.join(folder, 'SPMINDEX')):
            choice += '<div class="set off"><b>%s</b><br>%s Not available yet.</div>\n' % (e(title), e(machines))
            continue
        recs = records(os.path.join(folder, 'SPMINDEX'))
        choice += '<a class="set" href="%s/"><b>%s</b><br>%s Currently %d packages.</a>\n' % (
            name, e(title), e(machines), len(recs))
        test = 'sparemint2-test-%s.tar.gz' % name
        test = ('<p><b>Please help testing:</b> <a href="%s">%s</a> tests the programs on your '
                'computer, without installing anything (<a href="%s">how it works</a>).</p>\n'
                % (test, test, GUIDE)) if os.path.exists(os.path.join(folder, test)) else ''
        rows = ''.join(
            '<tr><td><a href="%s">%s</a></td><td>%s</td><td>%s</td><td class="n">%d&nbsp;KB</td>'
            '<td><a href="%s">source</a></td><td>%s</td></tr>\n'
            % (e(p['File']), e(p['Package']), e(p['Version']), e(p['Arch']),
               (int(p['Size']) + 1023) // 1024, e(srcurl + '/' + quote(p['Source'])),
               e(p['Summary'])) for p in recs)
        write(os.path.join(folder, 'index.html'),
              HEAD.format(title='SpareMiNT 2 packages: ' + e(name), up='../') + '''<p>%s</p>
%s<p><a href="../">Other computers</a> | machine-readable index: <a href="SPMINDEX"><code>SPMINDEX</code></a></p>
<table><tr><th>Package</th><th>Version</th><th>Arch</th><th class="n">Size</th><th>Source</th><th>Summary</th></tr>
%s</table></body></html>
''' % (intro, test, rows))
        print('%s/index.html: %d packages' % (folder, len(recs)))
    write(os.path.join(site, 'index.html'), HEAD.format(title='SpareMiNT 2 packages', up='') + '''<p>RPM packages for FreeMiNT. Which processor does your computer have?</p>
%s<p>Not sure? The 68000 packages run on all of them except ColdFire.</p>
<p>Tested in emulators, and with a first test on a Falcon 030 and a Falcon 060.
<a href="%s">Test it on your Atari</a>: nothing gets installed.</p>
<p>Built from %s. Each package links to its source rpm: the original source
code, all patches and the spec file. The programs are linked with the FreeMiNT C
library and GCC's libraries, built from the commits in
<a href="toolchain-sources.txt">toolchain-sources.txt</a>. The packages are not
signed yet: check downloads against the SHA256 sums in each set's
<code>SPMINDEX</code>.</p></body></html>
''' % (choice, GUIDE, SOURCE))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
