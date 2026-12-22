"""Beaver: how big is the echo of a doorway, a shut leaf and each furniture type. CALCULATED, nothing measured.
Physical optics on flat faces (Fresnel integrals in width and height), the floor as a mirror (floor-face corner echo), hollow block walls from block_shape.py
(the simulator's own drawn blocks for G502), doors and furniture as the simulator builds them: thin slabs on every face (ITU-R P.2040 or villa values).
Run: PYTHONPATH=sim:sim/lab .venv/bin/python sim/lab/things_physics.py"""
import os, sys
import numpy as np
from scipy.special import fresnel
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
os.environ.setdefault("HARD", "1"); os.environ.setdefault("VILLA", "G502")
import villa as V, block_shape as B

C0, E0 = 299792458.0, 8.8541878128e-12
F = np.linspace(1.6e9, 4.8e9, 401)
w_ = np.hanning(403)[1:-1]; WIN = w_ / w_.sum()
ROWS = (0.5, 0.8, 1.2, 1.5)
A_DIST = 1.0


def slab(er, sig, d, f=F):
    e = er - 1j * sig / (2 * np.pi * f * E0); n = np.sqrt(e); r = (1 - n) / (1 + n); q = np.exp(-2j * np.pi * f / C0 * d * n)
    den = 1 - r * r * q * q
    return r * (1 - q * q) / den, (1 - r * r) * q / den


ITU = dict(wood=(1.99, 0, .0047, 1.0718), chipboard=(2.58, 0, .0217, .78), plasterboard=(2.73, 0, .0085, .9395),
           marble=(7.074, 0, .0055, .9262), ground=(15.0, -.1, .035, 1.63))


def itu(m, f=F):
    a, b, c, d = ITU[m]; g = f / 1e9
    return a * g ** b, c * g ** d


def block(kind, villa="G502", damp=0.0):
    """Drawn hollow block of the simulator: (R, T) over F, straight on."""
    import hollow
    L, p = hollow.draw(kind, villa, damp)
    per = p["period"]
    fs = F[::5]
    v = np.array([B.layers([(t, [(w, e(q)) for w, e in cc]) for t, cc in L], q, per, 0.0, N=6) for q in fs]).conj()
    R = np.interp(F, fs, v[:, 0].real) + 1j * np.interp(F, fs, v[:, 0].imag)
    T = np.interp(F, fs, v[:, 1].real) + 1j * np.interp(F, fs, v[:, 1].imag)
    return R, T


R_IN, T_IN = block("in")
R_OUT, T_OUT = block("out", damp=float(V.HARD_INFO.get("damp_db", 0.0)))
T2 = np.abs(T_OUT) ** 2                        # two ways through the outer wall (loss only; its delay cancels in the ratios below)

door_sig = V.CUSTOM["door_wood"][1]
_r, _t = slab(2.0, door_sig, 0.02)
_k = 2 * np.pi * F / C0; _h = 0.02
R_DOOR = _r * np.exp(2j * _k * _h) + _t ** 2 * _r * np.exp(-2j * _k * _h) / (1 - _r ** 2 * np.exp(-4j * _k * _h))   # two faces 4 cm apart, phase from the wall's centre plane
R = dict(metal=-np.ones_like(F, complex), chipboard=slab(*itu("chipboard"), 0.018)[0], wood=slab(*itu("wood"), 0.03)[0],
         sofa=slab(1.6, 0.005, 0.10)[0], mattress=slab(2.5, 0.30, 0.20)[0], marble=slab(*itu("marble"), 0.03)[0])
T = dict(metal=np.zeros_like(F), chipboard=np.abs(slab(*itu("chipboard"), 0.018)[1]), wood=np.abs(slab(*itu("wood"), 0.03)[1]),
         sofa=np.abs(slab(1.6, 0.005, 0.10)[1]), mattress=np.abs(slab(2.5, 0.30, 0.20)[1]), door_wood=np.abs(slab(2.0, door_sig, 0.02)[1]))
eg, sg = itu("ground"); n_g = np.sqrt(eg - 1j * sg / (2 * np.pi * F * E0)); G_GND = (1 - n_g) / (1 + n_g)


def F1(x1, x2, xs, r, f=F):
    """Share of an endless mirror's echo given by the strip x1..x2, specular point xs, range r (monostatic)."""
    s = 2.0 / np.sqrt(C0 / f * r)
    S1, C1 = fresnel((np.clip(x1, -60, 60) - xs) * s); S2, C2 = fresnel((np.clip(x2, -60, 60) - xs) * s)
    return ((C2 - C1) - 1j * (S2 - S1)) / (1 - 1j)


def echo(gam, u1, u2, us, z0, z1, h, r, floor=True, add=None):
    """Complex response of a flat upright face (width u1..u2, height z0..z1) seen from height h, range r. Direct mirror echo, plus
    floor-face corner echo (both orders), plus floor-face-floor. Returns list of (response, one-way path length)."""
    out = [(gam * F1(u1, u2, us, r) * F1(z0, z1, h, r) / (2 * r), r)]
    if floor:
        rc = np.hypot(r, h)
        out.append((2 * G_GND * gam * F1(u1, u2, us, rc) * F1(z0, z1, 0.0, rc) / (2 * rc), rc))
        out.append((G_GND ** 2 * gam * F1(u1, u2, us, r) * F1(z0, z1, -h, r) / (2 * r), r))
    return out


def peak(paths, lo=None, hi=None, extra=1.0):
    """Strongest value of the windowed pulse between one-way distances lo..hi (default: all paths +-0.3 m)."""
    rs = [p[1] for p in paths]
    lo = min(rs) - 0.3 if lo is None else lo; hi = max(rs) + 0.3 if hi is None else hi
    r = np.arange(lo, hi, 0.01)
    H = sum(p[0] * np.exp(-2j * np.pi * F * 2 * p[1] / C0) for p in paths) * extra
    env = np.abs(np.exp(2j * np.pi * np.outer(2 * r / C0, F)) @ (WIN * H))
    return float(env.max())


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-12))


REF = peak([(R_OUT / (2 * A_DIST), A_DIST)])                                 # plain outer wall at 1 m


def inner(D, h):
    """Plain inner wall, whole, at depth D behind the outer wall."""
    return peak(echo(R_IN, -60, 60, 0.0, 0.0, 3.5, h, A_DIST + D), extra=T2)


def show_materials():
    band = lambda x: db(np.sqrt(np.mean(np.abs(x) ** 2)))
    print(f"mean |R| over 1.6-4.8 GHz, dB: inner block {band(R_IN):.1f}, outer block {band(R_OUT):.1f}, shut wood door {band(R_DOOR):.1f}, "
          + ", ".join(f"{k} {band(v):.1f}" for k, v in R.items()) + f", floor/ground {band(G_GND):.1f}")
    print("through one face, both ways, dB: " + ", ".join(f"{k} {2 * db(np.sqrt(np.mean(v ** 2))):.1f}" for k, v in T.items()))
    print(f"outer wall, one way, {db(np.sqrt(np.mean(np.abs(T_OUT) ** 2))):.1f} dB (damp {V.HARD_INFO.get('damp_db')} dB included)")


PIECES = [("fridge", "metal", 0.80, 0.0, 1.8), ("washer", "metal", 0.60, 0.0, 0.85), ("metal chair", "metal", 0.43, 0.0, 0.9),
          ("mirror 1.2 m", "metal", 1.20, 0.3, 2.0), ("wardrobe", "chipboard", 1.6, 0.0, 2.2), ("bookshelf", "wood", 1.6, 0.0, 2.0),
          ("sofa, long side", "sofa", 2.8, 0.0, 0.8), ("sofa, end", "sofa", 0.9, 0.0, 0.8), ("bed, side", "mattress", 2.0, 0.0, 0.5),
          ("bed, end", "mattress", 1.4, 0.0, 0.5), ("table top edge", "wood", 1.4, 0.72, 0.76), ("low table edge", "wood", 1.3, 0.40, 0.45),
          ("kitchen units", "chipboard", 3.0, 0.0, 0.9), ("shoe cabinet", "chipboard", 0.9, 0.0, 1.1)]


def furniture_table(D=2.0):
    print(f"\nFront face of one piece at {D} m depth, seen straight on: echo against a whole block wall at the same depth (dB), per antenna row")
    print(f"{'piece':18s}" + "".join(f"{h:>7.1f}" for h in ROWS) + "   best   vs outer wall")
    walls = [inner(D, h) for h in ROWS]
    out = {}
    for name, mat, W_, z0, z1 in PIECES:
        v = [peak(echo(R[mat], -W_ / 2, W_ / 2, 0.0, z0, z1, h, A_DIST + D), extra=T2) for h in ROWS]
        rel = [db(a / b) for a, b in zip(v, walls)]
        out[name] = (rel, db(max(v) / REF))
        print(f"{name:18s}" + "".join(f"{x:7.1f}" for x in rel) + f"{max(rel):7.1f}{db(max(v) / REF):10.1f}")
    print(f"{'whole wall':18s}" + "".join(f"{db(w / REF):7.1f}" for w in walls) + "   (vs outer wall)")
    return out


def doors(sides=("east", "west")):
    Dp = V.OUT["depth"]
    print("\nDoorway: how much weaker the echo is at the doorway's middle than on whole wall (dB), per row; 'shut' = wooden leaf in the frame")
    for side in sides:
        place = dict(west=lambda u: u, east=lambda u: 15.0 - u, back=lambda u: Dp - u, front=lambda u: u)[side]
        ax = "x" if side in ("front", "back") else "y"
        for w in V.WALLS:
            if w["z"][0] > 0.1 or w.get("grp") != "in" or w["axis"] != ax:
                continue
            D = place(w["at"])
            if D <= 0:
                continue
            for d1, d2 in w["doors"]:
                uc = (d1 + d2) / 2
                opens, shuts = [], []
                for h in ROWS:
                    r = A_DIST + D
                    solid = echo(R_IN, -60, 60, 0.0, 0.0, 3.5, h, r)
                    hole = echo(-R_IN, d1 - uc, d2 - uc, 0.0, 0.0, 2.1, h, r)      # take the doorway out of the whole wall
                    leaf = echo(R_DOOR, d1 - uc + 0.02, d2 - uc - 0.02, 0.0, 0.01, 2.09, h, r)
                    s = peak(solid, extra=T2)
                    opens.append(db(s / peak(solid + hole, lo=r - 0.1, hi=r + 0.45, extra=T2)))
                    shuts.append(db(s / peak(solid + hole + leaf, lo=r - 0.1, hi=r + 0.45, extra=T2)))
                print(f"  {side:5s} {w['name']:12s} depth {D:5.2f} m width {d2 - d1:4.2f} m | open " + " ".join(f"{x:5.1f}" for x in opens)
                      + f" | shut " + " ".join(f"{x:5.1f}" for x in shuts) + f" | rows {ROWS}")


def shadows():
    print("\nShadow on a wall behind the piece, two ways, straight through (dB): a box has a front and a back face")
    for k, v in T.items():
        t = db(np.sqrt(np.mean(v ** 2)))
        print(f"  {k:10s} {(4 if k != 'door_wood' else 4) * t:7.1f}" + ("  (metal: nothing gets through)" if k == "metal" else ""))
    for k, t, er, sg in (("sofa", 0.10, 1.6, 0.005), ("mattress", 0.20, 2.5, 0.3)):
        extra = 2 * t * (np.sqrt(er) - 1)
        print(f"  {k}: the wall behind also looks {100 * extra:.0f} cm deeper (two faces of {t} m, eps {er})")


if __name__ == "__main__":
    show_materials()
    furniture_table(2.0)
    doors()
    shadows()
