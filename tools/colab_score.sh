#!/bin/bash
# Score frozen rule D on the Colab maps (data/colab), 3 cores. Usage: tools/colab_score.sh G81 ... ; table -> results/oneside/held/colab/heldout_G81_G120.txt
set -- $*; cd "$(dirname "$0")/.."; O=results/oneside/held/colab; export HARD=1 OMP_NUM_THREADS=1 PYTHONPATH=$PWD/sim:$PWD/sim/lab BANDS=3 SEED=shield THIN=deep
printf '%s\n' "$@" | taskset -c 0-2 nice -n 19 xargs -P3 -I{} bash -c 'VILLA={} .venv/bin/python -W ignore sim/lab/many_looks.py data/colab pole:2.6,boom:2.0,boom:2.55 2>'$O'/err_{}.log | tail -1 > '$O'/D_{}.json'
.venv/bin/python - "$@" <<'PY' | tee $O/heldout_G81_G120.txt
import json, sys, numpy as np
R = {}
for v in sys.argv[1:]:
    try: R[v] = json.load(open(f"results/oneside/held/colab/D_{v}.json"))
    except Exception: print("missing", v)
print("villas scored", len(R), "(simulated)")
for k, name in (("1,0", "all dots"), ("1.5,s0.2", "rule D")):
    a = np.array([r[k][:3] for r in R.values()])
    if a is None: print("no key", k); continue
    s, l, f = a.mean(0); print(f"{name:9s} shown {s:.3f} false {f:.3f}  at the mark {int(np.sum((a[:,0]>=.5)&(a[:,2]<.3)))}  empty {int(np.sum(a[:,0]==0))}")
PY
