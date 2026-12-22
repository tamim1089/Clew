"""Villas G401 and up: closed rooms, furniture against walls, windows and neighbours on all sides, garden walls 1.5 to 4 m away.

Chosen by villa number only: villa_gen.make(n) calls make(n) for n > 400, villa_hard.make adds hard() on top, villa.py exposes
OUT, GAPS and DIST. G401 to G440 are the final test and G501 to G540 practice; both come from this file, unchanged after the first scan.
Every number carries S (source) or A (our assumption). Lengths in metres. Everything is simulated.
S1 Dubai Municipality rules reported by gulfnews.com (1.500713942): setback cut to 1.5 m; hard_numbers.json boundary_to_facade_gap_m
S2 hard_numbers.json (sources and estimates per line)
A walls are planes at their centre line, 0.20 m outer and 0.10 m inner, so clear width = distance of planes less the half thicknesses
Usage: python sim/villa_real.py   -> self-check on G501 to G700 (never prints anything about G401 to G440)
"""
import numpy as np
from scipy import ndimage

W, F1 = 15.0, 3.5
ST_Y0, ST_N, ST_RUN = 0.6, 14, 0.28; ST_Y1 = ST_Y0 + ST_N * ST_RUN      # the same stairs as in villa_gen.py
SIDES = ("west", "east", "back")
KIND = (("corridor", 0.50), ("split", 0.30), ("one", 0.20))             # A: share of floor plans
CORRIDOR = (1.0, 1.5)        # A: clear width (brief of the lead)
CLOSET = (0.6, 0.9)          # A: clear depth
SHUT, WIDE = 0.7, 0.20       # A: share of shut inner doors is drawn in villa_hard.py (0.7); share of wide openings
WIN_SHARE = dict(west=0.60, east=0.60, back=0.85)                       # A: share of outer walls with windows, per floor
HOUSE_SHARE = 0.75           # A: share of plot sides with a house behind the garden wall (else a lane or an empty plot)
GAP = (1.5, 2.5, 4.0)        # S1, S2: house to garden wall, low, likely, high; the neighbour keeps the same rule on the other side
DAMP = (0.0, 6.0)            # brief of the lead; hard_numbers.json has 1 to 8 dB (estimate)
SERVICE_DOOR = 0.5           # A: a kitchen door in a side or back wall
TOUCH = (0.02, 0.10)         # brief of the lead: air between a wall face and what stands against it
# name, along the wall, off the wall, height, base, material, class, floor, share that stands against a wall (all shares A)
PIECES = [("kitchen_base", 3.0, 0.60, 0.90, 0.0, "itu_chipboard", "kitchen", 0, 1.0), ("wardrobe", 1.6, 0.60, 2.2, 0.0, "itu_chipboard", "wardrobe", 0, 0.97),
          ("bed_down", 1.4, 2.0, 0.5, 0.0, "mattress", "bed", 0, 0.95), ("sofa_long", 2.8, 0.90, 0.8, 0.0, "sofa", "sofa", 0, 0.75),
          ("sofa_side", 2.2, 0.85, 0.8, 0.0, "sofa", "sofa", 0, 0.75), ("bookshelf", 1.6, 0.35, 2.0, 0.0, "itu_wood", "wardrobe", 0, 0.95),
          ("dining_table", 2.2, 1.1, 0.76, 0.72, "itu_wood", "table", 0, 0.05), ("tv_unit", 1.8, 0.45, 0.5, 0.0, "itu_wood", "cabinet", 0, 1.0),
          ("low_table", 1.3, 0.7, 0.45, 0.40, "itu_wood", "table", 0, 0.0), ("fridge", 0.8, 0.75, 1.8, 0.0, "itu_metal", "metal", 0, 1.0),
          ("washer", 0.6, 0.6, 0.85, 0.0, "itu_metal", "metal", 0, 1.0), ("oven", 0.6, 0.6, 0.90, 0.0, "itu_metal", "metal", 0, 1.0),
          ("shoe_cabinet", 0.9, 0.35, 1.1, 0.0, "itu_chipboard", "cabinet", 0, 1.0), ("chair_metal", 0.45, 0.45, 0.9, 0.0, "itu_metal", "metal", 0, 0.1),
          ("bed_up_1", 1.8, 2.0, 0.5, 0.0, "mattress", "bed", 1, 0.95), ("bed_up_2", 1.8, 2.0, 0.5, 0.0, "mattress", "bed", 1, 0.95),
          ("wardrobe_up", 2.0, 0.60, 2.2, 0.0, "itu_chipboard", "wardrobe", 1, 0.97), ("wardrobe_up_2", 1.6, 0.60, 2.2, 0.0, "itu_chipboard", "wardrobe", 1, 0.97),
          ("desk_up", 1.2, 0.6, 0.75, 0.70, "itu_wood", "table", 1, 0.9)]


def make(seed):
    for sub in range(3000):
        out = _draw(np.random.default_rng([2026, 12, 22, 99, seed, sub]))
        if out is not None: return out
    raise RuntimeError(f"no layout for villa {seed}")


def _draw(rng):
    u = lambda a, b: round(float(rng.uniform(a, b)), 3)
    D = u(10.5, 12.3); sx = u(1.0, 12.4); stair = (sx, round(sx + 1.6, 3)); ext = dict(t=0.20, mat="hollow_block")
    gaps = {s: round(float(rng.triangular(*GAP)), 2) for s in ("front",) + SIDES}
    dist = round(min(1.8, min(gaps.values()) - 0.25), 3)                 # A: antennas 0.25 m in front of the nearest garden wall, 1.8 m where there is room
    outer = [dict(name="facade", axis="x", at=0.0, a=0.0, b=W, z=(0, 7), doors=[], windows=[], **ext), dict(name="back", axis="x", at=D, a=0.0, b=W, z=(0, 7), doors=[], windows=[], **ext),
             dict(name="west", axis="y", at=0.0, a=0.0, b=D, z=(0, 7), doors=[], windows=[], **ext), dict(name="east", axis="y", at=W, a=0.0, b=D, z=(0, 7), doors=[], windows=[], **ext)]
    inner = []
    for pre, z in (("g", (0, F1)), ("f", (F1, 2 * F1))):
        q = _floor(rng, u, D, stair, pre, z, outer)
        if q is None: return None
        inner += q
    if not _openings(rng, u, D, stair, outer, inner): return None
    f = _furnish(rng, u, D, stair, outer, inner)
    if f is None: return None
    furniture, people, shoes = f; hole = (stair[0], stair[1], 0.4, 4.6)
    near = {}
    for s in SIDES:                                                    # what stands behind each garden wall
        if rng.random() < HOUSE_SHARE:
            L = W if s == "back" else D; ln = u(10.0, 20.0); a = u(L / 2 - ln / 2 - 4.0, L / 2 - ln / 2 + 4.0)     # A: length of the neighbour's front and its shift along the wall
            near[s] = dict(d=round(gaps[s] + float(rng.triangular(*GAP)), 2), a=a, b=round(a + ln, 3), h=7.0)
    units = [(s, u(0.5, (W if s == "back" else D) - 1.5)) for s in SIDES if rng.random() < 0.3]      # A: an air-conditioning unit on the ground beside the wall
    out = dict(gap=gaps, dist=dist, depth=D, width=W, neighbours=near, units=units, windows={w["name"]: [list(q[:4]) for q in w["windows"]] for w in outer}, doors={w["name"]: [list(q) for q in w["doors"]] for w in outer})
    return dict(WALLS=outer + inner, FURNITURE=furniture, PEOPLE=people, SHOES=shoes, STAIRS=dict(x=stair, y0=ST_Y0, n=ST_N, run=ST_RUN, rise=0.25),
                SLABS=[dict(name="slab1", z=3.5, rects=[(0, W, 0, D)], hole=hole), dict(name="roof", z=7.0, rects=[(0, W, 0, D)], hole=None)],
                COLUMNS=[(x, y) for y in (0.0, D) for x in (0.0, 5.0, 10.0, 15.0)], OUT=out, GAPS=gaps, DIST=dist, BOUNDARY_Y=-gaps["front"],
                BOUNDARY=dict(name="boundary", axis="x", at=-gaps["front"], a=-gaps["west"], b=round(W + gaps["east"], 3), z=(0, 2.5), t=0.20, mat="hollow_block", doors=[], windows=[]))


def _floor(rng, u, D, stair, pre, z, outer):
    """Closed rooms: a cross wall, a corridor or a stepped cross wall, side walls to the street and to the back, then closets and baths in some rooms."""
    L = []; add = lambda n, ax, at, a, b: L.append(dict(name=f"{pre}_{ax}_{n}", axis=ax, at=round(at, 3), a=round(a, 3), b=round(b, 3), z=z, t=0.10, mat="hollow_block", doors=[], windows=[]))
    lo = lambda a, b: ST_Y1 + 0.4 if a < stair[1] + 0.1 and b > stair[0] - 0.1 else 3.0                           # a cross wall may not cut the stairs
    k = rng.choice([q[0] for q in KIND], p=[q[1] for q in KIND]); cut_f, cut_b = [], []; xs = None
    if k == "one": y = u(lo(0, W), D - 2.6); add("cross", "x", y, 0, W); front = back = lambda x: y
    elif k == "corridor":
        c = u(*CORRIDOR) + 0.10; y = u(lo(0, W), D - 2.6 - c); y2 = y + c; add("hall1", "x", y, 0, W); front = lambda x: y; r = rng.random()
        if r < 0.4: add("hall2", "x", y2, 0, W); back = lambda x: y2
        else:                                                          # the corridor opens into a large room at one end
            xb = u(5.0, 10.0); cut_b = [xb]; west = r < 0.7; add("hall2", "x", y2, *((0, xb) if west else (xb, W))); add("hallend", "y", xb, y2, D); back = lambda x: y2 if (x < xb) == west else y
    else:
        xs = u(4.0, 11.0); y1, y2 = u(lo(0, xs), D - 2.6), u(lo(xs, W), D - 2.6)
        if abs(y1 - y2) < 0.8 or (stair[0] - 0.2 < xs < stair[1] + 0.2 and min(y1, y2) < ST_Y1 + 0.4): return None
        add("cross1", "x", y1, 0, xs); add("cross2", "x", y2, xs, W); add("step", "y", xs, min(y1, y2), max(y1, y2)); front = back = lambda x: y1 if x < xs else y2
    for band, cut, n in (("street", cut_f, int(rng.integers(1, 4))), ("back", cut_b, int(rng.integers(1, 5)))):   # A: 2 to 4 rooms on the street, 2 to 5 at the back
        for i in range(n):
            for _ in range(40):
                x = u(1.6, W - 1.6)
                if all(abs(x - q) > 1.6 for q in cut + [0.0, W] + ([xs] if xs else [])) and not (band == "street" and stair[0] - 0.25 < x < stair[1] + 0.25):
                    a, b = (0.0, front(x)) if band == "street" else (back(x), D); add(f"{band}{i}", "y", x, a, b); cut.append(x); break
    rooms = []
    for band, cut in (("street", cut_f), ("back", cut_b)):
        e = [0.0] + sorted(cut) + [W]
        for a, b in zip(e[:-1], e[1:]):
            if xs and a < xs < b: continue
            m = (a + b) / 2; rooms.append((a, b, *((0.0, front(m)) if band == "street" else (back(m), D))))
    rng.shuffle(rooms); n = int(rng.integers(1, 4)); done = 0            # A: 1 to 3 closets or bathrooms per floor
    for a, b, c, d in rooms:
        if done == n: break
        if c < ST_Y1 + 0.4 and a < stair[1] + 0.9 and b > stair[0] - 0.9: continue
        if rng.random() < 0.5:                                         # closet along one whole side of the room
            g = u(*CLOSET); s = int(rng.integers(4)); half = 0.05 + (0.10 if (a, b - W, c, d - D)[s] == 0 else 0.05); g += half
            if (b - a if s < 2 else d - c) < g + 2.2: continue
            if s < 2: add(f"closet{done}", "y", a + g if s == 0 else b - g, c, d)
            else: add(f"closet{done}", "x", c + g if s == 2 else d - g, a, b)
        else:                                                          # bathroom in a corner of the room
            w, h = u(1.5, 2.2), u(1.7, 2.6)                            # A
            if b - a < w + 1.0 or d - c < h + 1.0: continue
            l, t = rng.random() < 0.5, rng.random() < 0.5; x = a + w if l else b - w; y = c + h if t else d - h
            add(f"bath{done}a", "y", x, *((c, y) if t else (y, d))); add(f"bath{done}b", "x", y, *((a, x) if l else (x, b)))
        done += 1
    return L


def _openings(rng, u, D, stair, outer, inner):
    """Inner doors so that every room can be reached (a random tree of doors, corridor walls first, and a few more), then outer doors and windows clear of the inner walls."""
    for z0 in (0, F1):
        L = [w for w in inner if w["z"][0] == z0]; R = 0.05; g = np.ones((int(W / R) + 3, int(D / R) + 3), bool); ix = lambda v: int(round(v / R)) + 1
        g[[0, -1], :] = g[:, [0, -1]] = False; g[1, :] = g[ix(W), :] = False; g[:, 1] = g[:, ix(D)] = False
        for w in L:
            i, a, b = ix(w["at"]), ix(w["a"]), ix(w["b"])
            if w["axis"] == "x": g[a:b + 1, i] = False
            else: g[i, a:b + 1] = False
        lab, n = ndimage.label(g); up = list(range(n + 1)); E = []
        def root(i):
            while up[i] != i: i = up[i]
            return i
        for w in L:
            j = sorted({w["a"], w["b"], *[o["at"] for o in L if o is not w and o["axis"] != w["axis"] and w["a"] < o["at"] < w["b"] and o["a"] - .01 <= w["at"] <= o["b"] + .01]})
            for a, b in zip(j[:-1], j[1:]):
                if b - a < 0.95: continue
                m = (a + b) / 2; p = [lab[(ix(m), ix(w["at"]) + s) if w["axis"] == "x" else (ix(w["at"]) + s, ix(m))] for s in (-4, 4)]
                if 0 in p or p[0] == p[1]: continue
                E.append((float(rng.random()) + (0.0 if "hall" in w["name"] or "cross" in w["name"] else 0.5), a, b, w, p))
        for _, a, b, w, p in sorted(E, key=lambda q: q[0]):
            join = root(p[0]) != root(p[1])
            if not join and rng.random() > 0.15: continue               # A: 15 % of the other wall stretches have a door too
            small = "closet" in w["name"] or "bath" in w["name"]; wide = not small and rng.random() < WIDE; dw = u(0.65, 0.8) if small else u(1.2, 2.0) if wide else u(0.8, 1.0)      # A: door widths
            dw = dw if b - a > dw + 0.3 else 0.7
            for _ in range(20):
                d0 = u(a + 0.12, b - 0.12 - dw); r = (d0, d0 + dw, w["at"] - .5, w["at"] + .5) if w["axis"] == "x" else (w["at"] - .5, w["at"] + .5, d0, d0 + dw)
                if z0 or not (r[0] < stair[1] and r[1] > stair[0] and r[2] < ST_Y1 and r[3] > ST_Y0): break
            else: continue
            w["doors"] = sorted(w["doors"] + [(d0, round(d0 + dw, 3))]); up[root(p[0])] = root(p[1])
        if len({root(i) for i in range(1, n + 1)}) != 1: return False
    ends = lambda o, z0: [w["at"] for w in inner if w["z"][0] == z0 and w["axis"] != o["axis"] and min(abs(w["a"] - o["at"]), abs(w["b"] - o["at"])) < .01]
    def fit(o, z0, wmin, wmax, taken):
        for _ in range(100):
            w = u(wmin, wmax); a = u(0.5, o["b"] - 0.5 - w)
            if all(not a - .15 < e < a + w + .15 for e in ends(o, z0)) and all(a + w + .4 < s or a > e + .4 for s, e in taken): return a, round(a + w, 3)
    fac = outer[0]
    d = fit(fac, 0, 1.0, 1.5, [(stair[0], stair[1])])
    if not d: return False
    fac["doors"] = [d]
    if rng.random() < SERVICE_DOOR:
        o = outer[1 + int(rng.integers(3))]; d = fit(o, 0, 0.9, 1.0, [])
        if d: o["doors"] = [d]
    for o in outer:
        for z0 in (0, F1):
            if o is not fac and rng.random() > WIN_SHARE[o["name"]]: continue
            taken = [q for q in o["doors"]] if z0 == 0 else []
            for _ in range(int(rng.integers(2, 4)) if o is fac else int(rng.integers(1, 4))):              # A: 2 to 3 per floor on the street, 1 to 3 on the other sides
                small = o is not fac and rng.random() < 0.35; q = fit(o, z0, *((0.5, 0.8) if small else (1.0, 3.0) if o is fac else (0.8, 2.0)), taken)     # A: 35 % of side windows are small, high bathroom windows
                if q: taken.append(q); s, t = (1.6, 2.2) if small else (1.0, 2.2); o["windows"].append((*q, round(z0 + s, 2), round(z0 + t, 2), "itu_glass"))
    return True


def _furnish(rng, u, D, stair, outer, inner):
    stairs = (stair[0], stair[1], 0.0, ST_Y1 + 0.1); placed = {0: [stairs], 1: [stairs]}; hit = lambda p, q, g=0.0: p[0] - g < q[1] and p[1] + g > q[0] and p[2] - g < q[3] and p[3] + g > q[2]
    def solid(w, extra=0.0):
        h = w["t"] / 2 + extra; return (w["a"] - h, w["b"] + h, w["at"] - h, w["at"] + h) if w["axis"] == "x" else (w["at"] - h, w["at"] + h, w["a"] - h, w["b"] + h)
    here = {fl: outer + [w for w in inner if w["z"][0] == fl * F1] for fl in (0, 1)}
    keep = {fl: [((a, b, w["at"] - .6, w["at"] + .6) if w["axis"] == "x" else (w["at"] - .6, w["at"] + .6, a, b)) for w in here[fl] for a, b in w["doors"] if w not in outer or fl == 0] for fl in (0, 1)}     # A: 0.6 m stays free on both sides of a door
    glass = {fl: [(w, a, b) for w in outer for a, b, z0, *_ in w["windows"] if (z0 > F1) == bool(fl)] for fl in (0, 1)}
    def ok(p, fl, gap):
        if p[0] < .1 or p[1] > W - .1 or p[2] < .1 or p[3] > D - .1: return False
        return not any(hit(p, solid(w, .01)) for w in here[fl]) and not any(hit(p, q, gap) for q in placed[fl]) and not any(hit(p, q) for q in keep[fl])
    def against(lx, ly, h, fl, axis=None):
        S = [w for w in here[fl] if w["b"] - w["a"] > lx + .3 and axis in (None, w["axis"])]
        if not S: return None
        pr = np.array([w["b"] - w["a"] for w in S])
        for _ in range(200):
            w = S[int(rng.choice(len(S), p=pr / pr.sum()))]; s = 1 if rng.random() < .5 else -1; a = u(w["a"] + .15, w["b"] - .15 - lx); e = w["at"] + s * (w["t"] / 2 + u(*TOUCH)); c = sorted((e, e + s * ly))
            p = tuple(round(q, 3) for q in ((a, a + lx, *c) if w["axis"] == "x" else (*c, a, a + lx)))
            if h > 1.0 and any(g is w and a < y1 and a + lx > y0 for g, y0, y1 in glass[fl]): continue      # A: nothing tall in front of a window
            if ok(p, fl, .03): return p, w, s
    def free(lx, ly, fl, gap=.15):
        for _ in range(300):
            if rng.random() < .5: lx, ly = ly, lx
            x, y = u(.45, W - .45 - lx), u(.45, D - .45 - ly); p = (x, round(x + lx, 3), y, round(y + ly, 3))
            if ok(p, fl, gap) and not any(hit(p, solid(w, .25)) for w in here[fl]): return p
    F = []
    for name, lx, ly, h, base, mat, cls, fl, share in PIECES:
        lx, ly = round(lx * u(.9, 1.1), 3), round(ly * u(.95, 1.05), 3); at_wall = rng.random() < share         # A: sizes vary by 10 % along and 5 % across
        q = against(lx, ly, h, fl, "y" if name == "bed_down" else None) if at_wall else None                  # the lying person is modelled along x, so this bed is too
        p = q[0] if q else None if at_wall else free(*((ly, lx) if name == "bed_down" else (lx, ly)), fl)
        if p is None: return None
        z0 = fl * F1; F.append(dict(name=name, box=(*p, z0 + base, round(z0 + h, 3)), mat=mat, cls=cls, wall=q[1]["name"] if q else None)); placed[fl].append(p)
        if name == "kitchen_base" and not any(g is q[1] and (p[0] if q[1]["axis"] == "x" else p[2]) < y1 and (p[1] if q[1]["axis"] == "x" else p[3]) > y0 for g, y0, y1 in glass[0]):
            i = 2 if q[1]["axis"] == "x" else 0; b = list(p); b[i + (1 if q[2] > 0 else 0)] = round((p[i] + .35) if q[2] > 0 else (p[i + 1] - .35), 3)
            F.append(dict(name="kitchen_wall_units", box=(*b, 1.45, 2.15), mat="itu_chipboard", cls="kitchen", wall=q[1]["name"]))
        if name == "bed_down": bd = F[-1]["box"]
        if name == "dining_table":                                     # A: two to four wooden chairs pushed half under the long sides
            i = 0 if p[1] - p[0] > p[3] - p[2] else 2; j = 2 - i
            for k in range(int(rng.integers(2, 5))):
                m = p[i] + (p[i + 1] - p[i]) * (.28 if k % 2 else .72); e = p[j] if k < 2 else p[j + 1]; c = [0] * 4; c[i:i + 2] = (m - .22, m + .22); c[j:j + 2] = (e - .3, e + .15) if k < 2 else (e - .15, e + .3); c = tuple(round(v, 3) for v in c)
                if not any(hit(c, solid(w, .01)) for w in here[0]): F.append(dict(name=f"chair_{k}", box=(*c, 0.0, 0.85), mat="itu_wood", cls="chair", wall=None)); placed[0].append(c)
    P = []
    for name, lx, ly, h, cls, move, fl in (("P1_standing", .4, .25, 1.75, "human", (0, .005, 0), 0), ("P2_walking", .4, .25, 1.70, "human", (.05, 0, 0), 0), ("P4_standing_up", .4, .25, 1.70, "human", (0, .005, 0), 1), ("cat", .45, .15, .25, "animal", (0, .03, 0), 0)):
        for _ in range(300):
            x, y = u(.4, W - .4 - lx), u(.4, D - .4 - ly); p = (x, round(x + lx, 3), y, round(y + ly, 3))
            if ok(p, fl, .10) and not any(hit(p, solid(w, .10)) for w in here[fl]): break
        else: return None
        z0 = fl * F1; P.append(dict(name=name, box=(*p, z0, round(z0 + h, 3)), cls=cls, move=move)); placed[fl].append(p)
    cx, cy = (bd[0] + bd[1]) / 2, (bd[2] + bd[3]) / 2; P.insert(2, dict(name="P3_lying", box=(round(cx - .85, 3), round(cx + .85, 3), round(cy - .175, 3), round(cy + .175, 3), 0.50, 0.75), cls="human", move=(0, 0, .005)))
    s = free(.3, .3, 0, .02)
    return None if s is None else (F, P, [dict(name="shoes_hall", box=(*s, 0.0, 0.12), mat="leather", cls="object")])


def hard(h, v, seed):
    """Last step of villa_hard.make for these villas: garden walls on the other three sides, neighbours, units, damp; nothing mounted where a piece stands."""
    r = np.random.default_rng([2026, 12, 22, 98, seed]); O = v["OUT"]; g = O["gap"]; D = O["depth"]; bh = h["BOUNDARY_H"]; I = h["HARD_INFO"]; b = dict(t=0.20, mat="hollow_block", doors=[], windows=[], rc_s=[], rc_z=[])
    gw = dict(b, z=(0, bh), grp="bnd"); B = [dict(gw, name="plot_w", axis="y", at=-g["west"], a=-g["front"], b=D + g["back"]), dict(gw, name="plot_e", axis="y", at=W + g["east"], a=-g["front"], b=D + g["back"]), dict(gw, name="plot_b", axis="x", at=D + g["back"], a=-g["west"], b=W + g["east"])]
    for s, n in O["neighbours"].items():
        win = []
        for z0 in (1.0, 4.5):                                          # A: 0 to 3 windows per floor in the neighbour's wall
            k = int(r.integers(0, 4)); L = n["b"] - n["a"]
            for i in range(k): w = float(r.uniform(.8, 2.0)); a = float(r.uniform(L * i / k + .3, L * (i + 1) / k - .3 - w)) + n["a"]; win.append((round(a, 3), round(a + w, 3), z0, z0 + 1.2, "coat"))
        B.append(dict(b, name=f"next_{s[0]}", grp="out", z=(0, n["h"]), axis="x" if s == "back" else "y", at=dict(west=-n["d"], east=W + n["d"], back=D + n["d"])[s], a=n["a"], b=n["b"], windows=win))
    h["BEHIND"] = h["BEHIND"] + B; hit = lambda p, q: p[0] < q[1] and p[1] > q[0] and p[2] < q[3] and p[3] > q[2] and p[4] < q[5] and p[5] > q[4]; own = [f["box"] for f in v["FURNITURE"]]
    h["FURNITURE"] = [f for f in h["FURNITURE"] if not (f["name"].startswith(("split_ac", "mirror", "tv_")) and f["name"] != "tv_unit" and any(hit(f["box"], q) for q in own))]
    for k, (s, x) in enumerate(O["units"]):
        c = dict(west=(-.60, -.25, x, x + .9), east=(W + .25, W + .60, x, x + .9), back=(x, x + .9, D + .25, D + .60))[s]; h["FURNITURE"].append(dict(name=f"ac_unit_side{k}", box=(*[round(q, 3) for q in c], .1, .9), mat="itu_metal", cls="unit"))
    damp = round(float(r.uniform(*DAMP)), 2)
    if "DAMP_DB" not in __import__("os").environ:                       # block loss outside grows by the damp of this villa instead of the older rule
        old, blk = I["damp_db"], I["block_db"]
        for q in ("bnd", "out"): h["HB_SIG"][q] *= (blk + damp) / (blk + old)
        I["damp_db"] = damp
    I["outside"] = O; return h


if __name__ == "__main__":
    import villa_gen as G, villa_hard as H, villa as V
    T = []
    for s in range(501, 701):
        v = G.make(s); assert G.make(s) == v; g = [w for w in v["WALLS"][4:] if w["z"][0] == 0]; h = H.make(dict(CUSTOM=V.CUSTOM, **v), s, V.HB_EPS); O = v["OUT"]
        assert 1.5 <= min(v["GAPS"].values()) and max(v["GAPS"].values()) <= 4 and 1.25 <= v["DIST"] <= 1.8 and h["HARD_INFO"]["outside"] is O
        for f in v["FURNITURE"]:
            for w in v["WALLS"]:
                if w["z"][0] <= f["box"][4] < w["z"][1]:
                    b = f["box"]; i, j = (2, 0) if w["axis"] == "x" else (0, 2); assert not (b[i] < w["at"] < b[i + 1] and b[j] < w["b"] and b[j + 1] > w["a"]), (s, f, w)
        px = sorted(w["at"] for w in g if w["axis"] == "x"); near = [min(w["at"], (O["depth"] if w["axis"] == "x" else W) - w["at"]) for w in g]
        par = [abs(p["at"] - q["at"]) for i, p in enumerate(g) for q in g[:i] if p["axis"] == q["axis"] and min(p["b"], q["b"]) - max(p["a"], q["a"]) > .5]
        T.append((len(g), sum(w["b"] - w["a"] for w in g), min(near), min(par + [9]), sum(len(w["doors"]) for w in g), np.mean([f["wall"] is not None for f in v["FURNITURE"]]), len(O["neighbours"]), sum(bool(O["windows"][q]) for q in SIDES), min(O["gap"].values()), v["DIST"], h["HARD_INFO"]["damp_db"]))
    T = np.array(T); print("villa_real selftest ok, 200 villas (G501 to G700); 10 %, median, 90 %:")
    for n, c in zip("ground walls|metres of inner wall|nearest to an outer wall|nearest parallel pair|inner doors|share against walls|neighbours|sides with windows|smallest garden gap|antenna distance|damp dB".split("|"), T.T): print(f"  {n:26s}", *np.round(np.percentile(c, (10, 50, 90)), 2))
