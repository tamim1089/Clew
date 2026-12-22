#!/bin/bash
# Bring the bundles of tools/colab/farm.py home. Existing maps under data/ are kept, results are replaced by newer ones; results/oneside/around/v2 and v3 are frozen and refused. Usage: tools/colab/pull.sh <until, e.g. "10:00" or "tomorrow 08:00">
cd "$(dirname "$0")/../.."; END=$(date -d "$1" +%s); L=results/oneside/around/farm.log; S=results/oneside/around/bundles; mkdir -p $S
while [ $(date +%s) -lt $END ]; do
  timeout 60 colab ls -s clew /content/bundles 2>/dev/null | grep -oE 'b[0-9]{5}\.tgz' | sort -u | while read b; do [ -e $S/$b.done ] && continue
    timeout 180 colab download -s clew /content/bundles/$b $S/$b >/dev/null 2>&1 && tar tzf $S/$b > $S/$b.list 2>/dev/null || { rm -f $S/$b; continue; }
    if grep -qvE '^(data|results)/[A-Za-z0-9_./+-]+$' $S/$b.list || grep -qE '\.\.|^results/oneside/around/v[23]/' $S/$b.list; then echo "$(date +%T) $b REFUSED, odd file name" | tee -a $L; else grep '^data/' $S/$b.list > $S/d.lst; grep '^results/' $S/$b.list > $S/r.lst; { [ ! -s $S/d.lst ] || tar xzf $S/$b --skip-old-files -T $S/d.lst; } && { [ ! -s $S/r.lst ] || tar xzf $S/$b -T $S/r.lst; } && echo "$(date +%T) $b: $(wc -l < $S/$b.list) files, $(grep -c soft0 $S/$b.list) soft maps" | tee -a $L; fi; rm -f $S/$b; touch $S/$b.done; done
  [ $(df --output=avail /home | tail -1) -lt 1200000 ] && { echo "DISK UNDER 1.2 GB, stopping"; exit 1; }; sleep 15; done
