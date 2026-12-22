# Two-row check. Rule fixed before any result: image the low-row pairs and the high-row pairs separately
# (each has half the pairs, so detect at 10 dB, 3 dB below the main 13 dB); keep a run of the full map only
# where at least half of its bins have a detection within 0.10 m in y (same or next x bin) in BOTH row maps.
# Physics: a wall at panel height sits at the same depth for both rows; the ground straight below moves by the
# 0.4 m row spacing, and a slab or ceiling bounce moves by a different amount for each row.
import sys; sys.path.insert(0, "/home/hex/Clew/sim"); import numpy as np, oneside as O
def rowmask(tx, rx, z):
    return (np.abs(tx[:, 2] - z) < 0.05) & (np.abs(rx[:, 2] - z) < 0.05)
def per_wall(runs, xc, zt):
    tr = O.facing_truth(xc, zt); hit = {}
    for y, a, b, l, n in runs:
        for i in np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]:
            for t in tr[i]:
                if abs(t - y) <= 0.10: hit.setdefault(t, set()).add(i)
    return {t: round(len(hit.get(t, ())) / max(1, sum(1 for tt in tr if t in tt)), 2) for t in sorted({t for tt in tr for t in tt})}
def ghost(runs, xc, zt):
    tr = O.facing_truth(xc, zt); g = t = 0
    for y, a, b, l, n in runs:
        for i in np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]:
            t += 1; g += not any(abs(tt - y) <= 0.15 for tt in tr[i])
    return round(g / max(t, 1), 2), t
for case, zlo, zt, gap in (() if __name__ != "__main__" else (("A_bnd", 1.1, 1.5, 2.0), ("A_bnd", 1.8, 1.5, 2.0), ("A_bnd_mast", 3.0, 1.5, None), ("A_bnd_mast", 4.6, 4.8, None))):
    H, tx, rx, f = O.load(case); O.STATICS[case], _ = O.facade_statics(H, tx, rx, f, case)
    rng = np.random.default_rng(3); ys = np.arange(-2.6, 12.6, 0.02); xe = np.arange(-1.0, 16.0 + 1e-9, O.XBIN); xc = (xe[:-1] + xe[1:]) / 2
    maps = {}
    for key, m in (("all", O.pass_mask(tx, rx, zlo)), ("low", rowmask(tx, rx, zlo)), ("high", rowmask(tx, rx, zlo + 0.4))):
        Hn = O.add_noise(H[m], f, O.t_eq(tx, O.pass_mask(tx, rx, zlo)), rng)[0]
        P, dL = O.profiles(Hn, f)
        maps[key] = O.mirror_map(P, dL, f[0], tx[m], rx[m], ys, xe, O.walls_known(case))
    w, o, r = O.clean_walls(O.detect(maps["all"], ys), xc, rev_gap=gap)
    conf = {k: {} for k in ("low", "high")}
    for k in conf:
        for i, y, l in O.detect(maps[k], ys, snr_db=10.0):
            conf[k].setdefault(int(i), []).append(y)
    def ok(run):
        y, a, b, l, n = run; ii = np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]; good = 0
        for i in ii:
            if all(any(abs(yy - y) <= 0.10 for j in (i - 1, i, i + 1) for yy in conf[k].get(j, [])) for k in conf): good += 1
        return good >= 0.5 * len(ii)
    w2 = [s for s in w if ok(s)]; o2 = [s for s in o if ok(s)]
    print(f"{case} pass {zlo}: before  walls per wall {per_wall(w, xc, zt)} ghost {ghost(w, xc, zt)} | walls+objects ghost {O.score_scene(w + o, xc, z=zt)['ghost']}")
    print(f"{' ' * len(case)} pass {zlo}: after   walls per wall {per_wall(w2, xc, zt)} ghost {ghost(w2, xc, zt)} | walls+objects ghost {O.score_scene(w2 + o2, xc, z=zt)['ghost']}", flush=True)
