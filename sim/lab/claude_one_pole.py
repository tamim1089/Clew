"""Claude: walls from 20 m with only what is on the buying list: one pole with one antenna at 2.3 m and one at 2.8 m, moved along the house and stopped every 5 to 40 cm. Aimed G502 scans, 1.6 to 4.4 GHz, frozen far rule (crane_far_v4). Simulated, one house, truth only scores.
The stored scan has about 35 listening places on a bar at every stop, 2.5 cm to 42 cm beside the sender. The listed antenna is 27 cm wide, so side by side they can't be that close; one above the other they can.
A pole that stops every S cm is taken from the scan by keeping, for sender and listener at different heights, the pairs whose halfway points lie S cm apart (the echo follows the halfway point; at 22 m a gap of 40 cm changes the path by under 4 mm, known to the program).
  one way = sends at 2.3 m, listens at 2.8 m    both ways = also the other way round    all heights = also both at the same height (not possible with two antennas; shown to compare)
Pass mark, written before the first run: both sides, shown at least 0.9 of the full scan's in this band (0.35 west, 0.30 street) and wrong at most 0.05 more (0.21, 0.23). Control: walls moved 1 m under 0.05.
  python sim/lab/claude_one_pole.py <west|front>"""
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
for way in ("one way", "both ways", "all heights"):
    for S in (.05, .1, .2, .4):
        k = pole(S, way); p = f"mem/raw_hollow_G502_{side}_far20_pole_single.npz"; MEM.clear(); MEM[p] = dict(z, H_hollow=H[k].astype(np.complex64), tx=z["tx"][k], rx=z["rx"][k])
        try:
            with contextlib.redirect_stdout(io.StringIO()): q = V4._load(p); q["lim"] = -32.; M = V4.lines(q, "C")
        except Exception as e: print(f"{side:5s} {way:11s} every {S * 100:3.0f} cm, {k.sum():4d} sweeps | the program fails: {type(e).__name__} {str(e)[:60]}", flush=True); continue
        s, w, _, d = R.score(q, M); print(f"{side:5s} {way:11s} every {S * 100:3.0f} cm, {k.sum():4d} sweeps, {(np.abs(gap[k]) < .15).sum():3d} close | shown {s:.2f} wrong {w:.2f} of {d:5.1f} m drawn | walls moved 1 m {R.score(q, M, 1.)[0]:.2f}, 2.5 m {R.score(q, M, 2.5)[0]:.2f}", flush=True)
