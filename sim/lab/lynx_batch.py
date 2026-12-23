"""Lynx, round 3. Stored aimed G502 20 m scans, wall rule frozen (crane_far_c, -32 dB). SIMULATED, one house. No ray trace, nothing written but stdout.
Kill lines, written before the run:
  P3.8.15  dropped tones: passes if losing 1 or 2 random tones moves shown and wrong by under 0.02 (3 draws, both sides), whether the
  lost tones are the same at every stop (a band hole) or drawn afresh for each reading (two units colliding); killed otherwise
  P3.10.16 floor labels, west: a mark also in the 4.5/6.0 m scan is "upstairs", else "ground". Passes if 80 % of each label sits on a wall of that floor; killed otherwise
  P3.6.14  geometry: side lobes can act only past about 45 degrees off the beam; passes (no matter) if no wall place in the walk is that far off
  P3.10.11 sum: a wall stop lasts 0.5 s, a people stop 120 s; same places serve both only if the energy gap is under 5 times (7 dB)"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings, crane_far_c as C, crane_controls as CC; warnings.filterwarnings("ignore")
MEM = {}; _load, _savez = np.load, np.savez
np.load = lambda p, *a, **k: dict(MEM[p]) if isinstance(p, str) and p in MEM else _load(p, *a, **k)
def savez(p, *a, **k):
    if isinstance(p, str) and ("late_" in p or p.startswith("mem/")): MEM[p] = k
    else: _savez(p, *a, **k)
np.savez = savez
ang = np.degrees(np.arctan((15 + .5) / 22)); print(f"P3.6.14 calculated: farthest wall place from any stop is {ang:.0f} degrees off the beam (15.5 m along, 22 m across), side lobes start near 45: {'passes, no matter' if ang < 45 else 'killed'}")
print(f"P3.10.11 calculated: 120 s against 0.5 s is {120 / .5:.0f} times, {10 * np.log10(240):.0f} dB: killed, wall stops cannot listen for people")
base = {}
for side in ("west", "front"):
    z = dict(_load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz")); H = z["H_hollow"].astype(np.complex64); got = {}
    for n, seed, fresh in [(0, 0, 0)] + [(n, s, fr) for fr in (0, 1) for n in (1, 2) for s in ((1, 2, 3) if fr == 0 else (1, 2))]:
        X = H.copy(); g = np.random.default_rng(seed)
        if fresh: X[np.arange(len(X))[:, None], g.integers(1, 400, (len(X), n))] = 0
        else: X[:, g.choice(np.arange(1, 400), n, replace=False)] = 0
        MEM.clear(); p = f"mem/raw_hollow_G502_{side}_far20_pole_lynxb.npz"; MEM[p] = dict(z, H_hollow=X)
        q = C.load(p); M = C.lines(q, "C"); got[n, seed, fresh] = C.score(q, M)[:2]
        if n == 0: base[side] = (q, M)
    for fresh, seeds, what in ((0, (1, 2, 3), "same at every stop"), (1, (1, 2), "fresh each reading")):
        for n in (1, 2):
            v = np.array([got[n, s, fresh] for s in seeds])
            print(f"P3.8.15 {side} {n} tone(s) lost, {what}: shown {v[:, 0].min():.2f} to {v[:, 0].max():.2f}, wrong {v[:, 1].min():.2f} to {v[:, 1].max():.2f} (whole band {got[0, 0, 0][0]:.2f}, {got[0, 0, 0][1]:.2f}): {'passes' if np.abs(v - got[0, 0, 0]).max() < .02 else 'killed'}", flush=True)
MEM.clear(); q, M = base["west"]; U = C.lines(C.load("results/neon/raw_hollow_G502_west_far20_drone.npz"), "C")
for name, upper in (("ground", False), ("upstairs", True)):
    mine = [(k, p) for k, p in M if any(j == k and abs(r - p) <= .2 for j, r in U) == upper]; W = C.S.walls_of("G502", "west", upper)
    ok = sum(any(w["a"] < q["u"][k] < w["b"] and abs(w["at"] - p) <= .3 for w in W) for k, p in mine)
    print(f"P3.10.16 west labelled {name}: {ok * .1:.1f} of {len(mine) * .1:.1f} m on a wall of that floor ({ok / max(len(mine), 1):.2f}): {'passes' if mine and ok / len(mine) >= .8 else 'killed'}")
