import sys, time; sys.path.insert(0, "/home/hex/Clew/sim"); import numpy as np, oneside as O
case = "A_bnd_mast"
H, tx, rx, f = O.load(case)
print("passes", O.passes_of(tx), "pairs", len(H))
O.STATICS[case], _ = O.facade_statics(H, tx, rx, f, case)
for zlo, zt in ((3.0, 1.5), (4.6, 4.8)):
    t0 = time.time(); M, ys, xc = O.wall_map(case, passes=(zlo,))
    w, o, r = O.clean_walls(O.detect(M, ys), xc, rev_gap=None)
    walls_only = O.score_segments(w, xc) if zt < 3.5 else None
    sc = O.score_scene(w + o, xc, z=zt)
    tr = O.facing_truth(xc, zt); ywalls = sorted({t for tt in tr for t in tt})
    hit = {}
    for y, a, b, l, n in w + o:
        for i in np.where((xc >= a - 1e-9) & (xc <= b + 1e-9))[0]:
            for t in tr[i]:
                if abs(t - y) <= 0.15: hit.setdefault(t, set()).add(i)
    per = {t: round(len(hit.get(t, ())) / max(1, sum(1 for tt in tr if t in tt)), 3) for t in ywalls}
    np.savez(f"/home/hex/Clew/data/oneside/m1_map_{case}_{zlo}.npz", M=M, ys=ys, xc=xc)
    print(f"pass {zlo} m vs truth at z {zt}: {time.time()-t0:.0f} s", {k: sc[k] for k in ("found_facing", "ghost", "object_bins")}, "per wall", per)
    print("   objects:", ", ".join(sc["objects_seen"]))
    if walls_only: print("   walls-only scorer:", {k: walls_only[k] for k in ("found_facing", "ghost")})
