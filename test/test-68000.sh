#!/bin/bash
# Install test of the 68000 set in ARAnyM: the parts of spmtest.sh about
# programs that are in the set, plus a look at every program's header.
# ARAnyM has an FPU, so this doesn't show that none is needed: for that the
# programs are started in Hatari (docs/findings.md, "Machines without an FPU").
# Usage: WORK=~/atari-work test/test-68000.sh SITE/68000 [SECONDS]
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd)
: "${WORK:?set WORK}"
SET=${1:?usage: test-68000.sh SITE/68000 [SECONDS]}
KEEP='rpm -Va|tools|init set|network set|sshd over loopback|psmisc|sudo|e2fsprogs|sudo on a terminal|perl|archives and text tools|sh, df, find, pkg-config|everyday commands|log daemon, cron, logrotate, inetd|line endings over ssh|curl|pty login'
# without rpm-config/ (platform m68020): rpm then takes the machine for m68k
SPM_NO_CONFIG=1 SPM_FASTRAM=${SPM_FASTRAM:-160} SPM_BOOT="filesystem rpm bash coreutils" \
	bash "$REPO/test/spm-machine.sh" "$SET"/*/*.rpm
awk -v keep="$KEEP" 'BEGIN { n = split(keep, k, "|"); for (i = 1; i <= n; i++) ok[k[i]] = 1; on = 1 }
	/^echo "== / { s = $0; sub(/^echo "== /, "", s); sub(/".*/, "", s)
		on = NR < 20 || s in ok; if (NR > 20 && on) seen[s] = 1 }
	on && !/^echo DONE|spmtest.done/ { print }
	END { for (s in ok) if (!(s in seen)) { print "no section " s > "/dev/stderr"; exit 1 } }' \
	"$REPO/test/spmtest.sh" > "$WORK/spm/drive_c/spmtest.sh"
{ echo 'echo "== architecture"'
  echo 'rpm --eval %{_target_cpu}; rpm -qa --qf "%{ARCH}\n" | sort | uniq -c'
  echo 'timeout 20 top -b -n 1 | head -3; echo "top rc=$?"'
  echo "echo DONE"; echo "/bin/touch /h/spmtest.done"; } >> "$WORK/spm/drive_c/spmtest.sh"
bash -n "$WORK/spm/drive_c/spmtest.sh"
bash "$REPO/test/spm-machine.sh" --run "${2:-5400}"
