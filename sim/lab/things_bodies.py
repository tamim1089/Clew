"""Beaver: how loud is each body (or cat, or shoe) in a two-version difference, next to each furniture piece. SIMULATED data.
Same measure as the frozen scorer's furniture echo (things_score.py, 'WITH TWO VERSIONS'), applied to the living things; this file is
new, written after the west v4 scan arrived, and changes nothing in the frozen scorer. Run after 'things_score.py images G502':
.venv/bin/python sim/lab/things_bodies.py G502 west v4_people [v5_cat_shoe]"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import things_score as S

villa, side, versions = sys.argv[1], sys.argv[2], sys.argv[3:]
C = os.path.join(S.OUT_DIR, "cache")
load = lambda v: np.load(os.path.join(C, f"{villa}_low_{side}_{v}.npz"), allow_pickle=True)
Hs = S.house_from_villa(villa)
L, deep, axis, place, house = S.side_geom(Hs, side)
base = load("v1_base"); noise = load("noise")
u, d, ref = base["u"], base["d"], float(base["ref"])
db = lambda x: 10 * np.log10(np.maximum(x, 1e-30))
nz = (np.abs(noise["img"]) ** 2).mean((0, 1)); clut = (np.abs(base["img_bg"]) ** 2).mean((0, 1))
furn = load("v2_no_furn")
F_diff = (np.abs(base["img"] - furn["img"]) ** 2).mean((0, 1))


def at(box, diff, du=0.0):
    x0, x1, y0, y1 = box[:4]
    d0, d1 = sorted((place(x0 if axis == "y" else y0), place(x1 if axis == "y" else y1)))
    u0, u1 = (y0, y1) if axis == "y" else (x0, x1)
    iu = (u >= u0 + du - 0.1) & (u <= u1 + du + 0.1); jd = (d >= d0 - 0.15) & (d <= min(d0 + 0.3, d1 + 0.15))
    if not iu.any() or not jd.any():
        return None
    e = np.max(diff[np.ix_(iu, jd)]); c = np.median(clut[np.ix_((u >= u0 + du - 1.5) & (u <= u1 + du + 1.5), jd)])
    return dict(depth=round(float(d0), 2), echo=float(db(e / ref)), noise=float(db(e / np.median(nz[:, jd]))), clutter=float(db(e / c)), e=float(e))


print(f"{villa} {side}: furniture echoes (v1 minus v2), dB against the outer wall")
big = [at(p["box"], F_diff) for p in Hs["pieces"]]
big = sorted([r["echo"] for r in big if r], reverse=True)
print(f"  {len(big)} pieces: loudest {big[0]:.1f}, median {np.median(big):.1f}, quietest {big[-1]:.1f}")
for v in versions:
    a = load(v)
    diff = (np.abs(a["img"] - base["img"]) ** 2).mean((0, 1))
    things = S.LIVING.get((villa, v), [])
    print(f"  {v} minus v1:")
    for t in things:
        name, box = t
        r = at(box, diff)
        if r is None:
            print(f"    {name:12s} outside the picture (deeper than {d.max():.1f} m or off the wall)"); continue
        ctrl = [c["e"] for c in (at(box, diff, du) for du in (-3.0, -2.0, -1.5, 1.5, 2.0, 3.0)) if c]
        over_ctrl = db(r["e"] / max(ctrl)) if ctrl else float("nan")
        print(f"    {name:12s} depth {r['depth']:5.2f} m: {r['echo']:6.1f} dB vs outer wall, {r['noise']:5.1f} dB over noise, {r['clutter']:+5.1f} dB over one-scan clutter, {over_ctrl:+5.1f} dB over the loudest of 6 same-size empty spots")
