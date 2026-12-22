"""Mole: read Beaver's cached pictures of G502 west (base and no furniture). Where does the difference show, and how big is it where nothing could have changed?
Read only. Run: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_diff.py"""
import numpy as np
import things_score as S

Hs = S.house_from_villa("G502")
C = "docs/debate/agents/things/cache/G502_low_west_"
a, b, zn = (np.load(C + v + ".npz") for v in ("v1_base", "v2_no_furn", "noise"))
u, d, ref = a["u"], a["d"], float(a["ref"])
L, deep, axis, place, house = S.side_geom(Hs, "west")
diff = (np.abs(a["img"] - b["img"]) ** 2).mean((0, 1))
base = (np.abs(a["img"]) ** 2).mean((0, 1))
noise = (np.abs(zn["img"]) ** 2).mean((0, 1))
dist = np.full((len(u), len(d)), 9.0)       # distance to the nearest piece footprint
shade = np.zeros((len(u), len(d)), bool)    # at or behind some piece
U, D = np.meshgrid(u, d, indexing="ij")
for p in Hs["pieces"]:
    x0, x1, y0, y1 = p["box"][:4]
    d0, d1 = sorted((place(x0 if axis == "y" else y0), place(x1 if axis == "y" else y1)))
    u0, u1 = (y0, y1) if axis == "y" else (x0, x1)
    dist = np.minimum(dist, np.hypot(np.maximum.reduce([u0 - U, U - u1, 0 * U]), np.maximum.reduce([d0 - D, D - d1, 0 * D])))
    shade |= (U > u0 - 0.5) & (U < u1 + 0.5) & (D > d0 - 0.3)
med = lambda x, m: float(10 * np.log10(np.median(x[m]) / ref))
for name, m in (("on a piece (within 0.1 m)", dist < 0.1), ("0.5 to 1 m from any piece", (dist > 0.5) & (dist < 1.0)),
                ("more than 1 m from any piece", dist > 1.0), ("in front of every piece (nothing should change)", ~shade & (dist > 0.5))):
    print(f"{name:48s} cells {m.sum():5d}: difference {med(diff, m):6.1f}, one scan {med(base, m):6.1f}, noise {med(noise, m):6.1f} dB against outer wall; difference minus scan {med(diff, m) - med(base, m):+.1f}")
