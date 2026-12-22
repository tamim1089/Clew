# Regression: one walk window with POL=V and POL=VH must match the stored walk_A_bnd_dir.npz (V only) pair by pair.
import os, sys; sys.path.insert(0, "/home/hex/Clew/sim"); import numpy as np
import walk as W
xml, objs = W.build("A_bnd"); tx, rx = W.antennas()
pname, a, tw, rw = list(W.windows(tx, rx))[5]
d = np.load("/home/hex/Clew/data/oneside/walk_A_bnd_dir.npz"); key = {(tuple(np.round(t, 3)), tuple(np.round(r, 3))): k for k, (t, r) in enumerate(zip(d["tx"], d["rx"]))}
for pol in ("V", "VH"):
    W.POL = pol; H, n = W.run_window(xml, objs, tw, rw, 8, 200000)
    err = []
    for i, r in enumerate(rw):
        for j, t in enumerate(tw):
            k = key.get((tuple(np.round(np.float32(t[:3]), 3)), tuple(np.round(np.float32(r[:3]), 3))))
            if k is None: continue
            h = (H[i, j] if pol == "V" else H[i, j, 0]) * W.ELEMENT_SCALE
            err.append(np.linalg.norm(h - d["H"][k]) / np.linalg.norm(d["H"][k]))
    extra = ""
    if pol == "VH":
        hh = H[..., 1, :]; vv = H[..., 0, :]
        extra = f" HH/VV power {10 * np.log10(np.sum(abs(hh) ** 2) / np.sum(abs(vv) ** 2)):.1f} dB"
    print(pol, "pairs", len(err), "max rel err", f"{max(err):.2e}", "median", f"{np.median(err):.2e}", extra, flush=True)
