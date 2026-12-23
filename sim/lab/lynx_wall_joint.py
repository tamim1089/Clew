"""Walls behind a wall, nearest first: per lane the strongest wall is found blind, what it brings (own width, +g, +2g, twice its depth) and everything in front of it is taken out,
then the true wall behind is slid over what is left (maps of lynx_wall_slide.py). Calculated 10 cm block delay added. Simulated; truth places the walls and names which lie behind.
  python sim/lab/lynx_wall_joint.py"""
import json, glob, warnings, numpy as np; warnings.filterwarnings("ignore")
D = "/tmp/claude-1000/s/314614984985/scratchpad/lynx_slide"; S = np.arange(-1.5, 1.501, .05); OFF = np.arange(-.10, .501, .05)
EXTRA = dict(G501=.115, G502=.126, G503=.090, G504=.140)      # one more inner block wall, there and back, metres of depth
W = []
for p in sorted(glob.glob(f"{D}/*.npz")):
    z = np.load(p); name = p.split("/")[-1][:-4]; h, side = name.split("_"); u, v = z["u"], z["v"]; A = np.where(z["A"] < -900, -60., np.maximum(z["A"], -60.))
    deep = v[-1] + .6; back = bool(z["flip"]); sign = -1. if back else 1.; d = deep - v if back else v
    g = float(np.load(f"results/neon/raw_hollow_{h}_{side}_far20_pole_back10_over.npz")["dist"]) - 20.
    first = np.zeros(len(u))
    for k in range(len(u)):
        m = np.median(A[max(k - 5, 0):k + 6], 0); m[(np.abs(d - g) <= .25) | (np.abs(d - 2 * g) <= .25) | (d < .6)] = -99; first[k] = d[m.argmax()]
    rm = {"as before": np.zeros(A.shape, bool)}
    x = d[None, :] - first[:, None]
    rm["joint"] = (x <= .35) | (np.abs(x - g) <= .15) | (np.abs(x - 2 * g) <= .15) | (np.abs(d[None, :] - 2 * first[:, None]) <= .15)
    walls = json.load(open(p[:-3] + "json"))
    # oracle (relaxed constraint): the true first wall of each lane, from the plan, at its calculated echo depth +0.2; says what removal could give at best
    true1 = {}
    for up in (False, True):
        t = np.full(len(u), np.nan)
        for o in walls:
            if o["up"] == up: l = (u > o["a"]) & (u < o["b"]); t[l] = np.fmin(t[l], (deep - o["at"] if back else o["at"]) + .2)
        x = d[None, :] - t[:, None]; true1[up] = (x <= .35) | (np.abs(x - g) <= .15) | (np.abs(x - 2 * g) <= .15) | (np.abs(d[None, :] - 2 * t[:, None]) <= .15)
    for w in walls:
        lane = (u > w["a"]) & (u < w["b"])
        for c, e in w["doors"]: lane &= ~((u >= c) & (u <= e))
        if lane.sum() < 3: continue
        near = np.zeros(lane.sum(), bool)
        for o in walls:
            if o["up"] == w["up"] and sign * (w["at"] - o["at"]) > .3: near |= (u[lane] > o["a"]) & (u[lane] < o["b"])
        if near.mean() <= .5: continue
        rm["true first wall"] = true1[w["up"]]; j = int(np.abs(d - ((deep - w["at"] if back else w["at"]) + .2)).argmin())
        W.append(dict(kept=float((~rm["joint"][lane, j]).mean()), v=v, col={k: np.where(r, np.nan, A)[lane] for k, r in rm.items()}, at=w["at"], sign=sign, m=lane.sum() * .1, up=w["up"], h=h,
                      lo=float(np.median(first[lane])) + .6, deep=deep, back=back, gone=float(np.mean(np.abs((deep - w["at"] if back else w["at"]) + .2 - first[lane]) <= .35))))
def best(w, start, how):
    at = start + w["sign"] * S; ok = (at >= w["v"][0]) & (at <= w["v"][-1]); c = w["col"][how]
    j = np.clip(np.round((at - w["v"][0]) / (w["v"][1] - w["v"][0])).astype(int), 0, len(w["v"]) - 1); val = c[:, j]
    ok &= np.isfinite(val).mean(0) >= .5; L = np.where(ok, np.nan_to_num(np.nanmean(val, 0), nan=-1e9), -1e9)
    return float(S[L.argmax()]) if ok.any() else 99.
def fit(starts, how, extra):
    b = np.array([best(w, s, how) - (EXTRA[w["h"]] if extra else 0) for w, s in zip(W, starts)])
    k = max(OFF, key=lambda o: (sum(w["m"] for w, x in zip(W, b) if abs(x - o) <= .301), sum(w["m"] for w, x in zip(W, b) if abs(x - o) <= .051)))
    return b, float(k)
def share(b, o, tol, sel): m = sum(W[i]["m"] for i in sel); return sum(W[i]["m"] for i in sel if abs(b[i] - o) <= tol + 1e-3) / m
rng = np.random.default_rng(1); starts = []
for n in range(200):
    st = [rng.uniform(min(w["lo"], w["deep"] - 1.5), w["deep"] - 1.0) for w in W]; starts.append([w["deep"] - s if w["back"] else s for w, s in zip(W, st)])
print(f"{len(W)} walls behind a wall, {sum(w['m'] for w in W):.1f} m; the taken-out 'first wall' was this very wall on {sum(w['m'] * w['gone'] for w in W) / sum(w['m'] for w in W):.0%} of their metres")
print(f"joint: the wall's own place survives the removal on {sum(w['m'] * w['kept'] for w in W) / sum(w['m'] for w in W):.0%} of metres")
for label, how, extra in (("as before (nothing taken out)", "as before", False), ("joint, nearest first", "joint", True), ("true first wall taken out", "true first wall", True)):
    b, o = fit([w["at"] for w in W], how, extra); R = [fit(s, how, extra) for s in starts]
    for name, sel in (("all behind", range(len(W))), ("ground", [i for i, w in enumerate(W) if not w["up"]]), ("upstairs", [i for i, w in enumerate(W) if w["up"]])):
        ch = [share(x, k, .3, sel) for x, k in R]
        print(f"{label:30s} {name:10s} within 0.3 m {share(b, o, .3, sel):.0%} (chance {np.mean(ch):.0%}, 95th {np.percentile(ch, 95):.0%}), best {share(b, o, .05, sel):.0%}, offset {o:+.2f}")
