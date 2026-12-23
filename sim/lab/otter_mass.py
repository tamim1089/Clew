"""Otter, mass run of 23 Dec: sums on the stored aimed G502 pole scans from 20 m. Simulated. Truth only picks lanes and scores.
  P2.1.5 garden copy behind the steel gates against behind block; P1.10.14 wrong lines with the face windows' lanes masked;
  P1.10.13 score with every line shifted 0.5 m (what a 0.5 m width error does to the opposite side's lines); P2.3.13 front door; P2.4.17 walk ends.
  python sim/lab/otter_mass.py west|front"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
side = sys.argv[1]; os.environ.update(HARD="1", VILLA="G502", SIDE=side)
import numpy as np, crane_far_c as F, villa as V
S = F.S; f = f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"; q = F.load(f); u, v, A = q["u"], q["v"], np.where(np.isfinite(q["Az"]), q["Az"], -999.); gap = q["gap"]
W = q["W"]; z = np.load(f); tx = z["tx"]; along = tx[:, 0]
print(f"{side}: antennas along the wall from {along.min():.1f} to {along.max():.1f} m, map lanes {u[0]:.1f} to {u[-1]:.1f} m")
M = F.lines(q, "C"); s, w, t, d = F.score(q, M); print(f"  rule C: shown {s:.2f}, wrong {w:.2f} of {d:.1f} m")
m = F.score(q, M, .5); print(f"  [P1.10.13] same lines judged 0.5 m off: shown {m[0]:.2f}, wrong {m[1]:.2f}")
if side == "front":
    free = np.array([not any(o["a"] < x < o["b"] and abs(o["at"] + .15 - gap) <= .35 for o in W) for x in u])
    val = np.array([A[k, np.abs(v - gap) <= .12].max() for k in range(len(u))])
    gate = np.zeros(len(u), bool)
    for a, b in V.BOUNDARY["doors"]: gate |= (u > a + .2) & (u < b - .2)
    block = np.ones(len(u), bool)
    for a, b in V.BOUNDARY["doors"]: block &= (u < a - .2) | (u > b + .2)
    for n, sel in (("behind steel gate", gate & free), ("behind block", block & free)):
        print(f"  [P2.1.5] {n}: median {np.median(val[sel]):.1f} dB, over -32 in {np.mean(val[sel] > -32):.0%} of {sel.sum() * .1:.1f} m")
    win = [o for o in V.WALLS if o["name"] == "facade"][0]["windows"]
    inwin = np.zeros(len(u), bool)
    for a, b, z0, z1, _ in win: inwin |= (u > a) & (u < b)
    Mk = [(k, p) for k, p in M if not inwin[k]]
    wr = lambda L: sum(not any(abs(y - p) <= .3 for y in F.places(q)[k]) for k, p in L) * .1
    print(f"  [P1.10.14] window lanes {inwin.sum() * .1:.1f} m: wrong lines {wr(M):.1f} m of {len(M) * .1:.1f} drawn; with window lanes masked {wr(Mk):.1f} m of {len(Mk) * .1:.1f}; right lines {len(M) * .1 - wr(M):.1f} -> {len(Mk) * .1 - wr(Mk):.1f} m")
    d0 = [o for o in V.WALLS if o["name"] == "facade"][0]["doors"][0]
    Az = q["Az"]
    print(f"  [P2.3.13] front door at {d0[0]:.1f} to {d0[1]:.1f} m, steel: {[x['mat'] for x in V.FURNITURE if x['name'] == 'door_facade_0']}")
# P2.4.14: do wrong lines sit at twice a true wall's depth? compared with a shifted depth that should mean nothing
P = F.places(q); wrong = [(k, p) for k, p in M if not any(abs(y - p) <= .3 for y in P[k])]
for n, fac, add in (("at twice a wall depth", 2., 0.), ("control, twice plus 1.0 m", 2., 1.0)):
    hit = sum(any(abs(fac * (y + .15) + add - .15 - p) <= .2 for y in P[k]) for k, p in wrong)
    print(f"  [P2.4.14] wrong lines {n}: {hit * .1:.1f} of {len(wrong) * .1:.1f} m")
