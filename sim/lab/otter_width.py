"""Otter, P2.5.19: are mirrored-yard peaks as sharp in depth as real walls? G502 east, 1 m, simulated. Walls from the scan without yard, copies from (with yard minus without)."""
import os, sys, tempfile
os.environ.update(HARD="1", VILLA="G502", SIDE="east"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V, neon_hood_reconstruct as H
D = "results/neon/raw_hollow_G502_east_d100_%s_fb40.npz"; T = tempfile.mkdtemp()
a, b = np.load(D % "none"), np.load(D % "noext")
def focus(h):
    q = {n: b[n] for n in b.files}; q["H_hollow"] = h; p = f"{T}/raw_hollow_G502_east_w.npz"; np.savez(p, **q); _, x, d, M, _ = H.focus_side_fullband(p, "G502", "east"); os.remove(p); return x, d, np.asarray(M, float)
x, d, Mw = focus(b["H_hollow"]); _, _, My = focus(a["H_hollow"].astype(complex) - b["H_hollow"])
dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.)) - 1)
def widths(M, at):
    w, off = [], []
    for c in M:
        k = np.flatnonzero(np.abs(d - at) <= .2); j = k[np.argmax(c[k])]; lo = hi = j
        if j in (k[0], k[-1]): continue
        while lo > 0 and c[lo - 1] > c[j] - 6: lo -= 1
        while hi < len(c) - 1 and c[hi + 1] > c[j] - 6: hi += 1
        w.append((hi - lo) * (d[1] - d[0])); off.append(d[j] - at)
    return np.median(w), np.std(off), len(w)
print("map range dB", np.nanmin(Mw), np.nanmax(Mw))
for wl in [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == "y"]:
    at = 15. - wl["at"]; s = (x > wl["a"]) & (x < wl["b"]); W = widths(Mw[s], at); print("wall %-12s at %.2f m: width %.2f m, depth scatter %.2f m, %d places" % (wl["name"], at, *W))
for at in (2.09, 4.16): print("yard copy at %.2f m: width %.2f m, depth scatter %.2f m, %d places" % (at, *widths(My, at)))
