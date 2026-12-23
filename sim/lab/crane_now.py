"""Three tests on the stored aimed G502 scans from 20 m: do two heights agree, do false lines move with height, are wall meetings brighter. Rule C through crane_far_v4, limit not touched. Simulated. Truth only scores."""
import sys, os, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
V, R = F.V, F.R; rng = np.random.default_rng(1); DOORS = "nodoor" in sys.argv
def read(p):
    with contextlib.redirect_stdout(io.StringIO()):
        q = R.load(p); return q, [(k, z) for k, z in R.lines(q, "C") if not V.unseen_depth(q, V.from_face(q, z))]
def right(q, k, z): return any(abs(z - t) <= .3 for t in R.places(q)[k])
tot = {n: np.zeros(4) for n in ("full file", "both rows agree", "partner lanes shuffled", "agree, walls moved 1.0 m")}; par = np.zeros((2, 2)); meet, other, wins = [], [], []
def add(n, q, M, shift=0.):
    P = R.places(q, shift); got = {}
    for k, z in M: got.setdefault(k, []).append(z)
    tot[n] += [sum(any(abs(t - z) <= .2 for z in got.get(k, [])) for k, m in enumerate(P) for t in m), sum(map(len, P)), sum(not any(abs(t - z) <= .3 for t in P[k]) for k, z in M), len(M)]
for side in ("west", "front"):
    f = f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz"; q, M = read(f); D = dict(np.load(f)); tz, rz = np.round(D["tx"][:, 2], 2), np.round(D["rx"][:, 2], 2); rows = []
    for h in (2.3, 2.8):
        k = (tz == np.float32(h).round(2)) & (rz == np.float32(h).round(2)); p = f"{V.V.OWN if hasattr(V, 'V') else V.OWN}/{os.path.basename(f)}"
        np.savez(p, **dict(D, H_hollow=D["H_hollow"][k], tx=D["tx"][k], rx=D["rx"][k])); rows.append(read(p)[1]); os.remove(p)
    match = lambda x, Y: any(j == x[0] and abs(z - x[1]) <= .2 for j, z in Y)
    both = [x for x in rows[0] if match(x, rows[1])]; perm = rng.permutation(len(q["u"])); fake = [x for x in rows[0] if match(x, [(perm[j], z) for j, z in rows[1]])]
    add("full file", q, M); add("both rows agree", q, both); add("partner lanes shuffled", q, fake); add("agree, walls moved 1.0 m", q, both, 1.)
    for x in rows[0]: r = int(right(q, *x)); par[r] += (match(x, rows[1]), 1)
    cross = [w for w in V.S.walls_of("G502", "front" if side == "west" else "west") + V.S.walls_of("G502", "front" if side == "west" else "west", True)] if hasattr(V, "S") else None
    cross = F.T.S.walls_of("G502", "front" if side == "west" else "west") + F.T.S.walls_of("G502", "front" if side == "west" else "west", True)
    u, A, d = q["u"], q["Az"], V.from_face(q, q["v"])
    for w in q["W"]:
        up = w["z"][0] > 3; J = [c["at"] for c in cross if (c["z"][0] > 3) == up and c["a"] - .2 <= w["at"] <= c["b"] + .2 and w["a"] - .2 <= c["at"] <= w["b"] + .2]
        level = lambda x: float(A[np.abs(u - x) <= .15][:, np.abs(d - (w["at"] + .1)) <= .25].max())
        here = [level(x) for x in J if u[0] <= x <= u[-1] and (not DOORS or not R.C.near(np.array([x]), w["doors"], 0)[0])]
        away = [level(x) for x in u[2::3] if w["a"] < x < w["b"] and not R.C.near(np.array([x]), w["doors"], 0)[0] and all(abs(x - j) >= .6 for j in J)]
        if here and away: meet += here; wins += [np.mean([(h > a) + .5 * (h == a) for a in away]) for h in here]; other += away
for n, (hit, all_, wrong, drawn) in tot.items(): print(f"{n:26s}: shown {hit / all_:.2f}, wrong {wrong / max(drawn, 1):.2f} of {drawn * .1:.1f} m")
for r, n in ((1, "right"), (0, "wrong")): print(f"{n} lines of the 2.3 m row also drawn by the 2.8 m row: {par[r, 0] / max(par[r, 1], 1):.2f} of {par[r, 1] * .1:.1f} m")
print(f"wall meetings: {len(meet)} places, median {np.median(meet):.1f} dB; other places on the same walls: {len(other)}, median {np.median(other):.1f} dB; meeting wins {np.mean(wins):.2f} of the time")
