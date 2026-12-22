"""Furnished UAE villa for one-side Clew (milestone M0).

One source of truth for geometry, materials, furniture, people, a cat and shoes.
Coordinates in metres: x runs along the street (walking) side, y runs into the house, z up.
Facade at y = 0, back wall at y = 12, side walls at x = 0 and x = 15. Two floors of 3.5 m.
A 2.5 m hollow-block boundary wall stands at y = -2.0; the officer walks at y = -3.0.

Walls are planes at their centre line with a slab thickness (Sionna RT thin-slab model).
Wall material "hollow_block" is an equivalent slab fitted to NIST IR 6055 (203 mm hollow block,
one way 11.3 / 15.0 / 14.9 dB at 2 / 3 / 5 GHz): relative permittivity 3.5,
conductivity 0.0543 * f_GHz^0.268 S/m (fit 2026-12-12; slab formula gives 12.2 / 13.6 / 15.4 dB).

Usage: python sim/villa.py truth      -> results/oneside/villa_truth.json
"""
import json, os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLOOR = [(0.0, 3.5), (3.5, 7.0)]
SLAB_T = 0.20
DOOR_TOP = 2.1
EXT_T, INT_T, BND_T = 0.20, 0.10, 0.20       # hollow-block layer thickness (render and insulation ignored)
WALK_Y, BOUNDARY_Y, BOUNDARY_H = float(os.environ.get("WALK_Y", "-3.0")), -2.0, 2.5   # WALK_Y: a second walk further out

HB_EPS, HB_C, HB_D = 3.5, 0.0543, 0.268


def hb_sigma(f_hz):
    return HB_C * (f_hz / 1e9) ** HB_D


# Custom materials (relative permittivity, conductivity S/m, slab thickness m). Status: assumed unless noted.
CUSTOM = {
    "human":    (50.0, 1.5, 0.25),     # tissue, as in the earlier people runs
    "sofa":     (1.6, 0.005, 0.10),    # foam and fabric over a wooden frame
    "mattress": (2.5, 0.30, 0.20),     # spring mattress, a lossy grid of steel coils
    "leather":  (3.0, 0.01, 0.01),     # shoes
    "lowe":     (6.0, 2.0e3, 1.0e-5),  # silver low-e coating on glass, tuned for about 30 dB at 3 GHz (measured 26 to 56 dB, source)
}

# Each wall: axis 'x' runs along x at fixed y (faces the walker); axis 'y' runs along y at fixed x.
# doors: (start, end) along the wall, floor to floor + DOOR_TOP. windows: (start, end, z0, z1, material).
WALLS = [
    # outer shell, both floors
    dict(name="facade", axis="x", at=0.0, a=0.0, b=15.0, z=(0, 7), t=EXT_T, mat="hollow_block",
         doors=[(7.2, 8.3)], windows=[(1.5, 4.5, 1.0, 2.2, "itu_glass"), (11.5, 13.5, 1.0, 2.2, "lowe"),
                                     (2.0, 4.0, 4.5, 5.7, "itu_glass"), (10.5, 12.5, 4.5, 5.7, "lowe")]),
    dict(name="back", axis="x", at=12.0, a=0.0, b=15.0, z=(0, 7), t=EXT_T, mat="hollow_block", doors=[], windows=[]),
    dict(name="west", axis="y", at=0.0, a=0.0, b=12.0, z=(0, 7), t=EXT_T, mat="hollow_block", doors=[], windows=[]),
    dict(name="east", axis="y", at=15.0, a=0.0, b=12.0, z=(0, 7), t=EXT_T, mat="hollow_block", doors=[], windows=[]),
    # ground floor partitions
    dict(name="g_y5", axis="x", at=5.0, a=0.0, b=15.0, z=(0, 3.5), t=INT_T, mat="hollow_block",
         doors=[(2.0, 3.0), (7.0, 8.6), (12.0, 13.0)], windows=[]),
    dict(name="g_x6", axis="y", at=6.0, a=0.0, b=5.0, z=(0, 3.5), t=INT_T, mat="hollow_block", doors=[(3.6, 4.6)], windows=[]),
    dict(name="g_x10", axis="y", at=10.0, a=0.0, b=5.0, z=(0, 3.5), t=INT_T, mat="hollow_block", doors=[(1.5, 2.4)], windows=[]),
    dict(name="g_x10b", axis="y", at=10.0, a=5.0, b=12.0, z=(0, 3.5), t=INT_T, mat="hollow_block", doors=[(8.0, 9.0)], windows=[]),
    # first floor partitions
    dict(name="f_y6", axis="x", at=6.0, a=0.0, b=15.0, z=(3.5, 7.0), t=INT_T, mat="hollow_block",
         doors=[(3.0, 4.0), (8.0, 9.0), (12.5, 13.5)], windows=[]),
    dict(name="f_x5", axis="y", at=5.0, a=0.0, b=6.0, z=(3.5, 7.0), t=INT_T, mat="hollow_block", doors=[], windows=[]),
    dict(name="f_x10", axis="y", at=10.0, a=0.0, b=6.0, z=(3.5, 7.0), t=INT_T, mat="hollow_block", doors=[], windows=[]),
    dict(name="f_x7.5", axis="y", at=7.5, a=6.0, b=12.0, z=(3.5, 7.0), t=INT_T, mat="hollow_block", doors=[], windows=[]),
]
import os as _os
if _os.environ.get("VILLA") == "B":   # held-out layout for unbiased scores: same shell, split middle wall, other depths
    _w = lambda n, ax, at, a, b, z, doors: dict(name=n, axis=ax, at=at, a=a, b=b, z=z, t=INT_T, mat="hollow_block", doors=doors, windows=[])
    WALLS = WALLS[:4] + [
        _w("g_y4.25", "x", 4.25, 0.0, 8.0, (0, 3.5), [(3.0, 4.0)]),
        _w("g_y6.5", "x", 6.5, 8.0, 15.0, (0, 3.5), [(10.5, 11.5)]),
        _w("g_x8", "y", 8.0, 0.0, 6.5, (0, 3.5), [(1.5, 2.4)]),
        _w("g_x11.5", "y", 11.5, 6.5, 12.0, (0, 3.5), [(8.5, 9.5)]),
        _w("f_y7", "x", 7.0, 0.0, 15.0, (3.5, 7.0), [(2.0, 3.0), (6.0, 7.0), (11.0, 12.0)]),
        _w("f_x4", "y", 4.0, 0.0, 7.0, (3.5, 7.0), []),
        _w("f_x11", "y", 11.0, 0.0, 7.0, (3.5, 7.0), []),
    ]
BOUNDARY = dict(name="boundary", axis="x", at=BOUNDARY_Y, a=-4.0, b=19.0, z=(0, BOUNDARY_H), t=BND_T,
                mat="hollow_block", doors=[], windows=[])
# Reinforced concrete: slabs and columns (columns 0.3 m square at the facade and back corners and every 5 m)
SLABS = [dict(name="slab1", z=3.5, rects=[(0, 15, 0, 12)], hole=(8.4, 10.0, 0.4, 4.6)),
         dict(name="roof", z=7.0, rects=[(0, 15, 0, 12)], hole=None)]
COLUMNS = [(x, y) for y in (0.0, 12.0) for x in (0.0, 5.0, 10.0, 15.0)]
STAIRS = dict(x=(8.4, 10.0), y0=0.6, n=14, run=0.28, rise=0.25)   # rises along +y from the hall floor

# Furniture: box (x0, x1, y0, y1, z0, z1), material, class for scoring. Ground floor unless z0 >= 3.5.
FURNITURE = [
    dict(name="majlis_sofa_long", box=(0.4, 5.6, 4.0, 4.8, 0.0, 0.8), mat="sofa", cls="sofa"),
    dict(name="majlis_sofa_side", box=(0.3, 1.1, 0.6, 3.9, 0.0, 0.8), mat="sofa", cls="sofa"),
    dict(name="majlis_table", box=(2.2, 3.8, 2.2, 3.0, 0.40, 0.45), mat="itu_wood", cls="table"),
    dict(name="majlis_tv", box=(5.80, 5.86, 1.5, 3.0, 1.0, 1.8), mat="itu_metal", cls="metal"),
    dict(name="maid_bed", box=(11.0, 13.0, 3.0, 4.9, 0.0, 0.5), mat="mattress", cls="bed"),
    dict(name="maid_wardrobe", box=(13.4, 14.8, 0.3, 1.9, 0.0, 2.2), mat="itu_chipboard", cls="wardrobe"),
    dict(name="washing_machine", box=(10.3, 10.9, 0.3, 0.9, 0.0, 0.85), mat="itu_metal", cls="metal"),
    dict(name="dining_table", box=(2.0, 4.5, 8.0, 9.5, 0.72, 0.76), mat="itu_wood", cls="table"),
    dict(name="chair_metal_1", box=(2.3, 2.75, 7.4, 7.85, 0.0, 0.9), mat="itu_metal", cls="metal"),
    dict(name="chair_metal_2", box=(3.6, 4.05, 9.65, 10.1, 0.0, 0.9), mat="itu_metal", cls="metal"),
    dict(name="living_sofa", box=(6.0, 9.0, 10.8, 11.7, 0.0, 0.8), mat="sofa", cls="sofa"),
    dict(name="bookshelf", box=(0.3, 0.7, 6.0, 8.5, 0.0, 2.0), mat="itu_wood", cls="wardrobe"),
    dict(name="fridge", box=(14.0, 14.8, 10.8, 11.6, 0.0, 1.8), mat="itu_metal", cls="metal"),
    dict(name="oven", box=(12.0, 12.6, 11.3, 11.9, 0.0, 0.9), mat="itu_metal", cls="metal"),
    dict(name="kitchen_island", box=(11.5, 13.5, 7.5, 8.5, 0.0, 0.9), mat="itu_marble", cls="table"),
    dict(name="bed_up_1", box=(1.0, 3.0, 3.6, 5.6, 3.5, 4.0), mat="mattress", cls="bed"),
    dict(name="wardrobe_up_1", box=(3.4, 4.8, 0.3, 0.9, 3.5, 5.7), mat="itu_chipboard", cls="wardrobe"),
    dict(name="bed_up_2", box=(11.5, 13.5, 3.6, 5.6, 3.5, 4.0), mat="mattress", cls="bed"),
]
# Living things and small objects. move = displacement between frame A and frame B (m), for motion tests.
PEOPLE = [
    dict(name="P1_standing_majlis", box=(2.8, 3.2, 1.10, 1.35, 0.0, 1.75), cls="human", move=(0, 0.005, 0)),
    dict(name="P2_walking_living", box=(6.3, 6.7, 7.40, 7.65, 0.0, 1.70), cls="human", move=(0.05, 0, 0)),
    dict(name="P3_lying_maid_bed", box=(11.2, 12.9, 3.60, 3.95, 0.50, 0.75), cls="human", move=(0, 0, 0.005)),
    dict(name="P4_standing_up", box=(7.0, 7.4, 2.50, 2.75, 3.5, 5.2), cls="human", move=(0, 0.005, 0)),
    dict(name="cat_living", box=(2.8, 3.25, 6.00, 6.15, 0.0, 0.25), cls="animal", move=(0, 0.03, 0)),
]
SHOES = [dict(name="shoes_hall", box=(7.3, 7.6, 0.5, 0.8, 0.0, 0.12), mat="leather", cls="object")]

if _os.environ.get("VILLA", "")[:1] == "G":   # generated held-out villas G1, G2, ... (sim/villa_gen.py)
    import villa_gen as _g
    globals().update(_g.make(int(_os.environ["VILLA"][1:])))
if _os.environ.get("VILLA", "")[:1] == "H":   # villas of free width and depth (sim/villa_wide.py); plans only until the scan and the scoring no longer assume 15 m
    assert _os.environ.get("WIDE") == "plans", "H villas are not ready for scans or scores: walk, focus and score still assume a 15 m wide house. WIDE=plans loads the plan only"
    import villa_wide as _g
    globals().update(_g.make(int(_os.environ["VILLA"][1:])))
if "OUT" in globals():                         # G401 on (sim/villa_real.py): WALK_Y names a pass, "in the garden" (above -2) or "in the street", and the villa says where that is
    DISTS = {q: round(g - 0.25, 3) for q, g in GAPS.items()}      # way of walking since 2026-12-22 08:45: back to the garden wall, antennas 0.25 m in front of it on every side; then the echo by way of the garden wall falls into the outer wall
    if _os.environ.get("SIDE"): DIST = DISTS[_os.environ["SIDE"]]; OUT = dict(OUT, dist=DIST)      # one side is scanned or mapped; without SIDE, DIST is the single older distance
    if _os.environ.get("DIST_M"): DIST = float(_os.environ["DIST_M"]); OUT = dict(OUT, dist=DIST)      # test of another standing distance, metres from the house wall; without it nothing changes
    WALK_Y = -DIST if WALK_Y > -2.0 else round(BOUNDARY_Y - 1.0, 3)
else:
    OUT, GAPS, DIST = None, dict(front=2.0, west=2.0, east=2.0, back=2.0), 1.8     # house to garden wall per side, and house to antennas
    DISTS = dict(front=1.8, west=1.8, east=1.8, back=1.8)
CEILINGS, BEHIND, EPSF, HB_SIG, CONCRETE, HARD_INFO = [], [], {}, {}, "itu_concrete", {}
if _os.environ.get("HARD"):                   # real-villa features on top of any layout (sim/villa_hard.py)
    import villa_hard as _h
    _n = _os.environ.get("VILLA", "A"); _n = int(_n[1:]) if _n[:1] in ("G", "H") else {"A": 901, "B": 902}[_n or "A"]
    globals().update((_g.harden if _os.environ.get("VILLA", "")[:1] == "H" else _h.make)({k: globals()[k] for k in ("WALLS", "BOUNDARY", "FURNITURE", "CUSTOM", "COLUMNS", "STAIRS", "OUT") + (("SLABS",) if _os.environ.get("VILLA", "")[:1] == "H" else ())}, _n, HB_EPS))


def wall_pieces(w):
    """Rectangles (s0, s1, z0, z1) along a wall after cutting doors (per floor) and windows."""
    z0w, z1w = w["z"]
    floors = [(a, b) for a, b in FLOOR if a >= z0w - 1e-6 and b <= z1w + 1e-6] or [(z0w, z1w)]
    holes = []
    for f0, _ in floors:
        if f0 == 0.0 or w["name"].startswith("f_"):
            holes += [(d0, d1, f0, f0 + DOOR_TOP) for d0, d1 in w["doors"]]
    holes += [(s0, s1, z0, z1) for s0, s1, z0, z1, _ in w.get("windows", [])]
    xs = sorted({w["a"], w["b"], *[h[0] for h in holes], *[h[1] for h in holes]})
    zs = sorted({z0w, z1w, *[h[2] for h in holes], *[h[3] for h in holes]})
    out = []
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(h[0] <= cx <= h[1] and h[2] <= cz <= h[3] for h in holes):
                continue
            out.append((xs[i], xs[i + 1], zs[j], zs[j + 1]))
    return out


def windows(w):
    return [(s0, s1, z0, z1, m) for s0, s1, z0, z1, m in w.get("windows", [])]


def truth_cubes(res=0.05, z=1.3, floor=0):
    """Wall occupancy on a plan grid at height z, for scoring (same idea as the E4/E10 scoring)."""
    nx, ny = int(round(15.0 / res)) + 1, int(round(12.0 / res)) + 1
    g = np.zeros((nx, ny), bool)
    for w in WALLS:
        if not (w["z"][0] <= z <= w["z"][1]):
            continue
        for s0, s1, z0, z1 in wall_pieces(w):
            if not (z0 <= z <= z1):
                continue
            i0, i1 = int(round(s0 / res)), int(round(s1 / res))
            k = int(round(w["at"] / res))
            if w["axis"] == "x":
                g[i0:i1 + 1, k] = True
            else:
                g[k, i0:i1 + 1] = True
    return g


def truth():
    d = dict(walls=WALLS, boundary=BOUNDARY, slabs=SLABS, columns=COLUMNS, stairs=STAIRS, furniture=FURNITURE,
             people=PEOPLE, shoes=SHOES, walk_y=WALK_Y, hollow_block=dict(eps=HB_EPS, sigma_c=HB_C, sigma_d=HB_D),
             custom_materials=CUSTOM)
    os.makedirs(os.path.join(ROOT, "results", "oneside"), exist_ok=True)
    p = os.path.join(ROOT, "results", "oneside", "villa_truth.json")
    json.dump(d, open(p, "w"), indent=1)
    return p


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["truth"]:
        print(truth())
        # self-check: every wall piece lies inside its wall, and door holes are cut
        for w in WALLS:
            ps = wall_pieces(w)
            assert ps and all(w["a"] - 1e-9 <= p[0] < p[1] <= w["b"] + 1e-9 for p in ps), w["name"]
        assert len(wall_pieces(WALLS[0])) > 4
        print("furniture", len(FURNITURE), "people", sum(p["cls"] == "human" for p in PEOPLE), "self-check ok")
