#!/usr/bin/env python3
"""rpmtool.py: inspect and unpack RPM packages without rpm itself.

  rpmtool.py info  PKG.rpm...          name, version, arch/os, rpm version, payload, requires
  rpmtool.py files PKG.rpm             file list (from the header)
  rpmtool.py deps  PKG.rpm...          requirements the given set does not provide
  rpmtool.py index DIR                 write DIR/SPMINDEX for the RPMs under DIR; fails if a
                                       requirement is not provided within DIR
  rpmtool.py srcindex DIR              write DIR/SRPMINDEX for the source rpms in DIR
  rpmtool.py repack PKG.rpm... DIR     recompress payloads with gzip -9 into DIR
                                       (low memory to install; drops GPG signature)
  rpmtool.py x     PKG.rpm DESTDIR [ONLY]  (ONLY: just files under this path)
                                      unpack the payload into DESTDIR (needs zstd/xz/gzip
                                       on PATH or in $RPMTOOL_BIN; cpio newc parsed here)

Works for old SpareMiNT RPMs (rpm 3.0.x, gzip) and new ones (rpm 4.x, zstd/xz).
"""
import os, struct, subprocess, sys, stat

TAGS = {1000: 'NAME', 1001: 'VERSION', 1002: 'RELEASE', 1006: 'BUILDTIME',
        1021: 'OS', 1022: 'ARCH', 1023: 'PREIN', 1024: 'POSTIN', 1025: 'PREUN', 1026: 'POSTUN',
        1044: 'SOURCERPM', 1047: 'PROVIDENAME', 1048: 'REQUIREFLAGS', 1049: 'REQUIRENAME',
        1050: 'REQUIREVERSION', 1064: 'RPMVERSION', 1085: 'PREINPROG', 1086: 'POSTINPROG',
        1037: 'FILEFLAGS', 1116: 'DIRINDEXES', 1117: 'BASENAMES', 1118: 'DIRNAMES', 1124: 'PAYLOADFORMAT',
        1125: 'PAYLOADCOMPRESSOR', 1126: 'PAYLOADFLAGS', 1132: 'PLATFORM', 5011: 'FILEDIGESTALGO',
        1027: 'OLDFILENAMES', 1035: 'FILEDIGESTS', 1030: 'FILEMODES', 1004: 'SUMMARY', 1009: 'SIZE',
        1011: 'VENDOR', 1014: 'LICENSE'}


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


def unpack(data, dest, only=None):
    """Extract a newc ('070701'/'070702') cpio archive."""
    p, links, hard = 0, [], {}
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
        if only and not (name + '/').startswith(only.strip('/') + '/'):
            continue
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
            # a file with several names (hard links): only the last entry has
            # the contents, the others are empty
            if f[4] > 1:
                names = hard.setdefault((f[0], f[7], f[8]), [])
                names.append(target)
            else:
                names = [target]
            if fsize or f[4] == 1:
                for t in names:
                    with open(t, 'wb') as fh:
                        fh.write(body)
                    os.chmod(t, mode & 0o7777)
            else:
                open(target, 'wb').close()
                os.chmod(target, mode & 0o7777)
    for d, m in links:
        os.chmod(d, (m & 0o7777) | 0o700)


def _entries(b, off):
    """Raw header at off: list of [tag, type, count, databytes] in index
    order, and the header's end offset."""
    n, size = struct.unpack('>II', b[off + 8:off + 16])
    data = off + 16 + 16 * n
    ents = []
    for i in range(n):
        tag, typ, o, c = struct.unpack('>IIII', b[off + 16 + 16 * i:off + 32 + 16 * i])
        p = data + o
        if typ == 6:
            q = b.index(b'\0', p) + 1
        elif typ in (8, 9):
            q = p
            for _ in range(c):
                q = b.index(b'\0', q) + 1
        else:
            q = p + c * {0: 0, 1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1}[typ]
        ents.append([tag, typ, c, o, b[p:q]])
    return ents, data + size


def _build(ents, region):
    """Header bytes from entries. Data is laid out in the original order
    (by offset) with type alignment; the region trailer (the region tag's
    data) is regenerated, so it must stay the last item in the data."""
    order = sorted(range(len(ents)), key=lambda i: ents[i][3])
    n = len(ents)
    data, offs = b'', {}
    for i in order:
        tag, typ, c, _, d = ents[i]
        if tag == region:
            d = struct.pack('>IIiI', region, 7, -16 * n, 16)
        al = {3: 2, 4: 4, 5: 8}.get(typ, 1)
        data += b'\0' * (-len(data) % al)
        offs[i] = len(data)
        data += d
    idx = b''.join(struct.pack('>IIII', e[0], e[1], offs[i], e[2]) for i, e in enumerate(ents))
    return b'\x8e\xad\xe8\x01\0\0\0\0' + struct.pack('>II', n, len(data)) + idx + data


def repack(src, dst):
    """Recompress a package's payload with gzip -9 (unpacking needs ~32 KB
    instead of xz -9's 65 MB). The payload's contents are unchanged. The
    header changes in PAYLOADCOMPRESSOR and PAYLOADDIGEST only; the signature
    header is rebuilt with new checksums and without the old GPG signature
    (it covered the old header)."""
    import hashlib
    b = open(src, 'rb').read()
    sig, end = _entries(b, 96)
    hoff = (end + 7) & ~7
    hdr, pend = _entries(b, hoff)
    h, _ = parse(src)
    raw = decompress(b[pend:], h.get('PAYLOADCOMPRESSOR'))
    gz = subprocess.run(['gzip', '-9', '-n', '-c'], input=raw, stdout=subprocess.PIPE,
                        check=True).stdout
    for e in hdr:
        if e[0] == 1125:                                   # PAYLOADCOMPRESSOR
            e[4] = b'gzip\0'
        elif e[0] == 1126:                                 # PAYLOADFLAGS
            e[4] = b'9\0'
        elif e[0] == 5092:                                 # PAYLOADDIGEST (sha256)
            e[4] = hashlib.sha256(gz).hexdigest().encode() + b'\0'
    hb = _build(hdr, 63)
    keep = {62: None, 1007: None}                          # region, PAYLOADSIZE
    for e in sig:
        if e[0] in keep:
            keep[e[0]] = e
    new = [keep[62],
           [269, 6, 1, 1, hashlib.sha1(hb).hexdigest().encode() + b'\0'],
           [273, 6, 1, 2, hashlib.sha256(hb).hexdigest().encode() + b'\0'],
           [1000, 4, 1, 3, struct.pack('>I', len(hb) + len(gz))],
           [1004, 7, 16, 4, hashlib.md5(hb + gz).digest()]]
    if keep[1007]:
        new.append(keep[1007][:3] + [5] + keep[1007][4:])
    new[0] = new[0][:3] + [99] + new[0][4:]                # trailer goes last
    sb = _build(new, 62)
    sb += b'\0' * (-len(sb) % 8)
    with open(dst, 'wb') as fh:
        fh.write(b[:96] + sb + hb + gz)
    return len(b), 96 + len(sb) + len(hb) + len(gz)


def _ver(h):
    return '%s-%s' % (h['VERSION'], h['RELEASE'])


def _first(v):
    return v[0] if isinstance(v, list) else v


def index(paths, root):
    """Write root/SPMINDEX: one record per package (Debian Packages style,
    one field per line, records separated by a blank line). Depends lists
    the packages of this set that satisfy the package's requirements
    (versions are not compared). Returns the unresolved requirements."""
    import hashlib
    pk = []
    for p in sorted(paths):
        h, _ = parse(p)
        pk.append((p, h))
    prov, files = {}, {}
    for p, h in pk:
        for n in h.get('PROVIDENAME', []):
            prov.setdefault(n, h['NAME'])
        for f in filelist(h):
            files.setdefault(f, h['NAME'])
    out, missing = ['# SpareMiNT package index, format 1', ''], {}
    for p, h in pk:
        name = h['NAME']
        dep = set()
        for r in h.get('REQUIRENAME', []):
            if r.startswith('rpmlib('):
                continue
            who = prov.get(r) or files.get(r)
            if who is None:
                missing.setdefault(r, set()).add(name)
            elif who != name:
                dep.add(who)
        data = open(p, 'rb').read()
        rec = [('Package', name), ('Version', _ver(h)), ('Arch', h.get('ARCH')),
               ('File', os.path.relpath(p, root).replace(os.sep, '/')),
               ('Size', len(data)), ('Installed-Size', _first(h.get('SIZE', [0]))),
               ('SHA256', hashlib.sha256(data).hexdigest()),
               ('Summary', _first(h.get('SUMMARY', ''))),
               ('License', h.get('LICENSE', '')), ('Vendor', h.get('VENDOR', '')),
               ('Source', h.get('SOURCERPM', '')),
               ('Depends', ' '.join(sorted(dep)))]
        rec += [('Provides', n) for n in h.get('PROVIDENAME', [])]
        rec += [('Requires', r) for r in requires(h) if not r.startswith('rpmlib(')]
        out += ['%s: %s' % (k, v) for k, v in rec] + ['']
    with open(os.path.join(root, 'SPMINDEX'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(out))
    return missing


def srcindex(root):
    """Write root/SRPMINDEX: one line per source rpm, FILE DIGEST. DIGEST is
    over the names and digests of the files inside, so it only changes when
    the sources, patches or spec do, not with the build time."""
    import hashlib
    out = []
    for f in sorted(os.listdir(root)):
        if f.endswith('.src.rpm'):
            h, _ = parse(os.path.join(root, f))
            files = sorted(zip(h['BASENAMES'], h['FILEDIGESTS']))
            out.append('%s %s\n' % (f, hashlib.sha256(repr(files).encode()).hexdigest()))
    with open(os.path.join(root, 'SRPMINDEX'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.writelines(out)
    return len(out)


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
    elif cmd == 'index':
        root = argv[2]
        paths = [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs if f.endswith('.rpm')]
        missing = index(paths, root)
        print('%s/SPMINDEX: %d packages' % (root, len(paths)))
        for n in sorted(missing):
            print('unresolved: %-34s needed by %s' % (n, ' '.join(sorted(missing[n]))))
        sys.exit(1 if missing else 0)
    elif cmd == 'srcindex':
        print('%s/SRPMINDEX: %d source rpms' % (argv[2], srcindex(argv[2])))
    elif cmd == 'repack':
        for path in argv[2:-1]:
            dst = os.path.join(argv[-1], os.path.basename(path))
            a, z = repack(path, dst)
            print("%s: %d -> %d bytes (gzip -9)" % (dst, a, z))
    elif cmd == 'x':
        h, pl = parse(argv[2])
        unpack(decompress(pl, h.get('PAYLOADCOMPRESSOR')), argv[3], argv[4] if len(argv) > 4 else None)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv)
