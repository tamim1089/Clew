"""Mole: my door rows redone for 20 m outside the garden wall. Calculated (physical optics, flat faces, G502 block wall), no noise, no clutter, nothing measured.
Fixed 2026-12-22 23:4x after Finch's check: db() is 20 log and was fed power ratios, so every dB from the first run was doubled.
Along the wall the picture is focused (width lambda R / 2L); in height it is not: a level wall answers from a Fresnel patch at the antenna's own height.
Floor bounce left out. Dip = dB weaker than whole wall at the opening's middle, peak taken from 0.10 m before to 0.45 m behind the wall (same gate as at 1 m).
Run: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_far_rows.py"""
import numpy as np
import things_physics as P

F, C, db = P.F, P.C0, P.db
W = P.WIN; R = 27.0; ROWS = (1.2, 1.5, 2.3, 2.8); M = -np.ones_like(F, complex); Z = np.arange(0.0, 3.5, 0.005)
k = 2 * np.pi * F / C
gate = np.arange(-0.10, 0.451, 0.01)


def col(z0, z1, h, r):
    """height integral of one column part, per tone"""
    z = Z[(Z >= z0) & (Z < z1)]
    return np.exp(-1j * np.outer(k, (z - h) ** 2 / r)).sum(1) * 0.005


def peak(s, back=0.0):
    return np.abs(np.exp(1j * np.outer(gate - back, 2 * k)) @ (W * s)).max()


def dips(z=(0.0, 2.1), leaf=None, leafshare=1.0, behind=None, h_rows=ROWS):
    out = []
    for h in h_rows:
        solid = P.R_IN * col(0, 3.5, h, R)
        s = solid - P.R_IN * col(z[0], z[1], h, R)
        if leaf is not None: s = s + leafshare * leaf * col(z[0], z[1], h, R)
        total = np.exp(1j * np.outer(gate, 2 * k)) @ (W * s)
        if behind is not None:
            top, back, share = behind
            total = total + np.exp(1j * np.outer(gate - back, 2 * k)) @ (W * share * M * col(0, top, h, R + back))
        out.append(db(peak(solid) / np.abs(total).max()))
    return out


fmt = lambda v: " ".join(f"{x:5.1f}" for x in v)
print("rows", ROWS, "m; antennas", R, "m from the wall")
print("open doorway                        ", fmt(dips()))
print("shut wood leaf                      ", fmt(dips(leaf=P.R_DOOR)))
print("shut steel leaf                     ", fmt(dips(leaf=M)))
print("kitchen hatch 1.0-1.6 m             ", fmt(dips(z=(1.0, 1.6))))
print("glass pane (closed half of a slider)", fmt(dips(leaf=P.slab(6.3, .02, .008)[0])))
for name, top, share in (("metal chair", 0.9, 0.43 / 0.9), ("washer", 0.85, 0.6 / 0.9)):
    for back in (0.5, 1.0):
        print(f"open + {name} {back} m behind       ", fmt(dips(behind=(top, back, share))))

# things narrower than or near the focused width: focused response of a strip of width a against a long wall, walk 12 m
x = np.arange(-6, 6, 0.005); ants = np.arange(-6, 6.01, 0.1)


def narrow(a):
    tap = np.cos(np.pi / 2 * np.abs(ants) / 6) ** 2; fr = F[::8]; out = []
    for wid in (a, 12.0):
        s = x[np.abs(x) < wid / 2]; tot = 0
        for f in fr:
            kk = 2 * np.pi * f / C
            tot = tot + (tap @ (np.exp(-2j * kk * np.sqrt((ants[:, None] - s[None]) ** 2 + R ** 2)).sum(1) * np.exp(2j * kk * np.sqrt(ants ** 2 + R ** 2))))
        out.append(abs(tot))
    return out[0] / out[1]


s5 = narrow(0.05); s12 = narrow(1.2); s6 = narrow(0.6)
rm = lambda g: np.sqrt(np.sum(W * np.abs(g) ** 2))
print(f"focused strip against long wall: 5 cm {db(s5):.1f} dB, 0.6 m {db(s6):.1f} dB, 1.2 m {db(s12):.1f} dB")
for name, g in (("wood", P.R["wood"]), ("steel", M)):
    print(f"5 cm {name} frame strip, full height: {db(s5 * rm(g) / rm(P.R_IN)):6.1f} dB against block wall")
full = lambda h: rm(col(0, 3.5, h, R))
for name, wide, z0, z1 in (("table edge 1.2 m wide, 4 cm thick at 0.75 m", s12, 0.73, 0.77), ("wall mirror 0.6 x 0.9 m at 1.0-1.9 m", s6, 1.0, 1.9), ("wall mirror 1.2 x 1.0 m at 0.9-1.9 m", s12, 0.9, 1.9)):
    g = P.R["wood"] if "table" in name else M
    print(f"{name}: against block wall by row", fmt([db(wide * rm(g * col(z0, z1, h, R)) / rm(P.R_IN * col(0, 3.5, h, R))) for h in ROWS]))
print("a leaf or wall turned by an angle flashes to an antenna this far along from straight in front:", "  ".join(f"{a} deg {R * np.tan(np.radians(a)):.1f} m" for a in (5, 10, 20, 30, 45)))
print("focused width at 3.2 GHz: middle of a 12 m walk", round(100 * .0937 * R / (2 * 12), 1), "cm; at the walk's end (one side only, 6 m)", round(100 * .0937 * R / (2 * 6), 1), "cm")
