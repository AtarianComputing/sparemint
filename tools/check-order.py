#!/usr/bin/env python3
"""Check the build order in build/spm-buildall.sh against the dependencies.

Library specs are built as cross packages that install into the toolchain's
sys-root; a later package can only use them if they come earlier in the build
order. This compares each spec's cross BuildRequires with what the earlier
packages provide, taken from their build logs (the "Provides:" lines rpmbuild
prints), so it needs one complete build to have run (locally or the logs
from GitHub).

    WORK=~/atari-work tools/check-order.py [LOGDIR]

Errors: a dependency provided by a package later in the order (exit status 1).
Notes: dependencies no package in the set provides (toolchain parts such as
mintlib and gcc, or optional ones the spec can do without).
"""
import os, re, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get('WORK') or sys.exit('set WORK')
LOGS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WORK, 'spm-build', 'logs')
RPMINT = os.environ.get('RPMINT', os.path.join(WORK, 'src', 'rpmint'))

# names some specs use for what the providing spec calls otherwise
ALIAS = {'cross-mint-xz-devel': 'cross-mint-lzma-devel',
         'cross-mint-ldg-devel': 'cross-mint-libldg-devel'}

def norm(name):
    # the specs spell the cross prefix three ways
    name = name.replace('%{crossmint}', 'cross-mint-')
    name = re.sub(r'^cross-mint(elf)?-', 'cross-mint-', name)
    return ALIAS.get(name, name)

order = subprocess.run(['bash', os.path.join(REPO, 'build', 'spm-buildall.sh'), '--list'],
                       capture_output=True, text=True, env=dict(os.environ, WORK=WORK),
                       check=True).stdout.split()
pos = {}
for i, n in enumerate(order):
    pos.setdefault(n, i)              # a package listed twice is there from its first build

provider = {}                         # cross name -> package that provides it
for n in pos:
    log = os.path.join(LOGS, n + '-cross.log')
    if not os.path.exists(log):
        continue
    for line in open(log, errors='replace'):
        if line.startswith('Provides:'):
            words = line.split()[1:]
            for k, w in enumerate(words):
                if w.startswith('cross-mint') and (k == 0 or words[k - 1] not in ('=', '>=', '<=')):
                    provider.setdefault(norm(w), n)

def spec_of(n):
    p = os.path.join(REPO, 'specs', n + '.spec')
    return p if os.path.exists(p) else os.path.join(RPMINT, 'www', 'rpm', 'SPECS', n + '.spec')

errors, notes = [], {}
for n in pos:
    for line in open(spec_of(n), errors='replace'):
        m = re.match(r'\s*BuildRequires\s*:\s*(.*)', line)
        if not m:
            continue
        for dep in re.split(r'[\s,]+', re.sub(r'[<>=]+\s*\S+', '', m.group(1))):
            dep = norm(dep)
            if not dep.startswith('cross-mint-'):
                continue                  # host tools (autoconf, make, ...)
            p = provider.get(dep)
            if p is None:
                notes.setdefault(dep, []).append(n)
            elif p != n and pos[p] > pos[n]:
                errors.append('%s needs %s, which %s builds later' % (n, dep, p))

for e in errors:
    print('ERROR: ' + e)
if notes:
    print('provided by no package in the set (toolchain or optional):')
    for dep in sorted(notes):
        print('  %s (%s)' % (dep, ' '.join(notes[dep])))
print('%d packages in order, %d cross names provided, %d errors'
      % (len(pos), len(provider), len(errors)))
sys.exit(1 if errors else 0)
