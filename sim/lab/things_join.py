"""Beaver: the join test of my blueprint (2026-12-22). The row above the door head (2.3 m) as the reference an officer can record.
All data SIMULATED. Rules fixed on 2026-12-22 before the first run:
  low rows  = the low-row scan (0.5 to 1.5 m), pictures taken from the cache of things_score.py (version v1_base, house as it is)
  high row  = pairs with both antennas at 2.3 m from a ground wall scan of the same villa and side (rows 2.0 and 2.3 m), 1 uW noise added
  doors     = D(u) = high row dB minus low rows dB along each true inner wall, minus its median; a doorway scores by median D inside
              minus median D beside it. Share = share of solid places of the same wall that score lower.
  pass      = that share is higher than with the low rows alone, and on plain wall |D - median| <= 6 dB at 8 places in 10
              (correction posted 20:25: the sealed blueprint asked for 3 dB more contrast, which a subtraction cannot give)
  furniture = marks of the low rows as things_score.py finds them; a mark is dropped when the high row is as strong at the same place
              (within 0.1 m in depth, each against its own outer wall, high >= low - 3 dB)

  things_join.py G502 east results/neon/raw_hollow_G502_east_d100_noext_fb40.npz"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import things_score as S

ZHIGH = (2.2, 2.3, 2.4)


def high_part(path, Hs, side, uws):
    q = S.load(path, 7)
    keep = (q["tx"][:, 2] >= 2.2) & (q["rx"][:, 2] >= 2.2)
    q = dict(q, H=q["H"][keep], tx=q["tx"][keep], rx=q["rx"][keep])
    P, dL, f0 = S.compress(q["H"], q["f"])
    all_pairs = np.ones(len(q["tx"]), bool)
    lines = {}
    for w in S.walls_of(Hs, side):
        uw = uws[w["name"]]
        dd, zz = np.meshgrid(w["depth"] + S.DELTA, ZHIGH, indexing="ij")
        val = np.zeros((1, len(ZHIGH), len(uw), len(S.DELTA)), np.complex64)
        for i, u in enumerate(uw):
            v = S.focus_column([P], dL, f0, q["tx"], q["rx"], q["a"], u, dd.ravel(), zz.ravel(), all_pairs)[0]
            val[0, :, i] = v.reshape(len(S.DELTA), len(ZHIGH)).T
        lines[w["name"]] = S.wall_strength(val)
    L, deep, *_ = S.side_geom(Hs, side)
    u = np.arange(0.0, L + 1e-9, S.DU); d = np.arange(0.05, min(deep - 0.15, S.DMAX) + 1e-9, S.DD)
    dd, zz = np.meshgrid(d, ZHIGH, indexing="ij")
    pic = np.zeros((len(u), len(d)), np.float32)
    for i, ui in enumerate(u):
        v = S.focus_column([P], dL, f0, q["tx"], q["rx"], q["a"], ui, dd.ravel(), zz.ravel(), all_pairs)[0]
        pic[i] = (np.abs(v.reshape(len(d), len(ZHIGH))) ** 2).mean(1)
    ref = []
    for ui in np.arange(1.0, L - 1.0, 0.25):
        if any(a - 0.3 < ui < b + 0.3 for a, b in Hs["openings"].get(side, [])):
            continue
        near = np.arange(-0.05, 0.051, 0.01)
        v = S.focus_column([P], dL, f0, q["tx"], q["rx"], q["a"], ui, near, np.full(len(near), 2.3), all_pairs)[0]
        ref.append(np.abs(v).max() ** 2)
    return lines, u, d, pic, float(np.median(ref)), int(keep.sum())


def main(villa, side, high_path):
    S.forbid(villa)
    Hs = S.house_from_villa(villa)
    cache = os.path.join(S.OUT_DIR, "cache")
    Z = np.load(os.path.join(cache, f"{villa}_low_{side}_v1_base.npz"))
    Zn_path = os.path.join(cache, f"{villa}_low_{side}_{S.NOISE}.npz")
    Zn = np.load(Zn_path) if os.path.exists(Zn_path) else None
    walls = S.walls_of(Hs, side)
    uws = {w["name"]: Z[f"uw_{w['name']}"] for w in walls}
    lines, u, d, pic, ref_hi, n_hi = high_part(high_path, Hs, side, uws)
    ref_lo = float(Z["ref"])
    ops = Hs["openings"].get(side, [])
    res = dict(villa=villa, side=side, high=os.path.abspath(high_path), high_pairs=n_hi, doors=[], walls={})
    print(f"villa {villa} {side}: high row {n_hi} pairs from {os.path.basename(high_path)}")
    for w in walls:
        uw = uws[w["name"]]
        lo = S.wall_strength(Z[f"w_{w['name']}"]); hi = lines[w["name"]]
        D = S.db10(hi / ref_hi) - S.db10(lo / ref_lo)
        solid = np.ones(len(uw), bool) & (uw >= w["a"] + 0.2) & (uw <= w["b"] - 0.2)
        for d0, d1, _ in w["doors"]:
            solid &= ~((uw > d0 - 0.3) & (uw < d1 + 0.3))
        for o0, o1 in ops:
            solid &= ~((uw > o0 - 0.2) & (uw < o1 + 0.2))
        spread_join = float(np.mean(np.abs(D[solid] - np.median(D[solid])) <= 6)) if solid.any() else None
        lo_db = S.db10(lo / ref_lo)
        spread_low = float(np.mean(np.abs(lo_db[solid] - np.median(lo_db[solid])) <= 6)) if solid.any() else None
        res["walls"][w["name"]] = dict(depth=round(w["depth"], 2), within6_join=spread_join, within6_low=spread_low)
        print(f"  plain wall {w['name']:12s} at {w['depth']:5.2f} m: within 6 dB of its median: low rows {spread_low:.2f}, minus high row {spread_join:.2f}")
        s_join = 10 ** (-(D - np.median(D)) / 10)          # so that contrast() returns inside minus beside of D
        for d0, d1, state in w["doors"]:
            out = dict(wall=w["name"], depth=round(w["depth"], 2), width=round(d1 - d0, 2), state=state)
            for name, s in (("low", lo), ("join", s_join)):
                c = S.contrast(uw, s, d0, d1, w)
                neg = [x for x in (S.contrast(uw, s, a, b, w) for a, b in S.solid_windows(w, d1 - d0, ops)) if x is not None]
                out[name] = dict(score=None if c is None else round(c, 1), share=None if c is None else S.auc([c], neg),
                                 dprime=None if c is None or len(neg) < 3 else round(float((c - np.mean(neg)) / (np.std(neg) + 1e-9)), 2))
            res["doors"].append(out)
            fmt = lambda x: "-" if x is None else f"{x:+.1f} dB, share {x:.2f}"
            print(f"  doorway {w['name']:12s} {state} {d1 - d0:.2f} m: low rows {out['low']['score']} dB, share {out['low']['share']}, d' {out['low']['dprime']} | "
                  f"minus high row {out['join']['score']} dB, share {out['join']['share']}, d' {out['join']['dprime']}")

    N = len(Hs["pieces"])
    marks = S.marks_from(Z, Zn, side, Hs)
    kept = []
    for sc, um, dm, lev in marks:
        i = int(np.argmin(np.abs(u - um))); j = np.abs(d - dm) <= 0.1
        high_lev = S.db10(pic[i, j].max() / ref_hi)
        if high_lev < lev - 3:
            kept.append((sc, um, dm, lev))
    for name, mk in (("low rows", marks), ("after the high-row rule", kept)):
        merged = S.merge_marks({side: mk}, Hs)[:N]
        hm = S.match(merged, Hs["pieces"], "mid"); hf = S.match(merged, Hs["pieces"], "foot")
        walls_near = sum(S.near_wall(m, Hs) for m in merged)
        res[f"furniture {name}"] = dict(marks=len(merged), found_mid=len(hm), found_foot=len(hf), near_wall=walls_near,
                                        names=[Hs["pieces"][k]["name"] for k in hm.values()])
        print(f"  furniture, {name:24s}: {len(merged)} marks, {len(hm)} of {N} pieces (box middle), {len(hf)} (footprint), "
              f"{walls_near} marks on a wall line | {', '.join(res[f'furniture {name}']['names'])}")
    os.makedirs(S.OUT_DIR, exist_ok=True)
    out = os.path.join(S.OUT_DIR, f"join_{villa}_{side}.json")
    json.dump(res, open(out, "w"), indent=1)
    print("written", out)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
