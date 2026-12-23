#!/usr/bin/env python3
"""check-conflicts.py: files that are in more than one package, with different contents

  tools/check-conflicts.py DIR...

rpm refuses to install the second of two such packages. DIR is a folder
with the packages of one CPU (the site's 68020/ or 68000/). Exit status 1 if
there are any.
"""
import collections
import glob
import os
import stat
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rpmtool                                                    # noqa: E402

if len(sys.argv) < 2:
    sys.exit(__doc__)
bad = 0
for folder in sys.argv[1:]:
    owners = collections.defaultdict(dict)
    n = 0
    for f in glob.glob(os.path.join(folder, '**', '*.rpm'), recursive=True):
        h, _ = rpmtool.parse(f)
        n += 1
        for x, mode, digest in zip(rpmtool.filelist(h), h.get('FILEMODES', []), h.get('FILEDIGESTS', [])):
            if not stat.S_ISDIR(mode & 0xffff):
                owners[x][h['NAME']] = digest
    for x, o in sorted(owners.items()):
        if len(o) > 1 and len(set(o.values())) > 1:
            print('%s: %s' % (x, ' '.join(sorted(o))))
            bad += 1
    print('%s: %d packages checked' % (folder, n))
print('%d conflicts' % bad)
sys.exit(bad > 0)
