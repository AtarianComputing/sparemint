#!/usr/bin/env python3
"""check-stack.py: find programs whose functions need more stack than they have

  WORK=~/atari-work tools/check-stack.py [--all] PKG.rpm...

A program on MiNT has a fixed stack, set when it is linked (-Wl,-stack,256k).
Programs from Linux, where it is 8 MB, sometimes keep large buffers there:
wc had one of 256 KB and crashed with every file larger than that. This
disassembles the programs and lists functions that take more than half of
the program's stack at once (with --all: more than 32 KB). Exit status 1 if
one takes more than there is, or if the stack itself is too large: MiNT gives
a program 1 MB at the start by default, and it doesn't run if that is not
enough.
"""
import os
import re
import struct
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get('WORK') or sys.exit('set WORK')
CROSS = os.environ.get('CROSS') or os.path.join(WORK, 'cross-spm')
TOOL = os.path.join(CROSS, 'bin', 'm68k-atari-mintelf-')
# link.l #-n,%fp   lea -n(%sp),%sp   add/sub.l #n,%sp
FRAME = re.compile(r'\s(?:linkl %\w+,#(-\d+)|(?:addal|addl|addil) #(-\d+),%sp(?!@)|(?:subal|subl|subil) #(\d+),%sp(?!@))')

args = sys.argv[1:]
show_all = '--all' in args
bad = count = 0
for rpm in [a for a in args if a != '--all']:
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'rpmtool.py'), 'x', rpm, tmp],
                       stdout=subprocess.DEVNULL, check=True)
        for folder, _, files in os.walk(tmp):
            for name in files:
                path = os.path.join(folder, name)
                if os.path.islink(path):
                    continue
                with open(path, 'rb') as f:
                    if f.read(2) != b'\x60\x1a':
                        continue
                out = subprocess.run([TOOL + 'stack', path], capture_output=True, text=True).stdout
                m = re.search(r'(\d+) bytes', out)
                stack = int(m.group(1)) if m else 0
                count += 1
                if stack > 1000 << 10:
                    bad = 1
                    print('%-40s stack %4d KB  TOO LARGE FOR MINT' % (os.path.relpath(path, tmp), stack // 1024))
                dis = subprocess.run([TOOL + 'objdump', '-d', path], capture_output=True, text=True).stdout
                top = 0
                for m in FRAME.finditer(dis):
                    top = max(top, abs(int(next(g for g in m.groups() if g))))
                if top > 16 << 20:      # data that looks like code
                    continue
                if stack and (top > stack / 2 or show_all and top > 32768):
                    over = top + 8192 > stack
                    bad |= over
                    print('%-40s stack %4d KB, one function takes %4d KB%s' % (
                        os.path.relpath(path, tmp), stack // 1024, top // 1024, '  TOO MUCH' if over else ''))
print('%d programs checked' % count)
sys.exit(bad)
