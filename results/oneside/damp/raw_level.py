"""Where does the echo of a wall go? For every metre of real inner wall: its level in the raw scan against the receiver noise and against the other echoes at depths without a wall. Simulated.
The picture is the one of surface_spray.py (oneside.mirror_map: every pair at its mirror point, added in phase over 0.5 m), once on the scan without noise and once on noise alone, per antenna height.
Per metre and height: S = strongest level within 0.12 m of the wall's place (echo), N = mean noise level there, C = the same strongest level at depths 0.4 to 1.5 m from any wall of that axis (middle and 95 % point).
Usage: raw_level.py <villa> <map name, e.g. west or backup> ...    one JSON file per villa and map in results/oneside/damp/raw/"""
import sys, os, json; v = sys.argv[1]; os.environ.update(VILLA=v, HARD="1", WALK_Y="-1.8")
import numpy as np, oneside as O, villa as V, around as A
OUT = os.environ.get("OUT", "/content/out/results/oneside/damp/raw"); os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(5); ys = np.arange(-.1, 12.4, .02); xe = np.arange(-1.0, 16.0 + 1e-9, O.XBIN); xc = (xe[:-1] + xe[1:]) / 2
for m in sys.argv[2:]:
    p = f"{O.DATA}/walk_A_bnd_h_{m}_v{v}.npz"
    if not os.path.exists(p): print(v, m, "no scan"); continue
    side, kind = A.split(m) if m not in ("boom", "pole") else ("front", ""); d = np.load(p); H, tx, rx, f = d["H"], d["tx"].astype(float), d["rx"].astype(float), d["freqs"]; ax = "x" if side in ("front", "back") else "y"; dep = A.DEPTH if ax == "x" else A.W; own = lambda at: dep - at if side in ("back", "east") else at
    z = np.round((tx[:, 2] + rx[:, 2]) / 2, 2); lows = np.unique(np.round(tx[:, 2], 2))[::2]; fl = "f_" if tx[:, 2].min() > 3.5 else "g_"; W = [(own(w["at"]), w) for w in V.WALLS if w["name"].startswith(fl) and w["axis"] == ax]; R = []
    for lo in lows:
        q = (tx[:, 2] > lo - .01) & (tx[:, 2] < lo + .32) & (rx[:, 2] < lo + .32); case = f"{m}_{lo}_bnd"; O.STATICS[case], _ = O.facade_statics(H[q], tx[q], rx[q], f, case); wk = O.walls_known(case); te = O.t_eq(tx, q); Z = np.zeros_like(H[q]); noise, _ = O.add_noise(Z, f, te, rng)
        PS, dL = O.profiles(H[q], f); PN, _ = O.profiles(noise, f)
        for h in np.unique(z[q]):
            s = z[q] == h; S = O.mirror_map(PS[s], dL, f[0], tx[q][s], rx[q][s], ys, xe, wk); N = O.mirror_map(PN[s], dL, f[0], tx[q][s], rx[q][s], ys, xe, wk); top = np.array([S[:, max(j - 6, 0):j + 7].max(1) for j in range(len(ys))]).T
            for o, w in W:
                P = [(a, b) for a, b, z0, z1 in V.wall_pieces(w) if z0 <= h <= z1]; j = int(round((o - ys[0]) / .02))
                if not 0 <= j < len(ys): continue
                free = np.array([.5 < y < dep - .5 and .4 < min(abs(y - q0) for q0, _ in W) and abs(y - o) < 1.5 for y in ys])
                for a in np.arange(w["a"], w["b"] - .5, 1.0):
                    k = (xc > a) & (xc < a + 1) & np.array([any(s0 <= x <= s1 for s0, s1 in P) for x in xc])
                    if k.sum() < 8: continue
                    c = top[k][:, free].mean(0); R.append(dict(w=w["name"], own=round(float(o), 2), a=round(float(a), 2), z=float(h), S=float(top[k, j].mean()), N=float(N[k][:, max(j - 6, 0):j + 7].mean()), C=float(np.median(c)) if len(c) else None, C95=float(np.quantile(c, .95)) if len(c) else None))
    json.dump(dict(status="simulated", villa=v, map=m, damp=V.HARD_INFO["damp_db"], block=V.HARD_INFO["block_db"], R=R), open(f"{OUT}/{v}_{m}.json", "w")); L = lambda a: 10 * np.log10(np.array(a) + 1e-60)
    print(v, m, "damp", V.HARD_INFO["damp_db"], *(f"{n} own {o}: S/N {np.median(L([r['S'] / r['N'] for r in q])):.0f} S/C {np.median(L([r['S'] / r['C'] for r in q if r['C']] or [1])):.0f} dB;" for n, o, q in [(n, o, [r for r in R if r["w"] == n]) for n, o in sorted({(r["w"], r["own"]) for r in R})]), flush=True)
