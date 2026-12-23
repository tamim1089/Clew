#!/bin/bash
# Start a NEW Colab machine and scan the unseen houses from 20 m. Uses paid units (about 2 to 3 an hour), so only on hex's word.
# Usage: tools/colab/far_restart.sh go [T4|L4]        afterwards: python3 -u tools/colab/claude_queue/watch.py  and  tools/autoscore_20m.sh, both in the background
# Stop the machine when the lane is empty: colab stop -s clew   (files not fetched are lost)
[ "$1" = go ] || { sed -n 2,4p "$0"; exit 1; }
cd "$(dirname "$0")/../.."; T=$(mktemp -d); GPU=${2:-T4}
tar czf $T/clew.tgz sim/*.py sim/*.json sim/lab/*.py; cp tools/colab/claude_queue/lanes.py $T/
line() { echo "$1 | 45 | /content/clew | AIM=0.9 EVEN=0.8,0.5 UNION=2 SEED=42 ROWS=\"2.3,2.8\" NEON_RAYS=8000000 python3 -u sim/lab/claude_far_card.py $2 $3 20 far20_pole_aim"; }
# the last two are the practice house without its inner walls: every line the rule draws there is false (score: sim/lab/claude_noin_score.py)
{ line new_501_f_pole G501 front; line new_504_f_pole G504 front; line new_505_f_pole G505 front; line one_502_w_pole G502 west; line new_503_f_pole G503 front
  for w in "one_502_f_noin G502 front" "one_502_w_noin G502 west"; do set -- $w; line $1 $2 $3 | sed "s/| AIM=/| NOINNER=1 AIM=/; s/far20_pole_aim/far20_pole_noin/"; done; } > $T/B.txt
colab sessions 2>&1 | grep -q '\[clew\]' || { COLAB_CLI_REQUEST_TIMEOUT=90 setsid nohup colab new -s clew --gpu $GPU > $T/new.log 2>&1 < /dev/null; tail -2 $T/new.log; }
colab sessions 2>&1 | grep -q '\[clew\]' || { echo "No $GPU to be had, no machine is on."; exit 2; }
ver() { echo 'import importlib.metadata as m; print("VERSION", m.version("sionna-rt"), m.version("drjit"), m.version("mitsuba"))' | timeout 60 colab exec --timeout 50 -s clew 2>&1 | grep -o 'VERSION [0-9].*'; }
for i in 1 2 3 4; do ver && break; timeout 200 colab install -s clew sionna-rt==2.2.1 2>&1 | tail -1; sleep 5; done; [ -n "$(ver)" ] || { echo "simulator not installed. The machine is ON and costs units: colab stop -s clew"; exit 1; }
for f in clew.tgz lanes.py B.txt; do timeout 100 colab upload -s clew $T/$f /content/$f 2>&1 | tail -1; done
cat > $T/go.py <<'P'
import subprocess as s, os, time
s.run("mkdir -p /content/clew /content/claude/log /content/neon_out; tar xzf /content/clew.tgz -C /content/clew; cp /content/B.txt /content/claude/B.txt", shell=True, check=True)
s.Popen("setsid nohup python3 -u /content/lanes.py B > /content/claude/laneB.log 2>&1 < /dev/null &", shell=True); time.sleep(20)
print(open("/content/claude/events.txt").read()); print(open("/content/claude/log/new_501_f_pole.txt").read()[-400:])
P
timeout 90 colab exec -s clew -f $T/go.py 2>&1 | tail -12
