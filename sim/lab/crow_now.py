"""Crow: three controls on the aimed G502 20 m scans with the frozen crane_far_v4 rule. Simulated, one house. Truth only scores.
P10.3.8 tones shuffled per sweep (copies in RAM), P10.3.2 other houses' walls, P10.3.12 habit guess from G509-G540."""
import sys, os, importlib, tempfile, shutil; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, collections
import crane_far_v4 as V4, crane_controls as C, villa
V, T, R = V4.V, V4.T, V4.R
files = [f"results/neon/raw_hollow_G502_{s}_far20_pole_aim.npz" for s in ("west", "front")]
both = ("ground", "up")
def walls(h, side):
    axis = "x" if side == "front" else "y"
    os.environ.update(VILLA=h); importlib.reload(villa)
    return [w for w in C.plan(h) if w["axis"] == axis] + [w for w in villa.WALLS if w.get("grp") == "in" and w["z"][0] > 3 and w["axis"] == axis]
def tot(rows):
    a = np.sum(rows, 0); return f"shown {a[0] / max(a[1], 1):.2f} of {a[1] * .1:.1f} m, wrong {a[2] / a[3] if a[3] else 0:.2f} of {a[3] * .1:.1f} m"

got = []
for f in files:
    q, M = V.face(f); got.append((q, M))
own = [V.score(q, M, both) for q, M in got]; print("RULE   ", tot(own), flush=True)

if sys.argv[1] == "shuffle":
    for seed in (1, 2):
        d = tempfile.mkdtemp(dir="/dev/shm"); rng = np.random.default_rng(seed); gated, open_ = [], []
        try:
            for f in files:
                z = dict(np.load(f)); H = z["H_hollow"]
                z["H_hollow"] = np.array([row[rng.permutation(H.shape[1])] for row in H], H.dtype)
                p = os.path.join(d, os.path.basename(f)); np.savez(p, **z)
                q, M = T.face(p); heard = V.heard(p)[0]
                open_.append(V.score(q, M, both)); gated.append(V.score(q, M if heard else [], both)); os.remove(p)
        finally: shutil.rmtree(d, True)
        print(f"SHUFFLE seed {seed}: gate off {tot(open_)} | gate on {tot(gated)}", flush=True)
else:
    for h in ("G501", "G503", "G504", "G505"):
        rows = []
        for q, M in got:
            W = walls(h, q["side"]); rows.append(V.score(dict(q, W=W), M, both))
        print(f"OTHER {h}", tot(rows), flush=True)
    rows, draws = [], []
    for q, M in got:
        u = q["u"]; hist = collections.Counter()
        for n in range(509, 541):
            for w in walls(f"G{n}", q["side"]):
                for k in np.nonzero((u > w["a"]) & (u < w["b"]))[0]: hist[int(k), round(round(w["at"] / .2) * .2, 1)] += 1
        picks = []
        for (k, p), _ in sorted(hist.items(), key=lambda x: (-x[1], x[0])):
            if len(picks) >= len(M): break
            if not any(k == a and abs(p - b) <= .3 for a, b in picks): picks.append((k, p))
        rows.append(V.score(q, picks, both))
        keys = sorted(hist); w_ = np.array([hist[x] for x in keys], float); w_ /= w_.sum(); g = np.random.default_rng(len(rows))
        draws.append([V.score(q, [keys[i] for i in g.choice(len(keys), len(M), replace=False, p=w_)], both) for _ in range(300)])
    print("HABIT commonest places ", tot(rows), flush=True)
    a = np.sum(draws, 0); sh = a[:, 0] / a[:, 1]
    print(f"HABIT 300 draws by how common: shown {sh.mean():.2f} (95 % under {np.quantile(sh, .95):.2f}), wrong {(a[:, 2] / a[:, 3]).mean():.2f}", flush=True)
