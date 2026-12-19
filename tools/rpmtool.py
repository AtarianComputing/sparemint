#!/usr/bin/env python3
"""rpmtool.py: inspect and unpack RPM packages without rpm itself.

  rpmtool.py info  PKG.rpm...          name, version, arch/os, rpm version, payload, requires
  rpmtool.py files PKG.rpm             file list (from the header)
  rpmtool.py deps  PKG.rpm...          requirements the given set does not provide
  rpmtool.py x     PKG.rpm DESTDIR     unpack the payload into DESTDIR (needs zstd/xz/gzip
                                       on PATH or in $RPMTOOL_BIN; cpio newc parsed here)

Works for old SpareMiNT RPMs (rpm 3.0.x, gzip) and new ones (rpm 4.x, zstd/xz).
"""
import os, struct, subprocess, sys, stat

TAGS = {1000: 'NAME', 1001: 'VERSION', 1002: 'RELEASE', 1006: 'BUILDTIME',
        1021: 'OS', 1022: 'ARCH', 1023: 'PREIN', 1024: 'POSTIN', 1025: 'PREUN', 1026: 'POSTUN',
        1044: 'SOURCERPM', 1047: 'PROVIDENAME', 1048: 'REQUIREFLAGS', 1049: 'REQUIRENAME',
        1050: 'REQUIREVERSION', 1064: 'RPMVERSION', 1085: 'PREINPROG', 1086: 'POSTINPROG',
        1116: 'DIRINDEXES', 1117: 'BASENAMES', 1118: 'DIRNAMES', 1124: 'PAYLOADFORMAT',
        1125: 'PAYLOADCOMPRESSOR', 1126: 'PAYLOADFLAGS', 1132: 'PLATFORM', 5011: 'FILEDIGESTALGO',
        1027: 'OLDFILENAMES', 1030: 'FILEMODES'}


def read_header(b, off):
    if b[off:off + 3] != b'\x8e\xad\xe8':
        raise ValueError('no header magic at 0x%x' % off)
    n, size = struct.unpack('>II', b[off + 8:off + 16])
    idx = off + 16
    data = idx + 16 * n
    out = {}
    for i in range(n):
        tag, typ, o, c = struct.unpack('>IIII', b[idx + 16 * i:idx + 16 * i + 16])
        p = data + o
        if typ == 6:
            v = b[p:b.index(b'\0', p)].decode('latin-1')
        elif typ in (8, 9):
            v, q = [], p
            for _ in range(c):
                e = b.index(b'\0', q)
                v.append(b[q:e].decode('latin-1'))
                q = e + 1
        elif typ == 4:
            v = list(struct.unpack('>%dI' % c, b[p:p + 4 * c]))
        elif typ == 3:
            v = list(struct.unpack('>%dH' % c, b[p:p + 2 * c]))
        else:
            v = b[p:p + c] if typ == 7 else None
        out[TAGS.get(tag, tag)] = v
    return out, data + size


def parse(path):
    b = open(path, 'rb').read()
    if b[:4] != b'\xed\xab\xee\xdb':
        raise ValueError('%s: not an RPM' % path)
    sig, end = read_header(b, 96)
    end = (end + 7) & ~7
    hdr, payload = read_header(b, end)
    return hdr, b[payload:]


def filelist(h):
    if 'BASENAMES' in h:
        return [h['DIRNAMES'][d] + n for d, n in zip(h['DIRINDEXES'], h['BASENAMES'])]
    return h.get('OLDFILENAMES', [])


def requires(h):
    out = []
    for i, n in enumerate(h.get('REQUIRENAME', [])):
        f = h.get('REQUIREFLAGS', [0] * 999)[i]
        v = h.get('REQUIREVERSION', [''] * 999)[i]
        op = ('<' if f & 2 else '') + ('>' if f & 4 else '') + ('=' if f & 8 else '')
        out.append(n + (' %s %s' % (op, v) if v else ''))
    return out


def decompress(data, comp):
    tool = {'gzip': ['gzip', '-dc'], 'xz': ['xz', '-dc'], 'lzma': ['xz', '-dc', '--format=lzma'],
            'zstd': ['zstd', '-dc'], 'bzip2': ['bzip2', '-dc']}[comp or 'gzip']
    binp = os.environ.get('RPMTOOL_BIN')
    if binp and os.path.exists(os.path.join(binp, tool[0])):
        tool[0] = os.path.join(binp, tool[0])
    return subprocess.run(tool, input=data, stdout=subprocess.PIPE, check=True).stdout


def unpack(data, dest):
    """Extract a newc ('070701'/'070702') cpio archive."""
    p, links = 0, []
    while p < len(data):
        h = data[p:p + 110]
        if h[:6] not in (b'070701', b'070702'):
            raise ValueError('bad cpio magic at %d' % p)
        f = [int(h[6 + 8 * i:14 + 8 * i], 16) for i in range(13)]
        mode, fsize, nsize = f[1], f[6], f[11]
        name = data[p + 110:p + 110 + nsize - 1].decode('latin-1')
        q = (p + 110 + nsize + 3) & ~3
        body = data[q:q + fsize]
        p = (q + fsize + 3) & ~3
        if name == 'TRAILER!!!':
            break
        name = name[2:] if name.startswith('./') else name.lstrip('/')
        target = os.path.join(dest, name)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        if stat.S_ISDIR(mode):
            os.makedirs(target, exist_ok=True)
            links.append((target, mode))
        elif stat.S_ISLNK(mode):
            if os.path.lexists(target):
                os.remove(target)
            os.symlink(body.decode('latin-1'), target)
        elif stat.S_ISREG(mode):
            with open(target, 'wb') as fh:
                fh.write(body)
            os.chmod(target, mode & 0o7777)
    for d, m in links:
        os.chmod(d, (m & 0o7777) | 0o700)


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    cmd = argv[1]
    if cmd == 'info':
        for path in argv[2:]:
            h, pl = parse(path)
            print('%s-%s-%s  arch=%s os=%s rpm=%s payload=%s/%s digest=%s' % (
                h['NAME'], h['VERSION'], h['RELEASE'], h.get('ARCH'), h.get('OS'),
                h.get('RPMVERSION'), h.get('PAYLOADFORMAT', 'cpio'),
                h.get('PAYLOADCOMPRESSOR', 'gzip'), h.get('FILEDIGESTALGO', ['md5'])))
            for r in requires(h):
                print('   requires', r)
            for s in ('PREIN', 'POSTIN', 'PREUN', 'POSTUN'):
                if s in h:
                    print('   %s scriptlet (%s)' % (s.lower(), h.get(s + 'PROG', '/bin/sh')))
    elif cmd == 'files':
        h, _ = parse(argv[2])
        print('\n'.join(filelist(h)))
    elif cmd == 'deps':
        # which requirements of this package set are not provided by the set itself?
        provided, need = set(), []
        for path in argv[2:]:
            h, _ = parse(path)
            provided.update(h.get('PROVIDENAME', []))
            provided.update(filelist(h))
            for n in h.get('REQUIRENAME', []):
                need.append((n, h['NAME']))
        missing = {}
        for n, who in need:
            if n.startswith('rpmlib(') or n in provided:
                continue
            missing.setdefault(n, set()).add(who)
        for n in sorted(missing):
            print('%-40s needed by %s' % (n, ' '.join(sorted(missing[n]))))
    elif cmd == 'x':
        h, pl = parse(argv[2])
        unpack(decompress(pl, h.get('PAYLOADCOMPRESSOR')), argv[3])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv)
