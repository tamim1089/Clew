"""Does the echo know when it is sure? Lynx's slide test, first walls, two men, sorted by margin. Mark in docs/debate/NIGHT.md (SURE-ONLY). A CEILING: true lengths. Simulated, seen houses.
  slot.sh python sim/lab/raven_sure.py maps <scan>    then    slot.sh python sim/lab/raven_sure.py score"""
import sys, os, json, glob, re; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np
D = "/tmp/claude-1000/s/314614984985/scratchpad/raven_sure"; os.makedirs(D, exist_ok=True)
if sys.argv[1] == "maps":
    f = sys.argv[2]; h, side = re.search(r"raw_hollow_(\w+?)_(front|back)_", f).groups()
    import crane_controls as C; C.plan(h)
    import crane_far_c as R; q = R.load(f)
    np.savez(f"{D}/{h}_{side}.npz", u=q["u"], v=q["v"], A=q["Az"], flip=q["flip"], deep=q["deep"], gap=q["gap"])
    json.dump([dict(at=w["at"], a=w["a"], b=w["b"], doors=w["doors"], up=bool(w["z"][0] > 3), name=w["name"]) for w in q["W"]], open(f"{D}/{h}_{side}.json", "w")); sys.exit()
S = np.arange(-1.5, 1.501, .05); OFF = np.arange(-.10, .501, .05); W = []
for p in sorted(glob.glob(f"{D}/*.npz")):
    z = np.load(p); u, v, A = z["u"], z["v"], np.maximum(z["A"], -60.); A[z["A"] < -900] = np.nan; flip = bool(z["flip"]); sign = -1. if flip else 1.
    h, side = os.path.basename(p)[:-4].split("_"); walls = json.load(open(p[:-3] + "json"))
    for w in walls:
        lane = (u > w["a"]) & (u < w["b"])
        for c, e in w["doors"]: lane &= ~((u >= c) & (u <= e))
        if lane.sum() < 3: continue
        near = np.zeros(lane.sum(), bool)
        for o in walls:
            if o["up"] == w["up"] and sign * (w["at"] - o["at"]) > .3: near |= (u[lane] > o["a"]) & (u[lane] < o["b"])
        if near.mean() > .5: continue
        W.append(dict(h=h, side=side, key=(h, w["up"], w["name"]), v=v, col=A[lane], at=w["at"], sign=sign, deep=float(z["deep"]), gap=float(z["gap"]), flip=flip, m=lane.sum() * .1))
def best(w, start, off=0.):
    at = start + w["sign"] * S; ok = (at >= w["v"][0]) & (at <= w["v"][-1])
    d = w["deep"] - at if w["flip"] else at; ok &= (np.abs(d - w["gap"]) > .25) & (np.abs(d - 2 * w["gap"]) > .25)
    cols = np.array([np.interp(at, w["v"], np.nan_to_num(c, nan=-60.)) for c in w["col"]]); L = np.where(ok, cols.mean(0), -1e9)
    i = int(L.argmax()); far = L[np.abs(S - S[i]) > .5]
    return float(S[i]), float(L[i] - far.max()) if ok.any() else -1.
def fit(starts):
    b = [best(w, s) for w, s in zip(W, starts)]
    k = max(OFF, key=lambda d: (sum(w["m"] for w, (x, _) in zip(W, b) if abs(x - d) <= .301), sum(w["m"] for w, (x, _) in zip(W, b) if abs(x - d) <= .051)))
    return b, float(k)
def merge(b):
    one = {}
    for w, (x, mg) in zip(W, b):
        if w["key"] not in one or mg > one[w["key"]][1]: one[w["key"]] = (x, mg, w["m"], w["h"])
    return list(one.values())
def curve(rows, d, level):
    """draw surest first until `level` of the wall metres are shown; (wrong share, drawn metres) or None"""
    total = sum(r[2] for r in rows); sh = wr = dr = 0.
    for x, mg, m, h in sorted(rows, key=lambda r: -r[1]):
        dr += m; sh += m * (abs(x - d) <= .201); wr += m * (abs(x - d) > .301)
        if sh >= level * total - 1e-6: return wr / dr, dr
    return None
def at_metres(rows, d, metres):
    wr = dr = 0.
    for x, mg, m, h in sorted(rows, key=lambda r: -r[1]):
        dr += m; wr += m * (abs(x - d) > .301)
        if dr >= metres - 1e-6: break
    return wr / dr
b, d = fit([w["at"] for w in W]); rows = merge(b)
rng = np.random.default_rng(1); CH = []
for n in range(100):
    st = [rng.uniform(w["v"][0] + 1.0, w["v"][-1] - 1.0) for w in W]; x, k = fit(st); CH.append((merge(x), k))
print(f"{len(rows)} first walls, {sum(r[2] for r in rows):.1f} m, common offset {d:+.2f} m; shown if all drawn {sum(r[2] for r in rows if abs(r[0] - d) <= .201) / sum(r[2] for r in rows):.2f}, wrong {sum(r[2] for r in rows if abs(r[0] - d) > .301) / sum(r[2] for r in rows):.2f}")
npass = 0
for h in ("all", "G501", "G502", "G503", "G504"):
    pick = lambda L: [r for r in L if h in ("all", r[3])]; line = f"{h}:"
    for level in (.3, .4, .5):
        c = curve(pick(rows), d, level)
        if c is None: line += f"  shown {level:.2f} not reached;"; continue
        ch = np.mean([at_metres(pick(x), k, c[1]) for x, k in CH]); line += f"  shown {level:.2f}: wrong {c[0]:.2f} of {c[1]:.1f} m drawn (chance {ch:.2f});"
        if level == .4 and h != "all": npass += c[0] <= .30
        if level == .4 and h == "all": allok = c[0] <= .20
    print(line)
c = curve(rows, d, .4)
print(f"MARK {'MET' if c and c[0] <= .20 and npass >= 3 else 'NOT MET'}: {npass} of 4 houses at 0.30 or less")
