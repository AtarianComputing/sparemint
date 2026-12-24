#!/usr/bin/env python3
"""check-live.py: is the published set the one that was tested?

  tools/check-live.py TESTED PUBLISHED

Two copies of the site (68020/..., 68000/...): the one that was tested on
this PC and the one that GitHub built. It compares the files of all
packages. What must differ is left out: times inside .gz files and
libraries, and programs of the same size (the build date in them). The rest
is a difference between the two build machines, for example a library that
configure found on only one of them.
"""
import glob
import gzip
import os
import stat
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rpmtool                                                    # noqa: E402

if len(sys.argv) != 3:
    sys.exit(__doc__)
SMALL = 200     # bytes: the build folder's name, which is in every C program


def contents(path):
    out = {}
    with tempfile.TemporaryDirectory() as d:
        h, data = rpmtool.parse(path)
        rpmtool.unpack(rpmtool.decompress(data, h.get('PAYLOADCOMPRESSOR')), d)
        for r, _, names in os.walk(d):
            for n in names:
                p = os.path.join(r, n)
                m = os.lstat(p).st_mode
                if stat.S_ISLNK(m):
                    x = os.readlink(p).encode()
                elif stat.S_ISREG(m):
                    with open(p, 'rb') as g:
                        x = g.read()
                    if x[:2] == b'\x1f\x8b':
                        x = gzip.decompress(x)
                else:
                    x = b''
                out[p[len(d):]] = (m, x)
    return out


def names(root):
    return {os.path.relpath(p, root) for p in glob.glob(os.path.join(root, '**', '*.rpm'), recursive=True)
            if not p.endswith('.src.rpm')}


a, b = names(sys.argv[1]), names(sys.argv[2])
bad = 0
for p in sorted(a ^ b):
    print('only %s: %s' % ('tested' if p in a else 'published', p))
    bad += 1
for p in sorted(a & b):
    x, y = contents(os.path.join(sys.argv[1], p)), contents(os.path.join(sys.argv[2], p))
    for n in sorted(set(x) | set(y)):
        if n not in x or n not in y:
            print('%s: %s only %s' % (p, n, 'tested' if n in x else 'published'))
        elif x[n][0] != y[n][0]:
            print('%s: %s mode %o, published %o' % (p, n, x[n][0], y[n][0]))
        elif abs(len(x[n][1]) - len(y[n][1])) > SMALL:
            print('%s: %s has %d bytes, published %d' % (p, n, len(x[n][1]), len(y[n][1])))
        else:
            continue
        bad += 1
print('%d packages, %d differences' % (len(a & b), bad))
sys.exit(bad > 0)
