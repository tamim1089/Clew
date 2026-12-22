"""One practice scan's share of marks by antenna height and depth, for the background table of lines.py. Usage: VILLA=G41 python lines_back.py <soft maps> <out folder>; then python lines_back.py join <folder> <table.npz>"""
import sys, os, glob
import numpy as np
if sys.argv[1] == "join":
    T = {}
    for f in glob.glob(sys.argv[2] + "/*.npz"):
        z = np.load(f)
        for k in z.files: T.setdefault(k, []).append(z[k])
    out = {k: np.median(np.array([np.pad(q[:220], (0, max(0, 220 - len(q))), constant_values=np.nan) for q in v]), 0) if 0 else np.nan_to_num(np.nanpercentile(np.array([np.pad(q[:220].astype(float), (0, max(0, 220 - len(q))), constant_values=np.nan) for q in v]), float(os.environ.get("PCT", 75)), 0)) for k, v in T.items()}
    np.savez(sys.argv[3], **out); print(len(glob.glob(sys.argv[2] + "/*.npz")), "scans", {k: [round(float((i + .5) * .05), 2) for i in np.flatnonzero(q > .5)][:14] for k, q in sorted(out.items())}); sys.exit()
import lines as L
for s in ("west", "east", "back"):
    G = L.hits(sys.argv[1], s)
    if G: np.savez(f"{sys.argv[2]}/{os.environ['VILLA']}{s}.npz", **{f"{k:.2f}": g.mean(0) for k, g in G.items()})
