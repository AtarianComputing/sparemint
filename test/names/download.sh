#!/bin/bash
# download.sh ADDRESS: loads files from servers.py on MiNT and tells which program wrote outside its folder
S=${1:?address of the machine with servers.py}
N=0
chk() { r=; for f in $W/evil* /tmp/abs-* /tmp/drv-* /u/drv* /drv*; do [ -f "$f" ] && { r="$r $f"; rm -f "$f"; }; done; echo "$1: ${r:+OUTSIDE}${r:-ok}; inside: $(ls $W/x | tr '\n' ' ')"; }
t() { w=$1; shift; N=$((N+1)); W=/tmp/n$N; mkdir -p $W/x; cd $W/x; timeout 60 sh -c "$*" > /tmp/out 2>&1 </dev/null; rc=$?; chk "$w (rc=$rc)"; [ $rc = 0 ] || tail -2 /tmp/out | cut -c1-130; cd /tmp; }
printf '#!/bin/sh\n{ echo "$*"; cat; } | nc %s 8731\n' $S > /tmp/rsh; chmod 755 /tmp/rsh
t "wget URL" "wget -q http://$S:8000/..%5cevil-http http://$S:8000/%5ctmp%5cabs-http http://$S:8000/u:drv-http"; t "wget --content-disposition" "wget -q --content-disposition http://$S:8000/cd1 http://$S:8000/cd2 http://$S:8000/cd3"; t "wget -r" "wget -q -r -np http://$S:8000/r/"; t "wget ftp" "wget -q 'ftp://a:b@$S/*'"
t "curl -OJ" "curl -s -OJ http://$S:8000/cd1; curl -s -OJ http://$S:8000/cd2; curl -s -OJ http://$S:8000/cd3"; t "curl -O" "curl -s -O http://$S:8000/..%5cevil-http; curl -s -O http://$S:8000/u:drv-http"
t "rsync" "rsync -r -e /tmp/rsh $S:mod/ ."; t "rsync -R" "rsync -rR -e /tmp/rsh $S:mod/ ."; for i in 1 2 3; do t "scp -O, name $i" "scp -O -S /tmp/rsh $S:NAME$i ."; done; t "scp -r" "scp -r -S /tmp/rsh $S:/x ."; t "sftp get -r" "printf 'get -r /x\n' | sftp -S /tmp/rsh -b - $S"; t "sftp mget" "printf 'cd /x\nmget *\n' | sftp -S /tmp/rsh -b - $S"
t "ftp mget" "printf 'open $S\nuser a b\nprompt\nmget *\nbye\n' | ftp -n"; t "tnftp mget" "printf 'open $S\nuser a b\nprompt\nmget *\nbye\n' | tnftp -n"; t "ncftpget" "ncftpget -u a -p b $S . '*'"; t "ncftpget -R" "ncftpget -R -u a -p b $S . /"
