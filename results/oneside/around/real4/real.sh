#!/bin/bash
# Map and score the scans with windows and neighbours as they land. Until 07:05.
cd "$(dirname "$0")/../../../.."; R=results/oneside/around/real4; export HARD=1 PYTHONPATH=$PWD/sim:$PWD/sim/lab
while [ $(date +%H%M) -lt 0713 ]; do for v in G101 G102; do [ -s $R/real_$v.npz ] && continue
  [ -s $R/plain_$v.npz ] || VILLA=$v FOOT=0 tools/slot.sh .venv/bin/python -W ignore sim/lab/audit4_plan.py data/colab data/colab_sides data/err/soft0 $R/plain_$v.npz
  ok=1; for s in west east back; do [ -s data/err/r4_real_soft/spray_${v}_h_${s}_cf0.3_rep.bin ] || tools/slot.sh $R/map4.sh ${s}real_v$v $s $v real >> $R/real.log || { ok=0; break; }; done; [ $ok = 1 ] || break
  VILLA=$v FOOT=0 tools/slot.sh .venv/bin/python -W ignore sim/lab/audit4_plan.py data/colab data/err/r4_real_strict data/err/r4_real_soft $R/real_$v.npz; done; sleep 20; done
