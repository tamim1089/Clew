# Joint plan identification: ground floor from chest + mast 3.0 m detections (scores add, independent looks), first floor from mast 4.6 m.
# Ghost mask from the 1 cm / 10 % wrong street-side model (extpert), so the mask is not given the exact answer.
import os, sys, json
VILLA = sys.argv[1]
if VILLA == "B": os.environ["VILLA"] = "B"
sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import numpy as np, oneside as O, villa as V, planid as P
assert (VILLA == "B") == any(w["name"] == "g_y4.25" for w in V.WALLS)
TB = {"ground": dict(depth=12.0, mids=[(4.25, 0.0, 8.0, [(3.0, 4.0)]), (6.5, 8.0, 15.0, [(10.5, 11.5)])]),
      "first": dict(depth=12.0, mids=[(7.0, 0.0, 15.0, [(2.0, 3.0), (6.0, 7.0), (11.0, 12.0)])])}
sfx = "_vB" if VILLA == "B" else ""
def masked_det(full, ext, passes):
    H, tx, rx, f = O.load(full); st, _ = O.facade_statics(H, tx, rx, f, full)
    out = []
    for case in (full, ext):
        O.STATICS[case] = st; M, ys, xc = O.wall_map(case, passes=passes)
        w, o, r = O.clean_walls(O.detect(M, ys), xc, rev_gap=2.0); out.append(w + o)
    full_runs, ext_runs = out
    ext_det = [[(y, l) for y, a, b, l, *_ in ext_runs if a - 1e-9 <= x <= b + 1e-9] for x in xc]
    def keep(r):
        y, a, b, l = r[:4]; ii = np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]
        return abs(y) < 0.3 or sum(any(abs(y - ye) <= 0.10 and l - le < 6.0 for ye, le in ext_det[i]) for i in ii) < 0.5 * len(ii)
    kept = [r for r in full_runs if keep(r)]
    return xc, [[y for y, a, b, *_ in kept if a - 1e-9 <= x <= b + 1e-9] for x in xc]
looks = {"chest": masked_det(f"A_bnd_dir{sfx}", "A_bnd_dir_extpert", None),
         "mast3": masked_det(f"A_bnd_mast_dir{sfx}", "A_bnd_mast_dir_extpert", (3.0,)),
         "mast46": masked_det(f"A_bnd_mast_dir{sfx}", "A_bnd_mast_dir_extpert", (4.6,))}
rng = np.random.default_rng(7); lib = [P.random_plan(rng, [11.0, 11.5, 12.0, 12.5, 13.0]) for _ in range(2000)]
res = {}
for floor, use in (("ground", ["chest"]), ("ground", ["mast3"]), ("ground", ["chest", "mast3"]), ("first", ["mast46"])):
    t = TB[floor] if VILLA == "B" else P.truth(floor)
    S = lambda p: sum(P.score(p, *looks[k]) for k in use)
    s0 = S(t); sc = np.array([S(p) for p in lib]); k = int(np.argmax(sc))
    key = f"{floor} from {'+'.join(use)}"
    res[key] = dict(rank=int((sc >= s0).sum()) + 1, best_other_minus_true=round(float(sc[k] - s0), 1), best_other=str(lib[k]))
    print(VILLA, key, json.dumps(res[key]), flush=True)
json.dump(res, open(f"/home/hex/Clew/results/oneside/joint_{VILLA}.json", "w"), indent=1)
