#!/bin/bash
# Score the error maps of every villa whose three sides are there at a level, version 3 frozen, no foot maps in either column (FOOT=0), with the clean street maps and without any street map.
cd "$(dirname "$0")/../../../.."; O=results/oneside/around/real4/err; mkdir -p $O data/err/r4_empty; export HARD=1 PYTHONPATH=$PWD/sim:$PWD/sim/lab FOOT=0
one() { v=$1; l=$2; if [ $l = c0 ]; then S=data/colab_sides F=data/err/soft0; else S=data/err/r4_${l}_strict F=data/err/r4_${l}_soft; for m in west east back; do [ -s $F/spray_${v}_h_${m}_cf0.3_rep.bin ] && [ -s $S/spray_${v}_h_${m}_cf0.3_rep.bin ] || exit 0; done; fi
  for t in street nostreet; do st=data/colab; [ $t = nostreet ] && st=data/err/r4_empty; [ -s $O/${v}_${l}_$t.npz ] || VILLA=$v tools/slot.sh .venv/bin/python -W ignore sim/lab/audit4_plan.py $st $S $F $O/${v}_${l}_$t.npz; done
  if [ $l != c0 ] && [ -s $O/${v}_${l}_street.npz ] && [ -s $O/${v}_${l}_nostreet.npz ]; then rm -f $S/spray_${v}_h_*.bin $F/spray_${v}_h_*.bin; fi; }; export -f one; export O
for l in c0 c1 c2 c3 d1 n6; do for v in G{111..120}; do echo $v $l; done; done | xargs -P2 -L1 bash -c 'one "$@"' _
