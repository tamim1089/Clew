"""Data for app/villa.html: one simulated villa, as the radar drew it and as it really is. Nothing is guessed between the two.
Usage: VILLA=G41 HARD=1 PYTHONPATH=sim:sim/lab python tools/export_villa.py <front maps> <side maps>     writes app/villas/<villa>.json
found: wall runs from the marks (gaps up to 0.35 m joined, marks within 0.15 m in depth drawn as one wall). filled: the stretch between runs on the same line, which the radar did not see."""
import os, sys, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "sim"), os.path.join(ROOT, "sim", "lab")]
import numpy as np


def runs(d, tol=0.15, gap=0.35, least=0.4):
    """Marks (along, across) to straight runs [across, start, end], and the unseen stretches between runs of the same line."""
    d = np.asarray(d, float).reshape(-1, 2); left = np.ones(len(d), bool); seen, fill = [], []
    while left.any():
        y = d[:, 1]; c = [np.sum(left & (np.abs(y - v) <= tol)) for v in y[left]]; v = y[left][int(np.argmax(c))]; k = left & (np.abs(y - v) <= tol)
        x = np.sort(d[k, 0]); left &= ~k; at = float(np.median(d[k, 1])); part = [p for p in np.split(x, np.flatnonzero(np.diff(x) > gap) + 1) if p[-1] - p[0] >= least]
        seen += [[round(at, 2), round(float(p[0]), 2), round(float(p[-1]), 2)] for p in part]
        fill += [[round(at, 2), round(float(p[-1]), 2), round(float(q[0]), 2)] for p, q in zip(part, part[1:]) if q[0] - p[-1] <= 2.0]     # wider gaps are open floor as far as the radar knows
    return seen, fill


def rects(m, g=0.1):
    """A yes/no grid as few rectangles [x0, x1, y0, y1], in metres."""
    m = m.copy(); out = []
    for i, j in np.argwhere(m):
        if not m[i, j]: continue
        b = j
        while b < m.shape[1] and m[i, b]: b += 1
        a = i
        while a < m.shape[0] and m[a, j:b].all(): a += 1
        m[i:a, j:b] = False; out.append([round(float(q) * g, 2) for q in (i, a, j, b)])
    return out


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        t = np.random.default_rng(1).random((30, 20)) > 0.4; u = np.zeros_like(t, int)
        for x0, x1, y0, y1 in rects(t, 1): u[int(x0):int(x1), int(y0):int(y1)] += 1
        assert (u == t).all()
        x = np.r_[np.arange(1, 3, 0.05), np.arange(4, 6, 0.05)]; s, f = runs(np.c_[x, np.full(len(x), 5.0)])
        assert len(s) == 2 and len(f) == 1 and abs(f[0][1] - 2.95) < 0.02 and abs(f[0][2] - 4) < 0.02; print("selftest ok"); sys.exit()
    import house_plan as H, doors as DR, furniture as FU, shadows as SH
    P, V = H.P, H.V; v = os.environ["VILLA"]; floors = []
    for fl in (0, 1):
        D = H.plan(sys.argv[1], sys.argv[2], fl); z0 = 3.5 * fl; own = "f_" if fl else "g_"
        if fl and not len(D["x"]) + len(D["y"]): break                       # upper floor not scanned
        sx, fx = runs(D["x"]); sy, fy = runs(D["y"]); low = lambda b: z0 <= b[4] < z0 + 2.4 and b[5] < z0 + 3.0 and b[2] > 0
        walls = [dict(axis=w["axis"], at=w["at"], pieces=[[round(float(p[0]), 2), round(float(p[1]), 2), round(max(p[2] - z0, 0), 2), round(p[3] - z0, 2)] for p in V.wall_pieces(w) if p[2] < z0 + 3.4 and p[3] > z0 + 0.01], outer=not w["name"].startswith(("g_", "f_")))
                 for w in V.WALLS if w["name"].startswith(own) or not w["name"].startswith(("g_", "f_"))]
        things = [dict(box=[round(float(q) - (z0 if i > 3 else 0), 2) for i, q in enumerate(f["box"])], cls="door" if "door" in f["name"] else "thing", name=f["name"]) for f in V.FURNITURE if low(f["box"])]
        gap = [] if fl else [g[:5] for g in DR.clear(DR.gaps(D, sys.argv[2]), *sys.argv[1:3])]; low_scan = not fl and any(DR.low(sys.argv[2], s) is not None for s in FU.SIDES); hard = FU.blobs(sys.argv[1], sys.argv[2]) if low_scan else []
        clear = SH.extra(sys.argv[1], sys.argv[2], hard)[1] if low_scan else None      # shadow boxes failed on new villas (2 of 7 right): only the clear floor is used
        extra = dict(doors=gap, blocks=[b["box"] for b in hard], unseen=rects(~clear), low=low_scan, door_score=DR.score(gap), thing_score={k: q for k, q in FU.score(hard).items() if k != "things"}) if low_scan else dict(doors=[], blocks=[], low=False)
        floors.append(dict(extra, found=dict(x=sx, y=sy), filled=dict(x=fx, y=fy), truth=dict(walls=walls, things=things), score={k: H.score(D[k], k, fl) for k in ("x", "y")}))
    json.dump(dict(status="simulated", villa=v, width=P.A.W, depth=P.A.DEPTH, floors=floors), open(os.path.join(ROOT, "app", "villas", v + ".json"), "w")); print(v, len(floors), "floor(s),", *[f"{len(f['found']['x'])}+{len(f['found']['y'])} runs" for f in floors])
