# Boot test for the mintos init (spm-machine.sh --run with SPM_INIT=1):
# started by /etc/rc.local, so init has run /etc/rc and is about to start
# the gettys from /etc/ttytab.
exec >/h/spmtest.log 2>&1
sleep 10
echo "== processes"
ls /proc | sed 's/\..*//' | sort | uniq -c | tr '\n' ' '; echo
for p in init mingetty sshd; do ls /proc | grep -q "^$p\." && echo "$p running" || echo "$p NOT running"; done
echo "== sshd started by /etc/rc"
SO="-o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=60"
ssh $SO root@127.0.0.1 'echo SSH-OK'; echo "ssh rc=$?"
echo "== wtmp"
ls -l /var/log/wtmp /var/run/utmp 2>&1
echo "== halt"
sync
# no spmtest.done: --run waits its full time, so the screenshot shows what
# halt left on the console (a login prompt there means it rebooted)
sed -i /inittest/d /etc/rc.local
# /etc/rc.shutdown runs this before the services are stopped
echo "echo rc.shutdown ran >> /h/spmtest.log" > /etc/rc.shutdown.local
/sbin/halt
