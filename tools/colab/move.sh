#!/bin/bash
# Replace the Colab machine. Stops the session "clew", asks for the wanted card (a few tries), falls back to L4, installs, sends code, starts scans and farm.
# Usage: tools/colab/move.sh G4 <first bundle number>      log: results/oneside/around/move.log
cd "$(dirname "$0")/../.."; WANT=${1:-G4}; B0=${2:-1000}; L=results/oneside/around/move.log; say() { echo "$(date +%T) $*" | tee -a $L; }
have() { timeout 40 colab sessions 2>&1 | grep -q '\[clew\]'; }
say "stopping the old machine"; timeout 90 colab stop -s clew >> $L 2>&1; sleep 3; have && { say "old session still there, not going on"; exit 1; }
for g in ${LIST:-$WANT $WANT $WANT L4 L4 L4}; do
  COLAB_CLI_ASSIGN_RETRIES=0 COLAB_CLI_REQUEST_TIMEOUT=60 timeout 100 setsid nohup colab new -s clew --gpu $g > /tmp/clew_new.log 2>&1 < /dev/null; tail -2 /tmp/clew_new.log | cut -c1-200 >> $L
  have && { say "got $g"; break; }; say "no $g"; sleep ${PAUSE:-8}
done; have || { say "NO MACHINE"; exit 1; }
say "$(echo 'import os,subprocess; print("cores", os.cpu_count(), subprocess.run("free -g | sed -n 2p; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; ls /usr/lib64-nvidia | grep -i optix", shell=True, capture_output=True, text=True).stdout)' | timeout 60 colab exec --timeout 50 -s clew 2>&1 | grep -vE '^\s*$|colab\]' | tr '\n' ' ')"
for i in 1 2 3; do timeout 200 colab install -s clew sionna-rt==2.2.1 2>&1 | tail -1 >> $L; V=$(echo 'import importlib.metadata as m; print("VERSION", m.version("sionna-rt"), m.version("drjit"), m.version("mitsuba"))' | timeout 60 colab exec --timeout 50 -s clew 2>&1 | grep -o 'VERSION [0-9].*'); [ -n "$V" ] && break; done; say "$V"; [ -n "$V" ] || exit 1
C=$(echo 'import os; print("CORES", os.cpu_count())' | timeout 60 colab exec --timeout 50 -s clew 2>&1 | grep -oE 'CORES [0-9]+' | cut -d' ' -f2); [ "${C:-12}" -ge 40 ] && { W=16; F=26; } || { W=4; F=7; }
tar czf /tmp/clew_more.tgz $(cat tools/colab/more_files.txt 2>/dev/null) && timeout 100 colab upload -s clew /tmp/clew_more.tgz /content/more.tgz >> $L 2>&1
tools/colab/deploy.sh $W 2>&1 | tail -4 >> $L
printf '%s\n' "cd /content/clew; tar xzf /content/more.tgz; setsid nohup python3 -u tools/colab/farm.py $F $B0 > /content/logs/farm_err.log 2>&1 < /dev/null &" "sleep 3; pgrep -af 'farm.py|jobs.py'; cat /content/logs/farm_err.log" > /tmp/clew_ctl.sh; timeout 40 colab upload -s clew /tmp/clew_ctl.sh /content/ctl.sh >> $L 2>&1; sleep 12
timeout 30 colab download -s clew /content/logs/ctl.log /tmp/clew_ctl.log > /dev/null 2>&1; say "$(tr '\n' ' ' < /tmp/clew_ctl.log)"; say "ready: $W scans at a time, $F workers"
