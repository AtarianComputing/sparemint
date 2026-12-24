#!/usr/bin/env python3
"""check-deps.py DIR: can every package under DIR be installed from the packages
under DIR alone, versions included? Compares the way rpm does, so it finds
"perl >= 0:5.00405": rpm reads that as 5.405, newer than Perl 5.42.
Exits with 1 if something is missing."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rpmtool


def vercmp(a, b):
    """rpmvercmp() of rpm"""
    if a == b:
        return 0
    x, y = re.findall(r'\d+|[A-Za-z]+|~|\^', a), re.findall(r'\d+|[A-Za-z]+|~|\^', b)
    for i in range(max(len(x), len(y))):
        s, t = x[i] if i < len(x) else None, y[i] if i < len(y) else None
        if s == t:
            continue
        if '~' in (s, t):
            return -1 if s == '~' else 1
        if '^' in (s, t):
            if s is None or t is None:
                return -1 if s is None else 1
            return -1 if s == '^' else 1
        if s is None or t is None:
            return -1 if s is None else 1
        if s.isdigit() != t.isdigit():
            return 1 if s.isdigit() else -1
        if s.isdigit():
            s, t = int(s), int(t)
        if s != t:
            return 1 if s > t else -1
    return 0


def evr(s):
    e, _, r = s.rpartition(':')
    v, _, rel = r.partition('-')
    return int(e or 0), v, rel


def cmp_evr(a, b):
    if a[0] != b[0]:
        return 1 if a[0] > b[0] else -1
    return vercmp(a[1], b[1]) or (vercmp(a[2], b[2]) if a[2] and b[2] else 0)


def fits(pflags, pver, rflags, rver):
    if not rver or not pver:            # a provide without version fits only
        return not rver                 # a requirement without one
    c, p, r = cmp_evr(evr(pver), evr(rver)), pflags & 14, rflags & 14
    if c < 0:
        return bool(p & 4 or r & 2)
    if c > 0:
        return bool(p & 2 or r & 4)
    return bool(p & 8 and r & 8 or p & 2 and r & 2 or p & 4 and r & 4)


def main(d):
    prov, need, n = {}, [], 0
    for root, _, files in os.walk(d):
        for f in sorted(files):
            if not f.endswith('.rpm') or f.endswith('.src.rpm'):
                continue
            h, _ = rpmtool.parse(os.path.join(root, f))
            n += 1
            names = h.get('PROVIDENAME', [])
            for a, fl, v in zip(names, h.get(1112) or [8] * len(names), h.get(1113) or [''] * len(names)):
                prov.setdefault(a, []).append((fl, v))
            for a in rpmtool.filelist(h):
                prov.setdefault(a, []).append((0, ''))
            for a, fl, v in zip(h.get('REQUIRENAME', []), h['REQUIREFLAGS'], h['REQUIREVERSION']):
                if not a.startswith(('rpmlib(', '(')):
                    need.append((f, a, fl, v))
    bad = 0
    for f, a, fl, v in need:
        if any(fits(pf, pv, fl, v) for pf, pv in prov.get(a, [])):
            continue
        bad += 1
        op = ('<' if fl & 2 else '') + ('>' if fl & 4 else '') + ('=' if fl & 8 else '')
        have = ', '.join(sorted({pv for _, pv in prov.get(a, []) if pv})) or 'nothing'
        print('%s needs %s %s %s (the set has %s)' % (f, a, op, v, have))
    print('%d packages, %d requirements, %d not met' % (n, len(need), bad))
    return bad > 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
