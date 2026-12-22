#!/usr/bin/env python3
"""Compare configure results between two sets of build logs.

    tools/cmp-configure.py CLEAN_LOGDIR OTHER_LOGDIR

For every package log in both folders, lists the configure checks
("checking for X... yes") whose answers differ. A difference between a clean
build (build/spm-cleanbuild.sh, or GitHub's logs) and a long-used local build
means the package found a library in one and not the other: usually a
dependency that is built too late, or not declared at all. Paths of the work
folders are ignored.
"""
import os, re, sys

if len(sys.argv) != 3:
    sys.exit(__doc__)
A, B = sys.argv[1], sys.argv[2]

PATH = re.compile(r'/\S*?/atari-work(/clean/work)?')
CHECK = re.compile(r'^checking (.+?)\.\.\. (.*)$')
# checks about the build machine, not the Atari libraries: they differ
# between any two hosts
HOST = re.compile(r'maximum length of command line|^for (mt|gs|f77|python[\d.]*|pkg-config'
                  r'|m68k-atari-mintelf-pkg-config|perl|makeinfo|doxygen|dot|xsltproc'
                  r'|help2man|gperf|bison|flex|lex|yacc|byacc|m4|gm4|gnum4|tclsh.*)$'
                  r'|common suffixes of directories|Python|python|Java|Fortran|f77'
                  r'|yywrap|yytext|lex library|lex output|for a sed|for gawk|for mawk'
                  r'|for nawk|for awk|for grep|for egrep|for fgrep|BSD-compatible install'
                  r'|for a thread-safe mkdir|whether make supports|whether ln -s'
                  r'|build system type|for gcc$|for cc$', re.I)

def checks(path):
    res = {}
    for line in open(path, errors='replace'):
        m = CHECK.match(line.rstrip())
        if not m:
            continue
        q = PATH.sub('<W>', m.group(1))
        if HOST.search(q):
            continue
        a =PATH.sub('<W>', m.group(2)).replace('(cached) ', '').strip()
        res.setdefault(q, set()).add(a)
    return res

print('answers: first folder | second folder')
diffs = 0
for name in sorted(os.listdir(A)):
    if not name.endswith('.log') or not os.path.exists(os.path.join(B, name)):
        continue
    ca, cb = checks(os.path.join(A, name)), checks(os.path.join(B, name))
    lines = []
    for q in sorted(set(ca) & set(cb)):
        if ca[q] != cb[q]:
            lines.append('  %s: %s | %s' % (q, ' / '.join(sorted(ca[q])), ' / '.join(sorted(cb[q]))))
    if lines:
        diffs += 1
        print(name[:-4])
        print('\n'.join(lines))
print('configure differences: %d logs' % diffs)
