#!/usr/bin/env python3
"""rebuild-bumps.py: raise the release of packages that contain a changed library

  WORK=~/atari-work tools/rebuild-bumps.py SPMINDEX [--apply]

Our programs are linked statically: when a library changes, every program
that contains it changes too, but rpm only offers it as an update if its
release number goes up. This compares the specs with the published SPMINDEX (a
file or address) to see which libraries have a new version or release, and
finds the packages linked with them in the logs of the last build (-lNAME and
libNAME.a in the link commands, which also catches undeclared dependencies)
or by their BuildRequires.
Packages that are new themselves already get offered and are left alone.

Without --apply it only lists them. With it, specs in specs/ get a higher
Release and a changelog entry, the others a line in build/release-bumps.txt.
Run it when the updates are done, before the last build.

  ... SPMINDEX --programs RPMDIR "NOTE" [--apply]

After a change that goes into every program (the C library, linker options):
raises every package that has a program in RPMDIR (the packages of the last build)
and has no higher release yet. NOTE is the text for the changelog.
"""
import datetime
import glob
import os
import re
import subprocess
import sys
import tempfile
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get('WORK') or sys.exit('set WORK')
RPMINT = os.environ.get('RPMINT', os.path.join(WORK, 'src', 'rpmint'))
B = os.path.join(WORK, 'spm-build')
BUMPS = os.path.join(REPO, 'build', 'release-bumps.txt')
sys.path.insert(0, os.path.join(REPO, 'tools'))
import rpmtool                                                    # noqa: E402

# part of every program, or of none on the Atari; a toolchain change means
# rebuilding everything, which is not decided here
IGNORE = {'c', 'm', 'gcc', 'g', 'stdc++', 'supc++', 'pthread', 'socket'}


def read(f):
    return open(f, encoding='utf-8', errors='replace').read()


def published(url):
    """{source package: version-release}"""
    if '://' in url:
        req = urllib.request.Request(url, headers={'User-Agent': 'rebuild-bumps'})
        text = urllib.request.urlopen(req, timeout=60).read().decode('utf-8')
    else:
        text = read(url)
    out = {}
    for rec in text.split('\n\n'):
        f = dict(l.split(': ', 1) for l in reversed(rec.split('\n')) if ': ' in l)
        if 'Package' not in f:
            continue
        m = re.match(r'(.+)-([^-]+-[^-]+)\.src\.rpm$', f.get('Source', ''))
        if m:
            out[m.group(1)] = m.group(2)
        else:                                     # an index from before "Source:"
            out.setdefault(f['Package'], f['Version'])
    return out


def bumps():
    out = {}
    for line in read(BUMPS).split('\n'):
        w = line.split()
        if len(w) > 2 and not line.startswith('#'):
            out[w[0]] = int(w[1])
    return out


def spec_of(n):
    own = os.path.join(REPO, 'specs', n + '.spec')
    return (own, True) if os.path.exists(own) else \
        (os.path.join(RPMINT, 'www', 'rpm', 'SPECS', n + '.spec'), False)


def current(n, bump):
    path, own = spec_of(n)
    text = read(path)
    macros = dict(re.findall(r'^%(?:define|global)\s+(\w+)\s+(\S+)\s*$', text, re.M))
    val = []
    for tag in ('Version', 'Release'):
        v = re.search(r'^%s\s*:\s*(\S+)' % tag, text, re.M | re.I).group(1)
        val.append(re.sub(r'%\{\??(\w+)\}', lambda m: macros.get(m.group(1), m.group(0)), v))
    if not own and n in bump:                     # as spm-rpmbuild.sh does it
        val[1] = re.sub(r'^\d+', lambda m: str(int(m.group(0)) + bump[n]), val[1])
    return '-'.join(val)


def with_programs(folder):
    """source packages under folder that contain a GEMDOS program"""
    out = set()
    for f in sorted(glob.glob(os.path.join(folder, '**', '*.rpm'), recursive=True)):
        h, _ = rpmtool.parse(f)
        m = re.match(r'(.+)-[^-]+-[^-]+\.src\.rpm$', h.get('SOURCERPM', ''))
        if not m or m.group(1) in out or h.get('ARCH') == 'noarch':
            continue
        with tempfile.TemporaryDirectory() as t:
            subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'rpmtool.py'), 'x', f, t],
                           check=True, stdout=subprocess.DEVNULL)
            for d, _, names in os.walk(t):
                for n in names:
                    x = os.path.join(d, n)
                    if os.path.isfile(x) and not os.path.islink(x) and open(x, 'rb').read(2) == b'\x60\x1a':
                        out.add(m.group(1))
    return out


def main(argv):
    args = [a for a in argv[1:] if a != '--apply']
    programs = None
    if '--programs' in args:
        i = args.index('--programs')
        if len(args) < i + 3:
            sys.exit(__doc__)
        programs, why = args[i + 1:i + 3]
        del args[i:i + 3]
    if len(args) != 1:
        sys.exit(__doc__)
    order = list(dict.fromkeys(subprocess.run(
        ['bash', os.path.join(REPO, 'build', 'spm-buildall.sh'), '--list'],
        capture_output=True, text=True, check=True, env=dict(os.environ, WORK=WORK)).stdout.split()))
    old, bump = published(args[0]), bumps()
    now = {n: current(n, bump) for n in order}
    changed = {n for n in order if n in old and now[n] != old[n]}
    odd = [n for n in order if '%' in now[n]]
    changed -= set(odd)

    everything = with_programs(programs) if programs else set()
    libs = {}                                     # library name -> package
    for f in glob.glob(os.path.join(B, 'RPMS', 'noarch', 'cross-*.rpm')):
        h, _ = rpmtool.parse(f)
        m = re.match(r'(.+)-[^-]+-[^-]+\.src\.rpm$', h.get('SOURCERPM', ''))
        n = re.sub(r'^cross-mint(elf)?-', '', m.group(1) if m else h['NAME'])
        for x in rpmtool.filelist(h):
            m = re.search(r'/lib([^/]+)\.a$', x)
            if m and m.group(1) not in IGNORE:
                libs[m.group(1)] = n

    need = {}                                     # package -> changed libraries in it
    for n in order:
        log = os.path.join(B, 'logs', n + '-020.log')
        if n in changed or n not in old or not os.path.exists(log):
            continue
        used = set()
        for line in open(log, encoding='utf-8', errors='replace'):
            if ' -o ' in line and ('-l' in line or '.a' in line):
                used |= set(re.findall(r'(?<=\s)-l([\w+.-]+)', line))
                used |= set(re.findall(r'/lib([\w+.-]+)\.a\b', line))
        deps = {libs[u] for u in used if u in libs}
        for d in re.findall(r'(?:%\{crossmint\}|cross-mint(?:elf)?-)([\w+.-]+)',
                            '\n'.join(re.findall(r'^BuildRequires\s*:(.*)', read(spec_of(n)[0]), re.M))):
            d = re.sub(r'-devel$', '', d)
            deps.add(d if d in now else 'lib' + d)
        hit = sorted(deps & changed & set(libs.values()) - {n})
        if hit:
            need[n] = hit

    note = {n: 'Rebuild with ' + ', '.join(need[n]) for n in need}
    for n in order:
        if n in everything and n in old and n not in changed:
            need.setdefault(n, ['(has programs)'])
            note[n] = why

    print('changed since the published set: ' + (' '.join(sorted(changed)) or 'nothing'))
    print('new: ' + (' '.join(n for n in order if n not in old) or 'nothing'))
    if odd:
        print('version not understood: ' + ' '.join(odd))
    print('need a higher release, because their contents change: %d' % len(need))
    for n in sorted(need, key=str.lower):
        print('  %-16s %s' % (n, ' '.join(need[n])))
    if '--apply' not in argv or not need:
        return

    day = datetime.date.today()
    date = '%s %s %02d %d' % (day.strftime('%a'), day.strftime('%b'), day.day, day.year)
    lines = read(BUMPS).rstrip('\n').split('\n')
    lines += ['#', '# %d %s %d: rebuilt with changed libraries (tools/rebuild-bumps.py)'
              % (day.day, day.strftime('%b'), day.year)]
    for n in sorted(need, key=str.lower):
        path, own = spec_of(n)
        if own:
            s = read(path)
            m = re.search(r'^(Release\s*:\s*)(\d+)', s, re.M)
            s = s[:m.start(2)] + str(int(m.group(2)) + 1) + s[m.end(2):]
            s = s.replace('%changelog\n', '%%changelog\n* %s SpareMiNT <https://github.com/'
                          'AtarianComputing/sparemint>\n- %s\n\n' % (date, note[n]), 1)
            open(path, 'w', encoding='utf-8', newline='\n').write(s)
        else:
            lines = [l for l in lines if l.startswith('#') or l.split()[:1] != [n]]
            lines.append('%-18s %d    %s   %s' % (n, bump.get(n, 0) + 1, date, note[n]))
    open(BUMPS, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print('applied')


main(sys.argv)
