"""What stands where a depth without an inner wall still looks like a wall? Uses the places saved by wall_ceiling_band.py (BAND=0123), plain outer wall, G501 and G502 (building villas). For every thing in the plan: how often a place near it is false, against the average place. Second part: three ways of ranking the same peaks. Simulated.
Usage: VILLA=G501 python sim/lab/wall_false_spots.py"""
import os, pickle, numpy as np, villa as V
v = os.environ["VILLA"]; W, C = pickle.load(open(f"/tmp/claude-1000/s/314614984985/scratchpad/wcb_{v}_0123.pkl", "rb")); Dp = V.OUT["depth"]; dO = .2 * (np.sqrt(V.HB_EPS * V.EPSF["out"]) - 1); FL = -70.
C = [t for t in C if t[3] == "plain" and t[5]]; W = [t for t in W if t[3] == "plain" and t[5]]; X = {s: np.load(f"results/oneside/around/profile/{v}_{s}.npz")["x"] for s in ("west", "east", "back")}
over = lambda t: t[4] - max(t[5][0], FL) if t[4] >= max(t[5][1], FL) else -99.
c, w = np.array([over(t) for t in C]), np.array([over(t) for t in W]); T = np.quantile(c, .99); bad = c > max(T, 0); o = np.array([t[2] for t in W])
def near(t, m=.35):
    s, D, u = t[0], float(t[1]), X[t[0]][t[6]]; q = D - dO; g, a = V.GAPS[s], V.DISTS[s]; nb = V.OUT["neighbours"].get(s); hit = set()
    P = dict(west=(q, u), east=(15. - q, u), back=(u, Dp - q))[s]; L = 15. if s == "back" else Dp; k = 0 if s != "back" else 1      # k: axis that runs into the house
    for f in V.FURNITURE:
        b = f["box"]
        if b[4] > 3: continue
        lo, hi = (b[0], b[2]), (b[1], b[3])
        if lo[1 - k] - .3 < P[1 - k] < hi[1 - k] + .3 and lo[k] - m < P[k] < hi[k] + m: hit.add("furniture over 1.5 m" if b[5] > 1.5 else "furniture lower")
    S = V.STAIRS; ys = (S["y0"], S["y0"] + S["n"] * S["run"])
    if S["x"][0] - m < P[0] < S["x"][1] + m and ys[0] - m < P[1] < ys[1] + m: hit.add("stairs")
    if min(u, L - u) < 1.2: hit.add("next to a house corner")
    for w_ in V.WALLS:
        if w_["z"][0] > .1 or w_.get("grp") != "in": continue
        along = w_["axis"] != ("x" if s == "back" else "y")
        if along and abs(w_["at"] - u) < .5 and w_["a"] - .3 < P[k] < w_["b"] + .3: hit.add("wall seen end on")
        if not along and w_["a"] - .6 < u < w_["b"] + .6 and not w_["a"] < u < w_["b"] and abs(w_["at"] - P[k]) < m: hit.add("end of a wall, up to 0.6 m beside")
        if not along and any(d[0] - .2 < u < d[1] + .2 for d in w_["doors"]) and abs(w_["at"] - P[k]) < m: hit.add("doorway")
        if not along and w_["a"] < u < w_["b"] and .4 < P[k] * (1 if s == "west" else -1) - w_["at"] * (1 if s == "west" else -1) < 1.2: hit.add("0.4 to 1.2 m behind a wall")
    if any(abs(D - z) < .25 for z in (g, 2 * g - a, 2 * g)): hit.add("garden wall copy")
    if nb and any(abs(D - z) < .25 for z in (nb["d"], nb["d"] - a, 2 * nb["d"] - a)): hit.add("neighbour copy")
    if abs(q - (15. if s != "back" else Dp)) < .5: hit.add("far outer wall")
    return hit or {"nothing in the plan"}
N = [near(t) for t in C]; print(f"{v}: {len(C)} places without a wall, 1 % limit T {T:.1f} dB over the middle, {bad.sum()} false")
for k in sorted({x for n in N for x in n}, key=lambda k: -np.mean(bad[[k in n for n in N]])): m = np.array([k in n for n in N]); print(f"  {k:36s} {m.mean():5.2f} of the places, {np.mean(m[bad]):5.2f} of the false ones, {np.mean(bad[m]) / bad.mean():5.1f} times the average")
j = np.argsort(-c); seen = []; print("  strongest false places:")
for i in j:
    t = C[i]; u = X[t[0]][t[6]]
    if any(s == t[0] and abs(u - a) < .6 and abs(float(t[1]) - b) < .5 for s, a, b in seen): continue
    seen.append((t[0], u, float(t[1]))); print(f"    {t[0]:5s} {u:5.1f} m along, {float(t[1]):4.1f} m deep, level {t[4]:6.1f} dB, {c[i]:5.1f} over the middle: {', '.join(sorted(N[i]))}")
    if len(seen) == 14: break
print("  share of wall places shown at 0.3 % / 1 % false (all | first walls):")
lvc, lvw = np.array([t[4] for t in C]), np.array([t[4] for t in W]); dc = np.array([float(t[1]) for t in C]); dw = np.array([next((float(a) for a in [0]), 0) for t in W])
for nm, a, b in (("over the middle, floor -70", c, w), ("level alone", lvc, lvw), ("both, sum", c + lvc, w + lvw)):
    print(f"    {nm:28s}" + "   ".join(f"{np.mean(b > np.quantile(a, 1 - q)):.2f} | {np.mean(b[o == 0] > np.quantile(a, 1 - q)):.2f}" for q in (.003, .01)))
