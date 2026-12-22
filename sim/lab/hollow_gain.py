"""How much stronger are echoes from inside with hollow blocks? python hollow_gain.py <scan with H and H_hollow> <side>. Simulated; read as scan_small.py and colour2.py read it."""
import os, sys; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]; import json, numpy as np, villa as V, scan_small as S
z = np.load(sys.argv[1]); side = sys.argv[2]; D = V.OUT["depth"]; L = 15. if side in ("back", "front") else D; dp = D if side in ("back", "front") else 15.; f = dict(west=lambda q: q, east=lambda q: 15 - q, back=lambda q: D - q, front=lambda q: q)[side]; ax = "y" if side in ("west", "east") else "x"
G = [(f(w["at"]), w["a"], w["b"], [d[:2] for d in w["doors"]]) for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == ax]; P = {}
for n in ("H", "H_hollow"): x, d, Z, s = S.profile(z[n], z["tx"], z["rx"], z["freqs"], float(z["dist"]), L, dp); iz = (Z[:, 0] >= 1.9) & (Z[:, 1] <= 2.4); P[n] = np.sqrt((abs(s[iz]) ** 2).mean((0, 3)))
seen = (abs(P["H"]).max(1) > 0) & (x > z["tx"][:, 0].min() + .3) & (x < z["tx"][:, 0].max() - .3); R = {"wall, nothing in front": [], "wall, one or more in front": [], "copy by the garden wall": [], "outer wall": []}; dB = lambda v: 20 * np.log10(v + 1e-30)
def at(e, i): k = abs(d - e) < .3; return [dB(P[n][i, k].max()) for n in P]
for i in np.flatnonzero(seen):
    o = at(0, i); R["outer wall"].append([*o, 0, 0]); here = sorted(t for t in G if t[1] <= x[i] <= t[2] and not any(u <= x[i] <= w for u, w in t[3])); c = V.GAPS[side] - .17
    for m, t in enumerate(here): e = at(t[0] + .14, i); R["wall, nothing in front" if m == 0 else "wall, one or more in front"].append([*e, e[0] - o[0], e[1] - o[1]])
    if not any(abs(t[0] + .14 - c) < .5 for t in here): e = at(c, i); R["copy by the garden wall"].append([*e, e[0] - o[0], e[1] - o[1]])
print("rays", z["rays"], str(z["ray_share"]), "places", int(seen.sum()), "of 0.1 or 0.2 m")
for n, r in R.items():
    if r: r = np.array(r); g, q = r[:, 1] - r[:, 0], r[:, 3] - r[:, 2]; print(f"{n:28s} {len(r):3d} places | H {np.median(r[:, 2]):6.1f}, H_hollow {np.median(r[:, 3]):6.1f} dB under the outer wall | hollow stronger by {np.median(g):+5.1f} dB ({np.percentile(g, 25):+.1f} to {np.percentile(g, 75):+.1f}), against the outer wall {np.median(q):+5.1f} ({np.percentile(q, 25):+.1f} to {np.percentile(q, 75):+.1f})")
