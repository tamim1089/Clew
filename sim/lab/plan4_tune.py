"""Tuning only, on villas already seen (G41 to G60): scores every setting, and lists where false lines sit relative to real walls. Simulated.
Usage: python sim/lab/plan4_tune.py G41 G42 ...     one process per villa and setting, 3 at a time"""
import os, sys, json, subprocess, itertools
from concurrent.futures import ThreadPoolExecutor
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def one(a):
    v, L, M = a; e = dict(os.environ, VILLA=v, LEN=str(L), MODE=str(M), HARD="1", OMP_NUM_THREADS="1", PYTHONPATH=f"{R}/sim:{R}/sim/lab")
    r = subprocess.run([sys.executable, "-W", "ignore", f"{R}/sim/lab/plan4.py", f"{R}/data/pc1", f"{R}/data/colab_sides"], env=e, capture_output=True, text=True)
    return a, json.loads(r.stdout.splitlines()[-1])["R"] if r.returncode == 0 else r.stderr[-200:]


VS = [v for v in sys.argv[1:] if all(os.path.exists(f"{R}/data/colab_sides/spray_{v}_h_{s}_cf0.3_rep.bin") for s in ("west", "east", "back"))]
with ThreadPoolExecutor(3) as p: out = list(p.map(one, itertools.product(VS, (1.0, 1.5, 2.0), (1, 2))))
print(len(VS), "villas; mean over villas of share shown / luck, and false share of all marks pooled")
for L, M in itertools.product((1.0, 1.5, 2.0), (1, 2)):
    rows = [r for (v, l, m), r in out if (l, m) == (L, M) and isinstance(r, dict)]; line = f"LEN {L} MODE {M} "
    for k in ("front", "back", "x_both", "west", "east", "y_both"):
        q = np.array([r[k] for r in rows if r[k][1] > 0]); line += f"| {k} {np.mean(q[:, 0] / q[:, 1]):.2f}/{np.mean(q[:, 4] / q[:, 1]):.2f} false {q[:, 2].sum() / max(q[:, 3].sum(), 1):.2f} "
    print(line)
print("failed:", [(a, r) for a, r in out if not isinstance(r, dict)][:3])
print("per villa, LEN 1.5 MODE 2:"); [print(v, {k: r[k][:4] for k in ("front", "x_both", "y_both")}) for (v, l, m), r in out if (l, m) == (1.5, 2) and isinstance(r, dict)]
