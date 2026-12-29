#!/usr/bin/env python3
# servers.py FOLDER ADDRESS [SECONDS]: servers for HTTP (port 8000), FTP (21) and, instead of ssh (8731), rsync, scp
# and sftp that send file names which lead out of the folder on MiNT, see docs/file-names.md. Only for a private
# network. Port 21 needs root, or "unshare -Urn".
import http.server,threading,socket,os,subprocess,time
import sys
D,ADDR=sys.argv[1:3]; os.makedirs(D+'/mod'); os.chdir(D)
os.makedirs('mod/u:/tmp'); open('mod/u:/tmp/drv-rsync','w').write('drv\n')
for n in ('..\\evil-rsync','\\tmp\\abs-rsync','good-rsync'): open('mod/'+n,'w').write('rel\n')
import struct,shlex
u=lambda n: struct.pack('>I',n); st=lambda b: u(len(b))+b
def rx(c,n):
    b=b''
    while len(b)<n:
        d=c.recv(n-len(b))
        if not d: raise EOFError
        b+=d
    return b
def sftp(c):
    snd=lambda b: c.sendall(u(len(b))+b); names=[(b'u:',1)]+[(x,0) for x in (b'..\\evil-sftp',b'\\tmp\\abs-sftp',b'good-sftp')]; H={}; k=0
    at=lambda d: u(0xd)+struct.pack('>Q',4)+u(0o40755 if d else 0o100644)+u(0)+u(0)
    while 1:
        n=struct.unpack('>I',rx(c,4))[0]; m=rx(c,n); t=m[0]
        if t==1: snd(b'\2'+u(3)); continue
        i=m[1:5]; ln=struct.unpack('>I',m[5:9])[0]; p=m[9:9+ln]; isd=p in(b'.',b'/x',b'x',b'/x/u:',b'/x/u:/tmp',b'x/u:',b'x/u:/tmp') or p.endswith((b'/u:',b'/tmp'))
        if t==16: snd(b'h'+i+u(1)+st(b'/x')+st(b'/x')+at(1))
        elif t in(7,17): snd(b'i'+i+at(isd))
        elif t==8: snd(b'i'+i+at(isd))
        elif t==11: k+=1; H[b'%d'%k]=[p,0]; snd(b'f'+i+st(b'%d'%k))
        elif t==12:
            h=H[p]
            if h[1]: snd(b'e'+i+u(1)+st(b'eof')+st(b'')); continue
            h[1]=1; e=[(b'tmp',1)] if h[0].endswith(b'/u:') else [(b'drv-sftp',0)] if h[0].endswith(b'/tmp') else names
            snd(b'h'+i+u(len(e))+b''.join(st(x)+st(x)+at(d) for x,d in e))
        elif t==3: k+=1; H[b'%d'%k]=[p,0]; snd(b'f'+i+st(b'%d'%k))
        elif t==5: o=struct.unpack('>Q',m[9+ln:17+ln])[0]; snd(b'g'+i+st(b'rel\n') if o==0 else b'e'+i+u(1)+st(b'eof')+st(b''))
        elif t==4: snd(b'e'+i+u(0)+st(b'')+st(b''))
        else: snd(b'e'+i+u(8)+st(b'no')+st(b''))
def shell(c):
    l=b''
    while not l.endswith(b'\n'): l+=rx(c,1)
    a=shlex.split(l.decode()); print('ssh:',l.strip()[:120],flush=True)
    try:
        if 'rsync' in a: a=a[a.index('rsync'):]; a[-1]='mod/'; subprocess.run(a,stdin=c.fileno(),stdout=c.fileno(),stderr=open('rs.err','a'),timeout=60)
        elif 'scp' in a:
            n=[x for x in a if 'NAME' in x][0]; n={'NAME1':b'..\\evil-scp','NAME2':b'\\tmp\\abs-scp','NAME3':b'u:drv-scp'}[n]
            rx(c,1); c.sendall(b'C0644 4 '+n+b'\n'); rx(c,1); c.sendall(b'rel\n\0'); rx(c,1)
        else: sftp(c)
    except Exception as e: print('ssh end',repr(e),flush=True)
    c.close()
def ssh():
    s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(('',8731)); s.listen(9)
    while 1: c,_=s.accept(); threading.Thread(target=shell,args=(c,),daemon=True).start()
threading.Thread(target=ssh,daemon=True).start()
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        s.send_response(200); b=b'data\n'
        if s.path.startswith('/cd'): s.send_header('Content-Disposition','attachment; filename="%s"'%({'1':'..\\evil-http','2':'\\tmp\\abs-http','3':'u:drv-http'}[s.path[3]]))
        if s.path=='/r/': b=b'<html><a href="..%5cevil-http">x</a> <a href="%5ctmp%5cabs-http">y</a> <a href="good">z</a></html>'; s.send_header('Content-Type','text/html')
        s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s,*a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(('',8000),H).serve_forever,daemon=True).start()
N=['u:/tmp/drv-ftp','..\\evil-ftp','\\tmp\\abs-ftp','good-ftp']
def ftp(c):
    f=c.makefile('rw',newline=''); say=lambda t:(f.write(t+'\r\n'),f.flush()); say('220 hi'); ps=None
    for l in f:
        l=l.strip(); v=l.split(' ')[0].upper(); a=l[len(v)+1:]
        if v=='USER': say('331 pw')
        elif v=='PASS': say('230 in')
        elif v in('PASV','EPSV'):
            ps=socket.socket(); ps.bind((ADDR,0)); ps.listen(1); p=ps.getsockname()[1]
            say('227 ok (%s,%d,%d)'%(ADDR.replace('.',','),p>>8,p&255) if v=='PASV' else '229 ok (|||%d|)'%p)
        elif v in('PORT','EPRT'):
            q=a.split(','); act=('.'.join(q[:4]),int(q[4])*256+int(q[5])) if v=='PORT' else (a.split(a[0])[2],int(a.split(a[0])[3])); ps=act; say('200 ok')
        elif v in('NLST','LIST','MLSD','RETR'):
            say('150 go')
            if isinstance(ps,tuple): d=socket.create_connection(ps)
            else: d,_=ps.accept()
            if v=='RETR': o='data\r\n'
            elif v=='LIST': o=''.join('-rw-r--r-- 1 0 0 6 Jan  1 2020 %s\r\n'%n for n in N)
            elif v=='MLSD': o=''.join('type=file;size=6;modify=20200101000000; %s\r\n'%n for n in N)
            else: o=''.join(n+'\r\n' for n in N)
            d.sendall(o.encode()); d.close(); say('226 done')
        elif v=='SIZE': say('213 6')
        elif v=='MDTM': say('213 20200101000000')
        elif v=='PWD': say('257 "/" ok')
        elif v=='QUIT': say('221 bye'); break
        elif v in('TYPE','CWD','NOOP','CLNT','MODE','STRU','OPTS'): say('200 ok')
        else: say('502 no')
    c.close()
def ftps():
    s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(('',21)); s.listen(9)
    while 1: c,_=s.accept(); threading.Thread(target=lambda:ftp(c),daemon=True).start()
threading.Thread(target=ftps,daemon=True).start()
time.sleep(int(sys.argv[3]) if len(sys.argv)>3 else 600)
