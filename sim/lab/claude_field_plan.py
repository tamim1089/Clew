"""Claude: the field plan for walls, all at once, with only what is on the buying list. Aimed G502 scans from 20 m, 1.6 to 4.4 GHz, frozen far rule (crane_far_v4). Simulated, one house, truth only scores.
One man, one pole, sender at 2.3 m, listener at 2.8 m (claude_one_pole.py, 'one way'), stops every 5 or 10 cm along a tape. At every stop the whole pole is 10 cm rms off towards the house and 2 cm rms off along it, both unknown,
and sways 45 mm rms (period 1.5 s) during a 0.5 s sweep. Receiver noise of a 1 microwatt radio at 0.5 s a sweep is added before the lining-up (sim/line_up.py).
Pass mark, written before the first run: all 5 draws, both sides, shown and wrong each within 0.05 of the same pole held still in the exact place. Control: walls moved 1 m under 0.05; 'not lined up' must be worse.
  python sim/lab/claude_field_plan.py <west|front>"""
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
from line_up import line_up
f = z["freqs"].astype(float); C0 = 299792458.; sigma = np.sqrt(1.380649e-23 * 290 * 10**.6 / (.5 / len(f) * 1e-6 * 10**.6))
def run(G, t, r, name):
    p = f"mem/raw_hollow_G502_{side}_far20_pole_plan.npz"; MEM.clear(); MEM[p] = dict(z, H_hollow=G.astype(np.complex64), tx=t.astype(np.float32), rx=r.astype(np.float32))
    with contextlib.redirect_stdout(io.StringIO()): q = V4._load(p); q["lim"] = -32.; M = V4.lines(q, "C")
    s, w, _, d = R.score(q, M); print(f"{side:5s} {name:42s} | shown {s:.2f} wrong {w:.2f} of {d:5.1f} m drawn | walls moved 1 m {R.score(q, M, 1.)[0]:.2f}, 2.5 m {R.score(q, M, 2.5)[0]:.2f}", flush=True)
for S in (.05, .1):
    k = pole(S, "one way"); G, t, r = H[k].astype(complex), tx[k], rx[k]; band = (f <= 4.4e9)[None]; run(G, t, r, f"every {S * 100:.0f} cm, {k.sum()} stops, still and exact")
    for seed in range(1, 6):
        g = np.random.default_rng(200 + seed); n = len(G); y = g.normal(0, .1, n)[:, None] + .045 * np.sqrt(2) * np.sin(g.uniform(0, 2 * np.pi, n)[:, None] + 2 * np.pi * np.linspace(0, .5, len(f)) / 1.5)
        B = G * np.exp(4j * np.pi * f * y / C0) + (g.standard_normal(G.shape) + 1j * g.standard_normal(G.shape)) * sigma / np.sqrt(2) * band; e = g.normal(0, .02, n); t2, r2 = t.copy(), r.copy(); t2[:, 0] += e; r2[:, 0] += e
        if seed < 3: run(B, t2, r2, f"every {S * 100:.0f} cm, draw {seed}, not lined up")
        run(line_up(B, t2, r2, f, float(z["dist"]))[0], t2, r2, f"every {S * 100:.0f} cm, draw {seed}, lined up")
