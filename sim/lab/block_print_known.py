"""Level by band part (1.6-2.4, 2.4-3.2, 3.2-4.0, 4.0-4.8 GHz) at depths whose origin is KNOWN, G502 west, hollow blocks, real house against visible shell. Simulated. dB under the plain outer wall in the same band part."""
import os, sys; os.environ.update(HARD="1", VILLA="G502", SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, glob, villa as V
R = np.load("results/oneside/around/profile_hollow/G502_west.npz"); print("how the hollow blocks enter:", str(R["hollow"])[:700]); print("shell files:", sorted(os.path.basename(q) for q in glob.glob("results/oneside/around/profile_shell/*"))[:8])
def table(q, name):
    x, d, P = q["x"], q["d"], (np.abs(q["S"]) ** 2).mean(0); D = V.OUT["depth"]; ref = np.array([np.median(P[(x > 1.5) & (x < D - 1.5)][:, np.abs(d) < .15].max(1)[:, k]) for k in range(4)])
    print(name)
    for lab, p, a, b in (("garden wall copy 2.49", 2.49, 1.5, D - 1.5), ("garden wall copy 2.74", 2.74, 1.5, D - 1.5), ("garden wall copy 4.98", 4.98, 1.5, D - 1.5)) + tuple((f"{w['name']} at {w['at']:.2f}", w["at"], w["a"] + .4, w["b"] - .4) for w in V.WALLS if w.get("grp") == "in" and w["axis"] == "y" and w["z"][0] < .1):
        m = (x > a) & (x < b)
        if m.sum() < 4: continue
        c = np.median(P[m], 0); w = (d > p - .12) & (d < p + .40) if "copy" not in lab else np.abs(d - p) < .12; v = 10 * np.log10(c[w].max(0) / ref); print(f"  {lab:26s}", np.round(v, 0), "slope first to last band %.0f dB" % (v[-1] - v[0]))
table(R, "REAL house, hollow")
for f in sorted(glob.glob("results/oneside/around/profile_shell/*fair_hollow*G502_west*")) + sorted(glob.glob("results/oneside/around/profile_shell/*hollow*west*"))[:1]: table(np.load(f), "SHELL " + os.path.basename(f)); break
