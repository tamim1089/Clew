#!/bin/bash
# Brings the packs from /content/handover home, one after the other, and checks each. usage: tools/colab/fetch_handover.sh small shell p4s3 p4
cd "$(dirname "$0")/../.." || exit 1; D=data/oneside/colab_home
for n in "$@"; do
  for try in 1 2 3 4 5 6 7 8; do s=$(date +%s); timeout 400 colab download -s clew /content/handover/$n.tgz $D/$n.tgz.part > /dev/null 2>&1
    if [ -s $D/$n.tgz.part ] && gzip -t $D/$n.tgz.part 2>/dev/null; then mv $D/$n.tgz.part $D/$n.tgz; echo "$(date +%T) $n ok, $(stat -c %s $D/$n.tgz) bytes, $(tar tzf $D/$n.tgz | wc -l) names, $(( $(date +%s) - s )) s"; break; fi; echo "$(date +%T) $n not complete, try $try"; sleep 20; done; done
echo DONE
