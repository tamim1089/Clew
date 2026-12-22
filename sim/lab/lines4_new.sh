#!/bin/bash
# Score the frozen rule on villas whose 8 scans are complete. Laptop, one core, short. Usage: lines4_new.sh new|fix G501 G502 ...
cd "$(dirname "$0")/../.."; k=$1; shift; [ $k = fix ] && B=data/fix || B=data; C=data/err/v6$k/cache; F=results/oneside/around/v6/frozen1; export OMP_NUM_THREADS=1 HARD=1; run() { timeout 170 taskset -c 0-2 nice -n 10 .venv/bin/python -W ignore "$@"; }; ok=""
for v in "$@"; do
  case $v in G4[0-3][0-9]|G440|G400) echo "$v is a final test villa, refused"; continue;; esac
  miss=""; for m in west east back westfoot eastfoot backfoot boom pole; do d=colab_sides; case $m in boom|pole) d=colab;; esac; n=spray_${v}_h_${m}_cf0.3_rep.bin; [ -s $B/$d/$n ] && [ -s $B/err/soft0/$n ] || miss="$miss $m"; done
  [ -n "$miss" ] && { echo "$v not complete, missing:$miss"; continue; }
  [ -s $C/$v.npz ] || VILLA=$v PYTHONPATH=sim:sim/lab run sim/lab/lines4_cache.py $B/colab $B/colab_sides $B/err/soft0 $C || continue; ok="$ok $v"
done
[ -n "$ok" ] && PYTHONPATH=$F:sim:sim/lab run - $PWD/$B/err/soft0 $F/rule_oldedges.pkl $C 0.993 results/oneside/around/v6/new_edges_$k.json $ok <<'PY'
import sys, runpy, lines4 as Q
Q.SOFT = sys.argv[1]; sys.argv = ["lines4_frozen.py", "use", *sys.argv[2:]]; print("code from", Q.__file__); runpy.run_module("lines4_frozen", run_name="__main__")
PY
