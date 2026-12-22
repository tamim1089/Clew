"""Where does the far outer wall seem to be, against the near one? Its true place is known from outside (house width), so the difference is the house's own delay. Simulated. Run: ... crane_delay.py G502 G503"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, neon_hood_reconstruct as H
a, b = "ds = np.arange(0.45, L_depth - 0.55, DG)", "ds = np.arange(-0.21, 16.2, DG)"
src = F.src.replace("ds = np.arange(-0.21, L_depth - 0.55, DG)", b); assert b in src
ns = dict(H.__dict__); exec(src, ns)
for villa in sys.argv[1:]:
    for s in ("west", "east"):
        _, x, d, M, _ = ns["focus_side_fullband"](f"results/neon/raw_hollow_{villa}_{s}_d100_noext_fb40.npz", villa, s)
        near = (d >= -.15) & (d <= .25); far = (d >= 14.3) & (d <= 15.8); M = M[np.isfinite(M).all(1)]
        pn = d[near][np.argmax(M[:, near], 1)]; pf = d[far][np.argmax(M[:, far], 1)]; lv = M[:, far].max(1); good = lv >= np.median(lv)
        print(f"{villa} {s}: near wall seen at {np.median(pn):+.2f} m, far wall at {np.median(pf[good]):.2f} m (25 to 75 %: {np.percentile(pf[good],25):.2f} to {np.percentile(pf[good],75):.2f}), far minus near {np.median(pf[good]) - np.median(pn):.2f} m", flush=True)
