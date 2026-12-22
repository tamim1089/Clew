"""Mole: stairs seen from the front, and what a shut wood door has that a block wall has not. CALCULATED, flat faces, nothing measured.
Run: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/mole_stairs_doors.py"""
import numpy as np
import things_physics as P

F, C0, db = P.F, P.C0, P.db
W = P.WIN
lam = C0 / 3.2e9
A = 1.0                      # antennas 1 m from the outer wall
Y0 = 0.6                     # first riser, metres behind the outer wall


def rms(x):
    return float(np.sqrt(np.sum(W * np.abs(x) ** 2)))


def corner(gam2, h, i, rise, run, width=1.6):
    """Riser of step i on the tread under it: a right-angle corner, width along x. Effective mirror height 2*min(rise cos, run sin)."""
    y, z = A + Y0 + i * run, i * rise
    R = np.hypot(y, h - z)
    if h - z <= 0:
        return None
    phi = np.arctan2(h - z, y)
    ell = 2 * min(rise * np.cos(phi), run * np.sin(phi))
    resp = gam2 * P.F1(-width / 2, width / 2, 0.0, R) * P.F1(-ell / 2, ell / 2, 0.0, R) / (2 * R)
    wall = P.R_IN * P.T2 ** 0.5 / (2 * R)                      # whole block wall at the same range, behind the outer wall too
    return R, db(rms(resp * P.T2 ** 0.5) / rms(wall)), np.degrees(phi)


ec, sg = 5.24, 0.0462 * 3.2 ** 0.7822
G_con = abs((1 - np.sqrt(ec - 1j * sg / (2 * np.pi * 3.2e9 * 8.854e-12))) / (1 + np.sqrt(ec - 1j * sg / (2 * np.pi * 3.2e9 * 8.854e-12))))
GAM = dict(concrete=G_con ** 2, marble_on_concrete=float(np.mean(np.abs(P.R["marble"]))) ** 2, steel=1.0)
print(f"STAIRS from the front, first riser {Y0} m behind the outer wall, width 1.6 m. dB against a whole block wall at the same range. Depth cell 4.7 cm.")
for label, rise, run in (("simulator rise 0.25 run 0.28", 0.25, 0.28), ("UAE code rise 0.175 run 0.28", 0.175, 0.28)):
    print(label)
    for h in P.ROWS:
        v = [c for c in (corner(GAM["concrete"], h, i, rise, run) for i in range(1, 16)) if c]
        if not v:
            continue
        rng = [c[0] for c in v]
        gaps = [100 * abs(b - a) for a, b in zip(rng, rng[1:])]
        print(f"  row {h}: {len(v)} corners; concrete dB " + " ".join(f"{c[1]:.0f}" for c in v)
              + "; path steps cm " + " ".join(f"{g:.0f}" for g in gaps))
for m, g in GAM.items():
    print(f"  {m}: {db(g / GAM['concrete']):+.1f} dB against bare concrete")


# ---------------- shut door against block wall
def shape_left(sig, ref):
    """Share of sig that no scaled and shifted copy of ref explains (power ratio, dB)."""
    best = 1.0
    for tau in np.arange(-1.5e-9, 1.5e-9, 0.01e-9):
        m = ref * np.exp(-2j * np.pi * F * tau)
        g = np.vdot(m * W, sig) / np.vdot(m * W, m)
        best = min(best, (rms(sig - g * m) / rms(sig)) ** 2)
    return 10 * np.log10(best)


wall_lv = db(rms(P.R_IN))
r_hollow = None
ha, ta = P.slab(2.0, P.door_sig, 0.004)
k = 2 * np.pi * F / C0
gap = 0.032
r_h = ha + ta ** 2 * ha * np.exp(-2j * k * gap) / (1 - ha ** 2 * np.exp(-2j * k * gap))
solid = P.slab(2.0, P.door_sig, 0.04)[0]
glass = P.slab(6.3, 0.02, 0.008)[0]
print("\nSHUT LEAF against the block wall beside it. level = dB against the wall; shape = part of the leaf echo a scaled, shifted wall echo cannot copy")
for name, r in (("solid 4 cm wood", solid), ("hollow wood leaf", r_h), ("8 mm glass", glass), ("metal", -np.ones_like(F, complex))):
    lv = db(rms(r)) - wall_lv
    s = shape_left(r, P.R_IN)
    s_flat = shape_left(r, np.ones_like(F, complex))
    print(f"  {name:17s} level {lv:+5.1f} dB, shape differs from wall by {s:5.1f} dB -> that part sits {lv + s:+5.1f} dB under the wall echo;"
          f" differs from a plain mirror by {s_flat:5.1f} dB")
for name, d, er in (("wood leaf 4 cm", 0.04, 2.0), ("block wall 10 cm, its web material", 0.10, 4.0)):
    print(f"  two faces of {name}: {100 * d * np.sqrt(er):.0f} cm apart in path, {d * np.sqrt(er) / 0.047:.1f} depth cells")

print("\nSMALL PARTS of a shut door at 2 m depth, row 1.2 m: dB against the whole wall, and against a 0.9 x 2.1 m wood leaf")
r = A + 2.0


def pk(gam, u, z0, z1):
    return P.peak(P.echo(gam, -u / 2, u / 2, 0.0, z0, z1, 1.2, r), extra=P.T2)


wall = P.inner(2.0, 1.2)
leaf = pk(P.R_DOOR, 0.9, 0.0, 2.1)
M = -np.ones_like(F, complex)
for name, u, z0, z1 in (("steel frame strip 5 cm x 2.1 m", 0.05, 0.0, 2.1), ("handle plate 3 x 15 cm", 0.15, 0.99, 1.02),
                        ("hinge 3 x 10 cm", 0.03, 1.55, 1.65), ("lock box 9 x 9 cm", 0.09, 0.96, 1.05), ("floor gap 1 cm x 0.9 m", 0.9, 0.0, 0.01)):
    e = pk(M, u, z0, z1)
    print(f"  {name:32s} {db(e / wall):6.1f}  vs leaf {db(e / leaf):6.1f}")
print(f"  whole shut wood leaf             {db(leaf / wall):6.1f}")
