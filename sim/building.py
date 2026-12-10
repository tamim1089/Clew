"""Fake two-floor building for Clew experiments E3 to E9 and D2.

One source of truth. Walls are stored as centre lines with a thickness, because
Sionna RT models each surface as a thin slab (a closed box would be crossed twice).

Coordinates in metres. x runs east, y runs north, z up. Building footprint 12 m x 8 m,
two floors of 3 m. Run this file to write results/e3/building.json.
"""
import json, os
import numpy as np

EXT_T, INT_T, SLAB_T = 0.25, 0.12, 0.20      # wall and slab thickness (m)
DOOR_TOP = 2.1                                 # door height above its floor (m)
FLOOR_Z = [(0.0, 3.0), (3.0, 6.0)]

# Each wall: axis 'x' = runs along x at fixed y; axis 'y' = runs along y at fixed x.
# doors: list of (start, end) along the wall, from floor to floor+DOOR_TOP.
WALLS = [
    # exterior, concrete, full height
    dict(name="south", axis="x", at=0.0,  a=0.0, b=12.0, z=(0, 6), t=EXT_T, mat="concrete", doors=[(2.0, 3.0)]),
    dict(name="north", axis="x", at=8.0,  a=0.0, b=12.0, z=(0, 6), t=EXT_T, mat="concrete", doors=[]),
    dict(name="west",  axis="y", at=0.0,  a=0.0, b=8.0,  z=(0, 6), t=EXT_T, mat="concrete", doors=[]),
    dict(name="east",  axis="y", at=12.0, a=0.0, b=8.0,  z=(0, 6), t=EXT_T, mat="concrete", doors=[]),
    # ground floor interior, brick
    dict(name="g_y3.5", axis="x", at=3.5, a=0.0, b=12.0, z=(0, 3), t=INT_T, mat="brick", doors=[(3.5, 4.4), (8.0, 8.9)]),
    dict(name="g_y5.0", axis="x", at=5.0, a=0.0, b=12.0, z=(0, 3), t=INT_T, mat="brick", doors=[(1.5, 2.4), (4.8, 5.7), (9.0, 9.9)]),
    dict(name="g_x5.0", axis="y", at=5.0, a=0.0, b=3.5,  z=(0, 3), t=INT_T, mat="brick", doors=[]),
    dict(name="g_x4.0", axis="y", at=4.0, a=5.0, b=8.0,  z=(0, 3), t=INT_T, mat="brick", doors=[]),
    dict(name="g_x6.5", axis="y", at=6.5, a=5.0, b=8.0,  z=(0, 3), t=INT_T, mat="brick", doors=[]),
    # first floor interior, brick
    dict(name="f_y4.25", axis="x", at=4.25, a=0.0, b=12.0, z=(3, 6), t=INT_T, mat="brick", doors=[(2.0, 2.9), (6.0, 6.9), (10.0, 10.9)]),
    dict(name="f_x4.0",  axis="y", at=4.0,  a=0.0, b=4.25, z=(3, 6), t=INT_T, mat="brick", doors=[]),
    dict(name="f_x8.0",  axis="y", at=8.0,  a=0.0, b=4.25, z=(3, 6), t=INT_T, mat="brick", doors=[]),
    dict(name="f_x7.0",  axis="y", at=7.0,  a=4.25, b=8.0, z=(3, 6), t=INT_T, mat="brick", doors=[(6.0, 6.9)]),
]
# Held-out building 2 (CLEW_BLDG=2), written 21:58 on 10 Dec 2026 to test whether the E10 wall rules,
# chosen while looking at building 1, carry over. Same shell, slabs and people; different inner walls and
# the outer door moved to x 7.0 to 8.0 m. Not used for choosing any rule.
if os.environ.get("CLEW_BLDG", "1") == "2":
    WALLS = [dict(WALLS[0], doors=[(7.0, 8.0)])] + WALLS[1:4] + [
        dict(name="g_y3.0", axis="x", at=3.0, a=0.0, b=12.0, z=(0, 3), t=INT_T, mat="brick", doors=[(1.0, 1.9), (5.4, 6.3), (10.2, 11.1)]),
        dict(name="g_y4.6", axis="x", at=4.6, a=0.0, b=12.0, z=(0, 3), t=INT_T, mat="brick", doors=[(2.6, 3.5), (7.4, 8.3)]),
        dict(name="g_x3.5", axis="y", at=3.5, a=0.0, b=3.0, z=(0, 3), t=INT_T, mat="brick", doors=[]),
        dict(name="g_x8.5", axis="y", at=8.5, a=0.0, b=3.0, z=(0, 3), t=INT_T, mat="brick", doors=[]),
        dict(name="g_x3.0", axis="y", at=3.0, a=4.6, b=8.0, z=(0, 3), t=INT_T, mat="brick", doors=[]),
        dict(name="g_x9.0", axis="y", at=9.0, a=4.6, b=8.0, z=(0, 3), t=INT_T, mat="brick", doors=[]),
        dict(name="f_x6.0", axis="y", at=6.0, a=0.0, b=8.0, z=(3, 6), t=INT_T, mat="brick", doors=[(2.0, 2.9), (5.5, 6.4)]),
        dict(name="f_y5.0", axis="x", at=5.0, a=0.0, b=6.0, z=(3, 6), t=INT_T, mat="brick", doors=[(3.0, 3.9)]),
        dict(name="f_y3.2", axis="x", at=3.2, a=6.0, b=12.0, z=(3, 6), t=INT_T, mat="brick", doors=[(8.0, 8.9)]),
        dict(name="f_x9.5", axis="y", at=9.5, a=3.2, b=8.0, z=(3, 6), t=INT_T, mat="brick", doors=[]),
    ]
# Horizontal slabs: (z, list of (x0, x1, y0, y1) rectangles). Stair hole x 4.0-6.5, y 5.0-8.0.
SLABS = [
    dict(name="slab1", z=3.0, t=SLAB_T, mat="concrete",
         rects=[(0, 12, 0, 5.0), (0, 4.0, 5.0, 8.0), (6.5, 12, 5.0, 8.0)]),
    dict(name="roof", z=6.0, t=SLAB_T, mat="concrete", rects=[(0, 12, 0, 8)]),
]
# People: body boxes (x0, x1, y0, y1, z0, z1). Breathing moves the box 5 mm in +y.
PEOPLE = [
    dict(name="P1_ground_roomD", box=(10.6, 11.0, 6.70, 6.95, 0.0, 1.7)),
    dict(name="P2_first_roomSW", box=(1.8, 2.2, 1.90, 2.15, 3.0, 4.7)),
]
ENTRY = dict(name="front door", x=2.5, y=0.0, z=1.2)   # opening the drone uses


def wall_pieces(w):
    """Split a wall into solid rectangles (along-wall start, end, z0, z1), leaving door gaps."""
    z0, z1 = w["z"]
    pieces = []
    # door gaps exist on every floor the wall spans
    floors = [(fz0, fz1) for fz0, fz1 in FLOOR_Z if fz0 >= z0 and fz1 <= z1]
    for fz0, fz1 in floors:
        doors = sorted(w["doors"]) if fz0 == 0.0 or w["name"] not in ("south",) else []
        # exterior south door only on ground floor; interior walls span one floor anyway
        cur = w["a"]
        for d0, d1 in doors:
            if d0 > cur:
                pieces.append((cur, d0, fz0, fz1))
            pieces.append((d0, d1, fz0 + DOOR_TOP, fz1))       # lintel above door
            cur = d1
        if cur < w["b"]:
            pieces.append((cur, w["b"], fz0, fz1))
    return pieces


def boxes():
    """Axis-aligned solid boxes for every wall piece and slab: list of dicts with min, max."""
    out = []
    for w in WALLS:
        h = w["t"] / 2
        for s0, s1, z0, z1 in wall_pieces(w):
            if w["axis"] == "x":
                mn, mx = (s0, w["at"] - h, z0), (s1, w["at"] + h, z1)
            else:
                mn, mx = (w["at"] - h, s0, z0), (w["at"] + h, s1, z1)
            out.append(dict(name=w["name"], mat=w["mat"], min=list(mn), max=list(mx)))
    for s in SLABS:
        for x0, x1, y0, y1 in s["rects"]:
            out.append(dict(name=s["name"], mat=s["mat"],
                            min=[x0, y0, s["z"] - s["t"] / 2], max=[x1, y1, s["z"] + s["t"] / 2]))
    return out


def wall_mask(z, x_edges, y_edges):
    """True where a wall occupies the horizontal slice at height z. Grid given by cell edges."""
    xc = 0.5 * (x_edges[:-1] + x_edges[1:])
    yc = 0.5 * (y_edges[:-1] + y_edges[1:])
    X, Y = np.meshgrid(xc, yc, indexing="ij")
    m = np.zeros(X.shape, bool)
    for b in boxes():
        if b["min"][2] <= z <= b["max"][2] and b["name"] not in ("slab1", "roof"):
            m |= (X >= b["min"][0]) & (X <= b["max"][0]) & (Y >= b["min"][1]) & (Y <= b["max"][1])
    return m


def wall_mask_dilated(z, x_edges, y_edges, cells=1):
    """Wall mask grown by `cells` so thin walls are not lost between cell centres."""
    from scipy.ndimage import binary_dilation
    m = wall_mask(z, x_edges, y_edges)
    # thin walls (12 cm) can fall between 10 cm cell centres: rasterise with a centre-line pass too
    xc = 0.5 * (x_edges[:-1] + x_edges[1:]); yc = 0.5 * (y_edges[:-1] + y_edges[1:])
    for w in WALLS:
        if not (w["z"][0] <= z <= w["z"][1]):
            continue
        for s0, s1, z0, z1 in wall_pieces(w):
            if not (z0 <= z <= z1):
                continue
            if w["axis"] == "x":
                j = np.argmin(abs(yc - w["at"])); i = (xc >= s0) & (xc <= s1); m[i, j] = True
            else:
                i = np.argmin(abs(xc - w["at"])); j = (yc >= s0) & (yc <= s1); m[i, j] = True
    return binary_dilation(m, iterations=cells) if cells > 0 else m


if __name__ == "__main__":
    os.makedirs("results/e3", exist_ok=True)
    data = dict(footprint=[12.0, 8.0], floors=FLOOR_Z, walls=WALLS, slabs=SLABS, people=PEOPLE,
                entry=ENTRY, boxes=boxes(),
                note="boxes are solid wall/slab pieces (metres); door gaps are absent from boxes")
    with open("results/e3/building.json", "w") as f:
        json.dump(data, f, indent=1)
    print(f"building.json written: {len(data['boxes'])} solid boxes")
