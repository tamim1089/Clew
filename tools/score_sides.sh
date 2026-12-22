#!/bin/bash
# Score every held-out villa once, when its 7 maps are in (west, east, back at 2.0 to 2.8 m and west, east, back, front at foot height). Frozen rules only; 2 at a time.
# Usage: tools/score_sides.sh <seconds> [first villa] [last villa]      results -> results/oneside/around/held/<villa>.{v1,v2,doors,furniture}
cd "$(dirname "$0")/.."; END=$(( $(date +%s) + $1 )); export O=results/oneside/around/held HARD=1 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=1; mkdir -p $O
one() { v=$1; export VILLA=$v; P="nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore"; M="data/colab data/colab_sides"; o=$O/$v
  PYTHONPATH=$O/../v1:$PYTHONPATH $P $O/../v1/house_plan.py $M 0 > $o.v1 && $P sim/lab/doors.py $M > $o.doors && PYTHONPATH=$O/../v1d:$PYTHONPATH $P $O/../v1d/doors.py $M > $o.doors1 && $P sim/lab/furniture.py score $M | sed 's/^/frozen /' > $o.furniture && $P sim/lab/house_plan.py $M 0 > $o.v2 && $P tools/export_villa.py $M && echo "$(date +%T) $v scored" || echo "$(date +%T) $v FAILED"; }
export -f one
while [ $(date +%s) -lt $END ]; do
  for n in $(seq ${2:-101} ${3:-120}); do v=G$n; [ -s $O/$v.v2 ] && continue; k=0; for m in west east back westfoot eastfoot backfoot frontfoot; do [ -s data/colab_sides/spray_${v}_h_${m}_cf0.3_rep.bin ] && k=$((k+1)); done; [ $k = 7 ] && echo $v; done | xargs -r -P2 -I{} bash -c 'one {}'
  sleep 15
done
