"""Crow: two sides must agree on the distance before a mark is called a person. Simulated, G501 saved records only; pair field deleted on load."""
import sys, json, glob, numpy as np
sys.path.insert(0, "sim/lab"); import people_v3_decide as DE
STOPS = np.load("results/oneside/around/people/v4/s3/cover_G501_0.npz")["stops"]; SIDE = STOPS[:, 0].astype(int); NAMES = ("front", "back", "west", "east")
R = []
for f in sorted(glob.glob("results/oneside/around/people/v4/s3/echo/own_G501_*.jsonl")):
    for l in open(f): r = json.loads(l); r.pop("pairs", None); R.append(r)
d = lambda a, b: float(np.hypot(a[0] - b[0], a[1] - b[1])); grid = np.arange(-.9, .91, .02)
M = []; bodies = []
for r in R:
    ok = [y for y, (m, i) in enumerate(zip(r["found"], r["info"])) if DE.W[0] + float(np.dot(DE.W[1:], DE.feat(m, dict(i, **r["full"][y]), "G501")[1])) >= DE.KCUT]
    who, used = {}, set()
    for q, x, y in sorted((d(p, r["found"][y]), x, y) for x, p in enumerate(r["people"]) for y in ok):
        if q <= 1 and x not in used and y not in who: used.add(x); who[y] = (x, q)
    for y in ok:
        own = np.array(r["info"][y]["own"], float); lead = r["full"][y].get("lead") or {}; off = {s: [] for s in range(4)}
        for k, v in lead.items():
            if not v: continue
            i = int(k); power = np.maximum(v[1], v[2]); off[SIDE[i]].append((float(grid[int(np.argmax(power))]), min(own[i], 100.0)))
        heard = [s for s in range(4) if any(own[i] >= 12 for i in np.flatnonzero(SIDE == s))]
        mid = {}
        for s, q in off.items():
            if not q: continue
            q = np.array(sorted(q)); c = np.cumsum(q[:, 1]); mid[s] = float(q[np.searchsorted(c, c[-1] / 2), 0])
        kind = "true" if y in who else ("cat" if d(r["cat"], r["found"][y]) <= 1 else "false")
        M.append(dict(kind=kind, post=r["post"][who[y][0]] if y in who else None, err=who[y][1] if y in who else None, heard=heard, mid=mid))
    for x, p in enumerate(r["people"]): bodies.append(r["post"][x])
true = [m for m in M if m["kind"] == "true"]; false = [m for m in M if m["kind"] == "false"]; houses = len(R) / 2
err = np.array([m["err"] for m in true]); tol = float(np.quantile(err, .9))
print(f"floors {len(R)}, houses {houses:.0f}, true marks {len(true)}, false {len(false)} ({len(false) / houses:.2f} per house); true position error middle {np.median(err):.2f} m, 9 in 10 under {tol:.2f} m")
def show(name, rule):
    ft = sum(rule(m) for m in false); out = []
    for p in ("standing", "sitting", "lying"):
        a = [m for m in true if m["post"] == p]; out.append(f"{p} {sum(rule(m) for m in a)} of {len(a)} found ({bodies.count(p)} present)")
    lost = 1 - sum(rule(m) for m in true) / len(true)
    print(f"{name:52s} false person {ft:2d} = {ft / houses:.2f}/house | {'; '.join(out)} | true lost from 'person' {lost:.2f}")
show("today: every mark is a person", lambda m: True)
show("two sides hear it (no distance test)", lambda m: len(m["heard"]) >= 2)
for t in (tol, 0.2, 0.3, 0.5):
    show(f"two sides agree on distance within {t:.2f} m", lambda m, t=t: sum(abs(v) <= t for v in m["mid"].values()) >= 2)
opp = lambda m, t: any(a in m["mid"] and b in m["mid"] and abs(m["mid"][a]) <= t and abs(m["mid"][b]) <= t for a, b in ((0, 1), (2, 3)))
show(f"two OPPOSITE sides agree within {tol:.2f} m", lambda m: opp(m, tol))
for k, L in (("true", true), ("false", false)): print(k, "marks by number of sides that hear them 0..4:", np.bincount([len(m["heard"]) for m in L], minlength=5).tolist())
