#!/usr/bin/env python3
"""check-paths.py: programs and scripts that look for things of the build machine

  tools/check-paths.py DIR

DIR is the folder of one CPU's packages (the site's 68020/). It lists
- files with a path of the cross build in them (sys-root, hosttools, the
  build folder). Harmless in comments and manuals, a bug where a program or
  script uses it: mc called unzip that way.
- links to a file of the build machine
- scripts whose interpreter no package has ("#!/usr/bin/python")
- programs that a script calls with their full path and that no package has:
  makewhatis called /bin/gawk. Read each one; many are for other systems.
Debug names of the compiler's library in programs are not looked at.
"""
import glob
import os
import re
import stat
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rpmtool                                                    # noqa: E402

if len(sys.argv) != 2:
    sys.exit(__doc__)
PATH = re.compile(rb'/(?:hosttools|sys-root|spm-build)/')
PROG = re.compile(rb'(?<![\w.$}/*~)-])/(?:usr/)?s?bin/[A-Za-z][\w.+-]*')
# these look at many systems, or for an editor
OTHERS = re.compile(r'/(?:config\.guess|configure|\w+bug)$')
have, scripts, calls = set(), [], []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '**', '*.rpm'), recursive=True)):
    if f.endswith('.src.rpm'):
        continue
    h, data = rpmtool.parse(f)
    have.update(rpmtool.filelist(h))
    with tempfile.TemporaryDirectory() as d:
        rpmtool.unpack(rpmtool.decompress(data, h.get('PAYLOADCOMPRESSOR')), d)
        for r, dirs, names in os.walk(d):
            for n in dirs + names:
                p = os.path.join(r, n)
                if os.path.islink(p) and os.readlink(p).startswith('/home/'):
                    print('LINK %s %s: %s' % (h['NAME'], p[len(d):], os.readlink(p)))
                if not stat.S_ISREG(os.lstat(p).st_mode):
                    continue
                with open(p, 'rb') as g:
                    x = g.read()
                name = p[len(d):]
                if x[:8] == b'!<arch>\n' or x[:2] == b'\x1f\x8b':
                    continue
                hit = PATH.search(x)
                if hit:
                    text = re.split(rb'[^ -~]', x[max(0, hit.start() - 60):hit.start()])[-1] + \
                        re.split(rb'[^ -~]', x[hit.start():hit.start() + 60])[0]
                    print('PATH %s %s: %s' % (h['NAME'], name, text.decode()))
                if x[:2] == b'#!' and os.lstat(p).st_mode & 0o111 and '/share/doc/' not in name:
                    for line in x.split(b'\n')[1:] if not OTHERS.search(name) else []:
                        line = re.split(rb'(?:^|\s)#', line)[0]
                        calls += [(h['NAME'], name, c.decode()) for c in PROG.findall(line)]
                    w = x[2:].split(b'\n')[0].decode('latin1').split()
                    if w and os.path.basename(w[0]) == 'env' and len(w) > 1:
                        w = [w[1]]
                    if w:
                        scripts.append((h['NAME'], name, w[0]))
for pkg, name, i in scripts:
    if not any(c in have for c in ([i] if i[0] == '/' else ['/bin/' + i, '/usr/bin/' + i])):
        print('INTERPRETER %s %s: %s' % (pkg, name, i))
for pkg, name, c in sorted(set(calls)):
    if c not in have:
        print('PROGRAM %s %s: %s' % (pkg, name, c))
