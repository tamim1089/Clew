#!/bin/bash
# Tape and photo error test of the outside filter on the 40 held-out maps; 3 cores at low priority. Table goes to results/oneside/held/err/report.txt
cd "$(dirname "$0")/.."; E=results/oneside/held/err; export HARD=1 OMP_NUM_THREADS=1 PYTHONPATH=$PWD/sim:$PWD/sim/lab
for v in $(seq -f 'G%g' 21 40); do echo "$v pole -3.0 2.6 2.85"; echo "$v boom -1.8 2.55 2.8"; done |
  taskset -c 0-2 nice -n 19 xargs -P3 -L1 bash -c 'VILLA=$0 WALK_Y=$2 .venv/bin/python -W ignore sim/lab/filter_error.py app/data/spray_$0_h_$1_cf0.3_rep.bin $3 $4 2>'$E'/$1_$0.log | tail -1 > '$E'/$1_$0.json'
.venv/bin/python - > $E/report.txt <<'PY'
import json, glob, numpy as np
for m in ("pole", "boom"):
    R = [json.load(open(f)) for f in sorted(glob.glob(f"results/oneside/held/err/{m}_G*.json"))]; held = {v: json.load(open(glob.glob(f"results/oneside/held/{m}_{v}_*.json")[0])) for v in [r["villa"] for r in R]}
    assert all(r["sd"]["0"] == held[r["villa"]]["filtered"] for r in R), "zero error must repeat the held-out score"
    row = lambda n, A: print(f"{m:5s} {n:12s} shown {np.mean([a[0] for a in A]):.3f} luck {np.mean([a[1] for a in A]):.3f} false {np.mean([a[2] for a in A]):.3f}  n {len(A)}")
    row("no filter", [r["before"] for r in R]); [row(f"sd {s} m", [r["sd"][s] for r in R]) for s in R[0]["sd"]]; row("random bands", [held[r["villa"]]["random_filter"] for r in R])
PY
cat $E/report.txt
