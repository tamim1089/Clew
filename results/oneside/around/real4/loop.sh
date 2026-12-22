#!/bin/bash
# Until 07:05: score error levels as they complete, and map and score the plot wall scans as they arrive.
cd "$(dirname "$0")/../../../.."; R=results/oneside/around/real4; export HARD=1 PYTHONPATH=$PWD/sim:$PWD/sim/lab
errs() { while [ $(date +%H%M) -lt 0705 ]; do $R/score_err.sh >> $R/err_score.log 2>&1; sleep 20; done; }
gaps() { while [ $(date +%H%M) -lt 0700 ]; do for q in "2.5 G117" "3.0 G113" "2.5 G118" "3.0 G117" "2.5 G111" "2.5 G115"; do set -- $q; g=$1; v=$2; [ -s $R/gap${g/./}_$v.jsonl ] && continue
  ok=1; for s in west east back; do [ -s data/err/r4_g${g}_soft/spray_${v}_h_${s}_cf0.3_rep.bin ] || tools/slot.sh $R/map4.sh ${s}_v${v}_gap$g $s $v g$g >> $R/gap.log || { ok=0; break; }; done; [ $ok = 1 ] || break
  VILLA=$v FOOT=0 GAP=$g tools/slot.sh .venv/bin/python -W ignore sim/lab/audit4_gapscore.py data/colab data/err/r4_g${g}_strict data/err/r4_g${g}_soft frozen,shift,shift2,self,self2 > $R/t.$v && mv $R/t.$v $R/gap${g/./}_$v.jsonl; done; sleep 30; done; }
errs & gaps & wait
