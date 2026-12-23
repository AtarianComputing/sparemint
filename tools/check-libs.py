#!/usr/bin/env python3
"""check-libs.py: find libraries that nothing can be linked with

  WORK=~/atari-work tools/check-libs.py

The old a.out compiler put an underscore before every C name, our ELF one
doesn't. Assembler sources written for the old one compile, but define
_name where C asks for name (or the other way round), and only a program
that uses the library shows it. This looks through all libraries in the
toolchain's sys-root for a missing name that exists with or without the
underscore. Exit status 1 if there is one. Run it after a build.
"""
import glob
import os
import subprocess
import sys

WORK = os.environ.get('WORK') or sys.exit('set WORK')
CROSS = os.environ.get('CROSS') or os.path.join(WORK, 'cross-spm')
NM = os.path.join(CROSS, 'bin', 'm68k-atari-mintelf-nm')
LIB = os.path.join(CROSS, 'm68k-atari-mintelf', 'sys-root', 'usr', 'lib')
bad = count = 0
for multilib in ('', 'm68020-60', 'm5475'):
    defined, used = {}, {}
    for path in glob.glob(os.path.join(LIB, multilib, '*.a')):
        out = subprocess.run([NM, path], capture_output=True, text=True).stdout
        d, u = set(), set()
        for line in out.splitlines():
            p = line.split()
            if len(p) == 2 and p[0] == 'U':
                u.add(p[1])
            elif len(p) == 3 and p[1] in 'TtDdBbRrCWwVv':
                d.add(p[2])
        defined[path], used[path] = d, u - d
        count += 1
    everything = set().union(*defined.values())
    for path in sorted(used):
        names = sorted(n for n in used[path] - everything
                       if '_' + n in everything or n[:1] == '_' and n[1:] in everything)
        if names:
            bad = 1
            print('%s: %s' % (os.path.relpath(path, LIB), ' '.join(names)))
print('%d libraries checked' % count)
sys.exit(bad)
