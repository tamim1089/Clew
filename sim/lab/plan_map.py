# Parametric floor-plan inference: search every plan in a small grammar (no doors), keep the one the radar detections
# make most likely. The true plan is NOT put in the search set. Rules fixed before scoring:
#   primary wall cell: pd 0.5, pf 0.05, |dy| <= 0.10 m; facade-wall multiple at 2y over the wall's x span: pd 0.25, |dy| <= 0.15 m.
# Grammar: house depth 11 to 13 m (0.5 m); middle walls on a 0.25 m grid from 2 m to depth - 2 m:
#   none | one full wall | split wall (left y1 on [0, xs], right y2 on [xs, 15], xs 3 to 12 m by 0.5) | one partial wall | two full walls.
# Run: plan_map.py A|B [nomult]
import os, sys, json
VILLA = sys.argv[1]; MULT = not (len(sys.argv) > 2 and sys.argv[2] == "nomult")
if VILLA == "B": os.environ["VILLA"] = "B"
sys.path.insert(0, "/home/hex/Clew/sim")
import numpy as np, oneside as O, villa as V
assert (VILLA == "B") == any(w["name"] == "g_y4.25" for w in V.WALLS)
PD, PF, TOL, PDM, TOLM = 0.5, 0.05, 0.10, 0.25, 0.15
sfx = "_vB" if VILLA == "B" else ""

def masked_runs(full, ext, passes):
    H, tx, rx, f = O.load(full); st, _ = O.facade_statics(H, tx, rx, f, full); out = []
    for case in (full, ext):
        O.STATICS[case] = st; M, ys, xc = O.wall_map(case, passes=passes)
        w, o, r = O.clean_walls(O.detect(M, ys), xc, rev_gap=2.0); out.append((w, o))
    (w, o), (we, oe) = out
    return filter_runs(xc, w, o, we, oe)

def filter_runs(xc, w, o, we, oe):
    """Ghost mask (runs also seen in the perturbed-model walk) and facade-multiple filter; shared with sim/live.py."""
    ext_det = [[(y, l) for y, a, b, l, *_ in we + oe if a - 1e-9 <= x <= b + 1e-9] for x in xc]
    def keep(r):
        y, a, b, l = r[:4]; ii = np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]
        return abs(y) < 0.3 or sum(any(abs(y - ye) <= 0.10 and l - le < 6.0 for ye, le in ext_det[i]) for i in ii) < 0.5 * len(ii)
    w, o = [r for r in w if keep(r)], [r for r in o if keep(r)]
    allr = w + o
    def multiple(r2):
        # facade-wall multiple: at 2*y1 behind a run at y1, and at least 20 dB weaker (two extra reflections, |Γ| about 0.3 each:
        # about -20 dB; a real wall behind y1 pays about 14 dB two-way through a 0.1 m block wall, so it stays). Rule fixed before scoring.
        y2, a, b, l2 = r2[:4]; ii = np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]
        if y2 < 2.0: return False
        n = sum(any(abs(y2 - 2 * r1[0]) <= 0.15 and r1[3] - l2 >= 20.0 and r1[1] - 1e-9 <= xc[i] <= r1[2] + 1e-9 for r1 in allr) for i in ii)
        return n >= 0.5 * len(ii)
    return xc, [r for r in w if not multiple(r)], [r for r in o if not multiple(r)]

def cum_tables(xc, runs, ygrid):
    det = [[r[0] for r in runs if r[1] - 1e-9 <= x <= r[2] + 1e-9] for x in xc]
    def table(tol, pd):
        hit = np.array([[any(abs(d - y) <= tol for d in det[i]) for y in ygrid] for i in range(len(xc))], dtype=bool).reshape(len(xc), len(ygrid))   # keeps the shape when a look has no bins yet
        v = np.where(hit, np.log(pd / PF), np.log((1 - pd) / (1 - PF)))
        return np.vstack([np.zeros(len(ygrid)), np.cumsum(v, axis=0)])        # (nx+1, ny)
    return table(TOL, PD), table(TOLM, PDM)

class Scorer:
    def __init__(s, looks, ygrid):
        s.y = ygrid; s.looks = looks; s.tabs = [cum_tables(xc, runs, ygrid) for xc, runs in looks]
    def seg(s, y, x0, x1):
        """Log-likelihood ratio of a solid wall at depth y over [x0, x1], plus its facade multiple at 2y."""
        tot = 0.0; k = int(np.argmin(abs(s.y - y))); k2 = int(np.argmin(abs(s.y - 2 * y)))
        for (xc, _), (P, Mu) in zip(s.looks, s.tabs):
            i0, i1 = np.searchsorted(xc, x0 - 1e-9), np.searchsorted(xc, x1 + 1e-9)
            tot += P[i1, k] - P[i0, k]
            if MULT and 2 * y <= 12.4: tot += Mu[i1, k2] - Mu[i0, k2]
        return tot

def search(sc):
    best = []; xs_list = np.arange(3.0, 12.01, 0.5)
    for D in np.arange(11.0, 13.01, 0.5):
        G = np.arange(2.0, D - 2.0 + 1e-9, 0.25); base = sc.seg(D, 0.0, 15.0)
        full = {y: sc.seg(y, 0.0, 15.0) for y in G}
        L = {(y, xs): sc.seg(y, 0.0, xs) for y in G for xs in xs_list}; R = {(y, xs): sc.seg(y, xs, 15.0) for y in G for xs in xs_list}
        best.append((base, dict(depth=D, walls=[])))
        best += [(base + v, dict(depth=D, walls=[(y, 0.0, 15.0)])) for y, v in full.items()]
        best += [(base + L[y, xs], dict(depth=D, walls=[(y, 0.0, xs)])) for y in G for xs in xs_list]
        best += [(base + R[y, xs], dict(depth=D, walls=[(y, xs, 15.0)])) for y in G for xs in xs_list]
        best += [(base + L[a, xs] + R[b, xs], dict(depth=D, walls=[(a, 0.0, xs), (b, xs, 15.0)])) for a in G for b in G if a != b for xs in xs_list]
        best += [(base + full[a] + full[b], dict(depth=D, walls=[(a, 0.0, 15.0), (b, 0.0, 15.0)])) for a in G for b in G if b >= a + 1.0]
    best.sort(key=lambda t: -t[0]); return best

def length_error(drawn, xc, zt):
    """drawn: list of (y, x0, x1). Returns (missed, false, true) bin counts against the facing-wall truth (doors are gaps in truth)."""
    tr = O.facing_truth(xc, zt); d = [[y for y, a, b in drawn if a - 1e-9 <= x <= b + 1e-9] for x in xc]
    true = sum(len(t) for t in tr); missed = sum(1 for i in range(len(xc)) for t in tr[i] if not any(abs(t - y) <= 0.10 for y in d[i]))
    false = sum(1 for i in range(len(xc)) for y in d[i] if not any(abs(t - y) <= 0.15 for t in tr[i]))
    return missed, false, true

if __name__ == "__main__":
    looks = {"chest": masked_runs(f"A_bnd_dir{sfx}", "A_bnd_dir_extpert", None),
             "mast3": masked_runs(f"A_bnd_mast_dir{sfx}", "A_bnd_mast_dir_extpert", (3.0,)),
             "mast46": masked_runs(f"A_bnd_mast_dir{sfx}", "A_bnd_mast_dir_extpert", (4.6,))}
    ygrid = np.round(np.arange(-0.5, 12.6, 0.05), 2); res = {}
    for floor, use, zt in (("ground", ["chest"], 1.5), ("ground", ["mast3"], 1.5), ("ground", ["chest", "mast3"], 1.5), ("first", ["mast46"], 4.8)):
        sc = Scorer([(looks[k][0], looks[k][1] + looks[k][2]) for k in use], ygrid)
        ranked = search(sc); s_best, p_best = ranked[0]
        xc = looks[use[0]][0]
        drawn_map = [(0.0, 0.0, 15.0), (p_best["depth"], 0.0, 15.0)] + p_best["walls"]
        pix = [(r[0], r[1], r[2]) for r in looks[use[0]][1]] + [(0.0, float(xc[0]), float(xc[-1]))]
        m_map, f_map, t = length_error(drawn_map, xc, zt); m_pix, f_pix, _ = length_error(pix, xc, zt)
        alt = next((s, p) for s, p in ranked[1:] if p["depth"] != p_best["depth"] or len(p["walls"]) != len(p_best["walls"])
                   or any(abs(a[0] - b[0]) > 0.3 for a, b in zip(sorted(p["walls"]), sorted(p_best["walls"]))))
        key = f"{floor} from {'+'.join(use)}"
        res[key] = dict(best_plan=p_best, margin_to_next_different_layout=round(s_best - alt[0], 1), next_layout=alt[1],
                        plan_error=dict(missed=m_map, false=f_map, true=t, error=round((m_map + f_map) / t, 3)),
                        pixel_error=dict(missed=m_pix, false=f_pix, true=t, error=round((m_pix + f_pix) / t, 3)))
        print(VILLA, "mult" if MULT else "nomult", key, json.dumps(res[key], default=float), flush=True)
    json.dump(res, open(f"/home/hex/Clew/results/oneside/plan_map_{VILLA}{'' if MULT else '_nomult'}.json", "w"), indent=1, default=float)
