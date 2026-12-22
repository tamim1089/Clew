# Same pipeline, same rules, isotropic elements against the 3GPP panel element (both at the EIRP limit).
import sys; sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import numpy as np, oneside as O, json
from rows import per_wall, ghost
out = {}
for case, passes, zt, gap in (("A_bnd", None, 1.5, 2.0), ("A_bnd_dir", None, 1.5, 2.0), ("A_nob", None, 1.5, None), ("A_nob_dir", None, 1.5, None),
                              ("A_bnd_mast", (3.0,), 1.5, None), ("A_bnd_mast_dir", (3.0,), 1.5, None),
                              ("A_bnd_mast", (4.6,), 4.8, None), ("A_bnd_mast_dir", (4.6,), 4.8, None)):
    try:
        H, tx, rx, f = O.load(case)
    except FileNotFoundError:
        print(case, "missing"); continue
    O.STATICS[case], _ = O.facade_statics(H, tx, rx, f, case)
    M, ys, xc = O.wall_map(case, passes=passes)
    w, o, r = O.clean_walls(O.detect(M, ys), xc, rev_gap=gap)
    sc = O.score_scene(w + o, xc, z=zt); g, nb = ghost(w, xc, zt)
    key = f"{case} {passes or 'chest+raised'}"
    out[key] = dict(per_wall=per_wall(w, xc, zt), wall_ghost=g, wall_bins=nb, scene_ghost=sc["ghost"], objects=sc["objects_seen"])
    print(f"{key:34s} per wall {out[key]['per_wall']} false walls {g} ({nb} bins) | walls+objects false {sc['ghost']} objects {len(sc['objects_seen'])}", flush=True)
json.dump(out, open("/home/hex/Clew/results/oneside/element_compare.json", "w"), indent=1, default=str)
