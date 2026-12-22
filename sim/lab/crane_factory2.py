"""Version 2: the marks of the frozen version 1, each given one of three names. Simulated. Version 1 (crane_factory.py) is imported, not changed.
wall: the rest. door: high rows (2.0, 2.3 m) minus low rows (0.5, 0.8 m) at least T1 dB over a run of 0.5 to 1.6 m at one depth, with a wall mark at that depth within 0.4 m of one end. tall furniture: 2.0 m row at least T2 dB stronger than 2.3 m row (checked first).
Choice of T1, T2, on G502 only, fixed before the first run: among whole dB values, T1 maximises (doorways named right minus false doors), T2 maximises (furniture metres named furniture minus right wall metres named furniture); of equal values take the middle one.
Run: ... crane_factory2.py set      or      ... crane_factory2.py <G5xx> <west_d100> <east_d100> <west_low> <east_low>"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, crane_controls as C
T1, T2 = 6, 14  # dB, set on G502 2026-12-22 21:09, frozen
a = 'a_dist = float(q["dist"])'; assert a in F.src
ns = dict(F.ns); exec(F.src.replace(a, a + '\n    m = np.isclose(tx[:,2], ZT, atol=.05) & np.isclose(rx[:,2], ZT, atol=.05); H, tx, rx = H[m], tx[m], rx[m]'), ns)

def measure(villa, high, low):
    u, v, A, walls = F.load(villa, high); on = F.C.on_at(A, F.LIMIT)
    def level(f, s, fn):
        _, x, d, M, _ = fn(f, villa, s)
        col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u]); return np.array([col(p, 15. - v if s == "east" else v) for p in u]) - wall[:, None]
    both, row = {}, {}
    for s, hf, lf in zip(("west", "east"), high, low):
        both[s] = np.nan_to_num(level(hf, s, F.ns["focus_side_fullband"]), nan=-999.)
        for z in (.5, .8, 2.0, 2.3):
            ns["ZT"] = z; row[s, z] = level(lf if z < 1 else hf, s, ns["focus_side_fullband"])
    M = {}
    for i, j in zip(*np.nonzero(on)):
        s = "west" if both["west"][i, j] >= both["east"][i, j] else "east"
        h = {z: np.nanmax(row[s, z][i, max(0, j - 4):j + 5]) for z in (.5, .8, 2.0, 2.3)}
        M[i, j] = (max(h[2.0], h[2.3]) - (h[.5] + h[.8]) / 2, h[2.0] - h[2.3])
    return u, v, M, walls

def name(u, v, M, t1, t2):
    lab = {k: ("furniture" if M[k][1] >= t2 else "wall") for k in M}; runs = []
    for k in sorted((k for k in M if lab[k] == "wall" and M[k][0] >= t1), key=lambda k: (k[0], k[1])):
        for r in runs:
            if 0 < k[0] - r[-1][0] <= 2 and abs(k[1] - r[-1][1]) <= 3: r.append(k); break
        else: runs.append([k])
    doors = []
    for r in runs:
        length = (r[-1][0] - r[0][0] + 1) * .1
        beside = any(lab[k] == "wall" and M[k][0] < t1 and abs(v[k[1]] - v[r[0][1]]) <= .15 and (0 < u[r[0][0]] - u[k[0]] <= .4 or 0 < u[k[0]] - u[r[-1][0]] <= .4) for k in M)
        if .5 - 1e-9 <= length <= 1.6 + 1e-9 and beside:
            for k in r: lab[k] = "door"
            doors.append((u[r[0][0]] - .05, u[r[-1][0]] + .05, float(np.median([v[k[1]] for k in r]))))
    return lab, doors

def score(villa, u, v, M, walls, lab, doors):
    import villa as V
    W = [w for w in walls if w["axis"] == "y"]; D = [(w["at"], p, q) for w in W for p, q in w["doors"]]
    tall = [q["box"] for q in V.FURNITURE if q["cls"] not in ("door", "gate", "car") and q["box"][5] >= 1.5 and q["box"][4] < .5]
    wall_at = lambda k: any(w["a"] < u[k[0]] < w["b"] and not C.near(np.array([u[k[0]]]), w["doors"], 0)[0] and abs(w["at"] - v[k[1]]) <= .3 for w in W)
    door_at = lambda k: any(p - .3 < u[k[0]] < q + .3 and abs(at - v[k[1]]) <= .3 for at, p, q in D)
    furn_at = lambda k: any(y0 - .1 < u[k[0]] < y1 + .1 and x0 - .3 <= v[k[1]] <= x1 + .3 for x0, x1, y0, y1, _, _ in tall)
    wrong = sum(not (wall_at(k) or door_at(k) or furn_at(k)) for k in M) * .1
    has = [(w, [i for i in range(len(u)) if w["a"] < u[i] < w["b"] and not C.near(np.array([u[i]]), w["doors"], 0)[0]]) for w in W]
    shown = sum(any(k[0] == i and lab[k] == "wall" and abs(v[k[1]] - w["at"]) <= .2 for k in M) for w, I in has for i in I) * .1; total = sum(len(I) for _, I in has) * .1
    match = [[n for n, (at, p, q) in enumerate(D) if abs(dep - at) <= .3 and p - .3 <= (a + b) / 2 <= q + .3] for a, b, dep in doors]
    right = len({m[0] for m in match if m}); false = sum(not m for m in match)
    is_open = [not any(f["cls"] == "door" and abs((f["box"][0] + f["box"][1]) / 2 - at) < .2 and min(q, f["box"][3]) > max(p, f["box"][2]) for f in V.FURNITURE) for at, p, q in D]
    return dict(shown=shown, total=total, wrong=wrong, right=right, doors=len(D), open=sum(is_open), false=false,
                right_list=sorted(f"{D[m[0]][0]:.2f} m ({'open' if is_open[m[0]] else 'shut'})" for m in match if m),
                furn_right=sum(lab[k] == "furniture" and furn_at(k) and not wall_at(k) for k in M) * .1, wall_lost=sum(lab[k] == "furniture" and wall_at(k) for k in M) * .1)

if __name__ == "__main__":
    if sys.argv[1] == "set":
        b = "results/neon/raw_hollow_G502_%s_%s.npz"; villa = "G502"
        high = [b % (s, "d100_noext_fb40") for s in ("west", "east")]; low = [b % (s, "low_v1_base") for s in ("west", "east")]
    else: villa, high, low = sys.argv[1], sys.argv[2:4], sys.argv[4:6]; assert T1 is not None
    u, v, M, walls = measure(villa, high, low)
    if sys.argv[1] == "set":
        mid = lambda vals, key: [x for x in vals if key[x] == max(key.values())][(sum(key[y] == max(key.values()) for y in vals) - 1) // 2]
        K2 = {t: (lambda r: r["furn_right"] - r["wall_lost"])(score(villa, u, v, M, walls, *name(u, v, M, 99, t))) for t in range(2, 31)}
        t2 = mid(list(K2), {k: round(x, 2) for k, x in K2.items()})
        K1 = {t: (lambda r: r["right"] - r["false"])(score(villa, u, v, M, walls, *name(u, v, M, t, t2))) for t in range(0, 21)}
        t1 = mid(list(K1), K1)
        print("T2 scores", {k: round(x, 1) for k, x in K2.items() if x == max(K2.values())}); print("T1 scores", K1); print(f"chosen T1 {t1} dB, T2 {t2} dB")
    else: t1, t2 = T1, T2
    r = score(villa, u, v, M, walls, *name(u, v, M, t1, t2))
    print(f"{villa} T1 {t1} T2 {t2}: wall shown {r['shown']:.1f} of {r['total']:.1f} m, wrong {r['wrong']:.1f} m, doorways named right {r['right']} of {r['doors']} ({r['open']} open) {r['right_list']}, false doors {r['false']}, furniture named {r['furn_right']:.1f} m, wall lost to 'furniture' {r['wall_lost']:.1f} m")
    if villa != "G502": print("VERDICT:", "DEAD" if r["right"] < r["doors"] / 2 or r["false"] > 1 else "holds", "(kill: under half the doorways right, or over one false door)")
