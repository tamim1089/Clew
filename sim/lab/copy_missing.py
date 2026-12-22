"""Are the garden wall's copies in a scan at all? Expected strength of the copy at GAP over plain wall (house, garden wall, house) against what the small scan copy holds, place by place, senders and receivers at the same height. Expected = both walls endless and even: house echo x garden wall echo x a / (a + GAP), all relative to the outer wall echo. Simulated scans.
Usage: VILLA=G502 python sim/lab/copy_missing.py"""
import os, sys; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V, seams
v = os.environ["VILLA"]; Dp = V.OUT["depth"]; r = {g: abs(seams.reflection(V.HB_EPS * V.EPSF[g], V.HB_SIG[g], .2, 3.2e9)) for g in ("out", "bnd")}; dB = lambda q: 20 * np.log10(q)
print(v, "echo of the house wall %.1f dB, of the garden wall %.1f dB, garden wall %.2f m high" % (dB(r["out"]), dB(r["bnd"]), V.BOUNDARY_H))
for s in ("west", "east", "back", "front"):
    for ex, tag in ((dict(front="boom").get(s, s), "2.0/2.3"),(s + "low" if s != "front" else "pole", "low"), (s + "foot", "foot")):
        fn = f"results/oneside/around/profile/{v}_{ex}.npz"
        if not os.path.exists(fn): continue
        q = np.load(fn); S, x, d, z = q["S"], q["x"], q["d"], q["z"]; a, g = float(q["dist"]), V.GAPS[s]; L = 15. if s in ("back", "front") else Dp; o = next(w for w in V.WALLS if w["name"] == dict(front="facade").get(s, s)); ok = (x > .6) & (x < L - .6)
        for w in [w for w in o["windows"] if w[2] < 3]: ok &= ~((x > w[0] - .5) & (x < w[1] + .5))
        for w in o["doors"]: ok &= ~((x > w[0] - .5) & (x < w[1] + .5))
        if s == "front":
            for w in V.BOUNDARY["doors"]: ok &= ~((x > w[0] - .5) & (x < w[1] + .5))
        n = V.OUT["neighbours"].get(s); mix = [nm for nm, D in (("d-a", n["d"] - a), ("d-2a", n["d"] - 2 * a)) if abs(D - g) < .3] if n else []
        for i in range(len(z)):
            if z[i][0] != z[i][1] or z[i][0] > V.BOUNDARY_H - .2: continue
            p = lambda D: np.abs(S[i][:, np.abs(d - D) < .12]).sum(-1).max(1); m = dB(p(g) / p(0)); e = dB(r["out"] * r["bnd"] * a / (a + g)); m = m[ok]
            print(f"  {s:5s} height {z[i][0]:.2f} m: expected {e:.0f} dB; found: middle {np.median(m):.0f}, strongest tenth {np.percentile(m, 90):.0f}; share of {ok.sum()} plain places within 6 dB of expected {np.mean(abs(m - e) < 6):.2f}, over 20 dB too weak {np.mean(m < e - 20):.2f}" + (f"  (neighbour copy {mix} lies on top)" if mix else ""))
