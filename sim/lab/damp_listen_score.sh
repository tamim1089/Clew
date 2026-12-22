#!/bin/bash
# Frozen rules (v3 ground floor, v3 and up4 upstairs) on the same scans with the noise 0, 10 or 20 dB lower. Simulated. On Colab, in /content/damp_code.
# Usage: listen_score.sh <DB> <villa> ...    one line per rule in /content/out/results/oneside/damp/listen/<villa>_<DB>.txt
cd /content/damp_code; export PYTHONPATH=sim:sim/lab HARD=1 OMP_NUM_THREADS=1; DB=$1; shift; O=/content/out/results/oneside/damp/listen; mkdir -p $O; B=/content/out/data
for v in "$@"; do export VILLA=$v; m=$(mktemp -d); mkdir $m/s $m/f; for f in $B/colab_sides/spray_${v}_*; do ln -s $f $m/s/; done; for f in $B/err/soft0/spray_${v}_*; do ln -s $f $m/f/; done; n=0
  [ $DB = 0 ] || { for f in $B/err/listen${DB}s/spray_${v}_*; do [ -s $f ] && ln -sf $f $m/s/ && n=$((n+1)); done; for f in $B/err/listen$DB/spray_${v}_*; do [ -s $f ] && ln -sf $f $m/f/; done; }
  { echo "maps replaced: $n"; echo "ground_v3 $(python3 -W ignore sim/lab/lines.py $B/colab $m/s $m/f 2>&1 | tail -1)"; echo "up_v3 $(UPCUT=1 python3 -W ignore sim/lab/lines_up.py score $B/colab $m/s $m/f 2>&1 | tail -1)"; echo "up_up4 $(python3 -W ignore sim/lab/up4.py score $B/colab $m/s $m/f results/oneside/around/up4/background_up4.npz 2>&1 | tail -1)"; } > $O/${v}_$DB.txt; echo "== $v $DB"; cut -c1-700 $O/${v}_$DB.txt; rm -rf $m; done
