"""Beaver: join wall and door pieces from several sides into one house, without inventing one. No plan is read.

  python sim/lab/beaver_join.py join PIECES.json [OUT.json]   the far pieces
  python sim/lab/beaver_join.py test                          damage the true walls of G501 to G505, and the empty house (SIMULATED)
  python sim/lab/beaver_join.py dump G503                     true walls of one villa (own process: the house import is cached)

PIECES.json = {"W":15.0, "D":10.8, "now":seconds, "pieces":[...]}. House frame: x along the front face, y into the house.
  {"k":"wall"|"door", "axis":"x"|"y", "at":, "a":, "b":, "look":"west"|"east"|"front"|"back", "t":seconds, "floor":0|1, "state": door only}
      axis "x" runs along x at y=at; axis "y" runs along y at x=at.
  {"k":"shell", ...same fields}            an outer face, measured
  {"k":"through", "from":[x,y], "to":[x,y], "walls":n}   a line through the house that crossed n walls: it only flags, never draws
  {"k":"looked", "look":side, "u0":, "u1":, "depth":how deep, "t":}   what a side has covered, for the age of every 1 m cell
  A wall or door may also be given as its side sees it: {"look":"east", "depth":d, "u0":, "u1":} (d metres behind that face).

The rules, in full. A wall is SURE when two different sides saw it (a door mark beside it counts for its side); seen from one side it is
drawn dashed and closes nothing. Heights and repeats from one side are one look: their false copies are the same. A hole of 0.55 m or less
in a sure wall is closed (no doorway is that narrow). A wider hole is bridged only when a door mark lies in it and sure wall stands on both sides. A sure wall end is
carried to a crossing sure wall at most 0.5 m. Nothing else is added: no mirroring, no squaring off, no wall because a room would need it.
A room is a region closed on all sides. One region alone (the bare shell) is no room. Everything outside rooms and walls is can't tell.

"sure" rooms use those rules. "maybe" rooms also let a two-side stretch grow through one-side stretches that reach it; they are
only listed where no sure room is, and are to be drawn differently: in the damage test about 0.4 invented rooms a house."""
import os, sys, json, subprocess, hashlib
import numpy as np

TAU_OFF, TAU_GAP, TAU_END = 0.25, 0.55, 0.50     # 0.55 m: narrower than any doorway
DOOR_GAP, AREA, STUB = (0.55, 2.2), (1.5, 80.0), 1.5
MIN_SIDES = 2


def cluster(ps):
    """pieces of one axis -> [(line position, its pieces)]"""
    out = []
    for p in sorted(ps, key=lambda p: p["at"]):
        if out and p["at"] - out[-1][0] <= TAU_OFF:
            out[-1][1].append(p)
            out[-1][0] = float(np.average([q["at"] for q in out[-1][1]], weights=[q["b"] - q["a"] + 0.01 for q in out[-1][1]]))
        else:
            out.append([float(p["at"]), [p]])
    return out


def line(ps, min_sides, confirm):
    """one wall line -> (sure segments [a, b, how, t, sides], seen-once segments, door segments)"""
    walls = [p for p in ps if p["k"] in ("wall", "shell")]; doors = [p for p in ps if p["k"] == "door"]
    cuts = sorted({v for p in walls for v in (p["a"], p["b"])})
    sure, once = [], []
    for a, b in zip(cuts, cuts[1:]):
        m = (a + b) / 2
        cov = [p for p in walls if p["a"] <= m <= p["b"]]
        if not cov:
            continue
        sides = {p.get("look", "shell") for p in cov}
        sides |= {d.get("look", "shell") for d in doors if abs(d["a"] - b) <= 0.4 or abs(d["b"] - a) <= 0.4}
        shell = any(p["k"] == "shell" for p in cov)
        seg = [a, b, "seen", max(p.get("t", 0) for p in cov), sorted(sides)]
        (sure if shell or len(sides) >= min_sides else once).append(seg)

    def merge(segs):
        out = []
        for s in segs:
            if out and s[0] - out[-1][1] <= 1e-6 and s[2] == out[-1][2]:
                out[-1][1] = s[1]; out[-1][3] = min(out[-1][3], s[3]); out[-1][4] = sorted(set(out[-1][4]) | set(s[4]))
            else:
                out.append(list(s))
        return out

    if confirm == "touch":                                       # grow a two-side stretch through one-side stretches that reach it
        grown = True
        while grown:
            grown = False
            for o in list(once):
                if any(o[0] - s[1] <= TAU_GAP and s[0] - o[1] <= TAU_GAP for s in sure):
                    once.remove(o); sure.append(o); grown = True
        sure.sort()
    sure = merge(sure)
    filled, dseg = [], []
    for s in sure:
        if filled:
            a, b = filled[-1][1], s[0]; gap = b - a
            marks = [d for d in doors if min(b, d["b"]) - max(a, d["a"]) >= 0.5 * gap]
            if 1e-6 < gap <= TAU_GAP:
                filled.append([a, b, "gap", min(filled[-1][3], s[3]), []])
            elif DOOR_GAP[0] <= gap <= DOOR_GAP[1] and marks:
                states = {d.get("state", "unknown") for d in marks}
                dseg.append(dict(a=a, b=b, state=states.pop() if len(states) == 1 else "unknown", t=max(d.get("t", 0) for d in marks),
                                 sides=sorted({d.get("look", "shell") for d in marks})))
                filled.append([a, b, "door", dseg[-1]["t"], dseg[-1]["sides"]])
        filled.append(s)
    return filled, merge(once), dseg


def extend(lines):
    """carry a sure wall end to a crossing sure wall, at most TAU_END"""
    add = []
    for ax, other in (("x", "y"), ("y", "x")):
        for L in lines[ax]:
            for s in L["sure"]:
                for end, sgn in ((s[0], -1), (s[1], +1)):
                    if any(q is not s and q[0] - 1e-6 <= end + sgn * 0.01 <= q[1] + 1e-6 for q in L["sure"]):
                        continue                                        # not a free end
                    best = None
                    for M in lines[other]:
                        step = (M["at"] - end) * sgn
                        if not 0 < step <= TAU_END or (best is not None and step >= best[0]):
                            continue
                        if any(q[0] - TAU_END <= L["at"] <= q[1] + TAU_END for q in M["sure"]):
                            best = (step, M)
                    if best:
                        M = best[1]; a, b = sorted((end, M["at"]))
                        add.append((L, [a, b, "ext", s[3], []]))
                        if not any(q[0] <= L["at"] <= q[1] for q in M["sure"]):
                            q = min(M["sure"], key=lambda q: min(abs(q[0] - L["at"]), abs(q[1] - L["at"])))
                            a, b = sorted((L["at"], q[0] if L["at"] < q[0] else q[1]))
                            add.append((M, [a, b, "ext", q[3], []]))
    for L, seg in add:
        L["sure"].append(seg)


def rooms_of(lines, W, D):
    xs = sorted({0.0, W} | {L["at"] for L in lines["y"] if 0 < L["at"] < W} | {v for L in lines["x"] for s in L["sure"] for v in s[:2] if 0 < v < W})
    ys = sorted({0.0, D} | {L["at"] for L in lines["x"] if 0 < L["at"] < D} | {v for L in lines["y"] for s in L["sure"] for v in s[:2] if 0 < v < D})
    nx, ny = len(xs) - 1, len(ys) - 1

    def wall_on(axis, at, mid):
        """the sure segment of an axis line at position `at` that covers `mid`"""
        for L in lines[axis]:
            if abs(L["at"] - at) < 1e-9:
                hit = [s for s in L["sure"] if s[0] - 1e-9 <= mid <= s[1] + 1e-9]
                if hit:
                    return sorted(hit, key=lambda s: s[2] != "seen")[0]
        return None

    vx = {(i, j): wall_on("y", xs[i], (ys[j] + ys[j + 1]) / 2) for i in range(1, nx) for j in range(ny)}
    hy = {(i, j): wall_on("x", ys[j], (xs[i] + xs[i + 1]) / 2) for i in range(nx) for j in range(1, ny)}
    label = -np.ones((nx, ny), int); n = 0
    for i0 in range(nx):
        for j0 in range(ny):
            if label[i0, j0] >= 0:
                continue
            label[i0, j0] = n; stack = [(i0, j0)]
            while stack:
                i, j = stack.pop()
                for a, b, wall in ((i - 1, j, vx.get((i, j))), (i + 1, j, vx.get((i + 1, j))), (i, j - 1, hy.get((i, j))), (i, j + 1, hy.get((i, j + 1)))):
                    if 0 <= a < nx and 0 <= b < ny and wall is None and label[a, b] < 0:
                        label[a, b] = n; stack.append((a, b))
            n += 1
    inner = [dict(area=0.0, bound=0.0, seen=0.0, inner=0.0, stub=0.0, t=None, cells=[]) for _ in range(n)]
    for i in range(nx):
        for j in range(ny):
            R = inner[label[i, j]]; dx, dy = xs[i + 1] - xs[i], ys[j + 1] - ys[j]
            R["area"] += dx * dy; R["cells"].append([round(xs[i], 3), round(ys[j], 3), round(xs[i + 1], 3), round(ys[j + 1], 3)])
            for edge, length, outer in ((vx.get((i, j)), dy, i == 0), (vx.get((i + 1, j)), dy, i == nx - 1), (hy.get((i, j)), dx, j == 0), (hy.get((i, j + 1)), dx, j == ny - 1)):
                if outer:
                    R["bound"] += length; R["seen"] += length
                elif edge is not None:
                    R["bound"] += length; R["inner"] += length; R["seen"] += length if edge[2] == "seen" else 0
                    R["t"] = edge[3] if R["t"] is None else min(R["t"], edge[3])
    for (i, j), w in vx.items():                                 # a wall with the same region on both sides is a stub inside it
        if w is not None and label[i - 1, j] == label[i, j]:
            inner[label[i, j]]["stub"] += ys[j + 1] - ys[j]
    for (i, j), w in hy.items():
        if w is not None and label[i, j - 1] == label[i, j]:
            inner[label[i, j]]["stub"] += xs[i + 1] - xs[i]
    if n < 2:
        return []
    return [R for R in inner if AREA[0] <= R["area"] <= AREA[1] and R["inner"] >= 0.5 and R["stub"] <= STUB]


def one_rule(W, D, pieces, now=0, min_sides=MIN_SIDES, floor=0, confirm="interval"):
    ps = [p for p in pieces if p.get("floor", 0) == floor and p["k"] in ("wall", "door", "shell")]
    lines = {}
    for ax in ("x", "y"):
        lines[ax] = []
        for at, group in cluster([p for p in ps if p["axis"] == ax]):
            sure, once, doors = line(group, min_sides, confirm)
            shell = any(p["k"] == "shell" for p in group)
            if shell:                                            # the outer face is the edge of the grid
                at = 0.0 if at < (D if ax == "x" else W) / 2 else (D if ax == "x" else W)
            lines[ax].append(dict(at=at, sure=sure, once=once, doors=doors, shell=shell))
    extend(lines)
    rooms = rooms_of(lines, W, D)
    seg = lambda ax, at, a, b: {"from": [round(a, 3), round(at, 3)], "to": [round(b, 3), round(at, 3)]} if ax == "x" else {"from": [round(at, 3), round(a, 3)], "to": [round(at, 3), round(b, 3)]}
    out = dict(walls=[], doors=[], rooms=[])
    for ax in ("x", "y"):
        for L in lines[ax]:
            if L["shell"]:
                continue
            out["walls"] += [dict(seg(ax, L["at"], a, b), sure="sure", how=how, sides=sides, age_s=now - t) for a, b, how, t, sides in L["sure"] if how != "door"]
            out["walls"] += [dict(seg(ax, L["at"], a, b), sure="maybe", how=how, sides=sides, age_s=now - t) for a, b, how, t, sides in L["once"]]
            out["doors"] += [dict(seg(ax, L["at"], d["a"], d["b"]), state=d["state"], sure="sure", sides=d["sides"], age_s=now - d["t"]) for d in L["doors"]]
    for R in rooms:
        out["rooms"].append(dict(area=round(R["area"], 2), seen_share=round(R["seen"] / R["bound"], 2), age_s=None if R["t"] is None else now - R["t"], cells=R["cells"]))
    flags = []
    for t in (p for p in pieces if p["k"] == "through"):
        (x0, y0), (x1, y1) = t["from"], t["to"]; n = 0
        for w in out["walls"]:
            (a0, b0), (a1, b1) = w["from"], w["to"]
            r, s = (x1 - x0, y1 - y0), (a1 - a0, b1 - b0); den = r[0] * s[1] - r[1] * s[0]
            if abs(den) > 1e-9:
                u = ((a0 - x0) * s[1] - (b0 - y0) * s[0]) / den; v = ((a0 - x0) * r[1] - (b0 - y0) * r[0]) / den
                n += 0 < u < 1 and 0 <= v <= 1
        if n != t["walls"]:
            flags.append(dict(line=[t["from"], t["to"]], crossed=t["walls"], drawn=int(n), says="a wall is missing along here" if t["walls"] > n else "a drawn wall may be false"))
    out["flags"] = flags
    return out


def place(p, W, D):
    """a piece given as its side sees it -> house frame"""
    if "depth" not in p or p["k"] == "looked":
        return p
    side = p["look"]
    at = p["depth"] if side in ("west", "front") else (W if side == "east" else D) - p["depth"]
    return dict(p, axis="y" if side in ("west", "east") else "x", at=at, a=p["u0"], b=p["u1"])


def overlap(a, b):
    return sum(max(0, min(p[2], q[2]) - max(p[0], q[0])) * max(0, min(p[3], q[3]) - max(p[1], q[1])) for p in a for q in b)


def join(W, D, pieces, now=0, min_sides=MIN_SIDES, floor=0):
    pieces = [place(p, W, D) for p in pieces]
    res = one_rule(W, D, pieces, now, min_sides, floor, "interval")
    for R in res["rooms"]:
        R["sure"] = "sure"
    sure = list(res["rooms"])
    for R in one_rule(W, D, pieces, now, min_sides, floor, "touch")["rooms"]:
        if all(overlap(R["cells"], S["cells"]) < 0.1 * R["area"] for S in sure):
            res["rooms"].append(dict(R, sure="maybe"))
    boxes = []
    for p in pieces:
        if p["k"] == "looked":
            u0, u1, d, side = p["u0"], p["u1"], p["depth"], p["look"]
            box = dict(west=[0, u0, d, u1], east=[W - d, u0, W, u1], front=[u0, 0, u1, d], back=[u0, D - d, u1, D])[side]
            boxes.append(dict(box=[round(v, 2) for v in box], look=side, age_s=now - p["t"]))
    res["looked"] = boxes
    res["cell_age_s"] = [[min((b["age_s"] for b in boxes if b["box"][0] <= x + 0.5 <= b["box"][2] and b["box"][1] <= y + 0.5 <= b["box"][3]), default=None)
                          for x in range(int(np.ceil(W)))] for y in range(int(np.ceil(D)))]          # 1 m cells; null = never looked at
    return res


# ---------------------------------------------------------------- the test on true walls

def dump(villa):
    os.environ.update(VILLA=villa, HARD="1")
    here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(here), here]
    assert not (villa.startswith("G4") and len(villa) == 4), "G401 to G440 stay closed"
    import villa as V
    print(json.dumps(dict(W=float(V.OUT["width"]), D=float(V.OUT["depth"]), walls=[dict(name=w["name"], axis=w["axis"], at=float(w["at"]), a=float(w["a"]), b=float(w["b"]),
                     grp=w.get("grp"), z0=float(w["z"][0]), doors=[[float(a), float(b)] for a, b in w.get("doors", [])]) for w in V.WALLS])))


def truth(villa):
    r = subprocess.run([sys.executable, os.path.abspath(__file__), "dump", villa], capture_output=True, text=True, check=True)
    q = json.loads(r.stdout.strip().splitlines()[-1])
    q["inner"] = [w for w in q["walls"] if w["grp"] == "in" and w["z0"] <= 0.1]
    return q


def solid_parts(w):
    at = w["a"]
    for a, b in sorted(w["doors"]):
        if a > at:
            yield at, a
        at = max(at, b)
    if w["b"] > at:
        yield at, w["b"]


SEES = {"x": ("front", "back"), "y": ("west", "east")}
COPY = {"front": 1.82, "west": 2.49, "east": 2.08, "back": 3.54}      # Raven's false-copy depths behind each face, calculated


def shell(W, D):
    return [dict(k="shell", axis="x", at=0.0, a=0.0, b=W), dict(k="shell", axis="x", at=D, a=0.0, b=W),
            dict(k="shell", axis="y", at=0.0, a=0.0, b=D), dict(k="shell", axis="y", at=W, a=0.0, b=D)]


def false_pieces(W, D, rng, n_short, p_copy):
    out = []
    for side, ax, sign in (("front", "x", 1), ("back", "x", -1), ("west", "y", 1), ("east", "y", -1)):
        face, deep = (W, D) if ax == "x" else (D, W)
        for _ in range(rng.poisson(n_short)):
            d, L = rng.uniform(0.3, deep - 0.3), rng.uniform(0.5, 2.5); a = rng.uniform(0, face - L)
            out.append(dict(k="wall", axis=ax, at=d if sign > 0 else deep - d, a=a, b=a + L, look=side))
        if rng.random() < p_copy:
            d = COPY[side] + rng.normal(0, 0.05); L = 0.6 * face; a = rng.uniform(0, face - L)
            out.append(dict(k="wall", axis=ax, at=d if sign > 0 else deep - d, a=a, b=a + L, look=side))
    return out


def damaged(q, rng, keep, p_door, n_short, p_copy):
    """every side sees each 0.5 m of a true wall with chance `keep`, each doorway with chance `p_door`; depth error 6 cm"""
    out = shell(q["W"], q["D"]) + false_pieces(q["W"], q["D"], rng, n_short, p_copy)
    for w in q["inner"]:
        for look in SEES[w["axis"]]:
            at = w["at"] + rng.normal(0, 0.06)
            for a, b in solid_parts(w):
                n = max(1, int(round((b - a) / 0.5))); e = np.linspace(a, b, n + 1)
                for i in range(n):
                    if rng.random() < keep:
                        out.append(dict(k="wall", axis=w["axis"], at=at, a=float(e[i]), b=float(e[i + 1]), look=look))
            for a, b in w["doors"]:
                if rng.random() < p_door:
                    out.append(dict(k="door", axis=w["axis"], at=at, a=a + rng.normal(0, 0.05), b=b + rng.normal(0, 0.05), look=look, state="shut"))
    return out


def mask(rooms, W, D, h=0.1):
    nx, ny = int(round(W / h)), int(round(D / h))
    xs, ys = (np.arange(nx) + 0.5) * h, (np.arange(ny) + 0.5) * h
    out = []
    for R in rooms:
        m = np.zeros((nx, ny), bool)
        for x0, y0, x1, y1 in R["cells"]:
            m[(xs >= x0) & (xs < x1), :] |= (ys >= y0) & (ys < y1)
        out.append(m)
    return out


def drawn_right(walls, true, sure):
    """(length drawn, length of it within 0.3 m of a true wall) for walls of one certainty"""
    tot = good = 0.0
    for w in walls:
        if (w["sure"] == "sure") != sure:
            continue
        (x0, y0), (x1, y1) = w["from"], w["to"]; ax = "x" if abs(y1 - y0) < 1e-9 else "y"
        a, b, at = (x0, x1, y0) if ax == "x" else (y0, y1, x0)
        for m in np.arange(a + 0.05, b, 0.1):
            tot += 0.1
            good += 0.1 * any(t["axis"] == ax and abs(t["at"] - at) <= 0.3 and t["a"] - 0.3 <= m <= t["b"] + 0.3 for t in true)
    return tot, good


def test(trials=20):
    villas = ["G501", "G502", "G503", "G504", "G505"]
    Q = {v: truth(v) for v in villas}
    T = {}
    for v, q in Q.items():
        rooms = join(q["W"], q["D"], damaged(q, np.random.default_rng(0), 1.01, 1.01, 0, 0))["rooms"]
        T[v] = mask(rooms, q["W"], q["D"])
        print(f"{v}: {len(rooms)} true rooms from its own walls, {sum(R['area'] for R in rooms) / (q['W'] * q['D']):.0%} of the floor")
    print(f"\n{trials} damaged copies of each house per line: every side sees each 0.5 m of a wall with the chance shown, each doorway 0.8, depth error 6 cm,")
    print("one false short piece per side and in 7 of 10 cases a long false copy line per side. EMPTY house: shell, four short false pieces and a copy line per side.")
    print("sides needed | wall seen per side | SURE rooms found | invented a house | with MAYBE: found | invented a house | sure wall right | EMPTY: houses given any room")
    for min_sides in (2, 1):
        for keep in (1.01, 0.8, 0.6, 0.4):
            found = [0, 0]; invented = [0, 0]; total = empty = 0; s = [0.0, 0.0]
            for v, q in Q.items():
                for k in range(trials):
                    rng = np.random.default_rng(1000 * k + int(v[1:]))
                    j = join(q["W"], q["D"], damaged(q, rng, keep, 0.8, 1.0, 0.7), min_sides=min_sides)
                    iou = lambda a, b: (a & b).sum() / max((a | b).sum(), 1)
                    for n, rooms in enumerate(([R for R in j["rooms"] if R["sure"] == "sure"], j["rooms"])):
                        M = mask(rooms, q["W"], q["D"])
                        found[n] += sum(any(iou(t, m) >= 0.7 for m in M) for t in T[v])
                        invented[n] += sum(any(0.15 < (m & t).sum() / t.sum() < 0.85 for t in T[v]) for m in M)    # an edge runs through a true room
                    total += len(T[v])
                    a, b = drawn_right(j["walls"], q["inner"], True); s[0] += a; s[1] += b
                    empty += bool(join(q["W"], q["D"], shell(q["W"], q["D"]) + false_pieces(q["W"], q["D"], rng, 4.0, 1.0), min_sides=min_sides)["rooms"])
            n = trials * len(Q)
            print(f"{min_sides:12d} | {min(keep, 1):18.1f} | {found[0] / total:16.0%} | {invented[0] / n:16.2f} | {found[1] / total:17.0%} | {invented[1] / n:16.2f} | "
                  f"{s[1] / max(s[0], 1e-9):15.0%} | {empty}/{n}", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "dump":
        dump(sys.argv[2])
    elif cmd == "test":
        print("beaver_join.py", hashlib.sha256(open(__file__, "rb").read()).hexdigest()[:16])
        test(int(sys.argv[2]) if len(sys.argv) > 2 else 20)
    else:
        q = json.load(open(sys.argv[2]))
        res = join(q["W"], q["D"], q["pieces"], now=q.get("now", 0))
        res["upstairs"] = join(q["W"], q["D"], q["pieces"], now=q.get("now", 0), floor=1) if any(p.get("floor") == 1 for p in q["pieces"]) else "no pieces: not known"
        out = sys.argv[3] if len(sys.argv) > 3 else sys.argv[2].replace(".json", "_joined.json")
        json.dump(res, open(out, "w"), indent=1)
        print(f"{len(res['walls'])} wall segments ({sum(w['sure'] == 'sure' for w in res['walls'])} sure), {len(res['doors'])} doors, {len(res['rooms'])} rooms, {len(res['flags'])} flags -> {out}")
