"""Jiggle test: move senders and receivers by 3 or 15 mm, together or against each other (half each), along the wall, towards it and up; the level per height pair and depth part must not jump. Moving both together is the same as moving the whole villa. Simulated.
LIMIT, written before the first run: level change at most max(3 dB, 3 x the largest change by two other seeds) for 3 mm, max(6 dB, 3 x) for 15 mm, for every height pair and part whose level is above -90 dB under the outer wall echo. 15 mm turns two echoes from opposite directions by up to 115 degrees, so some fading is real.
A change that passes its limit counts as a fault only if a finer walk (0 to 15 mm) shows a step and not a slope. Control: SHORT_BOUNCES=0 at equal heights must fail.
Usage: VILLA=G503 SIDE=west X=6 RAYS=300000 python jiggle.py <out.json>"""
import os, sys, json, time; os.environ.update(HARD="1", HOLLOW="0", FAST="1", TX_PER_TRACE="0"); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk_hollow as K, around as A
side, x0, rays = os.environ["SIDE"], float(os.environ["X"]), int(os.environ["RAYS"]); K.YAW_DEG = A.YAW[side]; K.PANEL_W = 99; K.TX_PER_TRACE = 0; os.environ["VILLA"] += f"_jig{os.getpid()}"; xml, objs = K.build("A_bnd"); F = K.FREQS; w = np.hanning(len(F)); R = np.arange(0, 12, .03); Z = np.exp(2j * np.pi * np.outer(R, F) * 2 / 299792458.) / len(F)
HT = (2.0, 2.3, 2.9, 3.2); U = np.linspace(-.8, .8, 7); PART = ((-.3, .5), (.5, 2), (2, 4), (4, 7)); d = R - A.DIST
def level(dt, dr_, seed=42):
    K.SEED = seed; t = [(x0 + dt[0], -A.DIST + dt[1], z + dt[2]) for z in HT]; r = [(x0 + .025 + u + dr_[0], -A.DIST + dr_[1], z + dr_[2]) for z in HT for u in U]
    h = K.run_split(xml, objs, [(*p, "p") for p in A.to_house(side, t)], [(*p, "p") for p in A.to_house(side, r)], 8, rays)[0]; h = np.array(h).reshape(len(r), len(t), len(F)); p = np.abs((h * w) @ Z.T) ** 2; p = p.reshape(4, 7, 4, -1).mean(1)
    return np.array([[[10 * np.log10(p[i, j][(d >= a) & (d < b)].mean() + 1e-30) for a, b in PART] for i in range(4)] for j in range(4)])          # sender height, receiver height, part
t0 = time.time(); base = level((0, 0, 0), (0, 0, 0)); top = base[..., 0].max(); say = lambda n, l: print(f"{time.time() - t0:5.0f} s {n}", flush=True)
seeds = [level((0, 0, 0), (0, 0, 0), s) for s in (43, 44)]; spread = np.max([abs(s - base) for s in seeds], 0); out = dict(base=(base - top).round(1).tolist(), spread=spread.round(2).tolist(), moves={}); say("base and seeds; level under the wall echo, equal heights " + str((base - top)[range(4), range(4)].round().tolist()), 0); print("spread of seeds, middle and largest per part", np.median(spread, (0, 1)).round(2), spread.max((0, 1)).round(2))
def judge(n, l, mm):
    c = l - base; lim = np.maximum(3 if mm <= 3 else 6, 3 * spread); bad = (abs(c) > lim) & (np.maximum(base, l) - top > -90); out["moves"][n] = c.round(1).tolist(); say(f"{n}: middle {np.median(abs(c), (0, 1)).round(1)}, largest {abs(c).max((0, 1)).round(1)}, over the limit {int(bad.sum())} of {bad.size}", 0)
    for j, i, k in np.argwhere(bad)[:12]: print(f"        sender {HT[j]} receiver {HT[i]} part {PART[k]}: {base[j, i, k] - top:.0f} -> {l[j, i, k] - top:.0f} dB, limit {lim[j, i, k]:.1f}")
os.environ["SHORT_BOUNCES"] = "0"; judge("CONTROL short bounces off", level((0, 0, 0), (0, 0, 0)), 3); os.environ["SHORT_BOUNCES"] = "1"
for mm in (3, 15):
    for a, q in enumerate(("along", "towards", "up")):
        e = np.eye(3)[a] * mm / 1000; judge(f"{q} {mm} mm together", level(e, e), mm); judge(f"{q} {mm} mm against", level(-e / 2, e / 2), mm)
json.dump(out, open(sys.argv[1], "w")); print("END")
