# Street-side model with errors (facade +1 cm, boundary -1 cm, block permittivity x0.9): subtract raw and after a per-pair fit.
import sys, json; sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import numpy as np, oneside as O
from rows import per_wall, ghost
from fitsub import fit_subtract
D = "/home/hex/Clew/data/oneside/"
jobs = [("A_bnd_dir", "A_bnd_dir_extpert2", [(None, 1.5, 2.0)])]
if len(sys.argv) > 1 and sys.argv[1] == "mast":
    jobs = [("A_bnd_mast_dir", "A_bnd_mast_dir_extpert2", [((3.0,), 1.5, 2.0), ((4.6,), 4.8, 2.0)])]
res = {}
for full, ext, zsets in jobs:
    a = np.load(D + f"walk_{full}.npz"); b = np.load(D + f"walk_{ext}.npz")
    Hf, He = a["H"], b["H"]
    for tag, Hr in (("perr2_raw", Hf - He), ("perr2_fit", fit_subtract(Hf, He, a["freqs"]))):
        np.savez(D + f"walk_{full}_{tag}.npz", H=Hr.astype(np.complex64), tx=a["tx"], rx=a["rx"], freqs=a["freqs"])
        res.setdefault(full, {})[tag + "_leftover_rel"] = round(float(np.linalg.norm(Hr) / np.linalg.norm(Hf)), 4)
    st, _ = O.facade_statics(Hf, a["tx"], a["rx"], a["freqs"], full)
    for tag in ("perr2_raw", "perr2_fit"):
        case = f"{full}_{tag}"; O.STATICS[case] = st
        for passes, zt, gap in zsets:
            M, ys, xc = O.wall_map(case, passes=passes)
            w, o, r = O.clean_walls(O.detect(M, ys), xc, rev_gap=gap)
            w = [s for s in w if abs(s[0]) > 0.3] + [(0.0, float(xc[0]), float(xc[-1]), 0.0, len(xc))]
            sc = O.score_scene(w + o, xc, z=zt)
            row = dict(per_wall=per_wall(w, xc, zt), false=ghost(w, xc, zt), scene_false=sc["ghost"], objects=sc["objects_seen"])
            res[full][f"{tag} {passes or 'chest+raised'}"] = row
            print(full, tag, passes, json.dumps(row, default=str), flush=True)
    print(full, {k: v for k, v in res[full].items() if "leftover" in k}, flush=True)
json.dump(res, open(f"/home/hex/Clew/results/oneside/pert2_{sys.argv[1] if len(sys.argv) > 1 else 'chest'}.json", "w"), indent=1, default=str)
