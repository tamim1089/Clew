#!/bin/bash
# The frozen garden wall rule on G504, once: waits until west, east and back are home and pass scan_check.py; the rule and order 1 as control. Stops at 23:00. Hold it back: pkill -f run_g504_garden_once
cd "$(dirname "$0")/.." || exit 1; P=results/oneside/around/profile; O=$P/GARDEN_G504.txt; [ -e "$O" ] && { echo "already run"; exit 1; }
exec 9>"$P/.run_g504_lock"; flock -n 9 || exit 1; old=
while [ "$(date +%H%M)" -lt 2300 ]; do
  sleep 15; [ -s $P/G504_west.npz ] && [ -s $P/G504_east.npz ] && [ -s $P/G504_back.npz ] || continue
  now=$(stat -c '%Y %s' $P/G504_west.npz $P/G504_east.npz $P/G504_back.npz | tr '\n' ' '); [ "$now" = "$old" ] && continue; sleep 10
  [ "$now" = "$(stat -c '%Y %s' $P/G504_west.npz $P/G504_east.npz $P/G504_back.npz | tr '\n' ' ')" ] || continue; old=$now
  if ! OMP_NUM_THREADS=1 taskset -c 0-2 nice -n 15 .venv/bin/python -W ignore sim/lab/scan_check.py G504_west.npz G504_east.npz G504_back.npz > $P/.g504_gate.txt 2>&1; then echo "$(date +%T) G504 does not pass the check, not run"; continue; fi
  sha256sum -c $P/GARDEN_FROZEN.sha256 || { echo "frozen files changed, not run"; exit 1; }
  { date; for o in 0 1; do echo "== order $o (0 = the rule, 1 = control)"; VILLA=G504 OMP_NUM_THREADS=1 taskset -c 0-2 nice -n 15 .venv/bin/python -W ignore sim/lab/garden_score.py $o; done; } > "$O.part" 2>&1; mv "$O.part" "$O"; echo "$(date +%T) done"; exit 0
done
