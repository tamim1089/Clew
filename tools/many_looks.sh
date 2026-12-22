#!/bin/bash
# tools/many_looks.sh <looks> <villas...>   scores every rule setting on PC 1's maps, 3 cores, and prints the average table
cd "$(dirname "$0")/.."; L=$1; shift; O=results/oneside/held/looks; mkdir -p $O; export HARD=1 OMP_NUM_THREADS=1 PYTHONPATH=$PWD/sim:$PWD/sim/lab L O; N=$(echo $L | tr ":," "__")_b${BANDS:-1}${SEED:+_shield}${THIN:+_$THIN}
printf '%s\n' "$@" | N=$N taskset -c 0-2 nice -n 19 xargs -P3 -I{} bash -c 'VILLA={} .venv/bin/python -W ignore sim/lab/many_looks.py data/pc1 $L 2>$O/err_{}.log | tail -1 > $O/${N}_{}.json'
N=$N .venv/bin/python - "$@" <<'PY'
import json, os, sys, numpy as np
R = []
for v in sys.argv[1:]:
    try: R.append(json.load(open(f"results/oneside/held/looks/{os.environ['N']}_{v}.json")))
    except Exception as e: print("missing", v)
ks = [k for k in R[0] if "," in k and k[0].isdigit()]; print(R[0]["looks"], "villas", len(R))
for k in ks:
    a = np.array([r[k][:3] for r in R]); s, l, f = a.mean(0); p = 1 - f; print(f"  K,LEN {k:6s} shown {s:.3f} luck {l:.3f} false {f:.3f}  F {2*(s)*p/(s+p+1e-9):.3f}  reach 50/30: {int(np.sum((a[:,0]>=.5)&(a[:,2]<.3)))}  empty {sum(r[k][3]==0 for r in R)}" + (f"  | misplaced under 35 cm {np.mean([r['split'][k][0] for r in R]):.3f} invented {np.mean([r['split'][k][1] for r in R]):.3f}" if k in R[0].get("split", {}) else ""))
PY
