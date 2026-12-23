#!/usr/bin/env python3
"""check-060.py: find programs that can stop a computer with a 68060

  WORK=~/atari-work tools/check-060.py [--all] PKG.rpm|PROGRAM...

A 68060 executes "cas" (compare and swap) only for addresses that are a
multiple of 4. For others it raises exception 61 and software has to emulate
the instruction; where that is missing or faulty the computer stops. The m68k
aligns variables only to 2, so it is a matter of luck whether the lock of a
program works, and each new build can change it. GCC writes cas for atomic
variables. curl froze a Falcon 060 this way (issue 3).

This disassembles the programs. BAD: cas on a variable at a fixed address
that is not a multiple of 4; this fails whenever it is executed. With --all also
the programs that use cas through a pointer, where the address is not known
(memory from malloc() is fine). Exit status 1 if there is a BAD one.
"""
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get('WORK') or sys.exit('set WORK')
CROSS = os.environ.get('CROSS') or os.path.join(WORK, 'cross-spm')
OBJDUMP = os.path.join(CROSS, 'bin', 'm68k-atari-mintelf-objdump')
CAS = re.compile(r'^ *([0-9a-f]+):\tcas([bwl]) %d\d,%d\d,(\S+)')

args = [a for a in sys.argv[1:] if a != '--all']
if not args:
    sys.exit(__doc__)


def look(path):
    """([bad addresses], number of others)"""
    p = subprocess.Popen([OBJDUMP, '-d', '--no-show-raw-insn', path], stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True, errors='replace')
    bad, other, prev = [], 0, None
    for line in p.stdout:
        # GCC always uses the result right after it; anything else is data
        if prev and re.search(r'\t(seq|sne|beq|bne)', line):
            where, size, ea = prev
            m = re.match(r'0x([0-9a-f]+)', ea)
            if m:
                if size == 'l' and int(m.group(1), 16) % 4:
                    bad.append('%s at %s' % (ea, where))
            else:
                other += 1
        m = CAS.match(line)
        prev = m.groups() if m else None
    return bad, other


def programs(path):
    for d, _, names in os.walk(path):
        for n in sorted(names):
            p = os.path.join(d, n)
            if os.path.isfile(p) and not os.path.islink(p) and open(p, 'rb').read(2) == b'\x60\x1a':
                yield p


count = failed = pointers = 0
for arg in args:
    with tempfile.TemporaryDirectory() as t:
        if arg.endswith('.rpm'):
            subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'rpmtool.py'), 'x', arg, t],
                           check=True, stdout=subprocess.DEVNULL)
            todo = list(programs(t))
        else:
            todo = [arg]
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            for p, (bad, other) in zip(todo, pool.map(look, todo)):
                count += 1
                name = '%s: %s' % (os.path.basename(arg), os.path.basename(p)) if arg.endswith('.rpm') else p
                if bad:
                    failed += 1
                    print('BAD %s: %d places, first %s' % (name, len(bad), bad[0]))
                elif other:
                    pointers += 1
                    if '--all' in sys.argv:
                        print('    %s: %d through a pointer' % (name, other))
print('%d programs checked, %d with cas at a wrong address, %d with cas through a pointer only'
      % (count, failed, pointers))
sys.exit(failed > 0)
