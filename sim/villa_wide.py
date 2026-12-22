"""Second set of villas, H401 on: width and depth vary apart, hall and stairs move, an open void upstairs. Everything is simulated; plans only, NOT READY FOR SCANS (see STOP).
H401 to H440 final test, nobody opens them (make refuses). H501 to H540 practice. H541, H542 are copied from real plans (sim/villa_wide.py COPIES, link in OUT["source"]). H600 to H799 are used for the spread table.
Materials, windows, doors, furniture, neighbours and garden walls: the frozen rules of villa_real.py and villa_hard.py, run from private copies in memory in which only the lines in EDIT are changed (width, place of the stairs, void, number of windows per metre). The files themselves are not touched.
P = from the 13 plans in docs/research/one-side/real_villa_plans.csv; A = our assumption. Lengths in metres.
SIZE   width 11 to 28, depth 10 to 24, drawn evenly and apart. P: widths 11.8 to 33.7, depths 15.1 to 34. A: the low ends (11 and 10) allow for smaller villas that the 13 plans lack, the high ends leave out the largest plans; the even draw is ours too
OUTLINE a plain rectangle, the same on both floors. A real outline is stepped in 11 of 13 plans: missing here until the scan and the scoring can take a stepped side. A terrace upstairs is a stepped side too, so only the void is built
STOP   walk, focus and score still hold 15 m in many places, so villa.py loads an H villa only with WIDE=plans
Usage: python sim/villa_wide.py   -> self-check on H501 to H542 and H600 to H699"""
import os, types, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); F1 = 3.5; ST_N, ST_RUN = 14, .28; ROOM = (12., 45.)      # A: a room is cut again while it is larger than a size drawn from ROOM (m2)
VOID, HALL = .7, (("x", .35), ("y", .30), ("cut", .25), ("none", .10))      # A: share of villas that ask for a void; hall along the street, from street to back, only in one part of the house, none
WIDTH, DEPTH_ = (11., 28.), (10., 24.)
MODE = os.environ.get("INNER_WALL", "20"); assert MODE in ("20", "10"), "INNER_WALL is 20 or 10"; T_IN = .20 if MODE == "20" else .10      # INNER_WALL=20 (normal): inner walls 0.20 m, walls of baths and closets 0.10 m; INNER_WALL=10: 0.10 m everywhere, as in the G villas
# A: which wall is thin is ours. P: one Dubai villa's bill of quantities has 723 m2 of 200 mm and 296 m2 of 100 mm inner wall in the main house (0.71 is thick), plaster 15 mm; it does not say which rooms
ROOMS = os.environ.get("ROOMS", "fixed"); assert ROOMS in ("fixed", "grow"), "ROOMS is fixed or grow"      # fixed (normal): ROOM at every size. grow: sparser, the size at which cutting stops grows with the root of the floor area; set on five real plans (sim/lab/big_plans.py: V4 Select, V5 Executive, V6 Select, V6 Elite, Nawayef Homes 06), checked on others afterwards
room = lambda W, D: ROOM if ROOMS == "fixed" else tuple(q * max(1., W * D / 170.) ** .5 for q in (25., 90.))      # A: the form of the rule and the choice among 16 tried settings
thick = lambda name: .10 if any(q in name for q in ("_closet", "_bath")) else T_IN
EDIT = {"villa_real": [('stairs = (stair[0], stair[1], 0.0, ST_Y1 + 0.1); placed = {0: [stairs], 1: [stairs]}', 'stairs = (stair[0], stair[1], ST_Y0 - 0.1, ST_Y1 + 0.1); placed = {0: [stairs], 1: [stairs] + VOIDS}'),
                       ('range(int(rng.integers(2, 4)) if o is fac else int(rng.integers(1, 4)))', 'range(max(1, round((int(rng.integers(2, 4)) if o is fac else int(rng.integers(1, 4))) * o["b"] / (15.0 if o["axis"] == "x" else 11.4))))')],
        "villa_hard": [('W, F1 = 15.0, 3.5', 'W, F1 = v["OUT"]["width"], 3.5'), ('hy0, hy1 = st["x"][0], st["x"][1], 0.4, 4.6', 'hy0, hy1 = st["x"][0], st["x"][1], *HOLE_Y'), ('cols = [x for x in np.arange(0.0, W + 1e-6, 5.0)]', 'cols = COLS(W)'),
                       ('a=-10.0, b=25.0', 'a=-10.0, b=W + 10.0'), ('import villa_real\n', 'villa_real = REAL\n')]}


def _copy(name):
    s = open(os.path.join(HERE, name + ".py")).read()
    for a, b in EDIT[name]: assert s.count(a) == 1, f"{name}.py changed: {a[:40]}"; s = s.replace(a, b)
    m = types.ModuleType(name + "_wide"); m.__file__ = os.path.join(HERE, name + ".py"); exec(compile(s, name + "_wide", "exec"), m.__dict__); return m


def cols(W): return [float(x) for x in np.arange(0., W - 1., 5.)] + [W]


R, HD = _copy("villa_real"), _copy("villa_hard"); HD.REAL = R; HD.COLS = cols


def make(seed):
    assert not 401 <= seed <= 440, "H401 to H440 are the final test: not to be opened"
    if seed in COPIES: return _copied(seed)
    for sub in range(3000):
        out = _draw(np.random.default_rng([2026, 12, 22, 97, seed, sub]))
        if out is not None: return out
    raise RuntimeError(f"no layout for villa H{seed}")


def _setup(W, y0, n, voids): R.W = W; R.ST_Y0 = y0; R.ST_N = n; R.ST_Y1 = y0 + n * ST_RUN; R.VOIDS = voids


def _shell(W, D):
    e = dict(z=(0, 7), t=0.20, mat="hollow_block"); q = lambda n, ax, at, b: dict(name=n, axis=ax, at=at, a=0.0, b=b, doors=[], windows=[], **e)
    return [q("facade", "x", 0.0, W), q("back", "x", D, W), q("west", "y", 0.0, D), q("east", "y", W, D)]


def _draw(rng):
    u = lambda a, b: round(float(rng.uniform(a, b)), 3); W, D = u(*WIDTH), u(*DEPTH_); sx, sy = u(.4, W - 2.), u(.6, D - 4.6); stair = (sx, round(sx + 1.6, 3)); _setup(W, sy, ST_N, []); outer = _shell(W, D); inner, free = _floor(rng, u, W, D, stair, sy, "g", (0, F1)); fit = [c for c in free if 6 <= (c[1] - c[0]) * (c[3] - c[2]) <= 30]; void = fit[int(rng.integers(len(fit)))] if fit and rng.random() < VOID else None      # the void stands over one whole room
    inner += _floor(rng, u, W, D, stair, sy, "f", (F1, 2 * F1), void)[0]
    if not R._openings(rng, u, D, stair, outer, inner): return None
    if void and not _shut(void, inner): return None
    return _finish(rng, u, W, D, stair, sy, ST_N, outer, inner, tuple(round(q + e, 3) for q, e in zip(void, (.1, -.1, .1, -.1))) if void else None, None)


def _floor(rng, u, W, D, stair, sy, pre, z, void=None):
    """Hall first (four kinds), then every other part is cut in two until its rooms are small enough; closets and baths last, as in villa_real.py but by floor area."""
    L = []; add = lambda n, ax, at, a, b: L.append(dict(name=f"{pre}_{ax}_{n}", axis=ax, at=round(at, 3), a=round(a, 3), b=round(b, 3), z=z, t=thick(f"{pre}_{ax}_{n}"), mat="hollow_block", doors=[], windows=[])); no = [0]
    box = (stair[0] - .15, stair[1] + .15, sy - .3, sy + ST_N * ST_RUN + .4); shut = [box] + ([(void[0] - .9, void[1] + .9, void[2] - .9, void[3] + .9)] if void else [])
    clear = lambda ax, at, a, b: all(not (q[2] < at < q[3] and a < q[1] and b > q[0]) if ax == "x" else not (q[0] < at < q[1] and a < q[3] and b > q[2]) for q in shut)
    def cut(c, ax, at, name=None):
        a, b, p, q = c; no[0] += 1; add(name or f"room{no[0]}", ax, at, *((a, b) if ax == "x" else (p, q))); return ((a, b, p, at), (a, b, at, q)) if ax == "x" else ((a, at, p, q), (at, b, p, q))
    def hall(c, ax):
        lo, hi = (c[2], c[3]) if ax == "x" else (c[0], c[1]); g = u(*R.CORRIDOR) + T_IN
        if hi - lo < 6.4 + g: return [c]
        for _ in range(30):
            y = u(lo + 3., hi - 3. - g); s = c[:2] if ax == "x" else c[2:]
            if clear(ax, y, *s) and clear(ax, y + g, *s): p, r = cut(c, ax, y, f"hall{no[0]}a"); h, q = cut(r, ax, y + g, f"hall{no[0]}b"); halls.append(h); return [p, q]
        return [c]
    halls = []; whole = (0.0, W, 0.0, D); k = rng.choice([q[0] for q in HALL], p=[q[1] for q in HALL]); todo = [whole]
    if k in ("x", "y"): todo = hall(whole, k)
    elif k == "cut":
        ax = "y" if W > D else "x"; n = W if ax == "y" else D
        for _ in range(30):
            at = u(.35 * n, .65 * n)
            if clear(ax, at, 0, D if ax == "y" else W): p, q = cut(whole, ax, at, "cross"); first, other = (p, q) if rng.random() < .5 else (q, p); todo = hall(first, "x" if ax == "y" else "y") + [other]; break
    rooms = []
    while todo:
        c = todo.pop(); w, h = c[1] - c[0], c[3] - c[2]; done = w * h < u(*room(W, D)) or max(w, h) < 5.4
        for _ in range(0 if done else 30):
            ax = ("y" if w > h else "x") if min(w, h) < 5.4 or rng.random() < .8 else ("x" if w > h else "y"); n, o = (w, c[0]) if ax == "y" else (h, c[2]); at = u(o + max(2.6, .3 * n), o + n - max(2.6, .3 * n))
            if clear(ax, at, *(c[2:] if ax == "y" else c[:2])): todo += cut(c, ax, at); break
        else: rooms.append(c)
    order = [rooms[i] for i in rng.permutation(len(rooms))]; n = max(1, round(int(rng.integers(1, 4)) * W * D / 171)); k = 0; used = []
    for a, b, c, d in order:
        if k == n: break
        if any(a < q[1] + .8 and b > q[0] - .8 and c < q[3] + .8 and d > q[2] - .8 for q in shut): continue
        if rng.random() < .5:                                          # closet along one whole side of the room
            g = u(*R.CLOSET); s = int(rng.integers(4)); g += .05 + (.10 if (a, b - W, c, d - D)[s] == 0 else T_IN / 2)
            if (b - a if s < 2 else d - c) < g + 2.2: continue
            if s < 2: add(f"closet{k}", "y", a + g if s == 0 else b - g, c, d)
            else: add(f"closet{k}", "x", c + g if s == 2 else d - g, a, b)
        else:                                                          # bathroom in a corner of the room
            w, h = u(1.5, 2.2), u(1.7, 2.6)
            if b - a < w + 1. or d - c < h + 1.: continue
            l, t = rng.random() < .5, rng.random() < .5; x = a + w if l else b - w; y = c + h if t else d - h; add(f"bath{k}a", "y", x, *((c, y) if t else (y, d))); add(f"bath{k}b", "x", y, *((a, x) if l else (x, b)))
        k += 1; used.append((a, b, c, d))
    if void:
        a, b, c, d = void
        for i, (ax, at, p, q) in enumerate((("x", c, a, b), ("x", d, a, b), ("y", a, c, d), ("y", b, c, d))):
            if .01 < at < (D if ax == "x" else W) - .01: add(f"void{i}", ax, at, p, q)
    return L, [c for c in rooms if c not in used and not (c[0] < box[1] and c[1] > box[0] and c[2] < box[3] and c[3] > box[2])]


def _shut(void, inner):
    """The door rule gives every closed area a door. The void keeps none; a layout that needs the void as a way through is drawn again."""
    near = [w for w in inner if "_void" in w["name"] and w["doors"]]
    if sum(len(w["doors"]) for w in near) != 1: return False
    near[0]["doors"] = []; return True


def _finish(rng, u, W, D, stair, sy, n, outer, inner, void, source):
    _setup(W, sy, n, [void] if void else []); f = R._furnish(rng, u, D, stair, outer, inner)
    if f is None: return None
    gaps = {s: round(float(rng.triangular(*R.GAP)), 2) for s in ("front",) + R.SIDES}; dist = round(min(1.8, min(gaps.values()) - .25), 3); near = {}; hole = (stair[0], stair[1], round(sy - .2, 3), round(sy + n * ST_RUN + .08, 3))
    for s in R.SIDES:
        if rng.random() < R.HOUSE_SHARE: L = W if s == "back" else D; ln = u(10., 20.); a = u(L / 2 - ln / 2 - 4., L / 2 - ln / 2 + 4.); near[s] = dict(d=round(gaps[s] + float(rng.triangular(*R.GAP)), 2), a=a, b=round(a + ln, 3), h=7.0)
    units = [(s, u(.5, (W if s == "back" else D) - 1.5)) for s in R.SIDES if rng.random() < .3]
    slab = [dict(name="slab1", z=3.5, rects=[(0, W, 0, D)], hole=hole)]
    if void:                                                           # walk_hollow.py takes one rectangle and one hole per slab, so the floor is laid as two slabs
        i = 0 if void[0] >= hole[1] or hole[0] >= void[1] else 2; m = (max(void[i], hole[i]) + min(void[i + 1], hole[i + 1])) / 2; p, q = ((0, m, 0, D), (m, W, 0, D)) if i == 0 else ((0, W, 0, m), (0, W, m, D)); lo, hi = sorted((void, hole), key=lambda h: h[i]); slab = [dict(name="slab1", z=3.5, rects=[p], hole=lo), dict(name="slab1b", z=3.5, rects=[q], hole=hi)]
    out = dict(gap=gaps, dist=dist, depth=D, width=W, neighbours=near, units=units, windows={w["name"]: [list(q[:4]) for q in w["windows"]] for w in outer}, doors={w["name"]: [list(q) for q in w["doors"]] for w in outer}, void=void, source=source)
    return dict(WALLS=outer + inner, FURNITURE=f[0], PEOPLE=f[1], SHOES=f[2], STAIRS=dict(x=stair, y0=sy, n=n, run=ST_RUN, rise=.25), SLABS=slab + [dict(name="roof", z=7.0, rects=[(0, W, 0, D)], hole=None)], COLUMNS=[(x, y) for y in (0.0, D) for x in cols(W)], OUT=out, GAPS=gaps, DIST=dist, BOUNDARY_Y=-gaps["front"],
                BOUNDARY=dict(name="boundary", axis="x", at=-gaps["front"], a=-gaps["west"], b=round(W + gaps["east"], 3), z=(0, 2.5), t=.20, mat="hollow_block", doors=[], windows=[]))


def harden(v, seed, hb_eps):
    """villa_hard.make for an H villa; false ceilings and ducts under a void are taken away."""
    O = v["OUT"]; h0 = v["SLABS"][0]["hole"]; hs = [s["hole"] for s in v["SLABS"] if s["hole"] and s["hole"] != O["void"]]; _setup(O["width"], v["STAIRS"]["y0"], v["STAIRS"]["n"], []); HD.HOLE_Y = hs[0][2:]; h = HD.make(v, seed, hb_eps); q = O["void"]
    for w in h["WALLS"]:                                               # a group of its own: the block table of "in" is a 10 cm block. sim/hollow.py stops at this name, the copy sim/wide/hollow.py knows it
        if w["grp"] == "in" and w["t"] > .15: w["grp"] = "in20"
    for k in ("EPSF", "HB_SIG"):
        if "in" in h[k]: h[k] = dict(h[k], in20=h[k]["in"])
    if q:
        C = []
        for p in h["CEILINGS"]:
            (a, c, z), (b, _, _), (_, e, _), _ = p
            if z > F1 or a >= q[1] or b <= q[0] or c >= q[3] or e <= q[2]: C.append(p); continue
            C += [[(s, m, z), (t, m, z), (t, n, z), (s, n, z)] for s, t, m, n in ((a, max(a, q[0]), c, e), (min(b, q[1]), b, c, e), (max(a, q[0]), min(b, q[1]), c, max(c, q[2])), (max(a, q[0]), min(b, q[1]), min(e, q[3]), e)) if t - s > .05 and n - m > .05]
        h["CEILINGS"] = C; h["FURNITURE"] = [f for f in h["FURNITURE"] if not (f["name"].startswith(("duct", "water_heater")) and f["box"][5] < F1 + .01 and f["box"][0] < q[1] and f["box"][1] > q[0] and f["box"][2] < q[3] and f["box"][3] > q[2])]
    return h


# Copied from real plans, read by eye on a 1 m grid laid over the drawing (about 0.1 m). Straightened: small notches of the outline, balconies and porches; the front door sits in the straight front wall. NOT from the plan: heights of windows and doors, wall thickness (the drawings show 0.15 to 0.35 m; here by the rule at INNER_WALL), furniture, and the stairs, which are one straight flight here and two flights in both plans.
# wall: axis, at, from, to, doors; window: from, to
COPIES = {541: dict(name="Jubail V4 Select", link="https://jubailisland.ae/wp-content/uploads/2022/06/Villa-Type-V4-Select-V2.pdf", W=11.6, D=15.3, stair=(7.3, 8.9, 6.6, 9), void=(4.75, 6.85, 1.5, 5.0),
        g=[("x", 6.2, 0, 4.75, [(2.85, 3.75)]), ("y", 4.45, 6.2, 9.4, []), ("x", 9.4, 3.8, 4.75, []), ("x", 9.35, 8.95, 11.6, []), ("x", 6.35, 7.0, 11.6, []), ("x", 5.05, 0, 4.6, [(.85, 1.55), (1.85, 2.6), (3.05, 3.8)]), ("y", 1.75, 1.4, 5.05, [(1.65, 2.35)]), ("x", 3.5, 0, 1.75, []), ("x", 1.4, 0, 1.75, []), ("y", 1.15, 0, 1.4, []), ("y", 2.95, 2.95, 5.05, []), ("x", 2.95, 2.95, 4.6, []), ("y", 4.6, 0, 5.05, []), ("y", 7.0, 0, 6.35, [(4.45, 5.35)]), ("x", 4.4, 8.75, 11.6, []), ("y", 8.75, 4.4, 6.35, [(4.5, 5.2)])],
        f=[("x", 11.1, 0, 4.65, []), ("x", 11.1, 5.85, 7.1, []), ("x", 11.1, 8.7, 11.6, []), ("y", 6.5, 11.1, 15.3, []), ("y", 4.65, 10.5, 11.1, []), ("x", 9.3, 0, 11.6, [(2.45, 3.2), (4.8, 5.75), (6.0, 6.9)]), ("y", 5.85, 9.3, 11.1, []), ("y", 8.7, 9.3, 11.1, [(10.2, 10.9)]), ("y", 4.1, 6.65, 9.3, []), ("y", 4.7, 6.65, 9.3, []), ("x", 6.65, 0, 4.7, []), ("x", 6.35, 6.95, 11.6, []), ("y", 4.5, 0, 5.1, []), ("y", 6.95, 0, 6.35, [(5.1, 6.0)]), ("x", 4.5, 8.75, 11.6, []), ("y", 8.75, 4.5, 6.35, [(4.65, 5.35)])],
        doors=dict(facade=[(4.8, 5.9)], west=[(5.2, 6.0)]), win=dict(facade=([(1.95, 2.55), (7.55, 11.1)], [(1.2, 3.6), (7.5, 11.1)]), back=([(.5, 4.1), (4.75, 6.95), (7.55, 11.1)], [(.5, 4.1), (7.5, 11.1)]), west=([(6.9, 8.75)], [(5.1, 6.1), (6.9, 8.35), (9.5, 10.45)]), east=([(4.55, 5.4), (6.5, 9.2)], [(4.6, 5.4), (6.5, 9.2), (10.25, 11.0)]))),
    542: dict(name="Nawayef Homes 06", link="https://world.modon.com/abu-dhabi/hudayriyat/pdf/Nawayef%20East/Homes%20East%20Type%206%20Digital.pdf", W=11.9, D=15.0, stair=(1.6, 4.4, 6.2, 8), void=None,       # upper floor: drawn 0.7 m longer than the ground floor, pressed together by 4 % to the same depth
        g=[("y", 5.1, 0, 5.7, [(2.3, 3.3), (3.7, 4.5)]), ("x", 5.7, 0, 5.1, []), ("x", 3.5, 0, 5.1, []), ("y", 3.0, 3.5, 5.7, [(3.7, 4.5)]), ("y", 7.4, 0, 2.35, []), ("y", 7.75, 2.35, 5.2, []), ("y", 7.3, 5.2, 8.55, []), ("x", 7.85, 7.3, 10.6, []), ("y", 10.6, 7.2, 8.5, []), ("x", 5.2, 7.3, 10.9, [(9.7, 10.65)]), ("y", 9.35, 0, 5.2, [(1.35, 2.15), (3.55, 4.4)]), ("x", 2.35, 7.4, 9.35, []), ("x", 3.35, 9.35, 11.9, [(9.5, 10.35)]), ("y", 10.9, 5.0, 6.0, []), ("x", 5.6, 10.9, 11.9, [])],
        f=[("y", 5.15, 8.65, 15.0, []), ("x", 11.5, 0, 3.9, []), ("y", 2.15, 8.65, 11.5, [(9.7, 10.6)]), ("x", 8.65, 0, 11.9, [(4.05, 5.0), (5.7, 6.65), (9.35, 10.25)]), ("x", 10.7, 7.2, 11.9, []), ("y", 7.2, 6.1, 8.65, []), ("x", 6.1, 0, 4.7, []), ("x", 6.1, 7.2, 11.9, []), ("y", 3.1, 4.1, 6.1, []), ("y", 7.8, 4.1, 6.1, []), ("y", 10.8, 4.1, 6.1, []), ("x", 4.1, 0, 11.9, [(2.05, 2.95), (4.85, 5.7), (6.1, 7.0), (8.0, 8.85)]), ("y", 6.0, 0, 4.1, []), ("y", 4.2, 0, 2.7, []), ("x", 2.7, 4.2, 4.9, []), ("y", 7.75, 0, 2.7, []), ("x", 2.7, 7.05, 7.75, [])],
        doors=dict(facade=[(5.6, 6.9)], back=[(5.6, 6.7)], east=[(3.95, 4.9)]), win=dict(facade=([(1.3, 3.7)], [(.4, 3.35), (4.9, 5.8), (6.1, 7.1), (8.4, 11.4)]), back=([(.9, 3.8), (7.8, 10.7)], [(.9, 3.9), (7.6, 10.6)]), west=([(.9, 3.2), (3.95, 4.55), (6.2, 7.7), (9.75, 12.7)], [(.2, .7), (3.5, 3.95), (4.25, 4.7), (6.65, 8.1), (9.7, 10.5), (11.6, 14.0)]), east=([(1.4, 2.3), (6.2, 7.1), (9.5, 11.9)], [(.2, .7), (3.5, 3.95), (7.0, 7.9)])))}


def _thin(inner, W, D, small=6., g=.05):
    """Copied plans have no room names: a wall is thin where more than half of its length borders a closed area under 6 m2 (A)."""
    from scipy.ndimage import label
    for z in (0, F1):
        M = np.ones((int(W / g), int(D / g)), bool); L = [w for w in inner if w["z"][0] == z]
        for w in L: i = int(w["at"] / g); k = slice(max(int(w["a"] / g) - 1, 0), int(w["b"] / g) + 1); M[(slice(i - 1, i + 1), k) if w["axis"] == "y" else (k, slice(i - 1, i + 1))] = False
        n = label(M)[0]; area = np.bincount(n.ravel()) * g * g; tiny = (area < small) & (area > .5); tiny[0] = False; n = np.where(tiny[n], 1, 0)
        for w in L:
            i = int(w["at"] / g); k = slice(int(w["a"] / g), int(w["b"] / g)); a, b = (n[min(max(j, 0), n.shape[0] - 1), k] if w["axis"] == "y" else n[k, min(max(j, 0), n.shape[1] - 1)] for j in (i - 3, i + 3)); w["t"] = .10 if np.mean(a | b) > .5 else T_IN


def _copied(seed):
    c = COPIES[seed]; W, D = c["W"], c["D"]; x0, x1, sy, n = c["stair"]
    for sub in range(3000):
        rng = np.random.default_rng([2026, 12, 22, 97, seed, sub]); u = lambda a, b: round(float(rng.uniform(a, b)), 3); outer = _shell(W, D); inner = []
        for w in outer: w["doors"] = list(c["doors"].get(w["name"], [])); w["windows"] = [(a, b, z + 1., z + 2.2, "itu_glass") for z, L in zip((0., F1), c["win"][w["name"]]) for a, b in L]
        for pre, z in (("g", (0, F1)), ("f", (F1, 2 * F1))): inner += [dict(name=f"{pre}_{ax}_plan{i}", axis=ax, at=at, a=float(a), b=float(b), z=z, t=T_IN, mat="hollow_block", doors=list(d), windows=[]) for i, (ax, at, a, b, d) in enumerate(c[pre])]
        _thin(inner, W, D)
        out = _finish(rng, u, W, D, (x0, x1), sy, n, outer, inner, c["void"], dict(name=c["name"], link=c["link"]))
        if out is not None: return out
    raise RuntimeError(f"furniture does not fit into H{seed}")


if __name__ == "__main__":
    import villa as V; N = 0; vo = 0
    for s in [*range(501, 543), *range(600, 700)]:
        v = make(s); assert repr(make(s)) == repr(v); O = v["OUT"]; W, D = O["width"], O["depth"]; h = harden(dict(CUSTOM=V.CUSTOM, **v), s, V.HB_EPS); st = v["STAIRS"]; box = (*st["x"], st["y0"], st["y0"] + st["n"] * st["run"]); N += 1; vo += O["void"] is not None
        area = sum((r[1] - r[0]) * (r[3] - r[2]) for q in v["SLABS"][:-1] for r in q["rects"]); assert abs(area - W * D) < 1e-6
        for q in v["SLABS"][:-1]: r, o = q["rects"][0], q["hole"]; assert r[0] <= o[0] < o[1] <= r[1] and r[2] <= o[2] < o[3] <= r[3], (s, q)
        for w in v["WALLS"][4:]:
            assert 0 <= w["a"] < w["b"] <= (W if w["axis"] == "x" else D) and 0 < w["at"] < (D if w["axis"] == "x" else W) and all(w["a"] <= a < b <= w["b"] for a, b in w["doors"]), (s, w)
            i, j = (0, 2) if w["axis"] == "x" else (2, 0); assert not (w["a"] < box[i + 1] and w["b"] > box[i] and box[j] < w["at"] < box[j + 1]), (s, "a wall cuts the stairs", w)
        for f in v["FURNITURE"] + v["PEOPLE"]:
            b = f["box"]; assert 0 < b[0] < b[1] < W and 0 < b[2] < b[3] < D; q = O["void"]; assert not (q and b[4] >= F1 and b[0] < q[1] and b[1] > q[0] and b[2] < q[3] and b[3] > q[2]), (s, "in the void", f)
        q = O["void"]; assert not q or s in COPIES or not any(w["z"][0] == 0 and w["a"] < q[1 if w["axis"] == "x" else 3] - .01 and w["b"] > q[0 if w["axis"] == "x" else 2] + .01 and q[2 if w["axis"] == "x" else 0] < w["at"] < q[3 if w["axis"] == "x" else 1] for w in v["WALLS"][4:]), (s, "a wall under the void")
        assert all(0 <= x <= W and 0 <= y <= D for p in h["CEILINGS"] for x, y, _ in p) and h["HARD_INFO"]["outside"] is O and {w["name"] for w in h["BEHIND"]} >= {"plot_w", "plot_e", "plot_b"}; e = next(w for w in h["BEHIND"] if w["name"] == "plot_e"); assert abs(e["at"] - W - O["gap"]["east"]) < 1e-6
    print(f"villa_wide self-check ok: {N} villas, {vo} with a void")
