"""Raven: sanity check for raven_geom.py. Replace the traced garden by one made of the model's own parts (random strengths). The fit must remove it."""
import os, sys, tempfile
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, raven_geom as RG, raven_fitted as R
T = tempfile.mkdtemp(); real = R.D
for s in ("west", "east"):
    for k in ("none", "noext"):
        a = np.load(real % (s, k)); d = {n: a[n] for n in a.files}
        if k == "none":
            b = np.load(real % (s, "noext")); g, n = R.GN[s]; y = RG.echo(a, g, False) + .5j * RG.echo(a, n, True)
            y *= np.sqrt(np.sum(np.abs(a["H_hollow"] - b["H_hollow"]) ** 2) / np.sum(np.abs(y) ** 2)); d["H_hollow"] = b["H_hollow"] + y
        np.savez(f"{T}/{s}_{k}.npz", **d)
class P:
    def __mod__(self, sk): return f"{T}/{sk[0]}_{sk[1]}.npz"
R.D = P()
for s in ("west", "east"):
    RG.run(s, "small"); print(f"check {s}: own-template garden removed {RG.INFO['small'][s][0]:.1f} dB")
