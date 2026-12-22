"""Geometry for the upper floor rule up8.py (simulated villas, nothing fitted). Uses only what is known from outside: walking distance a of the side, antenna heights, floor levels 3.5 m and 7.0 m (assumed: storey 3.5 m), depths of walls already found.
1 places(): where every double bounce of a wall shows. Wall at depth p, way l = a + p, flat sheet H above or below the pair's middle height: depth = root(l^2 + H^2) - a. The depth depends on a, so it moves from side to side; a wall does not.
2 strength(): how strong a wall upstairs can be in one height pair, wall alone = 1. The floor slab below and the ceiling above it send a second wave nearly as strong with the opposite sign. The hung ceiling is not known from outside: heights 2.69 to 2.90 m over the floor and "no hung ceiling" are all tried; the middle and the worst are returned.
3 gap(): how far apart two sides put the same double bounce, in the plan. Under 0.15 m the two sides cannot tell it from a wall.
Usage: python sim/lab/up8_geometry.py      self-test and a table"""
import numpy as np
C0 = 299792458.; F1 = 3.5; ROOF = 7.0; SLAB = .2; HUNG = tuple(F1 + q for q in (2.69, 2.74, 2.79, 2.84, 2.90)); TONES = np.linspace(1.6e9, 4.8e9, 65)
def after(l, H): return float(np.hypot(l, H) - l)
def places(a, h, walls=(), garden=None, top=0., under=0.):
    """[(name, depth)] for one side and one height pair (h = middle height). walls: depths already found. garden: distance house to garden wall, top: its height; its copies only count for antennas under its top."""
    base = [("outer wall", 0.)] + [(f"wall {p:.2f}", p) for p in walls] + ([("GAP", garden), ("2GAP-a", 2 * garden - a), ("2GAP", 2 * garden)] if garden and h < top - .1 else [])
    sheets = [("ground", h), ("floor slab", h - F1), ("roof slab", ROOF - under - h)] if h > F1 else [("ground", h), ("ceiling slab", F1 - under - h)]      # under: 0 in our scans, where a slab is one sheet at 3.5 and 7.0 m; a real slab has its underside about 0.2 m lower
    return [(f"{n} + {s}", p + after(a + p, H)) for n, p in base for s, H in sheets]
def lossy(f, a, b, c, d): return a * (f / 1e9) ** b - 1j * c * (f / 1e9) ** d / (2 * np.pi * f * 8.8541878128e-12)      # ITU-R P.2040, as scan_check.partners
def sheet(f, up, e, t): c = np.sqrt(e - 1 + up ** 2); r = (e * up - c) / (e * up + c); u = np.exp(-4j * np.pi * f / C0 * t * c); return r * (1 - u) / (1 - r * r * u)
def one(R, h, sheets, f=TONES):
    """as scan_check.partners: wall at way R with double bounces over the sheets [(height, material)], largest value within 0.1 m"""
    w = np.hanning(len(f) + 2)[1:-1]; e = np.linspace(-.1, .1, 21)[:, None]; s = np.exp(4j * np.pi * f * e / C0) + 0j
    for at, m in sheets:
        H = abs(at - h); Q = np.hypot(R, H); eps, t = (lossy(f, 5.24, 0, .0462, .7822), SLAB) if m == "slab" else (lossy(f, 2.73, 0, .0085, .9395), .0125); s = s + sheet(f, H / Q, eps, t) * R / Q * 10 ** (-24 * (np.degrees(np.arctan2(H, R)) / 65) ** 2 / 20) * np.exp(4j * np.pi * f * (e - Q + R) / C0)
    return float(np.abs((s * w).sum(1)).max() / w.sum())
def strength(a, p, h, under=0.):
    """(middle, worst) over the unknown ceiling. under: as in places()."""
    v = [one(a + p, h, ((F1, "slab"), (ROOF - under, "slab")))] + [one(a + p, h, ((F1, "slab"), (g, "hung")) if h < g else ((g, "hung"), (ROOF - under, "slab"))) for g in HUNG]; return float(np.median(v)), float(min(v))
def gap(a1, a2, p, H, width):
    """Plan distance between a double bounce of the wall p (seen from side 1) as side 1 and the opposite side 2 draw it."""
    q = width - p; return abs((p + after(a1 + p, H)) - (width - (q + after(a2 + q, H))))
if __name__ == "__main__":
    assert abs(after(3.29, 2.9) - 1.095) < .001 and abs(after(3.29, 3.2) - 1.299) < .001            # seen in G502 back at 1.11 and 1.29 m
    assert abs(one(8., 5.0, ()) - 1) < 1e-9 and gap(2., 2., 5., 0., 12.) < 1e-9
    print("How strong an upper wall can be, wall alone = 0 dB: middle / worst over the unknown ceiling, a = 2.0 m"); P = (1., 2., 4., 6., 9.); print("middle height   " + "".join(f"wall at {p:.0f} m     " for p in P))
    for h in (3.85, 4.0, 4.15, 5.5, 5.65, 5.8, 6.05, 6.175, 6.3): print(f"{h:6.3f} m       " + "".join("{:5.0f} /{:4.0f} dB    ".format(*(20 * np.log10(max(v, 1e-3)) for v in strength(2., p, h))) for p in P))
    print("\nSame double bounce drawn by two opposite sides, distance in the plan (m); house 12 m deep, a = 1.8 and 3.3 m"); 
    for n, H in (("floor slab, pair at 4.0 m", .5), ("floor slab, 5.65 m", 2.15), ("roof slab, 6.175 m", .825)): print(f"  {n:28s}", *(f"wall at {p:.0f} m: {gap(1.8, 3.3, p, H, 12.):.2f}" for p in P))
