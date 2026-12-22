#!/bin/bash
# Keep the Colab session alive and its queue running. Usage: tools/colab/supervise.sh <until HH:MM> [workers]    log: results/oneside/around/colab.log
cd "$(dirname "$0")/../.."; mkdir -p results/oneside/around; L=results/oneside/around/colab.log; END=$(date -d "$1" +%s)
while [ $(date +%s) -lt $END ]; do
  if ! timeout 60 colab sessions 2>&1 | grep -q '\[clew\]'; then echo "$(date +%T) SESSION GONE, starting again" | tee -a $L; tools/colab/start.sh tools/colab/jobs.txt ${2:-6} >> $L 2>&1; fi
  timeout $(( END - $(date +%s) < 3000 ? END - $(date +%s) + 5 : 3000 )) colab exec --timeout 120 -s clew -f tools/colab/watch.py 2>&1 | grep --line-buffered ' ok, ' >> $L; sleep 8
done; echo "supervisor ended $(date +%T)"
