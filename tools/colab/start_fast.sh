#!/bin/bash
# New Colab machine with today's fast queue: asks for a G4, takes an L4 when the G4 is full (hex, 2026-12-23), then a T4, installs the simulator, sends code and queue, starts 7 processes.
# Paid units, about 2.7 an hour on the L4. Stop it: colab stop -s clew      tools/colab/start_fast.sh <work folder with c.sh, queue.txt, q2.py>
cd "$(dirname "$0")/../.."; W=$1; C="$W/c.sh"; say() { echo "$(date +%T) $*"; }
on() { "$C" sessions 2>&1 | grep -q '\[clew\]'; }
on || for g in G4 L4 T4; do
  a=$(COLAB_CLI_ASSIGN_RETRIES=0 COLAB_CLI_REQUEST_TIMEOUT=60 "$C" new -s clew --gpu $g 2>&1 | grep -oE "HTTP [0-9]+|imed out" | head -1); sleep 3
  on && { say "$g given"; break; }; say "no $g (${a:-no answer})"
done
on || { say "NO MACHINE"; exit 2; }
ver() { echo 'import importlib.metadata as m; print("VERSION", m.version("sionna-rt"), m.version("drjit"), m.version("mitsuba"))' > "$W/ver.py"; "$C" exec -s clew --timeout 50 -f "$W/ver.py" 2>&1 | grep -o 'VERSION [0-9].*'; }
for i in 1 2 3 4; do v=$(ver); [ -n "$v" ] && break; "$C" install -s clew sionna-rt==2.2.1 > /dev/null 2>&1; sleep 4; done; [ -n "$v" ] || { say "SIMULATOR NOT INSTALLED, the machine is on"; exit 1; }; say "$v"
tar czf "$W/fast2.tgz" sim/*.py sim/*.json sim/lab/*.py sim/lab/variants/*.py tools/colab/fast_queue.py
for f in fast2.tgz queue.txt; do "$C" upload -s clew "$W/$f" /content/$f > /dev/null 2>&1 || say "UPLOAD FAILED $f"; done
sed 's/^time.sleep(2); print("still/s.run("mkdir -p \/content\/clew\/results\/neon\/windows \/content\/clew\/log", shell=True); &/' "$W/q2.py" > "$W/q3.py"
n=7; "$C" sessions 2>&1 | grep -q "T4" && n=5      # a T4 has 16 GB: five scans at once
sed -i "s/fast_queue.py 7 >/fast_queue.py $n >/" "$W/q3.py"; "$C" exec -s clew --timeout 80 -f "$W/q3.py" 2>&1 | tail -8 | cut -c1-200; say "queue sent"
