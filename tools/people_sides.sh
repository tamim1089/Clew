#!/bin/bash
# Fetch every finished people trace from Colab and score it with the fixed settings. Usage: tools/people_sides.sh <seconds>      results -> results/oneside/around/people/
cd "$(dirname "$0")/.."; END=$(( $(date +%s) + $1 )); export O=results/oneside/around/people HARD=1 NOPEOPLE=1 PYTHONPATH=sim:sim/lab OMP_NUM_THREADS=1; mkdir -p $O
while [ $(date +%s) -lt $END ]; do
  for v in $(timeout 40 colab ls -s clew /content/clew/data/oneside 2>/dev/null | grep -oE 'around_people_G[0-9]+\.npz' | grep -oE 'G[0-9]+' | sort -u); do [ -s $O/$v.house ] && continue; f=data/oneside/around_people_$v.npz
    [ -s $f ] || timeout 180 colab download -s clew /content/clew/$f $f >/dev/null 2>&1 || { rm -f $f; continue; }
    P="nice -n 19 taskset -c 0-2 .venv/bin/python -W ignore"; VILLA=$v $P sim/lab/people_around.py score > $O/$v.score 2>$O/$v.err && VILLA=$v $P sim/lab/people_house.py > $O/$v.house 2>>$O/$v.err && echo "$(date +%T) $v people scored" || echo "$(date +%T) $v PEOPLE FAILED $(tail -1 $O/$v.err)"
  done; sleep 20
done
