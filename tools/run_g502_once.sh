#!/bin/bash
# The frozen neighbour subtraction on the new G502, once: waits until west, east and back are home and pass scan_check.py. Stops at 23:00. Kill it (pkill -f run_g502_once) to hold the run back.
cd "$(dirname "$0")/.." || exit 1; P=results/oneside/around/profile; O=$P/SUBTRACT_G502_new.txt; [ -e "$O" ] && { echo "already run"; exit 1; }
exec 9>"$P/.run_g502_lock"; flock -n 9 || exit 1; old=
while [ "$(date +%H%M)" -lt 2300 ]; do
  sleep 15; [ -s $P/G502_west.npz ] && [ -s $P/G502_east.npz ] && [ -s $P/G502_back.npz ] || continue
  now=$(stat -c '%Y %s' $P/G502_west.npz $P/G502_east.npz $P/G502_back.npz | tr '\n' ' '); [ "$now" = "$old" ] && continue; sleep 10
  [ "$now" = "$(stat -c '%Y %s' $P/G502_west.npz $P/G502_east.npz $P/G502_back.npz | tr '\n' ' ')" ] || continue; old=$now
  if ! OMP_NUM_THREADS=1 taskset -c 0-2 nice -n 15 .venv/bin/python -W ignore sim/lab/scan_check.py G502_west.npz G502_east.npz G502_back.npz > $P/.g502_gate.txt 2>&1; then echo "$(date +%T) G502 does not pass the check, not run"; continue; fi
  grep -E "up_subtract" $P/SUBTRACT_FROZEN.sha256 | sha256sum -c - || { echo "frozen files changed, not run"; exit 1; }
  { date; VILLA=G502 OMP_NUM_THREADS=1 taskset -c 0-2 nice -n 15 .venv/bin/python -W ignore sim/lab/up_subtract_score.py; } > "$O.part" 2>&1; mv "$O.part" "$O"; echo "$(date +%T) done"; exit 0
done
