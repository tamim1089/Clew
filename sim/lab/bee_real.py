"""Bee: R01 and R02, two ordinary two-floor villas from public government typical drawings (MBRHE Dubai, models 2 and 3;
link in docs/debate/agents/bee/plans.csv). Own use only, the drawings are not in the project. All scans from this file are simulated.

Lengths: scaled from the drawing, with the scale set by its printed room sizes (74 px/m and 59 px/m). Read by eye, so about 0.1 m.
Assumed, not on the drawing: window heights, door heights, wall thickness (0.20 outer, 0.10 inner, as in every villa here), the
shape of the stairs (one straight flight along x), garden wall gaps, neighbours, furniture, people, block recipe (drawn as for G villas).
Left out: the 0.6 m side bays beside the R01 stair, porch roofs, the outside spiral stair of R02, fittings.

Run a scan (same arguments as sim/lab/neon_hood_test.py, shared files are patched in memory only):
    python3 -u sim/lab/bee_real.py scan R01 west 1.0 40 d100_noext_fb40 no_ext_bound
    ROWS="2.3,2.8" NEON_RAYS=8000000 python3 -u sim/lab/bee_real.py far R01 west 20 far20_pole   (claude_far_card.py on R01, 20 m outside the garden wall)
    python sim/lab/bee_real.py check          load test, furniture count, walls behind walls, plots"""
import sys, os, types, inspect, importlib.abc, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); SIM = os.path.dirname(HERE)
sys.path[:0] = [SIM, HERE]
import numpy as np
import villa_real as VR

F1 = 3.5


def _walls(W, D, outer, ground, upper):
    """outer: name, axis, at, a, b, ground doors, windows (s0, s1, floor, small). ground/upper: axis, at, a, b, doors."""
    def win(L):
        return [(s0, s1, round(f * F1 + (1.6 if small else 1.0), 2), round(f * F1 + 2.2, 2), "itu_glass") for s0, s1, f, small in L]
    out = [dict(name=n, axis=ax, at=at, a=a, b=b, z=(0, 7), t=0.20, mat="hollow_block", doors=d, windows=win(w), outer=True) for n, ax, at, a, b, d, w in outer]
    for pre, z, L in (("g", (0, F1), ground), ("f", (F1, 2 * F1), upper)):
        out += [dict(name=f"{pre}_{ax}_{k}", axis=ax, at=at, a=a, b=b, z=z, t=0.10, mat="hollow_block", doors=d, windows=[]) for k, (ax, at, a, b, d) in enumerate(L)]
    return out


# R01: MBRHE model 2. Printed: majlis 3.80x5.40, living 6.00x3.60, kitchen 3.60x3.60, maid 2.20x2.10, terrace 4.20x6.60.
R01 = dict(W=10.12, D=12.22,
    outer=[  # the first four must be facade, back, west, east
        ("facade", "x", 0.0, 0.0, 4.01, [], [(2.41, 3.61, 0, 0), (2.42, 3.61, 1, 0)]),
        ("back", "x", 12.22, 4.01, 10.12, [], [(5.01, 6.81, 0, 0), (5.03, 6.82, 1, 0)]),
        ("west", "y", 0.0, 0.0, 7.01, [], [(0.81, 4.80, 0, 0), (5.80, 6.41, 0, 1), (5.80, 6.40, 1, 1)]),
        ("east", "y", 10.12, 1.81, 12.22, [(7.23, 8.16), (9.30, 10.20)], [(2.70, 4.50, 0, 0), (5.85, 6.90, 0, 1), (10.77, 11.40, 0, 1), (10.82, 11.40, 1, 1), (3.91, 4.50, 1, 1), (5.71, 8.31, 1, 0)]),
        ("facade2", "x", 1.81, 4.01, 10.12, [(4.23, 5.31)], [(5.82, 7.34, 0, 0), (5.82, 7.61, 1, 0)]),
        ("step_front", "y", 4.01, 0.0, 1.81, [(0.43, 1.41)], []),
        ("terrace_side", "x", 7.01, 0.0, 4.01, [], []),
        ("step_back", "y", 4.01, 7.01, 12.22, [(7.12, 8.20)], [(7.07, 8.20, 1, 0)]),
    ],
    ground=[("y", 4.01, 1.81, 7.01, [(5.81, 6.81)]),                       # living and majlis | stair hall
            ("x", 5.58, 0.0, 4.01, [(2.72, 3.92)]),                        # majlis | wash
            ("y", 1.66, 5.58, 7.01, [(5.64, 6.49)]), ("y", 2.66, 5.58, 7.01, [(5.64, 6.49)]),
            ("x", 8.42, 4.01, 10.12, [(6.62, 7.62)]),                      # kitchen and maid | corridor
            ("y", 7.76, 8.42, 12.22, []),                                  # kitchen | maid
            ("x", 10.66, 7.76, 10.12, [(7.81, 8.70)]),                     # maid | maid bath
            ("x", 7.07, 5.62, 10.12, [(9.12, 10.01)]),                     # corridor | stairs and laundry
            ("x", 5.61, 4.01, 10.12, [(4.07, 5.42)]),                      # living | stairs, open to the hall
            ("y", 9.07, 5.61, 7.07, [])],                                  # stairs | laundry
    upper=[("x", 8.41, 4.01, 10.12, [(4.13, 5.20)]), ("y", 7.81, 8.41, 12.22, [(9.10, 10.11)]), ("x", 10.16, 7.81, 10.12, [(8.27, 9.17)]),
           ("x", 5.61, 4.01, 10.12, [(6.63, 7.62)]), ("y", 4.01, 1.81, 7.01, [(5.85, 6.90)]),
           ("y", 2.65, 3.90, 7.01, []), ("x", 5.26, 0.0, 2.65, [(0.85, 1.75)]), ("x", 3.95, 0.0, 2.65, [(0.85, 1.75)]),
           ("y", 7.81, 1.81, 5.61, [(2.49, 3.50)]), ("x", 3.56, 7.81, 10.12, [(8.27, 9.17)])],
    stairs=dict(x=(5.62, 9.07), y=(5.66, 7.02)), outside=[(0, 4.01, 7.01, 12.22), (4.01, 10.12, 0, 1.81)],
    rooms=[(0, 4.01, 0, 7.01), (4.01, 10.12, 1.81, 12.22)])

# R02: MBRHE model 3. Printed: majlis 4.35x4.95, living 4.50x3.90, kitchen 3.30x4.05, maid 2.85x2.30, porch 1.70x3.25, terrace 4.60x2.75.
R02 = dict(W=11.20, D=12.17,
    outer=[
        ("facade", "x", 0.0, 6.66, 11.20, [], [(7.49, 10.32, 0, 0), (8.00, 9.57, 1, 0)]),
        ("back", "x", 12.17, 4.76, 11.20, [(8.42, 9.20)], [(5.83, 7.20, 0, 0), (5.23, 5.74, 1, 1), (7.90, 9.50, 1, 0)]),
        ("west", "y", 0.0, 2.19, 8.93, [], []),
        ("east", "y", 11.20, 0.0, 12.17, [(6.70, 7.56)], [(5.36, 5.95, 0, 1), (9.34, 10.10, 0, 0), (4.77, 5.37, 1, 1), (6.73, 7.33, 1, 1)]),
        ("facade2", "x", 2.19, 0.0, 4.76, [], [(2.42, 3.61, 0, 0), (2.28, 3.46, 1, 0)]),
        ("step_porch", "y", 4.76, 2.19, 3.27, [], []),
        ("porch_back", "x", 3.27, 4.76, 6.66, [(5.10, 6.30)], [(4.90, 6.25, 1, 0)]),
        ("step_majlis", "y", 6.66, 0.0, 3.27, [(1.27, 2.34)], []),
        ("terrace_side", "x", 8.93, 0.0, 4.76, [], [(0.93, 3.81, 0, 0), (1.40, 2.95, 1, 0)]),
        ("step_back", "y", 4.76, 8.93, 12.17, [], []),
    ],
    ground=[("y", 4.76, 6.55, 8.93, []), ("x", 6.58, 4.76, 6.81, []), ("y", 6.81, 6.58, 7.93, []),
            ("x", 7.93, 4.76, 8.20, [(5.50, 6.30), (7.10, 8.00)]), ("y", 8.20, 7.90, 12.17, []), ("x", 7.90, 8.20, 11.20, [(9.19, 10.12)]),
            ("x", 10.32, 8.20, 11.20, [(9.80, 10.60)]), ("y", 9.46, 10.32, 12.17, []),
            ("x", 6.64, 7.95, 11.20, []), ("y", 7.95, 5.08, 6.64, []), ("y", 9.36, 5.08, 6.64, [(5.40, 6.20)]),
            ("x", 5.08, 6.66, 11.20, [(8.25, 9.00)]), ("y", 6.66, 3.27, 5.08, []),
            ("x", 4.85, 0.0, 1.70, [(0.90, 1.60)]), ("y", 1.70, 2.19, 4.85, [])],
    upper=[("y", 6.55, 3.27, 12.17, [(5.55, 6.75)]), ("x", 4.87, 0.0, 4.76, []), ("y", 4.76, 4.87, 8.93, [(5.00, 6.05), (8.00, 8.85)]),
           ("x", 9.57, 4.76, 6.55, [(5.06, 5.82)]), ("x", 7.29, 4.76, 6.55, []), ("x", 8.59, 7.89, 11.20, []), ("x", 6.10, 7.89, 11.20, []),
           ("x", 3.56, 7.89, 11.20, []), ("y", 7.89, 3.56, 8.59, [(4.41, 5.31), (6.97, 7.80)]), ("y", 9.34, 3.56, 8.59, [(4.48, 5.35), (6.80, 7.65)]),
           ("x", 5.55, 6.55, 7.89, [(6.75, 7.80)]), ("x", 6.75, 6.55, 7.89, [(6.75, 7.80)])],
    stairs=dict(x=(1.75, 4.70), y=(2.30, 4.75)), outside=[(0, 4.76, 8.93, 12.17), (0, 4.76, 0, 2.19), (4.76, 6.66, 0, 3.27)],
    rooms=[(0, 4.76, 2.19, 8.93), (4.76, 6.66, 3.27, 12.17), (6.66, 11.20, 0, 12.17)])
PLANS = {1: R01, 2: R02}


def _furnisher(P):
    """villa_real._furnish, the same rule, for a house of this width; the ground outside the walls is blocked like the stairs."""
    st = P["stairs"]; blocked = [(*st["x"], *st["y"])] + P["outside"]
    src = inspect.getsource(VR._furnish)
    for old, new in (("placed = {0: [stairs], 1: [stairs]}", "placed = {0: [stairs] + BLOCKED, 1: [stairs] + BLOCKED}"),
                     ("stairs = (stair[0], stair[1], 0.0, ST_Y1 + 0.1)", "stairs = BLOCKED[0]")):
        assert old in src, old; src = src.replace(old, new)
    ns = dict(VR.__dict__, W=P["W"], BLOCKED=blocked); exec(src, ns); return ns["_furnish"]


def make(n):
    P = PLANS[n]; W, D = P["W"], P["D"]; seed = 1100 + n; furnish = _furnisher(P); st = P["stairs"]
    for sub in range(3000):
        rng = np.random.default_rng([2026, 12, 22, 99, seed, sub]); u = lambda a, b: round(float(rng.uniform(a, b)), 3)
        gaps = {s: round(float(rng.triangular(*VR.GAP)), 2) for s in ("front",) + VR.SIDES}
        walls = _walls(W, D, P["outer"], P["ground"], P["upper"])
        f = furnish(rng, u, D, st["x"], walls[:len(P["outer"])], walls[len(P["outer"]):])
        if f is None: continue
        furniture, people, shoes = f
        near = {}
        for s in VR.SIDES:                                              # as villa_real._draw
            if rng.random() < VR.HOUSE_SHARE:
                L = W if s == "back" else D; ln = u(10.0, 20.0); a = u(L / 2 - ln / 2 - 4.0, L / 2 - ln / 2 + 4.0)
                near[s] = dict(d=round(gaps[s] + float(rng.triangular(*VR.GAP)), 2), a=a, b=round(a + ln, 3), h=7.0)
        units = [(s, u(0.5, (W if s == "back" else D) - 1.5)) for s in VR.SIDES if rng.random() < 0.3]
        dist = round(min(1.8, min(gaps.values()) - 0.25), 3)
        out = dict(gap=gaps, dist=dist, depth=D, width=W, neighbours=near, units=units, rooms=P["rooms"], stair_y=st["y"], draw=sub,
                   windows={w["name"]: [list(q[:4]) for q in w["windows"]] for w in walls if w.get("outer")},
                   doors={w["name"]: [list(q) for q in w["doors"]] for w in walls if w.get("outer")})
        roof = [dict(name=f"roof{k}", z=7.0, rects=[r], hole=None) for k, r in enumerate(P["rooms"])]
        return dict(WALLS=walls, FURNITURE=furniture, PEOPLE=people, SHOES=shoes,
                    STAIRS=dict(x=st["x"], y=st["y"], along="x", y0=st["y"][0], n=14, run=round((st["x"][1] - st["x"][0]) / 14, 4), rise=0.25),
                    SLABS=[dict(name="slab1", z=3.5, rects=[(0, W, 0, D)], hole=(*st["x"], *st["y"]))] + roof,
                    COLUMNS=sorted({(round(a, 2), round(w["at"], 2)) for w in walls if w.get("outer") and w["axis"] == "x" for a in (w["a"], w["b"])}),
                    OUT=out, GAPS=gaps, DIST=dist, BOUNDARY_Y=-gaps["front"],
                    BOUNDARY=dict(name="boundary", axis="x", at=-gaps["front"], a=-gaps["west"], b=round(W + gaps["east"], 3), z=(0, 2.5), t=0.20, mat="hollow_block", doors=[], windows=[]))
    raise RuntimeError(f"furniture does not fit in R{n:02d}")


# ---- shared scripts assume a 15 m house; the changes below are made in memory, each one must still match ----
WIDTH = '(V_OUT["width"] if V_OUT else 15.0)'
PATCH = {
    "villa": [('if _os.environ.get("VILLA", "")[:1] == "G":', 'if _os.environ.get("VILLA", "")[:1] == "R":\n    import bee_real as _r\n    globals().update(_r.make(int(_os.environ["VILLA"][1:])))\nif _os.environ.get("VILLA", "")[:1] == "G":'),
              ('int(_n[1:]) if _n[:1] in ("G", "H") else', '1100 + int(_n[1:]) if _n[:1] == "R" else int(_n[1:]) if _n[:1] in ("G", "H") else')],
    "villa_hard": [("W, F1 = 15.0, 3.5", 'W, F1 = (v["OUT"]["width"] if v.get("OUT") else 15.0), 3.5'),
                   ('outer = w["name"] in ("facade", "back", "west", "east")', 'outer = w.get("outer") or w["name"] in ("facade", "back", "west", "east")'),
                   ('for c in long]', 'for c in long if max(w["a"], c - 0.15) < min(w["b"], c + 0.15)]'),
                   ('w = walls[int(r.integers(4, len(walls)))]', 'inner = [q for q in walls if q["grp"] == "in"]; w = inner[int(r.integers(len(inner)))]'),
                   ('u(0.5, 4.0); x1', '(u(5.0, 6.0) if W < 15 else u(0.5, 4.0)); x1'),
                   ('x, y = u(0.5, W - 1.5), u(2.0, D - 1.0)', 'x, y = u(5.0 if W < 15 else 0.5, W - 1.5), u(3.5 if W < 15 else 2.0, D - 1.0)'),
                   ('    base = sigma_for(block, hb_eps, 0.20)', '''    if v.get("OUT") and "rooms" in v["OUT"] and ceilings:          # R villas: ceilings only over the house, not over the terrace
        (hx0, hx1), (hy0, hy1) = st["x"], st["y"]; cut = lambda a, b, c, e: [q for q in ((a, min(b, hx0), c, e), (max(a, hx1), b, c, e), (max(a, hx0), min(b, hx1), c, min(e, hy0)), (max(a, hx0), min(b, hx1), max(c, hy1), e)) if q[1] - q[0] > 0.05 and q[3] - q[2] > 0.05]
        ceilings = [[(a, c, z), (b, c, z), (b, e, z), (a, e, z)] for z in sorted({q[0][2] for q in ceilings}) for room in v["OUT"]["rooms"] for a, b, c, e in cut(*room)]
    base = sigma_for(block, hb_eps, 0.20)''')],
    "walk_hollow": [('stq += box_quads(st["x"][0], st["x"][1], y0, y0 + st["run"], i * st["rise"], (i + 1) * st["rise"])',
                     'x0 = st["x"][0] + i * st["run"]\n        stq += box_quads(x0, x0 + st["run"], *st["y"], i * st["rise"], (i + 1) * st["rise"]) if st.get("along") == "x" else box_quads(st["x"][0], st["x"][1], y0, y0 + st["run"], i * st["rise"], (i + 1) * st["rise"])')],
    "around_hollow": [("W = 15.0; DIST = V.DIST", 'W = V.OUT["width"] if V.OUT else 15.0; DIST = V.DIST')],
}
MAIN = [("W_HOUSE = 15.0", 'W_HOUSE = V.OUT["width"] if V.OUT else 15.0'), ("(15.0, DEPTH) if side", "(W_HOUSE, DEPTH) if side"), ("else (DEPTH, 15.0)", "else (DEPTH, W_HOUSE)")]


def _patched(name, pairs):
    path = os.path.join(SIM if os.path.exists(os.path.join(SIM, name + ".py")) else HERE, name + ".py"); src = open(path).read()
    for old, new in pairs:
        assert src.count(old) == 1, f"{name}: '{old}' found {src.count(old)} times"; src = src.replace(old, new)
    return path, src


class _Loader(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, path=None, target=None):
        if name not in PATCH: return None
        spec = importlib.util.spec_from_loader(name, self, origin=_patched(name, PATCH[name])[0]); spec.has_location = True; return spec

    def create_module(self, spec): return None

    def exec_module(self, m):
        path, src = _patched(m.__name__, PATCH[m.__name__]); m.__file__ = path; exec(compile(src, path, "exec"), m.__dict__)


def install():
    sys.modules.setdefault("bee_real", sys.modules[__name__]); sys.meta_path.insert(0, _Loader())


if __name__ == "__main__":
    install()
    if sys.argv[1] == "scan":
        path, src = _patched("neon_hood_test", MAIN); sys.argv = [path] + sys.argv[2:]
        exec(compile(src, path, "exec"), dict(__name__="__main__", __file__=path))
    elif sys.argv[1] == "far":          # ROWS="2.3,2.8" NEON_RAYS=8000000 ... bee_real.py far R01 west 20 far20_pole
        path, src = _patched("claude_far_card", []); a = 's = open(os.path.join(HERE, "neon_hood_test.py")).read()'
        assert src.count(a) == 1; src = src.replace(a, "s = WIDE_SCAN"); sys.argv = [path] + sys.argv[2:]
        exec(compile(src, path, "exec"), dict(__name__="__main__", __file__=path, WIDE_SCAN=_patched("neon_hood_test", MAIN)[1]))
    else:
        import bee_real_check
