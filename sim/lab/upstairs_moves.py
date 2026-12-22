"""Hawk (folder: upstairs): what one move from 20 m outside the garden wall can reach, G501 to G505.
CALCULATED from the plans: straight lines and one loss per thing crossed. Nothing traced, nothing measured.

  python3 sim/lab/upstairs_moves.py walls G502      # wall metres by side and antenna height
  python3 sim/lab/upstairs_moves.py all             # every villa, walls, doors, people, ranking -> docs/debate/agents/upstairs/moves.json

Losses are each villa's own (sim/villa_hard.py), one way at straight angle: block 0.2 m (outer, garden), half of it for 0.1 m inner walls,
coated window glass 23 to 35 dB, concrete slab, beam and column 26 to 42 dB, wooden door leaf 2 to 5 dB, metal 40 dB.
The garden wall is passed over its top (ITU-R P.526 knife edge) or through it, whichever costs less. A wall answers only straight back,
so a wall counts as seen only from the side it runs along, at the antenna's own height ("first": no other inner wall in front)."""
import os, sys, json, importlib
import numpy as np
from scipy import ndimage

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STAND, SIDES, OUTER = 20.0, ("front", "back", "west", "east"), ("facade", "back", "west", "east")


def load(v):
    os.environ.update(VILLA=v, HARD="1"); os.environ.pop("SIDE", None); os.environ.pop("DIST_M", None)
    import villa as V
    importlib.reload(V)
    return V


class House:
    def __init__(self, name):
        V = load(name); self.V, self.name = V, name
        self.W = 15.0; self.D = float(next(w["at"] for w in V.WALLS if w["name"] == "back"))
        I = V.HARD_INFO
        self.L = dict(out=I["block_db"] + I["damp_db"], inner=I["block_db"] / 2, glass=I["glass_db"], conc=I["concrete_db"],
                      door=I["door_db"], bnd=I["block_db"] + I["damp_db"], metal=40.0, wood=3.0)
        self.gap, self.bh = V.GAPS, float(V.BOUNDARY_H)

    def radar(self, side, s, h):
        g = self.gap
        return {"front": (s, -(g["front"] + STAND), h), "back": (s, self.D + g["back"] + STAND, h),
                "west": (-(g["west"] + STAND), s, h), "east": (self.W + g["east"] + STAND, s, h)}[side]

    def length(self, side):
        return self.W if side in ("front", "back") else self.D


def plane(P0, P1, axis, at):
    """Where each segment P0 to P1 crosses the plane coord[axis] = at: mask, point, share of the way, cosine to the normal."""
    d = P1 - P0; n = np.where(np.abs(d[:, axis]) < 1e-9, 1e-9, d[:, axis]); t = (at - P0[:, axis]) / n
    hit = (t > 1e-4) & (t < 1 - 1e-4) & (np.abs(d[:, axis]) > 1e-9)
    Q = P0 + t[:, None] * d
    cos = np.clip(np.abs(d[:, axis]) / np.linalg.norm(d, axis=1), 0.3, 1.0)
    return hit, Q, t, cos


def boxhit(P0, P1, box):
    x0, x1, y0, y1, z0, z1 = box; lo, hi = np.array([x0, y0, z0]), np.array([x1, y1, z1]); d = P1 - P0
    with np.errstate(divide="ignore", invalid="ignore"):
        a, b = (lo - P0) / d, (hi - P0) / d
    para = np.abs(d) < 1e-9
    inside = (P0 >= lo) & (P0 <= hi)
    near = np.where(para, np.where(inside, -np.inf, np.inf), np.minimum(a, b)).max(1)
    far = np.where(para, np.where(inside, np.inf, -np.inf), np.maximum(a, b)).min(1)
    return (near < far) & (far > 1e-4) & (near < 1 - 1e-3)


def losses(H, P0, P1, lam):
    """One-way loss (dB) of every segment, by cause; and how many inner walls it goes through."""
    V, L, n = H.V, H.L, len(P0)
    out = {k: np.zeros(n) for k in ("garden", "outer", "inner", "door", "slab", "thing")}
    walls_in = np.zeros(n, int); hard = np.zeros(n, bool)      # hard: a window, beam, column or metal is in the way
    for w in V.WALLS:
        ax = 1 if w["axis"] == "x" else 0; al = 1 - ax
        hit, Q, t, cos = plane(P0, P1, ax, w["at"])
        if not hit.any():
            continue
        s, z = Q[:, al], Q[:, 2]
        piece = np.zeros(n, bool)
        for s0, s1, z0, z1 in V.wall_pieces(w):
            piece |= (s >= s0) & (s <= s1) & (z >= z0) & (z <= z1)
        piece &= hit
        if w["name"] in OUTER:
            rc = np.zeros(n, bool)
            for a, b in w.get("rc_s", []):
                rc |= (s >= a) & (s <= b)
            for a, b in w.get("rc_z", []):
                rc |= (z >= a) & (z <= b)
            win = np.zeros(n, bool)
            for s0, s1, z0, z1, _ in w.get("windows", []):
                win |= hit & (s >= s0) & (s <= s1) & (z >= z0) & (z <= z1)
            out["outer"] += np.where(piece, np.where(rc, L["conc"], L["out"]), 0) / cos
            out["outer"] += np.where(win, L["glass"], 0) / cos
            hard |= (piece & rc) | win
        else:
            out["inner"] += np.where(piece, L["inner"], 0) / cos
            walls_in += piece.astype(int)
    D = H.D
    for slab in V.SLABS:
        hit, Q, t, cos = plane(P0, P1, 2, slab["z"])
        x, y = Q[:, 0], Q[:, 1]; in_house = hit & (x >= 0) & (x <= H.W) & (y >= 0) & (y <= D)
        if slab.get("hole"):
            a, b, c, e = slab["hole"]; in_house &= ~((x >= a) & (x <= b) & (y >= c) & (y <= e))
        out["slab"] += np.where(in_house, L["conc"], 0) / np.maximum(np.abs((P1 - P0)[:, 2]) / np.linalg.norm(P1 - P0, axis=1), 0.3)
        hard |= in_house
    for f in V.FURNITURE:
        if f["cls"] in ("gate", "car"):
            continue
        metal = f["mat"] == "itu_metal"
        db = L["metal"] if metal else L["door"] if f["cls"] == "door" else L["wood"] if f["mat"] in ("itu_wood", "itu_chipboard") else 0
        if not db:
            continue
        hb = boxhit(P0, P1, f["box"])
        out["door" if f["cls"] == "door" else "thing"] += np.where(hb, db, 0)
        hard |= hb & metal
    # garden walls: front one carries the gates; the other three are plot_* walls
    g = H.gap
    garden = [("front", 1, -g["front"], (-g["west"], H.W + g["east"])), ("back", 1, D + g["back"], (-g["west"], H.W + g["east"])),
              ("west", 0, -g["west"], (-g["front"], D + g["back"])), ("east", 0, H.W + g["east"], (-g["front"], D + g["back"]))]
    gates = [f["box"] for f in V.FURNITURE if f["cls"] == "gate"]
    for _, ax, at, (a, b) in garden:
        hit, Q, t, cos = plane(P0, P1, ax, at)
        along, z = Q[:, 1 - ax], Q[:, 2]; hit &= (along >= a) & (along <= b)
        if not hit.any():
            continue
        r = np.linalg.norm(P1 - P0, axis=1); d1 = np.maximum(t * r, .1); d2 = np.maximum((1 - t) * r, .1)
        v = (H.bh - z) * np.sqrt(2 / lam * (1 / d1 + 1 / d2))
        with np.errstate(invalid="ignore"):
            J = np.where(v > -0.78, 6.9 + 20 * np.log10(np.sqrt((v - 0.1) ** 2 + 1) + v - 0.1), 0.0)
        metal = np.zeros(n, bool)
        if ax == 1 and at < 0:
            for x0, x1, _, _, _, z1 in gates:
                metal |= (along >= x0) & (along <= x1) & (z <= z1)
        through = np.where((z < H.bh) & ~metal, L["bnd"] / cos, np.inf)
        out["garden"] += np.where(hit, np.minimum(J, through), 0)
    return out, walls_in, hard


def inner_walls(H, floor):
    z0 = 0.0 if floor == 0 else 3.5
    return [w for w in H.V.WALLS if w["name"] not in OUTER and abs(w["z"][0] - z0) < 1e-6]


def wall_points(H, floor, step=0.05):
    """Every 5 cm of every inner wall: wall index, position along it."""
    ids, s = [], []
    W = inner_walls(H, floor)
    for k, w in enumerate(W):
        for q in np.arange(w["a"] + step / 2, w["b"], step):
            ids.append(k); s.append(q)
    return W, np.array(ids), np.array(s)


def wall_view(H, floor, side, h, lam=0.094):
    """For every wall point: 0 seen with no inner wall in front, 1 with one, 2 not seen. A door gap is not a wall."""
    W, ids, s = wall_points(H, floor)
    zrel = h - (0.0 if floor == 0 else 3.5)
    axis = "y" if side in ("west", "east") else "x"
    cls = np.full(len(ids), 2)
    face = np.array([W[k]["axis"] == axis for k in ids])
    gap = np.zeros(len(ids), bool)
    for i, (k, q) in enumerate(zip(ids, s)):
        gap[i] = zrel < 2.1 and any(a <= q <= b for a, b in W[k]["doors"])
    use = face & ~gap
    if not (0 < zrel < 3.5) or not use.any():
        return cls, gap
    P1 = np.array([(W[k]["at"], q, h) if W[k]["axis"] == "y" else (q, W[k]["at"], h) for k, q in zip(ids[use], s[use])])
    along = P1[:, 1] if axis == "y" else P1[:, 0]
    P0 = np.array([H.radar(side, a, h) for a in along])
    out, walls_in, hard = losses(H, P0, P1, lam)
    garden_two_way = 2 * out["garden"]
    c = np.where((walls_in == 0) & ~hard, 0, np.where((walls_in == 1) & ~hard, 1, 2))
    c[garden_two_way > 40] = 2
    cls[use] = c
    return cls, gap


def doors(H, floor, side, h):
    """Doors in reach: the wall on both sides of the gap (0.3 m each) is seen first, at a height below the door top."""
    zrel = h - (0.0 if floor == 0 else 3.5)
    if not (0.1 < zrel < 2.1):
        return set()
    W, ids, s = wall_points(H, floor); cls, gap = wall_view(H, floor, side, h)
    got = set()
    for k, w in enumerate(W):
        for j, (a, b) in enumerate(w["doors"]):
            left = (ids == k) & (s >= a - 0.3) & (s < a); right = (ids == k) & (s > b) & (s <= b + 0.3)
            sides_ok = [(cls[m] == 0).mean() > 0.5 for m in (left, right) if m.any()]
            if sides_ok and all(sides_ok):
                got.add((floor, w["name"], j))
    return got


def rooms(H, floor, cell=0.1):
    """Rooms of one floor: flood fill of the plan with every door closed."""
    z = 1.3 if floor == 0 else 4.8
    nx, ny = int(round(H.W / cell)) + 1, int(round(H.D / cell)) + 1
    g = np.ones((nx, ny), bool)
    for w in H.V.WALLS:
        if not (w["z"][0] <= z <= w["z"][1]):
            continue
        i0, i1 = int(round(w["a"] / cell)), int(round(w["b"] / cell)); k = int(round(w["at"] / cell))
        if w["axis"] == "x":
            g[max(i0, 0):i1 + 1, max(k - 0, 0):k + 1] = False
        else:
            g[max(k - 0, 0):k + 1, max(i0, 0):i1 + 1] = False
    lab, n = ndimage.label(g)
    keep = [r for r in range(1, n + 1) if (lab == r).sum() * cell * cell > 1.5]
    return lab, keep


def people_points(H, floor, step=0.3):
    lab, keep = rooms(H, floor)
    inside = ndimage.binary_erosion(lab > 0, iterations=2)
    pts, rid = [], []
    for x in np.arange(0.3, H.W - 0.2, step):
        for y in np.arange(0.3, H.D - 0.2, step):
            i, j = int(round(x / 0.1)), int(round(y / 0.1))
            if inside[i, j] and lab[i, j] in keep:
                pts.append((x, y)); rid.append(lab[i, j])
    return np.array(pts), np.array(rid), keep


POSTURE = dict(standing=(1.3, 0.0), sitting=(0.9, 18.0), lying=(0.6, 22.0))   # chest height, echo under a standing person's (dB, Wolf's medians)


def margin(H, side, s, h, floor, pts, chest, lam=0.125):
    """dB over the 15 dB needed, for a still person at each point: 25 mW at 2.4 GHz, 120 s (claude_far_sums: 63 dB at 5 m behind one 25 dB wall)."""
    z = chest + (0.0 if floor == 0 else 3.5)
    P1 = np.column_stack([pts, np.full(len(pts), z)])
    P0 = np.tile(np.array(H.radar(side, s, h), float), (len(pts), 1))
    out, _, _ = losses(H, P0, P1, lam)
    total = sum(out.values())
    R = np.linalg.norm(P1 - P0, axis=1)
    return 63 - 40 * np.log10(R / 27.1) - (2 * total - 25) - 15


if __name__ == "__main__":
    if sys.argv[1] == "walls":
        H = House(sys.argv[2])
        print(H.name, "D", H.D, "gaps", H.gap, "garden wall", H.bh, "losses", {k: round(v, 1) for k, v in H.L.items()})
        for floor, hs in ((0, (1.2, 1.5, 2.3, 2.8)), (1, (4.0, 4.3, 4.5, 6.0))):
            W, ids, s = wall_points(H, floor)
            for side in SIDES:
                axis = "y" if side in ("west", "east") else "x"
                for h in hs:
                    cls, gap = wall_view(H, floor, side, h)
                    per = " ".join(f"{W[k]['name']}:{((cls == 0) & (ids == k)).sum() * .05:.1f}/{((ids == k) & ~gap).sum() * .05:.1f}" for k in range(len(W)) if W[k]["axis"] == axis)
                    print(f"  floor {floor} {side:5s} {h} m  first {(cls == 0).sum() * .05:5.1f} m, behind one {(cls == 1).sum() * .05:4.1f} m | {per}")


# ---- every move on one villa, then the ranking over villas -------------------------------------------------------------
WALL_H, PEOPLE_H, FRAC = (1.3, 2.8, 4.2, 6.1), (2.8, 5.0, 7.0, 9.0), (1 / 6, 0.5, 5 / 6)
SCRATCH = "/tmp/claude-1000/s/314614984985/scratchpad/moves"


def villa(name):
    H = House(name); os.makedirs(SCRATCH, exist_ok=True); d = {}
    nw = [len(wall_points(H, f)[1]) for f in (0, 1)]
    for side in SIDES:
        for h in WALL_H:
            floor = 0 if h < 3.5 else 1
            cls, _ = wall_view(H, floor, side, h)
            v = np.zeros(sum(nw), bool); v[(0 if floor == 0 else nw[0]) + np.flatnonzero(cls == 0)] = True
            d[f"w_{side}_{h}"] = v
            dr = doors(H, floor, side, h) if h in (1.3, 4.2) else set()
            d[f"d_{side}_{h}"] = np.array(sorted(f"{f}|{n}|{j}" for f, n, j in dr), dtype="U40")
    d["ndoor"] = sum(len(w["doors"]) for f in (0, 1) for w in inner_walls(H, f))
    beds = [f["box"] for f in H.V.FURNITURE if f["cls"] == "bed"]
    for floor in (0, 1):
        pts, rid, keep = people_points(H, floor)
        d[f"rid_{floor}"] = rid
        bf = [((b[0] + b[1]) / 2, (b[2] + b[3]) / 2) for b in beds if (b[4] >= 3.4) == (floor == 1)]
        for side in SIDES:
            for k, fr in enumerate(FRAC):
                s = fr * H.length(side)
                for h in PEOPLE_H:
                    for p, (chest, pen) in POSTURE.items():
                        m = margin(H, side, s, h, floor, pts, chest) - pen
                        d[f"p_{side}_{k}_{h}_{floor}_{p}"] = m >= 0
                    if bf:
                        d[f"b_{side}_{k}_{h}_{floor}"] = margin(H, side, s, h, floor, np.array(bf), 0.6) - POSTURE["lying"][1] >= 0
        d[f"nbed_{floor}"] = len(bf)
    d["D"] = H.D
    np.savez(f"{SCRATCH}/{name}.npz", **d)
    print(name, "wall points", nw, "doors", int(d["ndoor"]), "beds", [int(d["nbed_0"]), int(d["nbed_1"])])


if __name__ == "__main__" and sys.argv[1] == "villa":
    villa(sys.argv[2])
