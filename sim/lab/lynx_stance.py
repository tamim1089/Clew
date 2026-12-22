"""Lynx: where two men stand. Static echoes from the garden wall (1.96 m, ends 2 m past the house) and the house front, against a sitting person. Calculated, 2.45 GHz, 14 dBm e.i.r.p.
Both walls are flat mirrors that END; the Fresnel integral gives what is left past the end or over the top. House front -8 dB, block 12.5 dB a passage (more when slanted), garden wall 13.5 dB a passage, breathing -5 dB, 0.3 m2."""
import numpy as np
from scipy.special import fresnel
lam = .122; EIRP = G = 14; L = lambda x: 10 * np.log10(x); W_H, GH = 15.0, 1.96
def F(v): S, C = fresnel(v); return complex(C + .5, S + .5) / (1 + 1j)              # part of a flat mirror from far off up to v: 0 none, 1 whole
def span(u_lo, u_hi): return abs(F(u_hi) - F(u_lo))
def mirror(a, b, h, y, xlo, xhi, ztop, rdb):
    d1, d2 = y - a[1], y - b[1]; xm = a[0] + (b[0] - a[0]) * d1 / (d1 + d2); tot = np.hypot(b[0] - a[0], d1 + d2)
    k = np.sqrt(2 * tot / (lam * (tot / 2) ** 2))
    f = span((xlo - xm) * k * (d1 + d2) / tot, (xhi - xm) * k * (d1 + d2) / tot) * span(-30, (ztop - h) * k)
    return EIRP + G + L((lam / (4 * np.pi * tot)) ** 2) + rdb + 20 * np.log10(max(f, 1e-6)), tot
def person(a, b, h, P):
    d1, d2 = np.hypot(*(P - a)), np.hypot(*(b - P)); wall = lambda u, d: 12.5 * d / max(abs(P[1] - u[1]), 1e-6) * 1.0 if True else 0
    return EIRP + G + L(lam ** 2 * .3 / (4 * np.pi) ** 3) - 20 * np.log10(d1 * d2) - wall(a, d1) - wall(b, d2) - 27 - 5, d1 + d2
def row(xa, xb, h, P=np.array((7.5, 5.))):
    a, b = np.array((xa, -22.1)), np.array((xb, -22.1)); p, lp = person(a, b, h, P)
    g, lg = mirror(a, b, h, -2.1, -2., 17., GH, -8); w, lw = mirror(a, b, h, 0., 0., W_H, 30., -8); s = max(g, w)
    return p, g, w, lg, lw, lp, s - p
print("pair on the street (x of the two, house 0 to 15) | height | person | garden wall | house front | strongest over person | paths: garden, house, person m")
for xa, xb in ((2.5, 12.5), (10, 26), (12, 28), (14, 30), (16, 30)):
    for h in (1.5, 2.8, 6.0):
        p, g, w, lg, lw, lp, o = row(xa, xb, h); print(f"  {xa:4}, {xb:4}  mid {(xa+xb)/2:4} | {h} | {p:6.1f} | {g:5.0f} | {w:5.0f} | {o:3.0f} | {lg:.0f}, {lw:.0f}, {lp:.0f}")
print("person at other places, pair 12 and 28, 2.8 m:", " ".join(f"({x},{y}) {row(12, 28, 2.8, np.array((x, y)))[0]:.0f}" for x in (1, 7.5, 14) for y in (2, 5, 10)))
print("person at other places, pair 2.5 and 12.5, 2.8 m:", " ".join(f"({x},{y}) {row(2.5, 12.5, 2.8, np.array((x, y)))[0]:.0f}" for x in (1, 7.5, 14) for y in (2, 5, 10)))
