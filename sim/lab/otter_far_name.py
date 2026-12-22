"""Names what is left wrong after Crane's rule C (sim/lab/crane_far_c.py) on the G502 pole files. Simulated; the house file is used only to name the lines.
A wrong line = no wall of either floor within 0.30 m of it in that lane. Pieces are joined along the lane (gap of 2 lanes, depth step 0.1 m).
For each piece: its level in the 2.3 m and 2.8 m rows alone, and every simple thing in the house file that could make it."""
import sys, os, itertools; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, crane_far_c as F
S, C = F.S, F.C; T = "/tmp/claude-1000/s/314614984985/scratchpad/pair"


def pieces(M, u, q):
    P = F.places(q); wrong = sorted((k, p) for k, p in M if not any(abs(z - p) <= .3 for z in P[k])); out = []
    for k, p in wrong:
        for c in out:
            if k - c[-1][0] <= 2 and abs(p - c[-1][1]) <= .1: c.append((k, p)); break
        else: out.append([(k, p)])
    return sorted(out, key=len, reverse=True), len(wrong), len(M)


for side in ("west", "front"):
    q = F.load(f"results/neon/raw_hollow_G502_{side}_far20_pole.npz"); M = F.lines(q, "C"); u, v = q["u"], q["v"]
    import villa as V
    out, nw, nm = pieces(M, u, q); print(f"\n{side}: {nw * .1:.1f} m wrong of {nm * .1:.1f} m drawn, {len(out)} pieces; garden {q['gap']:.2f} m")
    low = [S.one(f"{T}/raw_hollow_G502_{side}_far20_pole_h{h}.npz", "G502", side)[5] for h in (23, 28) if os.path.exists(f"{T}/raw_hollow_G502_{side}_far20_pole_h{h}.npz")]
    ax = "y" if side == "west" else "x"; other = "x" if ax == "y" else "y"
    for c in out:
        ks = [k for k, _ in c]; p = float(np.median([p for _, p in c])); a, b = u[min(ks)] - .05, u[max(ks)] + .05; pk = p + .15
        lev = lambda A: float(np.median([np.max(A[k][np.abs(v - (z + .15)) <= .12]) for k, z in c]))
        names = []
        for w in V.WALLS:
            fl = "upstairs" if w["z"][0] > 3 else "ground"; lap = min(b, w["b"]) - max(a, w["a"])
            if w["axis"] == ax and abs(w["at"] - p) <= .5 and lap > -.6: names.append(f"wall {w['name']} ({fl}) at {w['at']:.2f}, lanes {w['a']:.1f}-{w['b']:.1f}, doors {[(round(x, 1), round(y, 1)) for x, y in w['doors']]}")
            if w["axis"] == other and a - .35 <= w["at"] <= b + .35 and w["a"] - .3 <= p <= w["b"] + .3:
                end = "its end" if min(abs(p - w["a"]), abs(p - w["b"])) <= .3 else "its side, seen edge on"
                names.append(f"cross wall {w['name']} ({fl}) at u {w['at']:.2f}, {end}")
        for f in V.FURNITURE:
            x0, x1, y0, y1, z0, z1 = f["box"]; d0, d1, u0, u1 = (x0, x1, y0, y1) if ax == "y" else (y0, y1, x0, x1)
            if min(b, u1) - max(a, u0) > -.2 and (abs(d0 - pk) <= .3 or abs(d0 - p) <= .3): names.append(f"{f['name']} ({f['mat']}) face at {d0:.2f}, height {z0:.1f}-{z1:.1f}")
        for n in (1, 2):
            if abs(p - n * q["gap"]) <= .45: names.append(f"garden bounce {n}x = {n * q['gap']:.2f} m")
        over = [(w["at"], w["name"]) for w in V.WALLS if w["axis"] == ax and min(b, w["b"]) - max(a, w["a"]) > 0]
        planes = over + [(0.0, "face"), (-q["gap"], "gardenwall")]
        for (d1, n1), (d2, n2), (d3, n3) in itertools.product(planes, repeat=3):
            d = d1 - d2 + d3
            if d1 > d2 < d3 and d1 <= d3 and abs((d - p + 9.37) % 18.737 - 9.37) <= .2: names.append(f"3-hit {n1} > {n2} > {n3} = {d:.2f}")
        h = " ".join(f"{lev(A):.0f}" for A in low)
        print(f"  {len(c) * .1:.1f} m: lanes {a:.1f}-{b:.1f}, depth {p:.2f} m, rows 2.3/2.8 = {h} dB\n      " + ("; ".join(dict.fromkeys(names)) or "nothing in the house file"))
    right = [(k, z) for k, z in M if any(abs(y - z) <= .3 for y in F.places(q)[k])]
    if low:
        d = np.array([np.max(low[0][k][np.abs(v - (z + .15)) <= .12]) - np.max(low[1][k][np.abs(v - (z + .15)) <= .12]) for k, z in right])
        print(f"  true-wall lines ({len(right) * .1:.1f} m): level 2.3 minus 2.8 row, 10th/median/90th = {np.percentile(d, 10):.0f} / {np.median(d):.0f} / {np.percentile(d, 90):.0f} dB; 5 dB or more in {np.mean(d >= 5):.2f} of it")
