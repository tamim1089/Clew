#!/bin/bash
# Held-out test on this laptop: pole and boom for each villa, one scan at a time, 3 cores, 7 GB at most, finished parts are skipped.
# Usage: tools/held_local.sh G21 G22 ...      Stop it: touch results/oneside/held/STOP
cd "$(dirname "$0")/.."; O=results/oneside/held; mkdir -p $O/logs; rm -f $O/STOP; export PYTHONPATH=$PWD/sim:$PWD/sim/lab HARD=1 FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 RAYS=200000 DEPTH=8 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cap() { systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=0 taskset -c 0-2 nice -n 19 .venv/bin/python -W ignore "$@"; }
for v in "$@"; do for m in pole boom; do
 [ -e $O/STOP ] && { echo "stopped by STOP file"; exit; }
 if [ $m = pole ]; then export WALK_Y=-3.0; R="2.6,2.85"; else export WALK_Y=-1.8; R="2.55,2.8"; fi
 c=A_bnd_h_${m}_v$v; J=$O/${m}_${v}_$R.json; [ -s $J ] && continue; export VILLA=$v
 if [ ! -s data/oneside/walk_$c.npz ]; then
  while [ $(awk '/MemAvailable/ {print int($2/1048576)}' /proc/meminfo) -lt 5 ]; do sleep 30; done
  PASSES="row1:$R" TAG=_h_${m}_v$v cap -u sim/walk.py run A_bnd > $O/logs/trace_${v}_$m.log 2>&1 || { echo "$(date +%T) TRACE FAILED $v $m: $(tail -1 $O/logs/trace_${v}_$m.log | cut -c1-200)"; continue; }
 fi
 cap sim/lab/split_rows.py data/oneside/walk_$c.npz > $O/logs/map_${v}_$m.log 2>&1
 CF=0.3 REPEAT=1 VCONS=1 STRIP=1 CASES=${c}_p$(printf %.1f ${R%%,*}) OUTTAG=_h_$m cap sim/lab/surface_spray.py >> $O/logs/map_${v}_$m.log 2>&1 || { echo "$(date +%T) MAP FAILED $v $m: $(tail -1 $O/logs/map_${v}_$m.log | cut -c1-200)"; continue; }
 cap sim/lab/outside_filter.py app/data/spray_${v}_h_${m}_cf0.3_rep.bin ${R/,/ } 0.12 2>>$O/logs/map_${v}_$m.log | tail -1 > $J; echo "$(date +%T) $m $(cut -c1-300 $J)"
done; done; echo "LOCAL DONE"
