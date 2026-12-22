"""Wolf: what are the 'person' marks where nothing stands? Saved marks, simulated (no fan or curtain in these runs; cat and a still shoe only)."""
import sys, io, os, contextlib, importlib, numpy as np
sys.path[:0] = ["sim", "sim/lab"]
with contextlib.redirect_stdout(io.StringIO()): import people_owl_ghost as G
rng = np.random.default_rng(1); grid = np.arange(-.9, .91, .02)
def sides(villa): return np.load(f"results/oneside/around/people/v4/s3/cover_{villa}_0.npz")["stops"][:, 0].astype(int)   # 0 front, 1 back, 2 west, 3 east
def two(i, villa):
    """Crow's rule: two opposite sides each place the echo within 0.29 m of the mark's distance."""
    S = sides(villa); own = np.array(i["own"], float); off = {}
    for k, v in (i.get("lead") or {}).items():
        if v: off.setdefault(int(S[int(k)]), []).append((float(grid[int(np.argmax(np.maximum(v[1], v[2])))]), min(own[int(k)], 100.)))
    mid = {}
    for s, q in off.items():
        q = np.array(sorted(q)); c = np.cumsum(q[:, 1]); mid[s] = abs(float(q[np.searchsorted(c, c[-1] / 2), 0])) <= .29
    return bool((mid.get(0) and mid.get(1)) or (mid.get(2) and mid.get(3)))
F = []; T = [0, 0]; chance = []
for name, pat in G.SETS:
    for r in G.recs(pat):
        os.environ.update(VILLA=r["villa"], HARD="1"); import villa as V; importlib.reload(V)
        W = [w for w in V.WALLS if (w["z"][0] > 2) == bool(r["floor"])]
        M = []
        for y, (m, i) in enumerate(zip(r["found"], r["info"])):
            if m[2] + r.get("low", 6) <= 6 - 1e-9: continue
            ii = dict(i, **r["full"][y]) if "full" in r else i
            if G.DE.W[0] + float(np.dot(G.DE.W[1:], G.DE.feat(m, ii, r["villa"])[1])) >= G.DE.KCUT: M.append((m, ii))
        P = r["people"]; um, up = set(), set()
        for q, x, y in sorted((np.hypot(p[0] - m[0], p[1] - m[1]), x, y) for x, p in enumerate(P) for y, (m, _) in enumerate(M)):
            if q <= 1 and x not in up and y not in um: up.add(x); um.add(y)
        def mirrors(xy):
            for p in P:
                for w in W:
                    k = 1 if w["axis"] == "x" else 0; q = list(p); q[k] = 2 * w["at"] - q[k]
                    if np.hypot(q[0] - xy[0], q[1] - xy[1]) <= .75: return True
            return False
        for y, (m, i) in enumerate(M):
            if y in um: T[0] += 1; T[1] += two(i, r["villa"]); continue
            if np.hypot(m[0] - r["cat"][0], m[1] - r["cat"][1]) <= 1: continue
            near = min(np.hypot(p[0] - m[0], p[1] - m[1]) for p in P)
            same = any(abs(i["rate"] - M[z][1]["rate"]) < .014 for z in um)
            F.append(dict(set=name, near=near, over=m[2], same=same, mirror=mirrors(m), two=two(i, r["villa"]), person=any(x not in up and np.hypot(p[0] - m[0], p[1] - m[1]) <= 2 for x, p in enumerate(P)), dup=near <= 1))
            chance.append(np.mean([mirrors(rng.uniform((0, 0), (15, 11))) for _ in range(200)]))
n = len(F); print("false 'person' marks", n)
kinds = {}
for f in F:
    k = "second mark within 1 m of a person already marked" if f["dup"] else "satellite 1 to 2.5 m from a person" if f["near"] <= 2.5 else "mirror spot of a person in a wall line, over 2.5 m away" if f["mirror"] else "none of these"
    kinds.setdefault(k, []).append(f)
for k, v in kinds.items(): print(f"  {k}: {len(v)} | same breathing rate as a found person {sum(f['same'] for f in v)} | kept by the two-opposite-sides rule {sum(f['two'] for f in v)}")
print(f"mirror test hits {sum(f['mirror'] for f in F)}/{n}; a random point passes it {100 * np.mean(chance):.0f} % of the time, so it says little")
print(f"two-opposite-sides rule: false marks {n} -> {sum(f['two'] for f in F)}, true person marks {T[0]} -> {T[1]}")
