"""Does the echo know where each inner wall stands? The true wall (doorways left out) is slid -1.5 to +1.5 m over the rule C map and the mean level along it taken. Simulated. Truth places the walls.
One common offset (depth from the scanned face) for all walls, fitted; chance = the same walls started at random depths, offset fitted the same way (200 draws).
  python sim/lab/lynx_wall_slide.py maps <scan>     saves the map (one villa a process)
  python sim/lab/lynx_wall_slide.py score"""
import sys, os, json, glob, re; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
D = os.environ.get("SLIDE_D", "/tmp/claude-1000/s/314614984985/scratchpad/lynx_slide"); os.makedirs(D, exist_ok=True)
if sys.argv[1] == "maps":
    f = sys.argv[2]; h, side = re.search(r"raw_hollow_(\w+?)_(front|back)_", f).groups()
    import crane_controls as C; C.plan(h)      # sets the villa before anything reads it
    import crane_far_c as R; q = R.load(f)
    np.savez(f"{D}/{h}_{side}.npz", u=q["u"], v=q["v"], A=q["Az"], flip=q["flip"])
    json.dump([dict(at=w["at"], a=w["a"], b=w["b"], doors=w["doors"], up=w["z"][0] > 3, name=w["name"]) for w in q["W"]], open(f"{D}/{h}_{side}.json", "w")); sys.exit()
S = np.arange(-1.5, 1.501, .05); OFF = np.arange(-.10, .501, .05); W = []
for p in sorted(glob.glob(f"{D}/*.npz")):
    z = np.load(p); u, v, A = z["u"], z["v"], np.maximum(z["A"], -60.); A[z["A"] < -900] = np.nan; sign = -1. if z["flip"] else 1.
    walls = json.load(open(p[:-3] + "json"))
    for w in walls:
        lane = (u > w["a"]) & (u < w["b"]); 
        for c, e in w["doors"]: lane &= ~((u >= c) & (u <= e))
        if lane.sum() < 3: continue
        # behind another wall: most of its lanes have a wall of the same floor nearer to the scanned face
        near = np.zeros(lane.sum(), bool)
        for o in walls:
            if o["up"] == w["up"] and sign * (w["at"] - o["at"]) > .3: near |= (u[lane] > o["a"]) & (u[lane] < o["b"])
        W.append(dict(v=v, col=A[lane], at=w["at"], sign=sign, m=lane.sum() * .1, up=w["up"], behind=near.mean() > .5, long=lane.sum() >= 30, file=os.path.basename(p)[:-4]))
def best(w, start):
    """shift (from start, in depth from the face) where the mean level is highest; None if the map holds too little there"""
    at = start + w["sign"] * S; ok = (at >= w["v"][0]) & (at <= w["v"][-1])
    cols = np.array([np.interp(at, w["v"], np.nan_to_num(c, nan=-60.)) for c in w["col"]]); L = np.where(ok, cols.mean(0), -1e9)
    return float(S[L.argmax()])
def fit(starts):
    b = np.array([best(w, s) for w, s in zip(W, starts)])
    k = max(OFF, key=lambda d: (sum(w["m"] for w, x in zip(W, b) if abs(x - d) <= .301), sum(w["m"] for w, x in zip(W, b) if abs(x - d) <= .051)))
    return b, float(k)
def share(b, d, tol, sel): m = sum(W[i]["m"] for i in sel); return sum(W[i]["m"] for i in sel if abs(b[i] - d) <= tol + 1e-3) / m if m else 0., m
b, d = fit([w["at"] for w in W])
rng = np.random.default_rng(1); R_ = []
for n in range(200):
    st = [rng.uniform(w["v"][0] + 1.0, w["v"][-1] - 1.0) for w in W]; R_.append(fit(st))
print(f"{len(W)} walls, {len(set(w['file'] for w in W))} faces, common offset {d:+.2f} m")
groups = [("all", lambda w: True), ("ground", lambda w: not w["up"]), ("upstairs", lambda w: w["up"]), ("first wall behind the face", lambda w: not w["behind"]),
          ("behind another wall", lambda w: w["behind"]), ("long, 3 m and more", lambda w: w["long"]), ("short", lambda w: not w["long"])]
for name, g in groups:
    sel = [i for i, w in enumerate(W) if g(w)]
    line = f"{name:28s} {share(b, d, 0, sel)[1]:5.1f} m: best {share(b, d, .05, sel)[0]:.0%} (chance {np.mean([share(x, k, .05, sel)[0] for x, k in R_]):.0%}), within 0.3 m {share(b, d, .3, sel)[0]:.0%} (chance {np.mean([share(x, k, .3, sel)[0] for x, k in R_]):.0%}, 95th of chance {np.percentile([share(x, k, .3, sel)[0] for x, k in R_], 95):.0%})"
    print(line)
