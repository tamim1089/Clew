"""Doorway as an ABSOLUTE level with the front wall's echo as the ruler: piece echo / face echo, front wall loss and distance taken off. 8 m of walk, each place its own depth. Halves: the walk before and after the place, 4 m each. Simulated, seen houses.
  python sim/lab/lynx_abs_level.py <house> <row m> <scan>      then: python sim/lab/lynx_abs_level.py table"""
import sys, io, json, runpy, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
P = "/tmp/claude-1000/s/314614984985/scratchpad/lynx_abs_{}_{}.json"
T1 = dict(G501=12.2, G503=13.3)      # front wall one way, dB, 1.6 to 4.8 GHz (claude_two_walls.py, calculated)
if sys.argv[1] != "table":
    h, z, f = sys.argv[1], float(sys.argv[2]), sys.argv[3]; import crane_controls as C; C.plan(h); sys.argv = ["x", f, str(z)]
    with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path("sim/lab/crane_depth_window.py", run_name="__main__")
    s, D, u, K = g["s"], g["D"], g["u"], g["F"]; off = np.arange(-.05, .351, .03)
    def level(x, depths, c, width):      # crane_focus.level with the stretch centred at c
        k = np.flatnonzero((np.round(s.tx[:, 2], 2) == z) & (np.round(s.rx[:, 2], 2) == z) & (np.abs(s.xm - c) <= width / 2 + 1e-9))
        w = K.tukey((s.xm[k] - c) / width); y = s.a + depths[None, :]; d1 = np.sqrt((s.tx[k, 0] - x)[:, None] ** 2 + y ** 2); d2 = np.sqrt((s.rx[k, 0] - x)[:, None] ** 2 + y ** 2); cos = y / d1
        path = d1 + d2 + 2 * s.t * (np.sqrt(np.maximum(s.eps - 1 + cos ** 2, .1)) - cos); at = (path / s.dL) % s.n; i = at.astype(int); q = at - i; kk = k[:, None]
        v = (1 - q) * s.P[kk, i % s.n] + q * s.P[kk, (i + 1) % s.n]
        return np.abs((w[:, None] * v * np.exp(2j * np.pi * s.f0 * path / K.C)).sum(0)) / w.sum()
    part = dict(full=(0, 8), left=(-2, 4), right=(2, 4))
    face = {p: np.median([level(x, s.depth(0.) + np.arange(-.15, .25, .03) if s.side == "front" else np.arange(-.15, .25, .03), x + dc, wd).max() for x in u]) for p, (dc, wd) in part.items()}
    out = []
    for w in g["W"]:
        if not w["doors"]: continue
        lanes = [x for x in u if w["a"] < x < w["b"] and not D.other_wall(dict(W=g["W"]), w, x)]
        if len(lanes) < 6: continue
        Dp = s.depth(w["at"]); L = {p: {x: level(x, Dp + off, x + dc, wd).max() for x in lanes} for p, (dc, wd) in part.items()}
        items = [("plain", float(c)) for name, c, r in g["plain"] if name == w["name"]] + [(t, a) for name, a, t, r in g["views"] if name == w["name"]]
        for kind, a in items:
            b = a + .9 if kind == "plain" else next(e for c, e in w["doors"] if c == a)
            I = [x for x in lanes if a + .15 <= x <= b - .15]
            if len(I) < 3: continue
            rec = dict(house=h, z=z, wall=w["name"], x=float(a), kind=kind, D=float(Dp))
            for p in part: rec[p] = float(20 * np.log10(np.median([L[p][x] for x in I]) / face[p] + 1e-30) + 20 * np.log10((s.a + Dp) / s.a) + 2 * T1[h])
            out.append(rec)
    json.dump(out, open(P.format(h, int(z * 10)), "w")); print(h, z, len(out), "pieces, face", {p: round(float(20 * np.log10(v)), 1) for p, v in face.items()}); sys.exit()
def get(h, z): return json.load(open(P.format(h, z)))
def judge(label, test, train):
    lim = {p: np.percentile([r[p] for r in train if r["kind"] == "plain"], 10) for p in ("full", "left", "right")}
    print(f"{label}: limit {lim['full']:.1f} dB")
    for kind in ("open", "shut", "plain"):
        R = [r for r in test if r["kind"] == kind]
        print(f"   {kind:5s} {len(R):2d}: under the limit {sum(r['full'] < lim['full'] for r in R):2d} | under in both halves {sum(r['left'] < lim['left'] and r['right'] < lim['right'] for r in R):2d} | full AND both halves {sum(r['full'] < lim['full'] and r['left'] < lim['left'] and r['right'] < lim['right'] for r in R):2d}"
              + ("" if kind == "plain" else " | levels " + " ".join(f"{r['full']:.1f}" for r in R)))
A, B = get("G501", 12), get("G503", 12)
judge("ground G501, limit from G503", A, B); judge("ground G503, limit from G501", B, A)
judge("upstairs G503 4.1 m, limit from its own plain (one house only)", get("G503", 41), get("G503", 41))
for h, z in (("G501", 12), ("G503", 12), ("G503", 41)):
    R = [r for r in get(h, z) if r["kind"] == "plain"]; v = np.array([r["full"] for r in R]); w = {}
    for r in R: w.setdefault(r["wall"], []).append(r["full"])
    inside = np.sqrt(np.concatenate([(np.array(x) - np.mean(x)) ** 2 for x in w.values()]).mean()); lr = np.median([abs(r["left"] - r["right"]) for r in R])
    print(f"spread {h} {z / 10} m plain: median {np.median(v):.1f}, 10th to 90th {np.percentile(v, 10):.1f} to {np.percentile(v, 90):.1f}, rms {v.std():.1f} dB, inside one wall {inside:.1f} dB, left against right half {lr:.1f} dB | walls " + ", ".join(f"{n} {np.mean(x):.1f}" for n, x in w.items()))
    if z == 12:
        J = {(o["wall"], round(o["x"], 1)): o for o in json.load(open(f"/tmp/claude-1000/s/314614984985/scratchpad/lynx_holes_{h}.json"))}
        M = [(r["full"], J[r["wall"], round(r["x"], 1)]) for r in R if (r["wall"], round(r["x"], 1)) in J]
        print("   correlation of plain level with: " + ", ".join(f"{k} {np.corrcoef([m[0] for m in M], [float(m[1][k]) for m in M])[0, 1]:+.2f}" for k in ("win", "col", "cross", "D")))
