#!/bin/bash
# THE FROZEN DOORWAY TEST, G502 to G505, once. WRITTEN 2026-12-22 FOR THE HANDOVER, NEVER RUN. Read docs/handover/parts/doors_and_furniture.md, section 5, first.
# Usage, from the repo root:
#   tools/colab/doors_frozen_test.sh check  <folder with the raw scans>    looks at files, marks and checksums only. Opens no score.
#   tools/colab/doors_frozen_test.sh go     <folder with the raw scans>    scores each villa once with both frozen versions, then pools.
# Raw scans: walk_A_bnd_h_<scan>_v<villa>.npz, on the Colab machine in /content/clew/data/oneside. ELEVEN scans per villa.
# There is NO plain "front" scan (the plain street scans are called pole and boom). The first starter waited for it and would never have scored.
cd "$(dirname "$0")/../.." || exit 1; MODE=$1; RAW=$2; O=results/oneside/around/things5; F=$O/frozen_solver
[ "$MODE" = check ] || [ "$MODE" = go ] || { sed -n 2,7p "$0"; exit 1; }; [ -d "$RAW" ] || { echo "no such folder: $RAW"; exit 1; }
SCANS="west westfoot westlow east eastfoot eastlow back backfoot backlow frontfoot frontlow"; VILLAS="G502 G503 G504 G505"; bad=0
(cd $F && sha256sum -c SHA256SUMS) || exit 1
for f in doors6_solve.py doors6_wall.py doors9_front.py; do cmp -s $F/$f sim/lab/$f || { echo "sim/lab/$f differs from the frozen file"; bad=1; }; done
for v in $VILLAS; do for m in $SCANS; do [ -f "$RAW/walk_A_bnd_h_${m}_v$v.npz" ] || { echo "missing: $v $m"; bad=1; }; done; done; [ $bad = 0 ] || { echo "NOT READY, nothing scored"; exit 1; }
PYTHONPATH=sim:sim/lab python3 -W ignore - "$RAW" "$VILLAS" "$SCANS" <<'P' || { echo "RAW FILES REFUSED, nothing scored"; exit 1; }
import sys, numpy as np
raw, villas, scans = sys.argv[1:4]; sys.argv = ["x"]
import scan_check as K
ok = True
for v in villas.split():
    for m in scans.split():
        try: e = K.made(np.load(f"{raw}/walk_A_bnd_h_{m}_v{v}.npz"))
        except Exception as x: e = [f"cannot be read: {x}"]
        ok &= not e; print(v, m, "ok" if not e else "REFUSED " + ", ".join(e))
sys.exit(not ok)
P
[ "$MODE" = go ] || { echo "ready. Nothing scored."; exit 0; }
ls $O/solve_G50[2-5]_{true,front}_frozen.json 2>/dev/null | grep -q . && { echo "a score exists already; the test counts once"; exit 1; }
export HARD=1 JOINT=1 OMP_NUM_THREADS=${OMP_NUM_THREADS:-3} PYTHONPATH=sim:sim/lab; unset WALLS
for v in $VILLAS; do
  VILLA=$v python3 -W ignore sim/lab/doors6_wall.py "$RAW" $O/solve_${v}_true_frozen.json || exit 1
  VILLA=$v python3 -W ignore sim/lab/doors9_front.py score "$RAW" $O/solve_${v}_front_frozen.json || exit 1
done
echo "== first version, pooled";  python3 sim/lab/doors6_pool.py $O/solve_G50[2-5]_true_frozen.json
echo "== second version, pooled"; python3 sim/lab/doors6_pool.py $O/solve_G50[2-5]_front_frozen.json
