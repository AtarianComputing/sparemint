#!/usr/bin/env python3
"""check-updates.py: which packages have a newer version upstream?

  check-updates.py SPMINDEX          compare the package index with
                                     https://release-monitoring.org
  check-updates.py SPMINDEX NAME...  only these packages

SPMINDEX is a file or an address, for example
https://atariancomputing.github.io/sparemint/68020/SPMINDEX. Prints a Markdown
table: package, our version, newest stable version, and a note from
build/update-notes.txt (why a package stays where it is). Nothing is changed.
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request

API = 'https://release-monitoring.org/api/v2/projects/?items_per_page=50&name='
HERE = os.path.dirname(os.path.abspath(__file__))
# the same names exist there for other things (nano, tar, dash ...)
OTHER = {'npmjs', 'pypi', 'crates.io', 'rubygems', 'maven', 'packagist', 'hackage',
         'cpan', 'cran', 'nuget', 'pub', 'stackage'}
NOTES = os.path.join(HERE, '..', 'build', 'update-notes.txt')


def get(url):
    if '://' not in url:
        return open(url, encoding='utf-8').read()
    req = urllib.request.Request(url, headers={'User-Agent': 'check-updates'})
    with urllib.request.urlopen(req, timeout=60) as f:
        return f.read().decode('utf-8')


def index(url):
    """{source package name: version}, one entry for each source rpm"""
    out, rec = {}, {}
    for line in get(url).split('\n') + ['']:
        if ': ' in line:
            k, v = line.split(': ', 1)
            rec.setdefault(k, v)
        elif not line and rec:
            m = re.match(r'(.+)-([^-]+)-[^-]+\.src\.rpm$', rec.get('Source', ''))
            if m:
                out[m.group(1)] = m.group(2)
            elif 'Source' not in rec:
                out[rec['Package']] = rec['Version'].rsplit('-', 1)[0]
            rec = {}
    return out


def notes():
    """NAME [PROJECT] [| note]: another name upstream, or a reason to stay"""
    names, why = {}, {}
    for line in open(NOTES, encoding='utf-8'):
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        left, _, note = line.partition('|')
        left = left.split()
        if len(left) > 1:
            names[left[0]] = left[1]
        if note.strip():
            why[left[0]] = note.strip()
    return names, why


def key(v):
    """sortable: numbers by value, letters after them (1.1.1p > 1.1.1)"""
    return [(1, int(x), '') if x.isdigit() else (0 if x in ('rc', 'beta', 'alpha', 'pre') else 2, 0, x)
            for x in re.findall(r'\d+|[a-zA-Z]+', v)]


def newest(project):
    d = json.loads(get(API + urllib.parse.quote(project)))
    best = None
    for it in d.get('items', []):
        if it['name'].lower() != project.lower() or it.get('ecosystem') in OTHER:
            continue
        if it.get('backend', '').lower() in OTHER or 'npm' in it.get('backend', ''):
            continue
        for v in (it.get('stable_versions') or [])[:1]:
            v = re.sub(r'^[^\d]*|-release$', '', v).replace('_', '.')
            # several projects can share a name: GNU's, else the one with
            # most versions
            n = (it.get('backend') == 'GNU project', len(it.get('versions') or []))
            if v and (best is None or n > best[0]):
                best = (n, v)
    return best and best[1]


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    have = index(argv[1])
    names, why = notes()
    pick = argv[2:] or sorted(have, key=str.lower)
    rows, same, unknown = [], [], []
    for p in pick:
        proj = names.get(p, p)
        if proj == '-':
            unknown.append(p)
            continue
        try:
            new = newest(proj)
        except Exception as e:                   # one failure, not the whole list
            print('%s: %s' % (p, e), file=sys.stderr)
            new = None
        if not new:
            unknown.append(p)
        elif key(new) > key(have[p]):
            rows.append((p, have[p], new, why.get(p, '')))
        else:
            same.append(p)
    print('| Package | Here | Newest | Note |\n| --- | --- | --- | --- |')
    for r in rows:
        print('| %s | %s | %s | %s |' % r)
    print('\nNewer version upstream: %d. Up to date: %d.' % (len(rows), len(same)))
    print('Not tracked: %d (%s)' % (len(unknown), ' '.join(unknown)))


main(sys.argv)
