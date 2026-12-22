#!/bin/bash
# Put the current code and job order on Colab and (re)start the job runner. Usage: tools/colab/deploy.sh [workers]
cd "$(dirname "$0")/../.."; T=$(mktemp -d); tar czf $T/clew.tgz sim/*.py sim/*.json sim/lab/*.py tools/colab/*.py
echo ${1:-6} > $T/workers; for a in "$T/clew.tgz /content/clew.tgz" "tools/colab/jobs.txt /content/jobs.txt" "$T/workers /content/workers"; do timeout 200 colab upload -s clew $a 2>&1 | tail -1; done
timeout 60 colab restart-kernel -s clew 2>&1 | tail -1
cat > $T/go.py <<PY
import subprocess
print(subprocess.run("mkdir -p /content/clew /content/logs; ps aux | grep '[t]ools/colab/jobs.py' | awk '{print \$2}' | xargs -r kill; mv /content/logs/jobs.log /content/logs/jobs_old_\$(date +%H%M).log; tar xzf /content/clew.tgz -C /content/clew; ps aux | grep -cE '[a]round.py|[c]olab_scan.py'; nproc; free -g | sed -n 2p", shell=True, capture_output=True, text=True).stdout)
subprocess.Popen("setsid nohup python -u /content/clew/tools/colab/jobs.py ${1:-6} ${2:-0} > /content/logs/driver.log 2>&1 &", shell=True); print("runner started")
PY
timeout 90 colab exec --timeout 80 -s clew -f $T/go.py 2>&1 | tail -6; echo "$(date +%T) deploy finished"
