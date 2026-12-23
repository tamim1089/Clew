"""Claude: the two-antenna pole (claude_one_pole.py), counted for each floor on its own, the way the frozen far scorer does it (crane_far_v4.score). Aimed G502 scans from 20 m, simulated, one house, truth only scores.
First line per side is the full scan over the full band: it must give the known 0.57 ground and 0.17 upstairs west, 0.48 and 0 street, or this count is not the same count.   python sim/lab/claude_pole_floors.py <west|front>"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
with contextlib.redirect_stdout(io.StringIO()): import crane_far_v4 as V4
R = V4.R; side = sys.argv[1]; MEM = {}; _load, _savez = np.load, np.savez
np.load = lambda p, *a, **k: dict(MEM[p]) if isinstance(p, str) and p in MEM else _load(p, *a, **k)
np.savez = lambda p, *a, **k: MEM.__setitem__(p, k) if isinstance(p, str) and ("late_" in p or p.startswith("mem/")) else _savez(p, *a, **k)
z = dict(_load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz")); H = z["H_hollow"] * (z["freqs"] <= 4.4e9)[None]; tx, rx = z["tx"].astype(float), z["rx"].astype(float); gap = (rx - tx)[:, 0]; up, dn = tx[:, 2] < 2.5, rx[:, 2] < 2.5
mid = (tx[:, 0] + rx[:, 0]) / 2
def pole(S, way):
    keep = np.zeros(len(H), bool)
    for a, b in {"one way": [(True, False)], "both ways": [(True, False), (False, True)], "all heights": [(True, False), (False, True), (True, True), (False, False)]}[way]:
        I = np.nonzero((up == a) & (dn == b))[0]
        for m in np.arange(mid.min(), mid.max() + 1e-6, S):
            near = I[np.abs(mid[I] - m) < .013]
            if len(near): keep[near[np.argmin(np.abs(gap[near]))]] = True
    return keep
full = z["H_hollow"]; all_ = np.ones(len(H), bool)
for name, G, k in (("full scan, full band", full, all_), ("full scan, 1.6-4.4 GHz", H, all_), ("one pole, every 5 cm", H, pole(.05, "one way")), ("one pole, every 10 cm", H, pole(.1, "one way"))):
    p = f"mem/raw_hollow_G502_{side}_far20_pole_floors.npz"; MEM.clear(); MEM[p] = dict(z, H_hollow=G[k].astype(np.complex64), tx=z["tx"][k], rx=z["rx"][k])
    with contextlib.redirect_stdout(io.StringIO()): q = V4._load(p); q["lim"] = -32.; M = V4.lines(q, "C")
    out = []
    with contextlib.redirect_stdout(io.StringIO()): tags = V4.V.floor_of(p, q, M)
    for fl, label in (("ground", "ground"), ("up", "upstairs")):   # a line counts only for the floor the program gave it
        mine = [m for m, g in zip(M, tags) if g == label]; h, t, w, d = V4.score(q, mine, (fl,)); h0 = V4.score(q, mine, (fl,), 1.)[0]; out.append(f"{fl} {h / t if t else 0:.2f} of {t * .1:.1f} m (walls moved 1 m {h0 / t if t else 0:.2f})")
    a = V4.score(q, M, ("ground", "up")); print(f"{side:5s} {name:24s} | " + " | ".join(out) + f" | both {a[0] / a[1]:.2f}, wrong {a[2] / a[3]:.2f} of {a[3] * .1:.1f} m", flush=True)
