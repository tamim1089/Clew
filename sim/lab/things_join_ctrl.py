"""Beaver: control for the join (2026-12-22, written before its first run). All data SIMULATED.
The join claims the gain comes from a row above the door head (2.1 m) hearing solid wall. Control: take the row just
UNDER the head (2.0 m) instead. Everything else as things_join.py. The 2.3 m row is recomputed by the same code and
must give the frozen numbers.
Prediction: with the 2.0 m row the two weak doorways (13.4 m west, 1.63 m east) stay under 0.90.
If both reach 0.90 or more, the gain does not come from hearing the wall over the door.

  things_join_ctrl.py G502 east results/neon/raw_hollow_G502_east_d100_noext_fb40.npz"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as S


def row_lines(path, Hs, side, uws, z):
    q = S.load(path, 7)
    keep = (np.abs(q["tx"][:, 2] - z) < 0.1) & (np.abs(q["rx"][:, 2] - z) < 0.1)
    q = dict(q, H=q["H"][keep], tx=q["tx"][keep], rx=q["rx"][keep])
    P, dL, f0 = S.compress(q["H"], q["f"])
    every = np.ones(len(q["tx"]), bool)
    heights = (z - 0.1, z, z + 0.1)
    lines = {}
    for w in S.walls_of(Hs, side):
        uw = uws[w["name"]]
        dd, zz = np.meshgrid(w["depth"] + S.DELTA, heights, indexing="ij")
        val = np.zeros((1, len(heights), len(uw), len(S.DELTA)), np.complex64)
        for i, u in enumerate(uw):
            v = S.focus_column([P], dL, f0, q["tx"], q["rx"], q["a"], u, dd.ravel(), zz.ravel(), every)[0]
            val[0, :, i] = v.reshape(len(S.DELTA), len(heights)).T
        lines[w["name"]] = S.wall_strength(val)
    return lines, int(keep.sum())


def main(villa, side, high_path):
    S.forbid(villa)
    Hs = S.house_from_villa(villa)
    Z = np.load(os.path.join(S.OUT_DIR, "cache", f"{villa}_low_{side}_v1_base.npz"))
    walls = S.walls_of(Hs, side)
    uws = {w["name"]: Z[f"uw_{w['name']}"] for w in walls}
    ops = Hs["openings"].get(side, [])
    for z in (2.3, 2.0):
        hi, n = row_lines(high_path, Hs, side, uws, z)
        print(f"villa {villa} {side}: low rows against the {z} m row ({n} pairs)")
        for w in walls:
            uw = uws[w["name"]]
            lo = S.wall_strength(Z[f"w_{w['name']}"])
            D = S.db10(hi[w["name"]]) - S.db10(lo)          # the two reference levels cancel in the median
            solid = (uw >= w["a"] + 0.2) & (uw <= w["b"] - 0.2)
            for d0, d1, _ in w["doors"]:
                solid &= ~((uw > d0 - 0.3) & (uw < d1 + 0.3))
            for o0, o1 in ops:
                solid &= ~((uw > o0 - 0.2) & (uw < o1 + 0.2))
            within = float(np.mean(np.abs(D[solid] - np.median(D[solid])) <= 6)) if solid.any() else float("nan")
            print(f"  wall {w['name']:12s} {w['depth']:5.2f} m: plain wall within 6 dB {within:.2f}")
            s_join = 10 ** (-(D - np.median(D)) / 10)
            for d0, d1, state in w["doors"]:
                c = S.contrast(uw, s_join, d0, d1, w)
                neg = [x for x in (S.contrast(uw, s_join, a, b, w) for a, b in S.solid_windows(w, d1 - d0, ops)) if x is not None]
                if c is not None:
                    print(f"    doorway {state} {d1 - d0:.2f} m: {c:+.1f} dB, share {S.auc([c], neg):.2f} of {len(neg)} solid places")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
