"""Random furnished villas for the held-out test (gate M3): VILLA=G1 ... G20 in sim/villa.py.

Rules fixed 2026-12-16 before any generated villa was traced or scored. Every position is continuous, so no wall
sits on the plan search's 0.25 m grid. Kept the same as villa A: house width 15 m, two 3.5 m floors, facade at y = 0,
boundary wall, wall materials. Random: house depth, windows, doors, stairs, partitions on both floors, furniture,
people and cat. Depth stops at 12.3 m because the imager's depth window stops at 12.6 m.

Usage: python sim/villa_gen.py   -> self-check over seeds 1 to 200
"""
import numpy as np

W, F1 = 15.0, 3.5
STAIR_Y0, STAIR_N, STAIR_RUN = 0.6, 14, 0.28
STAIR_Y1 = STAIR_Y0 + STAIR_N * STAIR_RUN              # 4.52 m
# name, x size, y size, height, base, material, class (sizes as in villa A); the last column is the floor
CATALOGUE = [("sofa_long", 3.0, 0.9, 0.8, 0.0, "sofa", "sofa", 0), ("sofa_side", 0.8, 2.4, 0.8, 0.0, "sofa", "sofa", 0),
             ("low_table", 1.6, 0.8, 0.45, 0.40, "itu_wood", "table", 0), ("bed_down", 2.0, 1.9, 0.5, 0.0, "mattress", "bed", 0),
             ("wardrobe", 1.4, 0.6, 2.2, 0.0, "itu_chipboard", "wardrobe", 0), ("washer", 0.6, 0.6, 0.85, 0.0, "itu_metal", "metal", 0),
             ("dining_table", 2.5, 1.5, 0.76, 0.72, "itu_wood", "table", 0), ("chair_metal", 0.45, 0.45, 0.9, 0.0, "itu_metal", "metal", 0),
             ("bookshelf", 0.4, 2.0, 2.0, 0.0, "itu_wood", "wardrobe", 0), ("fridge", 0.8, 0.8, 1.8, 0.0, "itu_metal", "metal", 0),
             ("bed_up_1", 2.0, 2.0, 0.5, 0.0, "mattress", "bed", 1), ("bed_up_2", 2.0, 2.0, 0.5, 0.0, "mattress", "bed", 1),
             ("wardrobe_up", 1.4, 0.6, 2.2, 0.0, "itu_chipboard", "wardrobe", 1)]


def make(seed):
    if seed > 400 and seed != 1001:                    # G401 on (final test) and G501 on (practice): every realistic part at once; 1001 is used by blind_baseline.py
        import villa_real
        return villa_real.make(seed)
    for sub in range(1000):                            # a layout whose furniture or people do not fit is drawn again
        out = _draw(np.random.default_rng([2026, 12, 16, seed, sub]), near=300 < seed <= 310, hall=(1.85, 2.15) if seed > 320 else (1.2, 2.1) if seed > 310 else None)      # G301 on: walls close to the outer walls; G311 on: a corridor, G321 on: one 1.85 to 2.15 m wide
        if out is not None:
            return out
    raise RuntimeError(f"no layout for seed {seed}")


def _draw(rng, near=False, hall=None):
    u = lambda a, b: round(float(rng.uniform(a, b)), 3)
    D = u(10.5, 12.3); sx = u(1.0, 12.4); stair = (sx, round(sx + 1.6, 3))
    ext = dict(t=0.20, mat="hollow_block")

    def openings(n, wmin, wmax, taken=()):
        out = []
        for _ in range(200):
            if len(out) == n:
                return sorted(out)
            w = u(wmin, wmax); a = u(0.6, W - 0.6 - w)
            if all(a + w + 0.5 < s or a > e + 0.5 for s, e in list(taken) + out):
                out.append((a, round(a + w, 3)))
        return None

    door = openings(1, 1.0, 1.5)
    g_win = openings(int(rng.integers(2, 4)), 1.0, 3.0, door); f_win = openings(int(rng.integers(2, 4)), 1.0, 3.0)
    if g_win is None or f_win is None:
        return None
    glass = lambda: "itu_glass" if rng.random() < 0.5 else "lowe"
    walls = [dict(name="facade", axis="x", at=0.0, a=0.0, b=W, z=(0, 7), doors=door,
                  windows=[(a, b, 1.0, 2.2, glass()) for a, b in g_win] + [(a, b, 4.5, 5.7, glass()) for a, b in f_win], **ext),
             dict(name="back", axis="x", at=D, a=0.0, b=W, z=(0, 7), doors=[], windows=[], **ext),
             dict(name="west", axis="y", at=0.0, a=0.0, b=D, z=(0, 7), doors=[], windows=[], **ext),
             dict(name="east", axis="y", at=W, a=0.0, b=D, z=(0, 7), doors=[], windows=[], **ext)]

    def partition(name, axis, at, a, b, z):
        doors = []
        for k in range(1 + int(b - a > 7)):            # one door, two in a long wall, each in its own part of the wall
            n = 1 + int(b - a > 7); lo, hi = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            w = u(0.9, 1.6)
            if hi - lo > w + 0.6:
                d0 = u(lo + 0.3, hi - 0.3 - w); doors.append((d0, round(d0 + w, 3)))
        walls.append(dict(name=name, axis=axis, at=at, a=a, b=b, z=z, t=0.10, mat="hollow_block", doors=doors, windows=[]))

    for pre, z in (("g", (0, F1)), ("f", (F1, 2 * F1))):
        kind = rng.choice(["one", "split", "two"], p=[0.35, 0.40, 0.25])
        if kind == "one":
            rows = [(u(3.0, D - 2.5), 0.0, W)]
        elif kind == "split":
            xs = u(4.0, 11.0); rows = [(u(3.0, D - 2.5), 0.0, xs), (u(3.0, D - 2.5), xs, W)]
            if abs(rows[0][0] - rows[1][0]) < 0.5:
                return None
        else:
            y1 = u(3.0, D - 5.0); rows = [(y1, 0.0, W), (u(y1 + 2.5, D - 2.5), 0.0, W)]
        if any(a < stair[1] + 0.1 and b > stair[0] - 0.1 and y < STAIR_Y1 + 0.3 for y, a, b in rows):
            return None                                # a partition may not cut the stairs or the stair opening
        for k, (y, a, b) in enumerate(rows):
            partition(f"{pre}_x{k}", "x", y, a, b, z)
        depth_at = lambda x: sorted(y for y, a, b in rows if a - 1e-6 <= x <= b + 1e-6)
        used = [0.0, W] + ([rows[0][2]] if kind == "split" else [])
        if kind == "split":                            # the step between the two halves is closed by a side wall
            ya, yb = sorted((rows[0][0], rows[1][0]))
            if stair[0] - 0.1 < rows[0][2] < stair[1] + 0.1 and ya < STAIR_Y1 + 0.3:
                return None
            partition(f"{pre}_y_step", "y", rows[0][2], ya, yb, z)
        for zone, n in (("front", int(rng.integers(1, 4))), ("back", int(rng.integers(0, 3)))):
            for k in range(n):
                for _ in range(50):
                    x = u(2.2, W - 2.2)
                    if all(abs(x - q) > 2.2 for q in used) and not (zone == "front" and stair[0] - 0.2 < x < stair[1] + 0.2):
                        ys = depth_at(x); a, b = (0.0, ys[0]) if zone == "front" else (ys[-1], D)
                        partition(f"{pre}_y_{zone}{k}", "y", x, a, b, z); used.append(x); break
            used = [0.0, W] + ([rows[0][2]] if kind == "split" else [])

    if near:                                           # ground floor: a small room at the back, one at the street and a strip along a side wall
        g = [w for w in walls[4:] if w["z"][0] == 0]; W1 = lambda ln: (0.0, ln) if rng.random() < 0.5 else (W - ln, W)
        for name, at, (a, b) in (("g_x_nearback", D - u(1.0, 2.4), W1(u(3.0, 6.0))), ("g_x_nearstreet", u(1.0, 2.4), W1(u(2.5, 5.0)))):
            at = round(at, 3); a, b = round(a, 3), round(b, 3)
            if any(w["axis"] == "y" and w["a"] < at < w["b"] and a - 0.6 < w["at"] < b + 0.6 for w in g) or any(w["axis"] == "x" and abs(w["at"] - at) < 0.9 and w["a"] < b and w["b"] > a for w in g):
                return None
            if at < STAIR_Y1 + 0.3 and a < stair[1] + 0.2 and b > stair[0] - 0.2:
                return None
            partition(name, "x", at, a, b, (0, F1))
        x = u(1.0, 2.1); x = x if rng.random() < 0.5 else round(W - x, 3); lo, hi = (0.0, min(w["at"] for w in g if w["axis"] == "x" and w["a"] <= x <= w["b"]))
        if stair[0] - 0.3 < x < stair[1] + 0.3 or any(w["axis"] == "x" and w["a"] < x < w["b"] and lo < w["at"] < hi for w in walls[4:] if w["z"][0] == 0):
            return None
        partition("g_y_nearside", "y", x, lo, hi, (0, F1))

    if hall:                                           # ground floor: a second wall this far from a cross wall, the two sides of a corridor
        g = [w for w in walls[4:] if w["z"][0] == 0]; r = [w for w in g if w["axis"] == "x"]; r = r[int(rng.integers(len(r)))]
        at = round(r["at"] + (1 if rng.random() < 0.5 else -1) * u(*hall), 3); ln = min(u(5.0, 9.0), r["b"] - r["a"]); a = u(r["a"], r["b"] - ln) if r["b"] - r["a"] > ln else r["a"]; b = round(a + ln, 3)
        if not 2.5 < at < D - 2.5 or any(w["axis"] == "x" and w is not r and abs(w["at"] - at) < 0.9 and w["a"] < b and w["b"] > a for w in g) or any(w["axis"] == "y" and w["a"] < at < w["b"] and a - 0.1 < w["at"] < b + 0.1 for w in g):
            return None
        if at < STAIR_Y1 + 0.3 and a < stair[1] + 0.2 and b > stair[0] - 0.2:
            return None
        partition("g_x_hall", "x", at, a, b, (0, F1))

    boxes = [(stair[0], stair[1], 0.0, STAIR_Y1 + 0.1, 0, 7.0)]
    def free(x0, x1, y0, y1, fl, gap=0.15):
        z0 = fl * F1
        if x0 < 0.3 or x1 > W - 0.3 or y0 < 0.3 or y1 > D - 0.3:
            return False
        for w in walls[4:]:
            if w["z"][0] == z0:
                bx = (w["a"], w["b"], w["at"], w["at"]) if w["axis"] == "x" else (w["at"], w["at"], w["a"], w["b"])
                if x0 - gap < bx[1] and x1 + gap > bx[0] and y0 - gap < bx[3] and y1 + gap > bx[2]:
                    return False
        return all(not (x0 - gap < b[1] and x1 + gap > b[0] and y0 - gap < b[3] and y1 + gap > b[2] and b[4] < z0 + F1 and b[5] > z0) for b in boxes)
    def place(lx, ly, fl, y_max=None):
        for _ in range(300):
            x0, y0 = u(0.3, W - 0.3 - lx), u(0.3, min(D - 0.3 - ly, y_max or 99))
            if free(x0, x0 + lx, y0, y0 + ly, fl):
                return x0, y0
        return None

    furniture, beds = [], {}
    for name, lx, ly, h, base, mat, cls, fl in CATALOGUE:
        p = place(lx, ly, fl)
        if p is None:
            return None
        z0 = fl * F1; b = (p[0], round(p[0] + lx, 3), p[1], round(p[1] + ly, 3), z0 + base, round(z0 + h, 3))
        furniture.append(dict(name=name, box=b, mat=mat, cls=cls)); boxes.append(b[:4] + (z0, b[5])); beds[name] = b
    bd = beds["bed_down"]; people = []
    for name, lx, ly, h, cls, move, fl in (("P1_standing", 0.4, 0.25, 1.75, "human", (0, 0.005, 0), 0), ("P2_walking", 0.4, 0.25, 1.70, "human", (0.05, 0, 0), 0),
                                           ("P4_standing_up", 0.4, 0.25, 1.70, "human", (0, 0.005, 0), 1), ("cat", 0.45, 0.15, 0.25, "animal", (0, 0.03, 0), 0)):
        p = place(lx, ly, fl)
        if p is None:
            return None
        z0 = fl * F1; b = (p[0], round(p[0] + lx, 3), p[1], round(p[1] + ly, 3), z0, round(z0 + h, 3))
        people.append(dict(name=name, box=b, cls=cls, move=move)); boxes.append(b)
    people.insert(2, dict(name="P3_lying", box=(round(bd[0] + 0.15, 3), round(bd[0] + 1.85, 3), round(bd[2] + 0.7, 3), round(bd[2] + 1.05, 3), 0.50, 0.75),
                          cls="human", move=(0, 0, 0.005)))
    p = place(0.3, 0.3, 0)
    if p is None:
        return None
    hole = (stair[0], stair[1], 0.4, 4.6)
    return dict(WALLS=walls, FURNITURE=furniture, PEOPLE=people,
                SHOES=[dict(name="shoes_hall", box=(p[0], p[0] + 0.3, p[1], p[1] + 0.3, 0.0, 0.12), mat="leather", cls="object")],
                STAIRS=dict(x=stair, y0=STAIR_Y0, n=STAIR_N, run=STAIR_RUN, rise=0.25),
                SLABS=[dict(name="slab1", z=3.5, rects=[(0, W, 0, D)], hole=hole), dict(name="roof", z=7.0, rects=[(0, W, 0, D)], hole=None)],
                COLUMNS=[(x, y) for y in (0.0, D) for x in (0.0, 5.0, 10.0, 15.0)])


if __name__ == "__main__":
    seen = set()
    for s in range(1, 201):
        v = make(s); ws = v["WALLS"]; D = ws[1]["at"]
        assert 10.5 <= D <= 12.3 and len(ws) >= 6 and len(v["PEOPLE"]) == 5 and len(v["FURNITURE"]) == len(CATALOGUE)
        for w in ws:
            assert all(w["a"] <= a < b <= w["b"] for a, b in w["doors"]), (s, w)
        for w in ws[4:]:                               # no furniture, person or stair inside a partition
            for b in [f["box"] for f in v["FURNITURE"]] + [q["box"] for q in v["PEOPLE"]]:
                if w["z"][0] <= b[4] < w["z"][1]:
                    lo, hi = (2, 3) if w["axis"] == "x" else (0, 1); a, c = (0, 1) if w["axis"] == "x" else (2, 3)
                    assert not (b[lo] < w["at"] < b[hi] and b[a] < w["b"] and b[c] > w["a"]), (s, w["name"], b)
        seen.add(tuple(round(w["at"], 2) for w in ws))
        assert make(s)["WALLS"] == ws                  # the same seed gives the same villa
    assert len(seen) == 200
    print("villa_gen selftest ok: 200 distinct valid villas")
