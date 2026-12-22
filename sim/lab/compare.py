import sys; sys.path.insert(0, "/home/hex/Clew/sim"); import numpy as np, oneside as O
def per_wall(runs, xc, zt):
    tr = O.facing_truth(xc, zt); hit = {}
    for y, a, b, l, n in runs:
        for i in np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]:
            for t in tr[i]:
                if abs(t - y) <= 0.10: hit.setdefault(t, set()).add(i)
    return {t: round(len(hit.get(t, ())) / max(1, sum(1 for tt in tr if t in tt)), 2) for t in sorted({t for tt in tr for t in tt})}
rows = [("chest+raised, A_bnd", "data/oneside/linetest_A_bnd.npz", 1.5, 2.0),
        ("chest+raised, A_nob", "data/oneside/linetest_A_nob.npz", 1.5, None),
        ("mast 3.0 m, A_bnd", "data/oneside/m1_map_A_bnd_mast_3.0.npz", 1.5, None),
        ("mast 4.6 m, A_bnd (1st floor)", "data/oneside/m1_map_A_bnd_mast_4.6.npz", 4.8, None)]
for name, fn, zt, gap in rows:
    d = np.load("/home/hex/Clew/" + fn); M, ys, xc = d["M"], d["ys"], d["xc"]
    w, o, r = O.clean_walls(O.detect(M, ys), xc, rev_gap=gap)
    tr = O.facing_truth(xc, zt)
    def ghost(runs):
        g = t = 0
        for y, a, b, l, n in runs:
            for i in np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]:
                t += 1; g += not any(abs(tt - y) <= 0.15 for tt in tr[i])
        return round(g / max(t, 1), 2)
    sc = O.score_scene(w + o, xc, z=zt)
    print(f"{name:30s} walls only: per wall {per_wall(w, xc, zt)} ghost {ghost(w)} | walls+objects: per wall {per_wall(w + o, xc, zt)} ghost {sc['ghost']} object share {sc['object_bins']}")
