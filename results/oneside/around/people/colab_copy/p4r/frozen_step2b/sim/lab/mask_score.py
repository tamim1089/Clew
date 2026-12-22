# Ghost mask from the street-side-only simulation: a detection is dropped when the street-side-only map has a detection
# within 0.10 m at the same x and the full map is less than 6 dB above it. The mask needs the street-side geometry to a few cm,
# not the mm phase accuracy subtraction needed. Run: mask_score.py A|B [ext_suffix]
import os, sys, json
VILLA = sys.argv[1]; EXT = sys.argv[2] if len(sys.argv) > 2 else "ext"
if VILLA == "B": os.environ["VILLA"] = "B"
sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import numpy as np, oneside as O, planid as P
from rows import per_wall, ghost
TB = {"ground": dict(depth=12.0, mids=[(4.25, 0.0, 8.0, [(3.0, 4.0)]), (6.5, 8.0, 15.0, [(10.5, 11.5)])]),
      "first": dict(depth=12.0, mids=[(7.0, 0.0, 15.0, [(2.0, 3.0), (6.0, 7.0), (11.0, 12.0)])])}
sfx = "_vB" if VILLA == "B" else ""
def runs(case, passes, statics):
    O.STATICS[case] = statics; M, ys, xc = O.wall_map(case, passes=passes)
    w, o, r = O.clean_walls(O.detect(M, ys), xc, rev_gap=2.0); return w, o, xc
res = {}
for floor, full, ext, passes, zt in (("ground", f"A_bnd_dir{sfx}", f"A_bnd_dir_{EXT}", None, 1.5),
                                     ("first", f"A_bnd_mast_dir{sfx}", f"A_bnd_mast_dir_{EXT}", (4.6,), 4.8),
                                     ("ground_mast3", f"A_bnd_mast_dir{sfx}", f"A_bnd_mast_dir_{EXT}", (3.0,), 1.5)):
    H, tx, rx, f = O.load(full); st, _ = O.facade_statics(H, tx, rx, f, full)
    w, o, xc = runs(full, passes, st); we, oe, _ = runs(ext, passes, st)
    ext_det = [[(y, l) for y, a, b, l, *_ in we + oe if a - 1e-9 <= x <= b + 1e-9] for x in xc]
    def keep(run):
        y, a, b, l = run[:4]; ii = np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]
        bad = sum(any(abs(y - ye) <= 0.10 and l - le < 6.0 for ye, le in ext_det[i]) for i in ii)
        return bad < 0.5 * len(ii)
    wm = [r for r in w if keep(r) or abs(r[0]) < 0.3]; om = [r for r in o if keep(r)]
    row = {}
    for tag, ww, oo in (("plain", w, o), ("masked", wm, om)):
        det = [[y for y, a, b, *_ in ww + oo if a - 1e-9 <= x <= b + 1e-9] for x in xc]
        fl = "ground" if floor.startswith("ground") else "first"
        t = TB[fl] if VILLA == "B" else P.truth(fl); s0 = P.score(t, xc, det)
        rng = np.random.default_rng(7); sc = np.array([P.score(P.random_plan(rng, [11.0, 11.5, 12.0, 12.5, 13.0]), xc, det) for _ in range(2000)])
        row[tag] = dict(per_wall=per_wall(ww, xc, zt), false=ghost(ww, xc, zt), scene_false=O.score_scene(ww + oo, xc, z=zt)["ghost"],
                        plan_rank=int((sc >= s0).sum()) + 1, best_random_minus_true=round(float(sc.max() - s0), 1))
    res[floor] = row; print(VILLA, EXT, floor, json.dumps(row, default=str), flush=True)
json.dump(res, open(f"/home/hex/Clew/results/oneside/mask_{VILLA}_{EXT}.json", "w"), indent=1, default=str)
