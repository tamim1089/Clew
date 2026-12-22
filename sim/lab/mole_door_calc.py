"""Mole: eight door questions by physical optics (flat faces, G502 hollow block wall, nothing measured). Dip = dB weaker than whole wall at the opening's middle.
PREDICTIONS before the run: hatch dims rows 1.2/1.5 by 5 dB or more and row 0.5 by 1 dB or less; a metal chair or washer 0.5 m behind an open doorway cuts the dip below 5 dB at low rows;
wood frame is 10 dB or more under the leaf; hollow and solid leaf differ by less than the -24 dB clutter; double door with one leaf open reads between shut and open.
Run: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_door_calc.py"""
import numpy as np
import things_physics as P

ROWS, F, C0, db = P.ROWS, P.F, P.C0, P.db
W = P.WIN
M = -np.ones_like(F, complex)


def dips(extra_paths, D=1.6, w=0.9, z=(0.0, 2.1), leaf=None):
    out = []
    for h in ROWS:
        r = 1.0 + D
        solid = P.echo(P.R_IN, -60, 60, 0.0, 0.0, 3.5, h, r)
        hole = P.echo(-P.R_IN, -w / 2, w / 2, 0.0, z[0], z[1], h, r, floor=z[0] == 0)
        more = extra_paths(h, r)
        out.append(db(P.peak(solid, extra=P.T2) / P.peak(solid + hole + more, lo=r - 0.1, hi=r + 0.45, extra=P.T2)))
    return out


fmt = lambda v: " ".join(f"{x:5.1f}" for x in v)
none = lambda h, r: []
print("rows", ROWS)
print("open 0.9 m doorway                 ", fmt(dips(none)))
print("shut wood leaf                     ", fmt(dips(lambda h, r: P.echo(P.R_DOOR, -.43, .43, 0, .01, 2.09, h, r))))
print("kitchen hatch 0.9 x 0.6, 1.0-1.6 m ", fmt(dips(none, z=(1.0, 1.6))))
for name, w_, z1 in (("metal chair", .43, .9), ("washer", .6, .85)):
    for back in (0.5, 1.0):
        print(f"open + {name} {back} m behind      ", fmt(dips(lambda h, r: P.echo(M, -w_ / 2, w_ / 2, 0, 0, z1, h, r + back))))
print("sliding, half (0.45 m open + glass)", fmt(dips(lambda h, r: P.echo(P.slab(6.3, .02, .008)[0], 0.0, .45, 0, .01, 2.09, h, r), w=0.9)))
print("double 1.4 m, one leaf shut        ", fmt(dips(lambda h, r: P.echo(P.R_DOOR, -.70, 0.0, 0, .01, 2.09, h, r), w=1.4)))
print("double 1.4 m, both open            ", fmt(dips(none, w=1.4)))
print("double 1.4 m, both shut            ", fmt(dips(lambda h, r: P.echo(P.R_DOOR, -.68, .68, 0, .01, 2.09, h, r), w=1.4)))

pk = lambda g, u: P.peak(P.echo(g, -u / 2, u / 2, 0.0, 0.0, 2.1, 1.2, 3.0), extra=P.T2)
wall = P.inner(2.0, 1.2)
leaf = pk(P.R_DOOR, .9)
for name, g in (("wood", P.R["wood"]), ("steel", M)):
    print(f"5 cm {name} frame strip: {db(pk(g, .05) / wall):6.1f} dB vs wall, {db(pk(g, .05) / leaf):6.1f} dB vs wood leaf")


def left(a, b):
    """part of leaf a that no scaled copy of leaf b explains, dB against the block wall's mean echo"""
    rms = lambda x: np.sqrt(np.sum(W * np.abs(x) ** 2))
    res = []
    for tau in np.arange(-1.5e-9, 1.5e-9, 0.01e-9):      # the face's exact depth is unknown, so a shift is free
        m = b * np.exp(-2j * np.pi * F * tau)
        res.append(rms(a - np.vdot(m * W, a) / np.vdot(m * W, m) * m))
    return db(min(res) / rms(P.R_IN))


ha, ta = P.slab(2.0, P.door_sig, 0.004)
k = 2 * np.pi * F / C0
hollow = ha + ta ** 2 * ha * np.exp(-2j * k * .032) / (1 - ha ** 2 * np.exp(-2j * k * .032))
solid = P.slab(2.0, P.door_sig, 0.04)[0]
glass = P.slab(6.3, .02, .008)[0]
print(f"hollow leaf against solid leaf, part that differs: {left(hollow, solid):6.1f} dB under the wall echo")
print(f"8 mm glass against metal, part that differs:       {left(glass, M):6.1f} dB under the wall echo")
