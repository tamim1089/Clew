#!/bin/bash
# Runs sim/lab/scan_check.py once on every new small scan copy (G5xx) as it comes home; one core, stops at 23:00.
# All output: results/oneside/around/profile/SCAN_CHECK_NEW.txt. Verdicts only, without wall names: SCAN_CHECK_VERDICTS.txt. A file that is written again is checked again.
cd "$(dirname "$0")/.." || exit 1; P=results/oneside/around/profile; O=$P/SCAN_CHECK_NEW.txt; Q=$P/SCAN_CHECK_VERDICTS.txt; T=$P/.scan_check_done; touch "$T"
exec 9>"$P/.scan_check_lock"; flock -n 9 || { echo "a watcher is already running"; exit 1; }
while [ "$(date +%H%M)" -lt 2300 ]; do
  for f in "$P"/G5[0-9][0-9]_*.npz; do
    [ -s "$f" ] || continue; k="$(basename "$f") $(stat -c '%Y %s' "$f")"; grep -qxF "$k" "$T" && continue
    [ $(( $(date +%s) - $(stat -c %Y "$f") )) -lt 8 ] && continue                       # still being written
    r=$(OMP_NUM_THREADS=1 taskset -c 0-2 nice -n 15 timeout 110 .venv/bin/python -W ignore sim/lab/scan_check.py "$(basename "$f")" 2>&1); c=$?; echo "$k" >> "$T"
    { echo "== $(date +%H:%M) $(basename "$f") exit $c"; echo "$r"; } >> "$O"
    { echo "== $(date +%H:%M) $(basename "$f") exit $c"; echo "$r" | grep -E "FAULTY|OK|TESTABLE" | sed -E 's/;.*//' | cut -c1-110; echo "$r" | grep -E "Error|no scan" ; } >> "$Q"
  done
  sleep 15
done
