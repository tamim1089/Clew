import sys; sys.path.insert(0, "/home/hex/Clew/sim"); sys.path.insert(0, "/home/hex/Clew/sim/lab")
import numpy as np, oneside as O
from rows import per_wall, ghost
for tag in ("_mast", "_mast_nocol", "_mast_nogr"):
    case = "A_bnd" + tag
    H, tx, rx, f = O.load(case); O.STATICS[case], _ = O.facade_statics(H, tx, rx, f, case)
    for zlo, zt in ((3.0, 1.5), (4.6, 4.8)):
        M, ys, xc = O.wall_map(case, passes=(zlo,))
        w, o, r = O.clean_walls(O.detect(M, ys), xc)
        print(f"{case:18s} pass {zlo}: walls per wall {per_wall(w, xc, zt)} ghost {ghost(w, xc, zt)} | walls+objects ghost {O.score_scene(w + o, xc, z=zt)['ghost']}", flush=True)
