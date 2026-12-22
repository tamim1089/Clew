#!/bin/bash
# The gap scans again with the repeat filter told the measured distance (BACK = gap - 1.9 m), then the shifted rule on them.
cd "$(dirname "$0")/../../../.."; export R=results/oneside/around/real4 HARD=1 PYTHONPATH=$PWD/sim:$PWD/sim/lab
one() { g=$1; v=$2; for s in west east back; do BACK=$(python3 -c "print(round($g-1.9,2))") tools/slot.sh $R/map4.sh ${s}_v${v}_gap$g $s $v b$g >> $R/back.log; done
 VILLA=$v FOOT=0 GAP=$g tools/slot.sh .venv/bin/python -W ignore sim/lab/audit4_gapscore.py data/colab data/err/r4_b${g}_strict data/err/r4_b${g}_soft frozen,shift,shift2,self2 > $R/back${g/./}_$v.jsonl; }; export -f one
printf '%s\n' "2.5 G118" "2.5 G117" "2.5 G113" "3.0 G117" "3.0 G113" | xargs -P3 -L1 bash -c 'one "$@"' _
echo "$(date +%T) back done" >> $R/back.log
