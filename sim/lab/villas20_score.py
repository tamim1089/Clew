"""Score one generated villa's wall dots (rules in docs/research/one-side/villas20_2026-12-16.md).

Usage: VILLA=G7 python sim/lab/villas20_score.py <dots.bin> <out.json>     one villa
       python sim/lab/villas20_score.py selftest
Dots: float32 (x, y, z, level, kind) from surface_spray.py.
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
import numpy as np, oneside as O, villa as V

XC = np.arange(-1.0, 16.0 - 1e-9, O.XBIN) + O.XBIN / 2
INSIDE = np.where((XC > 0.05) & (XC < 14.95))[0]
FLOORS = {"ground": ((2.9, 3.49), 3.2, (0.0, 3.5)), "first": ((4.5, 5.1), 4.8, (3.5, 7.0))}   # dot heights, truth height, floor
TOL, TOL_GHOST = 0.10, 0.15


def facing(z):
    """Facing walls at height z: [(name, y, set of x bins)] with doors cut out."""
    out = []
    for w in V.WALLS:
        if w["axis"] != "x" or not w["z"][0] <= z <= w["z"][1]:
            continue
        seg = [(a, b) for a, b, z0, z1 in V.wall_pieces(w) if z0 <= z <= z1] + [(a, b) for a, b, z0, z1, _ in V.windows(w) if z0 <= z <= z1]
        out.append((w["name"], w["at"], {int(i) for i in INSIDE if any(a <= XC[i] <= b for a, b in seg)}))
    return out


def score_floor(D, zr, zt, fl):
    d = D[(D[:, 2] >= zr[0]) & (D[:, 2] <= zr[1])]; ix = np.clip(((d[:, 0] + 1.0) / O.XBIN).astype(int), 0, len(XC) - 1)
    at = {}
    for i, y in zip(ix, d[:, 1]):
        at.setdefault(int(i), []).append(float(y))
    walls, errs = [], []
    for name, yw, bins in facing(zt):
        e = [min((abs(y - yw) for y in at.get(i, [])), default=9.0) for i in sorted(bins)]
        errs += [x for x in e if x <= TOL]; walls.append(dict(name=name, y=yw, steps=len(bins), shown=int(sum(x <= TOL for x in e))))
    objs = O.scene_objects(*fl); W = facing(zt); ghost = []
    deep = [(int(i), float(y), float(z)) for i, y, z in zip(ix, d[:, 1], d[:, 2]) if y > 0.3 and i in set(INSIDE.tolist())]
    for i, y, z in deep:
        on_wall = any(i in b and abs(y - yw) <= TOL_GHOST for _, yw, b in W)
        on_obj = any(b[0] - 0.3 <= XC[i] <= b[1] + 0.3 and b[2] - 0.25 <= y <= b[3] + 0.25 and b[4] <= z + 0.3 and b[5] >= z - 0.3 for _, b in objs)
        if not on_wall and not on_obj:
            ghost.append((i, y, 0.0))
    uniq = sorted({(i, round(y / 0.05) * 0.05) for i, y, _ in ghost})
    false_walls = [s[:3] for s in O.segments([(i, y, 0.0) for i, y in uniq], XC) if s[2] - s[1] + O.XBIN >= 1.0]
    side = sum(b - a for w in V.WALLS if w["axis"] == "y" and w["z"][0] <= zt <= w["z"][1] for a, b, z0, z1 in V.wall_pieces(w) if z0 <= zt <= z1)
    return dict(walls=walls, errs=errs, deep=len(deep), ghost=len(ghost), false_walls=false_walls, side_m=side)


def score(D, floors=FLOORS):
    F = {k: score_floor(D, *v) for k, v in floors.items()}
    W = [w for f in F.values() for w in f["walls"]]; inner = [w for w in W if w["name"][:2] in ("g_", "f_")]
    s = lambda L: sum(w["shown"] for w in L) / max(1, sum(w["steps"] for w in L))
    errs = [e for f in F.values() for e in f["errs"]]; side = sum(f["side_m"] for f in F.values()); fac = sum(w["steps"] for w in W) * O.XBIN
    return dict(facing_shown=round(s(W), 3), inner_shown=round(s(inner), 3), inner_found=sum(w["shown"] >= 0.5 * w["steps"] for w in inner), inner_total=len(inner),
                back_shown=round(s([w for w in W if w["name"] == "back"]), 3), all_wall_shown=round(s(W) * fac / (fac + side), 3),
                ghost=round(sum(f["ghost"] for f in F.values()) / max(1, sum(f["deep"] for f in F.values())), 3), dots_inside=sum(f["deep"] for f in F.values()),
                false_walls=sum(len(f["false_walls"]) for f in F.values()), err_m=round(float(np.median(errs)), 4) if errs else None,
                detail={k: dict(walls=f["walls"], false_walls=[[round(float(v), 2) for v in s] for s in f["false_walls"]]) for k, f in F.items()})


def selftest():
    """Perfect dots must score 1.0 with no ghosts; dots 0.5 m too deep must score as ghosts."""
    mk = lambda dy: np.array([(XC[i], yw + dy, zt, 1, 0) for zr, zt, fl in FLOORS.values() for _, yw, b in facing(zt) for i in b], np.float32)
    a = score(mk(0.0)); b = score(mk(0.5))
    assert a["facing_shown"] == 1.0 and a["inner_found"] == a["inner_total"] and a["ghost"] == 0 and a["false_walls"] == 0, a
    assert b["facing_shown"] == 0.0 and b["ghost"] > 0.5 and b["false_walls"] >= 2, b
    print("villas20_score selftest ok", os.environ.get("VILLA", "A"), {k: a[k] for k in ("facing_shown", "all_wall_shown", "ghost", "inner_total")})


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        selftest()
    else:
        r = score(np.fromfile(sys.argv[1], np.float32).reshape(-1, 5)); r["villa"] = os.environ.get("VILLA", "A")
        json.dump(r, open(sys.argv[2], "w"), indent=1); print(r["villa"], {k: v for k, v in r.items() if k != "detail"}, flush=True)
