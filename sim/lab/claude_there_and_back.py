"""Claude: which floor is a wall on, with only two antennas? Aimed G502 scans from 20 m, 1.6 to 4.4 GHz, frozen far rule and its own floor step (crane_far_v3.floor_of). Simulated, one house, truth only scores.
The floor step compares the same line seen at 2.3 m and at 2.8 m. One pole that sends at 2.3 and listens at 2.8 m has only the middle height, so it answers 'not known' for every line (claude_pole_floors.py).
Tried here, 'there and back': two antennas at the same height, walk along at 2.3 m, raise the pole, walk back at 2.8 m, a stop every S cm. The two would sit about 30 cm apart, side by side; the stored pairs are 2.5 to 42 cm apart
and are picked so that their halfway points lie S cm apart (at 22 m a gap of 42 cm changes the path by about 4 mm, known to the program). Coupling between the two is not in the simulation.
Errors as in claude_field_plan.py, drawn afresh for each walk's stops: 10 cm rms towards the house, 2 cm rms along it, sway 45 mm rms in a 0.5 s sweep, noise of a 1 microwatt radio, then lined up on the house front. Height errors are not in it.
Pass mark, written before the first run: each floor's share at least 0.9 of the full scan's (0.56 and 0.17 west, 0.48 and 0 street) and wrong at most 0.05 more (0.21, 0.23). Control: walls moved 1 m under 0.05, and the full scan must give those numbers.
  python sim/lab/claude_there_and_back.py <west|front>"""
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
    p = f"mem/raw_hollow_G502_{side}_far20_pole_back.npz"; MEM.clear(); MEM[p] = dict(z, H_hollow=G.astype(np.complex64), tx=t.astype(np.float32), rx=r.astype(np.float32)); out = []
    with contextlib.redirect_stdout(io.StringIO()): q = V4._load(p); q["lim"] = -32.; M = V4.lines(q, "C"); tags = V4.V.floor_of(p, q, M)
    for fl, label in (("ground", "ground"), ("up", "upstairs")):
        mine = [m for m, g in zip(M, tags) if g == label]; h, n, w, d = V4.score(q, mine, (fl,)); out.append(f"{label} {h / n:.2f} shown, {w / d if d else 0:.2f} of {d * .1:4.1f} m wrong, moved {V4.score(q, mine, (fl,), 1.)[0] / n:.2f}")
    a = V4.score(q, M, ("ground", "up")); print(f"{side:5s} {name:40s} | " + " | ".join(out) + f" | both {a[0] / a[1]:.2f}, {a[2] / a[3]:.2f} of {a[3] * .1:4.1f} m wrong | floor not known {sum(g not in ('ground', 'upstairs') for g in tags) / max(len(tags), 1):.2f}", flush=True)
def back(S):
    keep = np.zeros(len(H), bool)
    for low in (True, False):
        I = np.nonzero((up == low) & (dn == low))[0]
        for m in np.arange(mid.min(), mid.max() + 1e-6, S):
            near = I[np.abs(mid[I] - m) < .013]
            if len(near): keep[near[np.argmax(np.abs(gap[near]))]] = True
    return keep
run(H, tx, rx, "full scan, control")
band = (f <= 4.4e9)[None]
for S in (.05, .1, .2):
    k = back(S); G, t, r = H[k].astype(complex), tx[k], rx[k]; run(G, t, r, f"every {S * 100:.0f} cm, {k.sum()} stops, still and exact")
    for seed in range(1, 6) if S < .15 else ():
        g = np.random.default_rng(300 + seed); n = len(G); y = g.normal(0, .1, n)[:, None] + .045 * np.sqrt(2) * np.sin(g.uniform(0, 2 * np.pi, n)[:, None] + 2 * np.pi * np.linspace(0, .5, len(f)) / 1.5)
        B = G * np.exp(4j * np.pi * f * y / C0) + (g.standard_normal(G.shape) + 1j * g.standard_normal(G.shape)) * sigma / np.sqrt(2) * band; e = g.normal(0, .02, n); t2, r2 = t.copy(), r.copy(); t2[:, 0] += e; r2[:, 0] += e
        run(line_up(B, t2, r2, f, float(z["dist"]))[0], t2, r2, f"every {S * 100:.0f} cm, draw {seed}, lined up")
