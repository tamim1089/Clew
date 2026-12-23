"""The slide test (lynx_wall_slide.py) on the UPPER floor walls, one antenna height at a time, against the stored over scan of the same side. 0.45 m of walk, antenna place exact. Simulated.
First walls and walls behind a wall apart, chance beside (random starts, offset fitted the same way). Maps and walls of G501-G504 must be in scratchpad/lynx_slide (lynx_wall_slide.py maps).
  python sim/lab/lynx_height_slide.py <new scan> [more]     also prints the files pooled"""
import sys, re, os, json; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
D = "/tmp/claude-1000/s/314614984985/scratchpad/lynx_slide"; S = np.arange(-1.5, 1.501, .05); OFF = np.arange(-.10, .501, .05)

def maps(f, h, side):
    """[(row label, map)] of one scan: every height row apart; the over scan's two rows added in power"""
    import crane_controls as C; C.plan(h)
    import crane_focus as K
    s = K.Scan(f); old = np.load(f"{D}/{h}_{side}.npz"); u, v, flip = old["u"], old["v"], bool(old["flip"]); d = s.deep - v if flip else v; face = np.arange(-.15, .25, .03); out = []
    for z in s.rows:
        P = np.array([s.level(z, x, d, Ls=(.45,))[:, 0] ** 2 for x in u]); F = np.array([s.level(z, x, face, Ls=(.45,)).max() ** 2 for x in u])
        out.append((z, P, F))
    if "_over" in f: out = [("over " + "+".join(f"{z:.1f}" for z in s.rows), sum(o[1] for o in out), sum(o[2] for o in out))]
    return u, v, flip, [(z if isinstance(z, str) else f"{z:.1f} m alone", 10 * np.log10(P / (F[:, None] + 1e-30) + 1e-30)) for z, P, F in out]

def walls(u, v, flip, A, h, side):
    W = []; sign = -1. if flip else 1.; all_ = json.load(open(f"{D}/{h}_{side}.json")); A = np.maximum(A, -60.)
    for w in all_:
        if not w["up"]: continue
        lane = (u > w["a"]) & (u < w["b"])
        for c, e in w["doors"]: lane &= ~((u >= c) & (u <= e))
        if lane.sum() < 3: continue
        near = np.zeros(lane.sum(), bool)
        for o in all_:
            if o["up"] and sign * (w["at"] - o["at"]) > .3: near |= (u[lane] > o["a"]) & (u[lane] < o["b"])
        W.append(dict(v=v, col=A[lane], at=w["at"], sign=sign, m=lane.sum() * .1, behind=near.mean() > .5))
    return W

def best(w, start):
    at = start + w["sign"] * S; ok = (at >= w["v"][0]) & (at <= w["v"][-1]); j = np.clip(np.round((at - w["v"][0]) / (w["v"][1] - w["v"][0])).astype(int), 0, len(w["v"]) - 1)
    return float(S[np.where(ok, w["col"][:, j].mean(0), -1e9).argmax()])
def fit(W, starts):
    b = np.array([best(w, s) for w, s in zip(W, starts)])
    return b, float(max(OFF, key=lambda d: (sum(w["m"] for w, x in zip(W, b) if abs(x - d) <= .301), sum(w["m"] for w, x in zip(W, b) if abs(x - d) <= .051))))
def report(label, W):
    rng = np.random.default_rng(1); R = [fit(W, [rng.uniform(w["v"][0] + 1., w["v"][-1] - 1.) for w in W]) for n in range(200)]; b, d = fit(W, [w["at"] for w in W]); line = []
    for name, beh in (("first", False), ("behind", True)):
        sel = [i for i, w in enumerate(W) if w["behind"] == beh]; m = sum(W[i]["m"] for i in sel)
        if not sel: line.append(f"{name}: no wall"); continue
        sh = lambda b, d: sum(W[i]["m"] for i in sel if abs(b[i] - d) <= .301) / m; ch = [sh(*r) for r in R]
        line.append(f"{name} {len(sel)} walls {m:4.1f} m: {sh(b, d):4.0%} (chance {np.mean(ch):.0%}, 95th {np.percentile(ch, 95):.0%})")
    print(f"  {label:16s} offset {d:+.2f} | " + " | ".join(line), flush=True)

pool = {}
for f in sys.argv[1:]:
    h, side = re.search(r"raw_hollow_(\w+?)_(front|back)_", f).groups()
    over = f"results/neon/raw_hollow_{h}_{side}_far20_pole_back10_over.npz"; print(f"{h} {side}: {os.path.basename(f)}")
    for g in (over, f):
        u, v, flip, M = maps(g, h, side)
        for label, A in M:
            W = walls(u, v, flip, A, h, side); key = "over" if label.startswith("over") else label; pool.setdefault(key, {})[h, side] = W; report(label, W)
if len(sys.argv) > 2:
    print("POOLED (each scan against the over scan of the same sides)")
    for key, got in pool.items():
        if key == "over": continue
        report(f"{key}", sum(got.values(), [])); report(f"over, same sides", sum((pool['over'][k] for k in got), []))
