# Subtract the street-side model (ground, boundary wall, facade with windows, columns), image what is left.
# Rules as before; the facade counts as known (it is part of the street-side model, measured from outside).
import sys, json; sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import numpy as np, oneside as O
from rows import per_wall, ghost
from planinfer import nmap, viterbi, segments, MINLEN
D = "/home/hex/Clew/data/oneside/"
def write_res(full, ext, out, fit=False):
    a = np.load(D + f"walk_{full}.npz"); b = np.load(D + f"walk_{ext}.npz")
    assert np.allclose(a["tx"], b["tx"]) and np.allclose(a["rx"], b["rx"])
    Hr = a["H"] - b["H"]
    np.savez(D + f"walk_{out}.npz", H=Hr.astype(np.complex64), tx=a["tx"], rx=a["rx"], freqs=a["freqs"])
    return float(np.linalg.norm(Hr) / np.linalg.norm(a["H"]))
res = {}
for full, ext, out, zsets in (("A_bnd_dir", "A_bnd_dir_ext", "A_bnd_dir_res", [(None, 1.5, 2.0)]),
                              ("A_bnd_mast_dir", "A_bnd_mast_dir_ext", "A_bnd_mast_dir_res", [((3.0,), 1.5, 2.0), ((4.6,), 4.8, 2.0)])):
    try:
        rel = write_res(full, ext, out)
    except FileNotFoundError as e:
        print("missing", e); continue
    Hf, txf, rxf, ff = O.load(full)
    st, _ = O.facade_statics(Hf, txf, rxf, ff, full); O.STATICS[full] = st; O.STATICS[out] = st
    for passes, zt, gap in zsets:
        row = {"leftover_energy_rel": round(rel, 4)}
        for case in (full, out):
            M, ys, xc = O.wall_map(case, passes=passes)
            w, o, r = O.clean_walls(O.detect(M, ys), xc, rev_gap=gap)
            if case == out:
                w = [s for s in w if abs(s[0]) > 0.3] + [(0.0, float(xc[0]), float(xc[-1]), 0.0, len(xc))]
            row[case] = dict(per_wall=per_wall(w, xc, zt), false=ghost(w, xc, zt),
                             scene_false=O.score_scene(w + o, xc, z=zt)["ghost"], objects=O.score_scene(w + o, xc, z=zt)["objects_seen"])
        key = f"{full} {passes or 'chest+raised'}"; res[key] = row
        print(key, json.dumps(row, default=str), flush=True)
json.dump(res, open("/home/hex/Clew/results/oneside/residual.json", "w"), indent=1, default=str)

