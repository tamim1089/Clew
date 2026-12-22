"""Beaver: far scans -> wall pieces (Crane's frozen far rules A, B and C, one side at a time) -> beaver_join.py. SIMULATED.

  python sim/lab/beaver_far_pieces.py results/neon/raw_hollow_G502_west_far20_pole.npz [more files of the same villa]

Pole and low files make the ground floor, drone files the upper floor; "high" (8 and 10 m) files are left out.
Writes things/far_<villa>_<rule>.json and ..._joined.json. Shown: true inner wall of the directions the sides could see,
with a drawn line within 0.20 m (doorways not counted). Wrong, as Crane scores it: drawn line with no solid wall within
0.30 m (a doorway counts as no wall); "either floor" forgives an upstairs wall; "door too" also forgives a doorway. "walls cut" removes the true walls' own echoes first, so all it draws is false.
The house outline W x D comes from the simulation; in the field it has to come from the face echoes and positions."""
import os, re, sys, json, time
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
import crane_far_c as C3                                          # Crane's frozen loader and rules, imported unchanged
import crane_far_score as F
import beaver_join as J

OUT = "docs/debate/agents/things"
AXIS = dict(west="y", east="y", front="x", back="x")


def runs(M, u):
    """marks (u index, depth) -> lines (depth, from, to), grouped as lynx_assemble.py does"""
    got = []
    for k, p in sorted(M):
        for r in got:
            if 0 < k - r[-1][0] <= 2 and abs(p - r[-1][1]) <= 0.1:
                r.append((k, p)); break
        else:
            got.append([(k, p)])
    return [(float(np.median([p for _, p in r])), float(u[r[0][0]] - 0.05), float(u[r[-1][0]] + 0.05)) for r in got]


def score(walls, true, axes, up):
    """walls: drawn segments of the join. -> (shown, wrong on the ground floor, wrong counting either floor, metres drawn)"""
    seg = []
    for w in walls:
        (x0, y0), (x1, y1) = w["from"], w["to"]
        seg.append(("x", y0, x0, x1) if abs(y1 - y0) < 1e-9 else ("y", x0, y0, y1))
    n = hit = 0
    for t in true:
        if t["axis"] not in axes:
            continue
        for a, b in J.solid_parts(t):
            for m in np.arange(a + 0.05, b, 0.1):
                n += 1; hit += any(s[0] == t["axis"] and abs(s[1] - t["at"]) <= 0.2 and s[2] - 0.05 <= m <= s[3] + 0.05 for s in seg)
    d = bad = bad_any = bad_door = 0
    for ax, at, a, b in seg:
        for m in np.arange(a + 0.05, b, 0.1):
            d += 1
            on = lambda W: any(t["axis"] == ax and abs(t["at"] - at) <= 0.3 and any(x - 0.1 <= m <= y + 0.1 for x, y in J.solid_parts(t)) for t in W)
            g = on(true); bad += not g; bad_any += not (g or on(up))
            bad_door += not any(t["axis"] == ax and abs(t["at"] - at) <= 0.3 and t["a"] - 0.1 <= m <= t["b"] + 0.1 for t in true + up)
    return (hit / n if n else 0.0), (bad / d if d else 0.0), (bad_any / d if d else 0.0), 0.1 * d, (bad_door / d if d else 0.0)


def main(files):
    villa = None; got = {}; sides = {0: set(), 1: set()}
    for path in files:
        villa, side, kind = re.search(r"raw_hollow_(\w+?)_(west|east|front|back)_far20_(\w+)\.npz", path).groups()
        if kind not in ("pole", "low", "drone"):
            print(f"{villa} {side} {kind}: left out"); continue
        floor = 1 if kind == "drone" else 0
        sides[floor].add(side)
        q = C3.load(path); t = int(os.path.getmtime(path)); cut = C3.walls_cut(q)
        for rule in "ABC":
            for empty in (False, True):
                M = C3.lines(q, rule, cut=cut if empty else None)
                P = got.setdefault((rule, empty), [])
                for at, a, b in runs(M, q["u"]):
                    P.append(dict(k="wall", look=side, depth=round(at, 3), u0=round(a, 2), u1=round(b, 2), floor=floor, t=t))
                P.append(dict(k="looked", look=side, u0=float(q["u"][0]), u1=float(q["u"][-1]), depth=round(q["deep"] - 0.6, 2), floor=floor, t=t))
        print(f"{villa} {side} {kind}: read", flush=True)
    q = J.truth(villa); W, D = q["W"], q["D"]
    up = [w for w in q["walls"] if w["grp"] == "in" and w["z0"] > 3]
    true_rooms = J.mask(J.join(W, D, J.damaged(q, np.random.default_rng(0), 1.01, 1.01, 0, 0))["rooms"], W, D)
    axes = {AXIS[s] for s in sides[0]}
    used = sides[0] | sides[1]
    tag = "_" + next(iter(used)) if len(used) == 1 else ""          # a one-side run does not overwrite the joined files
    print(f"ground floor from {sorted(sides[0])}; true rooms {len(true_rooms)}; upstairs from {sorted(sides[1]) or 'nothing'}")
    for (rule, empty), pieces in sorted(got.items()):
        allp = J.shell(W, D) + pieces
        res = J.join(W, D, allp, now=int(time.time()))
        if not empty:
            json.dump(dict(W=W, D=D, now=int(time.time()), pieces=allp), open(f"{OUT}/far_{villa}_{rule}{tag}.json", "w"))
            json.dump(res, open(f"{OUT}/far_{villa}_{rule}{tag}_joined.json", "w"))
        M = J.mask(res["rooms"], W, D)
        found = sum(any((t_ & m).sum() / max((t_ | m).sum(), 1) >= 0.7 for m in M) for t_ in true_rooms)
        invented = sum(any(0.15 < (m & t_).sum() / t_.sum() < 0.85 for t_ in true_rooms) for m in M)
        a = score(res["walls"], q["inner"], axes, up)
        s = score([w for w in res["walls"] if w["sure"] == "sure"], q["inner"], axes, up)
        print(f"rule {rule}{' WALLS CUT' if empty else '':10s}: all lines {a[3]:5.1f} m, shown {a[0]:.2f}, wrong {a[1]:.2f} ({a[2]:.2f} either floor, {a[4]:.2f} door too) | "
              f"sure lines {s[3]:4.1f} m, wrong {s[1]:.2f} | rooms sure {sum(R['sure'] == 'sure' for R in res['rooms'])}, maybe {sum(R['sure'] == 'maybe' for R in res['rooms'])}, "
              f"true found {found}, invented {invented}")


if __name__ == "__main__":
    main(sys.argv[1:])
