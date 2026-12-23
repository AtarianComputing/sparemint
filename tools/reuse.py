#!/usr/bin/env python3
"""reuse.py: use a package from an earlier build if nothing in it changed

Called by build/spm-rpmbuild.sh when SPM_REUSE names a folder:

  reuse.py check NAME INPUTS   exit status 0: the stored packages were put in
                               place; 1: build it
  reuse.py store NAME INPUTS   keep what was just built

INPUTS is a checksum of everything of the package's own: spec, patches, source
archives, build script, toolchain. The rest is what it takes from packages
built before it. Our programs are linked statically, so a new zlib means a new
build of everything that uses zlib. These dependencies are recorded while
building, from

  - the headers GCC opened (SUNPRO_DEPENDENCIES; includes configure's tests,
    but not compiles by automake, which pass an option that switches it off)
  - the libraries in the link commands (-lNAME, libNAME.a) in the logs
  - the spec's BuildRequires

so undeclared ones are found too. A package's key is made of its INPUTS and
the keys of its dependencies; a stored package is used only if all of those
are the same as when it was built. A full build without SPM_REUSE still makes
sense from time to time: a package can't notice a library that is new.

SPM_REUSE/NAME/ holds the packages, logs and info.json (NAME.2 for a package
that is in the build order twice, NAME@68000 for its 68000 build).
WORK/spm-build/reuse-state.json says what
this run has used or built so far; build/spm-buildall.sh starts it afresh.
"""
import hashlib
import json
import os
import re
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get('WORK') or sys.exit('set WORK')
STORE = os.environ.get('SPM_REUSE') or sys.exit('set SPM_REUSE')
CROSS = os.environ.get('CROSS') or os.path.join(WORK, 'cross-spm')
B = os.path.join(WORK, 'spm-build')
STATE = os.path.join(B, 'reuse-state.json')
sys.path.insert(0, os.path.join(REPO, 'tools'))
import rpmtool                                                    # noqa: E402


def load(path, default):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save(path, data):
    with open(path + '.new', 'w', encoding='utf-8') as f:
        json.dump(data, f)
    os.replace(path + '.new', path)


def read(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            return f.read()
    except OSError:
        return ''


def key(inputs, deps):
    text = inputs + ''.join('\n%s %s' % d for d in sorted(deps.items()))
    return hashlib.sha256(text.encode()).hexdigest()


def slot(state, name):
    """the package's folder; the second build in one run has its own"""
    n = state.get(name, {}).get('count', 0) + 1
    return os.path.join(STORE, name if n == 1 else '%s.%d' % (name, n)), n


def done(state, name, count, info):
    state[name] = {'count': count, 'key': info['key'], 'dev': info['dev']}
    save(STATE, state)


def check(name, inputs):
    state = load(STATE, {})
    folder, count = slot(state, name)
    info = load(os.path.join(folder, 'info.json'), None)
    if not info:
        print('reuse: %s is not stored' % name)
        return 1
    if info['inputs'] != inputs:
        print('reuse: %s itself has changed' % name)
        return 1
    new = [d for d, k in info['deps'].items() if state.get(d, {}).get('key') != k]
    if new:
        print('reuse: %s uses %s, which changed' % (name, ', '.join(sorted(new))))
        return 1
    if not all(os.path.isfile(os.path.join(folder, os.path.basename(f))) for f in info['files']):
        print('reuse: files of %s are missing' % name)
        return 1
    for f in info['files']:
        dest = os.path.join(B, f)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(os.path.join(folder, os.path.basename(f)), dest)
        if os.path.basename(f).startswith('cross-'):
            if os.spawnlp(os.P_WAIT, 'sh', 'sh', '-c', 'exec python3 "$0" x "$1" / "$2" >/dev/null',
                          os.path.join(REPO, 'tools', 'rpmtool.py'), dest, CROSS):
                sys.exit('reuse: cannot install %s' % dest)
            h = rpmtool.parse(dest)[0]
            ghosts = h.get('FILEFLAGS') or []         # 64: listed, but not included
            want = [x for k, x in enumerate(rpmtool.filelist(h)) if x.startswith(CROSS + '/')
                    and not (k < len(ghosts) and ghosts[k] & 64)]
            if not want or any(not os.path.lexists(x) for x in want):
                sys.exit('reuse: %s did not arrive in %s' % (os.path.basename(dest), CROSS))
    done(state, name, count, info)
    return 0


def used(name, state, logs):
    """{package: key} of the packages this one was built with"""
    spec = name.split('@')[0]
    libs, headers, names = {}, {}, {}
    for pkg, s in state.items():
        for kind, x in s['dev']:
            {'lib': libs, 'header': headers, 'name': names}[kind][x] = pkg
    found = set()
    deps = os.path.join(B, 'logs', spec + '.headers')
    for m in re.finditer(r'/sys-root/usr/include/(\S+)', read(deps)):
        found.add(headers.get(os.path.normpath(m.group(1))))
    for log in logs:
        text = read(log)
        for x in set(re.findall(r'(?<=\s)-l([\w+.-]+)', text)) | \
                set(re.findall(r'/lib([\w+.-]+)\.a\b', text)):
            found.add(libs.get(x))
        for m in re.finditer(r'checking for (\S+\.h)\.\.\. (?:\(cached\) )?yes', text):
            found.add(headers.get(m.group(1)))
    for path in (os.path.join(REPO, 'specs', spec + '.spec'),
                 os.path.join(os.environ.get('RPMINT') or os.path.join(WORK, 'src', 'rpmint'),
                              'www', 'rpm', 'SPECS', spec + '.spec')):
        if os.path.exists(path):
            for line in re.findall(r'^BuildRequires\s*:(.*)', read(path), re.M | re.I):
                for x in re.findall(r'(?:%\{crossmint\}|cross-mint(?:elf)?-)([\w+.-]+)', line):
                    found.add(names.get(x) or names.get(re.sub(r'-devel$', '', x)))
            break
    return {d: state[d]['key'] for d in found if d and d != name}


def store(name, inputs):
    state = load(STATE, {})
    folder, count = slot(state, name)
    logs, files = [], []
    for cpu in ('cross', '000', '020', 'v4e'):
        log = os.path.join(B, 'logs', '%s-%s.log' % (name.split('@')[0], cpu))
        # a log from an earlier run is not this build's
        if os.path.exists(log) and os.path.getmtime(log) >= float(os.environ['SPM_STARTED']):
            logs.append(log)
            files.append(os.path.relpath(log, B))
            files += [os.path.relpath(f, B) for f in re.findall(r'^Wrote: (\S+\.rpm)$', read(log), re.M)]
    files = list(dict.fromkeys(files))
    dev = set()
    for f in files:
        if not os.path.basename(f).startswith('cross-') or not f.endswith('.rpm'):
            continue
        h, _ = rpmtool.parse(os.path.join(B, f))
        dev.add(('name', re.sub(r'^cross-mint(elf)?-', '', h['NAME'])))
        for p in h.get('PROVIDENAME', []):
            if p.startswith('cross-mint'):
                dev.add(('name', re.sub(r'^cross-mint(elf)?-', '', p)))
        for x in rpmtool.filelist(h):
            m = re.search(r'/lib([^/]+)\.a$', x)
            if m:
                dev.add(('lib', m.group(1)))
            m = re.search(r'/usr/include/(.+)$', x)
            if m:
                dev.add(('header', m.group(1)))
    deps = used(name, state, logs)
    info = {'inputs': inputs, 'deps': deps, 'key': key(inputs, deps),
            'files': files, 'dev': sorted(dev)}
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    for f in files:
        shutil.copy2(os.path.join(B, f), folder)
    save(os.path.join(folder, 'info.json'), info)        # last: complete now
    done(state, name, count, info)
    print('reuse: %s stored, uses %s' % (name, ' '.join(sorted(deps)) or 'no other package'))
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[1] not in ('check', 'store'):
        sys.exit(__doc__)
    sys.exit({'check': check, 'store': store}[sys.argv[1]](*sys.argv[2:]))
