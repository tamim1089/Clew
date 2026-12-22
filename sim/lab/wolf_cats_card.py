"""Wolf: a cat on a bed or a sofa, heard by the frozen people rule. Simulated. Uses Bat's bat_movers_card.py (same echo, same rule, same run loop); only the points and the things are replaced.
Card:   bash wolf_cats_card.sh <input folder> [work folder]        Laptop: python sim/lab/wolf_cats_card.py dry | score <folder that holds out_G503 and out_G504>
Ground floor of G503 and G504 (never used for people). Places: bed_down (top 0.5 m), sofa_long, sofa_side (solid boxes to 0.8 m in the model, so a cat on a sofa sits at 0.87 m).
Cat: -17 to -13 dBsm (3 to 6 kg, guess), breathing 2 mm at 0.15 to 0.6 Hz (as Bat's sleeping cat), still. Adult lying on the same furniture: Bat's on_bed pose.
PREDICTION (written 2026-12-22 22:50, before any run): cat on furniture called 'person' in 15 % of runs (5 to 35 %); cat on the floor 3 %; adult lying on furniture found as 'person' in 35 %, and 1 in 10 of the heard adults is 'low'.
KILL LINES: C1 cat on a bed or sofa called 'person' in more than 5 % of runs -> the word 'person' from height is dropped: show 'person or pet'.
C2 adult on a bed or sofa: more than 1 in 10 of those heard are called 'low' -> 'low' may not be read as pet. Under 30 cat-on-furniture runs: no verdict."""
import os, sys, json, types, numpy as np, bat_movers_card as B
VILLAS = ("G503", "G504"); PLACES = ("bed_down", "sofa_long", "sofa_side")
def points(PP):
    """13 named points (house coordinates, m): two cat spots on each piece of furniture, one adult spot on it, one cat on the floor beside it."""
    V = PP.V; D = PP.D; F = {f["name"]: f["box"] for f in V.FURNITURE if f["box"][4] < 1}; pts = {}
    def free(x, y):
        if not (.3 < x < 14.7 and .3 < y < D - .3): return False
        if any(b[0] - .15 < x < b[1] + .15 and b[2] - .15 < y < b[3] + .15 and b[4] < 1.8 for b in F.values()): return False
        return not any(w["z"][0] < 1 < w["z"][1] and abs((y if w["axis"] == "x" else x) - w["at"]) < .25 and w["a"] - .25 < (x if w["axis"] == "x" else y) < w["b"] + .25 for w in V.WALLS)
    for i, name in enumerate(PLACES):
        x0, x1, y0, y1, z0, z1 = F[name]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; lx = x1 - x0 >= y1 - y0; L = (x1 - x0) if lx else (y1 - y0)
        for j, s in enumerate((-.25, .25)): pts[f"catf{i}{j}"] = (cx + s * L * lx, cy + s * L * (not lx), z1 + .07)
        pts[f"s{i}_60"] = (cx, cy, z1 + .12)
        side = [(cx, y1 + .4), (cx, y0 - .4), (x1 + .4, cy), (x0 - .4, cy), (cx, y1 + .8), (cx, y0 - .8), (x1 + .8, cy), (x0 - .8, cy)]
        x, y = next(q for q in side if free(*q)); pts[f"catl{i}"] = (x, y, .2)
    pts["s3_60"] = pts["s0_60"]; return pts
def cat(kind, r, pts):
    p = int(r.integers(3)); name = f"catl{p}" if kind == "cat_floor" else f"catf{p}{int(r.integers(2))}"; db = r.uniform(-17, -13); S = 240
    q = np.interp(np.linspace(0, B.t[-1], S), B.t, B.breathing(r, .002, r.uniform(.15, .6))); return [B.part(name, B.vec(), db, B.time_weights(S), q, (0, -1, 0))]
KINDS = ("cat_furn", "cat_furn2", "cat_floor")
B.points, B.mover, B.MOVERKINDS = points, cat, KINDS; B.POSES = dict(on_bed=B.POSES["on_bed"])
def where(kind, draw, pts):
    """The cat's spot of one run, drawn again from its seed (as B.run makes it)."""
    code = [*KINDS, "on_bed"].index(kind); r = np.random.default_rng(7000 + code * 101 + draw); return pts[cat(kind, r, pts)[0]["point"][0]]
def score(D):
    T = {"cat on furniture": [0, 0, 0], "cat on floor": [0, 0, 0], "adult on furniture": [0, 0, 0]}
    for v in VILLAS:
        f = f"{D}/out_{v}/marks.jsonl"
        if not os.path.exists(f): print("missing", f); continue
        Z = np.load(f"{D}/movers_{v}/points.npz"); pts = {str(k): z for k, z in zip(Z["names"], Z["xyz"])}
        for row in map(json.loads, open(f)):
            k = row["thing"]; key = "adult on furniture" if k == "on_bed" else "cat on floor" if k == "cat_floor" else "cat on furniture"; at = np.array(row["truth"] if k == "on_bed" else where(k, row["draw"], pts)[:2])
            near = {m["kind"] for m in row["marks"] if np.hypot(m["x"] - at[0], m["y"] - at[1]) <= 1}; T[key][0 if "person" in near else 1 if "low" in near else 2] += 1
    print("SIMULATED. G503 and G504, ground floor, 32 places x 120 s, 1.0 m, frozen people rule.\n\n| what was there | runs | called person | called low | not heard |\n|---|---|---|---|---|")
    for k, (p, l, o) in T.items(): print(f"| {k} | {p + l + o} | {p} | {l} | {o} |")
    p, l, o = T["cat on furniture"]; a, b, _ = T["adult on furniture"]
    if p + l + o < 30: print("\nNO VERDICT: under 30 cat-on-furniture runs")
    else: print(f"\nC1 {'CROSSED' if p / (p + l + o) > .05 else 'not crossed'}: cat on furniture called person {p}/{p + l + o}\nC2 {'CROSSED' if b > .1 * (a + b) else 'not crossed'}: adults on furniture called low {b} of {a + b} heard")
def dry(tree):
    """laptop: points exist and are clear of furniture on the tree the card uses; every thing gives an echo through a stand-in path; the trace hook lines are there; the scorer redraws each cat spot."""
    sys.path[:0] = [f"{tree}/sim", f"{tree}/sim/lab"]; import importlib
    for v in VILLAS:
        os.environ.update(VILLA=v, HARD="1", NOPEOPLE="1"); import villa as V; importlib.reload(V)
        D = float(next(w["at"] for w in V.WALLS if w["name"] == "back")); pts = points(types.SimpleNamespace(V=V, D=D)); assert len(pts) <= 16
        boxes = [f["box"] for f in V.FURNITURE]; inside = [k for k, (x, y, z) in pts.items() if any(b[0] < x < b[1] and b[2] < y < b[3] and b[4] < z < b[5] for b in boxes)]
        print(v, len(pts), "points, heights", sorted({round(float(p[2]), 2) for p in pts.values()}), "inside furniture:", inside)
        P = {k: np.array([p]) for k, p in pts.items()}; xy = {k: p[0, :2] for k, p in P.items()}; F = np.linspace(1.6e9, 4.8e9, 11); Bm = B.patterns()
        link = lambda name, j: (np.array([1e-3 + 0j]), np.array([1e-8 + 0j]), np.ones((1, len(F)), complex), np.array([[0., -1., 0.]]))
        for k in KINDS + ("on_bed",):
            for d in range(4):
                r = np.random.default_rng(1 + d); parts = B.person(k, r, P, d, [(3.5, 1.5)])[0] if k == "on_bed" else cat(k, r, P)
                y = B.echo(np, F, parts, link, Bm, np.array([0., -1.]), [(3, 4)], xy); assert np.isfinite(y).all() and np.abs(y).max() > 0, (k, d)
        for k in KINDS: assert where(k, 5, pts)[2] == (.2 if k == "cat_floor" else where(k, 5, pts)[2])
    src = open(f"{tree}/sim/lab/people_v4_paths.py").read()
    for old in ('P = few(spots(FL)); os.environ["VILLA"]', 'B = [(x, y, z + FL * F1, "p") for z in (1.2, 0.2) for x, y in P]'): assert src.count(old) == 1, old
    print("DRY PASS")
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "dry": dry(os.path.abspath(sys.argv[2]))
    elif mode == "score": score(sys.argv[2])
    else: dict(trace=B.trace, run=B.run)[mode]()
