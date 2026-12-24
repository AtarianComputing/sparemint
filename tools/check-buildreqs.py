#!/usr/bin/env python3
"""check-buildreqs.py: does every source rpm name what it needs to be built?

  tools/check-buildreqs.py LOGS SITE SRPMS [NAME...]

LOGS: the build logs (NAME-020.log), SITE: the packages (.../68020), SRPMS: the
source rpms. The cross build has all tools and libraries at hand, so a missing
BuildRequires only shows on the Atari, after minutes or hours. This looks in the
logs for the tools that were run and the libraries that were linked, and
compares their packages with what is installed there: what
rpm-build-sparemint needs, plus the BuildRequires of the source rpm, plus
everything these need themselves.
Exits with 1 if something is missing."""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rpmtool                                                    # noqa: E402

# package: what its use looks like in a log
RUN = r'(?m)^(?:\+ |/bin/(?:ba)?sh (?:\S*/)?(?:missing|ylwrap) (?:.* )?)?(?:\S*/)?%s(?: |$)'
TOOLS = {
    'autoconf': r'(?m)^\+ (?:autoreconf|autoconf|autoheader)\b',
    'automake': r'(?m)^(?:\+ (?:aclocal|automake)\b|autoreconf: running: automake)',
    'libtool': r'(?m)^(?:\+ libtoolize\b|autoreconf: running: libtoolize)',
    'gettext': r'(?m)^(?:checking whether to use NLS\.\.\. yes|\+ autopoint\b|autoreconf: running: autopoint)',
    'bison': RUN % 'bison', 'flex': RUN % 'flex', 'gperf': RUN % 'gperf',
    'help2man': RUN % 'help2man', 'groff': RUN % '(?:groff|nroff)', 'pkgconf': r'(?m)^checking for \S+ (?:>= \S+ )?with pkg-config',
    'unzip': RUN % 'unzip', 'ninja': RUN % 'ninja', 'xxd': RUN % 'xxd',
}
OWN = {'c', 'm', 'gcc', 'g', 'stdc++', 'supc++', 'gem', 'socket', 'pthread'}


def main(logs, site, srpms, only):
    pk, prov, libs = {}, {}, {}
    for f in sorted(glob.glob(os.path.join(site, '*', '*.rpm'))):
        h, _ = rpmtool.parse(f)
        n = h['NAME']
        pk[n] = h
        for a in h.get('PROVIDENAME', []):
            prov.setdefault(a, n)
        for a in rpmtool.filelist(h):
            prov.setdefault(a, n)
            m = re.search(r'/lib/lib([^/]+)\.a$', a)
            if m:
                libs.setdefault(m.group(1), n)

    def closure(names):
        seen, todo = set(), list(names)
        while todo:
            n = todo.pop()
            n = n if n in pk else prov.get(n)
            if n is None or n in seen:
                continue
            seen.add(n)
            todo += [a for a in pk[n].get('REQUIRENAME', []) if not a.startswith('rpmlib(')]
        return seen

    base = closure(['rpm-build-sparemint', 'bash', 'coreutils'])
    bad = n = 0
    for f in sorted(glob.glob(os.path.join(srpms, '*.src.rpm'))):
        h, _ = rpmtool.parse(f)
        name = h['NAME']
        log = os.path.join(logs, name + '-020.log')
        if only and name not in only or not os.path.exists(log):
            continue
        n += 1
        with open(log, encoding='utf-8', errors='replace') as g:
            text = g.read()
        used = {p: p for p, rx in TOOLS.items() if p in pk and re.search(rx, text)}
        for line in text.split('\n'):
            if ' -o ' in line and 'mintelf-' in line:
                for x in re.findall(r'\s-l([\w+.-]+)', line):
                    if x not in OWN and x in libs:
                        used[libs[x]] = '-l' + x
        own = {q for q in pk if pk[q].get('SOURCERPM') == os.path.basename(f)} | {name}
        # the source rpms come from the cross build; on the Atari, rpm reads the
        # spec again and finds the names without cross-mint-
        req = [re.sub(r'^cross-mint(elf)?-', '', a) for a in h.get('REQUIRENAME', [])
               if not a.startswith('rpmlib(') and a != 'cross-mintelf-essential']
        have = base | closure(req) | own
        miss = sorted(p if w == p else '%s (%s)' % (p, w) for p, w in used.items() if p not in have)
        gone = sorted(a for a in set(req) if a not in pk and a not in prov)
        if miss or gone:
            bad += 1
            print('%-18s %s%s' % (name, 'missing: ' + ', '.join(miss) if miss else '',
                                  '  not in the set: ' + ', '.join(gone) if gone else ''))
    print('%d source rpms checked, %d incomplete' % (n, bad))
    return bad > 0


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:4], sys.argv[4:]))
