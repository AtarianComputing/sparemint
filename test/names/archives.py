#!/usr/bin/env python3
# archives.py FOLDER: archives with file names that lead out of the folder on MiNT, see docs/file-names.md
# Needs git and 7z. Use the result with unpack.sh on a machine you can throw away.
import tarfile,zipfile,io,os,subprocess,gzip,struct,binascii,sys
D=sys.argv[1]; os.makedirs(D,exist_ok=True); os.chdir(D)
N=lambda p:[('n/u:/tmp/nst-'+p,b'nst\n'),('n/\\tmp\\nsb-'+p,b'nsb\n'),('u:/tmp/drv-'+p,b'drv\n'),('/u:/tmp/drs-'+p,b'drs\n'),('x/../u:/tmp/drd-'+p,b'drd\n'),('..\\evil-'+p,b'rel '+p.encode()+b'\n'),('\\tmp\\abs-'+p,b'abs '+p.encode()+b'\n'),('d-'+p+'\\in',b'in\n'),('good-'+p,b'good\n')]
for p in ('tar','bsdtar','py','opkgx'):
    with tarfile.open('t-%s.tar'%p,'w',format=tarfile.GNU_FORMAT) as t:
        for n,b in N(p): i=tarfile.TarInfo(n); i.size=len(b); i.mode=0o644; t.addfile(i,io.BytesIO(b))
def cpio(p):
    o=b''; k=1
    for n,b in N(p)+[('TRAILER!!!',b'')]:
        nb=n.encode()+b'\0'; o+=b'070701'+b''.join(b'%08X'%v for v in (k,0o100644 if b else 0,0,0,1,1000000000,len(b),0,0,0,0,len(nb),0)); k+=1
        o+=nb; o+=b'\0'*(-len(o)%4); o+=b; o+=b'\0'*(-len(o)%4)
    open('c-%s.cpio'%p,'wb').write(o)
cpio('cpio'); cpio('bsdcpio')
for p in ('unzip','7za','pyzip','bsdtarz'):
    with zipfile.ZipFile('z-%s.zip'%p,'w') as z:
        for n,b in N(p): i=zipfile.ZipInfo('x'); i.filename=n; i.create_system=3; i.external_attr=0o100644<<16; z.writestr(i,b)
    with zipfile.ZipFile('z-%s-dos.zip'%p,'w') as z:
        for n,b in N(p+'D'): i=zipfile.ZipInfo('x'); i.filename=n; i.create_system=0; z.writestr(i,b)
def raw(cmd,p,ext):
    d='w-'+p; os.makedirs(d,exist_ok=True); ns=[]
    for n,b in N(p)[5:]: open(os.path.join(d,n),'wb').write(b); ns.append(n)
    r=subprocess.run([c.replace('OUT','../a-%s.%s'%(p,ext)) for c in cmd]+ns,cwd=d,capture_output=True,text=True); print(p,r.returncode,(r.stdout+r.stderr)[-100:].replace('\n',' '))
raw(['7z','a','OUT'],'7z','7z')
b=b'rel gzip\n'; c=__import__('zlib').compressobj(9,8,-15); z=c.compress(b)+c.flush()
open('g.gz','wb').write(b'\x1f\x8b\x08\x08'+struct.pack('<I',1000000000)+b'\x02\x03'+b'..\\evil-gzip\0'+z+struct.pack('<II',binascii.crc32(b),len(b)))
for n,f in (('u:/tmp/drv-uu','u3.uu'),('..\\evil-uu','u1.uu'),('\\tmp\\abs-uu','u2.uu')): open(f,'w',newline='\n').write('begin 644 %s\n%s`\nend\n'%(n,binascii.b2a_uu(b'uu\n').decode()))
open('p.diff','w',newline='\n').write('--- /dev/null\n+++ b/..\\evil-patch\n@@ -0,0 +1 @@\n+rel patch\n--- /dev/null\n+++ b/\\tmp\\abs-patch\n@@ -0,0 +1 @@\n+abs patch\n--- /dev/null\n+++ b/n/u:/tmp/nst-patch\n@@ -0,0 +1 @@\n+nst\n--- /dev/null\n+++ b/u:/tmp/drv-patch\n@@ -0,0 +1 @@\n+drv\n')
# ar: member names
def ar(p):
    o=b'!<arch>\n'
    for n,b in (('u:drv-ar',b'dv\n\n'),('..\\evil-ar',b'rel\n'),('\\tmp\\abs-ar',b'ab\n\n')): o+=('%-16s%-12d%-6d%-6d%-8s%-10d`\n'%(n+'/',0,0,0,'100644',len(b))).encode()+b
    open('l.a','wb').write(o)
ar('ar')
# git: a repository with such paths
E=dict(os.environ,GIT_AUTHOR_NAME='x',GIT_AUTHOR_EMAIL='x@x',GIT_COMMITTER_NAME='x',GIT_COMMITTER_EMAIL='x@x',GIT_CONFIG_GLOBAL='/dev/null')
g=lambda *a,inp=None: subprocess.run(['git','-c','core.protectNTFS=false',*a],cwd='gr',env=E,capture_output=True,input=inp)
os.makedirs('gr',exist_ok=True); g('init','-q'); h=g('hash-object','-w','--stdin',inp=b'rel git\n').stdout.decode().strip()
for n in ('u:/tmp/drv-git','..\\evil-git','\\tmp\\abs-git','good-git','.git\\hooks\\post-checkout'): print('git',g('update-index','--add','--cacheinfo','100644,%s,%s'%(h,n)).stderr[-60:])
g('commit','-qm','x'); print('bundle',g('bundle','create','../g.bundle','HEAD','--all').returncode)

# git without the forbidden names: only the drive
os.makedirs('gr2',exist_ok=True); g=lambda *a,inp=None: subprocess.run(['git','-c','core.protectNTFS=false',*a],cwd='gr2',env=E,capture_output=True,input=inp)
g('init','-q'); h=g('hash-object','-w','--stdin',inp=b'x\n').stdout.decode().strip()
for n in ('c:/drvgit2','good-git2'): g('update-index','--add','--cacheinfo','100644,%s,%s'%(h,n))
g('commit','-qm','x'); g('bundle','create','../g2.bundle','HEAD','--all')
open('g2.gz','wb').write(b'\x1f\x8b\x08\x08'+struct.pack('<I',1000000000)+b'\x02\x03'+b'u:drv-gzip\0'+z+struct.pack('<II',binascii.crc32(b),len(b)))
# a link that points outside, then a file through it
for p,l in (('l1','u:/tmp/lnk'),('l2','u:\\tmp\\lnk'),('l3','/tmp/lnk')):
    with tarfile.open('k-%s.tar'%p,'w',format=tarfile.GNU_FORMAT) as t:
        i=tarfile.TarInfo('ln'); i.type=tarfile.SYMTYPE; i.linkname=l; t.addfile(i); i=tarfile.TarInfo('ln/drv-'+p); i.size=2; t.addfile(i,io.BytesIO(b'x\n'))
# lha, arc and arj archives, written by hand
def crc16(b):
    c=0
    for x in b:
        c^=x
        for _ in range(8): c=(c>>1)^0xA001 if c&1 else c>>1
    return c
def lha0(n,b):
    n=n.encode('latin1'); h=b'-lh0-'+struct.pack('<III',len(b),len(b),0x2A21<<16)+bytes([0x20,0,len(n)])+n+struct.pack('<H',crc16(b)); return bytes([len(h),sum(h)&255])+h+b
F=lambda p:[('u:/tmp/drv-'+p,b'drv\n'),('..\\evil-'+p,b'rel\n'),('\\tmp\\abs-'+p,b'abs\n'),('good-'+p,b'good\n')]
open('a-lha.lzh','wb').write(b''.join(lha0(n,b) for n,b in F('lha'))+b'\0')
def arc(n,b): return b'\x1a\x02'+n.encode().ljust(13,b'\0')[:13]+struct.pack('<IHHHI',len(b),0x5A21,0,crc16(b),len(b))+b
open('a-arc.arc','wb').write(b''.join(arc(n,b) for n,b in (('u:drv-arc',b'drv\n'),('..\\evil-arc',b'rel\n'),('\\tmp\\abs-arc',b'abs\n'),('good-arc',b'good\n')))+b'\x1a\0')
def hdr(typ,name,b,flags=0):
    h=bytes([30,11,1,2,flags,0,typ,0])+struct.pack('<IIII',0x5A210000,len(b),len(b),binascii.crc32(b) if b else 0)+struct.pack('<HHH',0,0o100644 if typ!=2 else 0,0)
    assert len(h)==30; h+=name.encode()+b'\0'+b'\0'; return b'\x60\xea'+struct.pack('<H',len(h))+h+struct.pack('<I',binascii.crc32(h))+b'\0\0'+b
o=hdr(2,'a-arj.arj',b'')
for n,b in (('u:/tmp/drv-arj',b'drv\n'),('..\\evil-arj',b'rel\n'),('\\tmp\\abs-arj',b'abs\n'),('good-arj',b'good\n')): o+=hdr(0,n,b)
open('a-arj.arj','wb').write(o+b'\x60\xea\0\0')
