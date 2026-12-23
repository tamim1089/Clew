"""What stands near the drawn lines where no wall or door is (two men over the garden wall, frozen rule C; same list as claude_shut_solid.py).
A look at seen houses after the scores, simulated. Geometry only; truth is used only to name causes. Every cause is compared with random depths in the same lanes (chance).
  /home/hex/ai-bridge/slot.sh python sim/lab/raven_nothing.py"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_over as O
R = O.R

def bad_list(h):
    S = []
    for s in ("front", "back"): q = O.load(h, s); S.append((s, q, O.lines(q)))
    q0 = S[0][1]; All = R.places(q0, 0.); pool = []
    for s, q, M in S:
        new = []
        for k, p in M:
            near = [z for z in All[k] if abs(z - p) <= .3]; st = 2 if any(not O.strip(q, z) for z in near) else 1 if near else 0
            lev = float(q["Az"][k][np.abs(q["v"] - p) <= .1].max() - q["lim"])
            same = [e for e in pool if e[0] == k and abs(e[1] - p) <= .3]
            if same: same[0][2] = max(same[0][2], st); same[0][3].add(s); same[0][4] = max(same[0][4], lev)
            else: new.append([k, p, st, {s}, lev])
        pool += new
    import villa as V
    D = [(w, a, b) for w in q0["W"] for a, b in w["doors"]]
    door = lambda k, p: any(a <= q0["u"][k] <= b and w["a"] < q0["u"][k] < w["b"] and abs(w["at"] - p) <= .3 for w, a, b in D)
    return S, V, [e for e in pool if e[2] == 0 and not door(e[0], e[1])], All

def causes(V, S, All, x, p):
    """names of everything within 0.3 m in depth at lane x, at 2.0 to 4.0 m height; and double bounces"""
    out = {}
    W = V.WALLS; depth = next(w["at"] for w in W if w["name"] == "back")
    for w in W:
        if w["name"] in ("facade", "back") and abs(p - w["at"]) <= .3: out["house face (not in the exam's wall list)"] = w["name"]
        elif w["axis"] == "x" and abs(p - w["at"]) <= .3 and (w["a"] - .5 < x <= w["a"] or w["b"] <= x < w["b"] + .5): out["just past a wall end"] = w["name"]
        elif w["axis"] == "y" and abs(x - w["at"]) <= .15 and w["a"] - .3 <= p <= w["b"] + .3:
            out["end of a crossing wall" if min(abs(p - w["a"]), abs(p - w["b"])) <= .3 else "crossing wall (runs in depth)"] = w["name"]
    for f in V.FURNITURE:
        x0, x1, y0, y1, z0, z1 = f["box"]
        if not f["name"].startswith("door_") and x0 - .1 <= x <= x1 + .1 and y0 - .3 <= p <= y1 + .3 and z1 >= 2.0 and z0 <= 4.0:
            out["metal item" if f["mat"] == "itu_metal" else "wardrobe or other furniture"] = f["name"]
    st = V.STAIRS
    if st["x"][0] - .1 <= x <= st["x"][1] + .1 and st["y0"] - .3 <= p <= st["y0"] + st["n"] * st["run"] + .3: out["stairs"] = "flight"
    for sl in V.SLABS:
        edges = [e for r in sl["rects"] for e in (r[2], r[3]) if r[0] <= x <= r[1]] + ([sl["hole"][2], sl["hole"][3]] if sl.get("hole") and sl["hole"][0] <= x <= sl["hole"][1] else [])
        if sl["z"] <= 4.0 and any(abs(p - e) <= .3 for e in edges): out["slab edge"] = sl["name"]
    if any(abs(x - cx) <= .25 and abs(p - cy) <= .45 for cx, cy in V.COLUMNS): out["column"] = "column"
    for s, q, _ in S:
        d = depth - p if s == "back" else p; g = q["gap"]
        walls = [depth - z if s == "back" else z for z in All[int(np.argmin(np.abs(q["u"] - x)))]]
        allw = sorted({round(float(v), 2) for v in walls if v > .3})
        if any(abs(d - (a + g)) <= .2 for a in allw): out["double bounce: garden wall and inner wall"] = s
        if any(abs(d - 2 * a) <= .2 for a in allw): out["double bounce: face and inner wall"] = s
        if any(abs(d - (2 * b - a)) <= .2 for a in allw for b in allw if b > a + .3): out["double bounce: two inner walls"] = s
        z = q["z_ant"]
        if any(abs(d - (a + z * z / (2 * (a + g + 20.)))) <= .1 and z * z / (2 * (a + g + 20.)) > .12 for a in allw): out["floor and wall corner"] = s
    return out

TOT = {}; LUCK = {}; N = 0; NONE = 0
rng = np.random.default_rng(1)
for h in ("G503", "G501", "G504"):
    with contextlib.redirect_stdout(io.StringIO()):
        S, V, bad, All = bad_list(h)
    for s, q, _ in S:
        z = np.load(f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_over.npz")["tx"][:, 2]; q["z_ant"] = float(np.median(z)); q["zs"] = sorted({round(float(a), 2) for a in z})
    u = S[0][1]["u"]; depth = next(w["at"] for w in V.WALLS if w["name"] == "back")
    print(f"== {h}: nothing there {len(bad) * .1:.1f} m; antenna heights {S[0][1]['zs']} / {S[1][1]['zs']}; house depth {depth:.1f} m")
    runs = []
    for e in sorted(bad, key=lambda e: (e[0], e[1])):
        r = next((r for r in runs if e[0] - r[-1][0] <= 2 and abs(e[1] - r[-1][1]) <= .3), None)
        (r.append(e) if r else runs.append([e]))
    for r in sorted(runs, key=len, reverse=True):
        c = {}
        for e in r:
            for name, who in causes(V, S, All, float(u[e[0]]), e[1]).items(): c.setdefault(name, [0, who]); c[name][0] += 1
        sides = "+".join(sorted(set().union(*[e[3] for e in r])))
        print(f"  {len(r) * .1:.1f} m side {sides}: x {u[r[0][0]]:.1f} to {u[r[-1][0]]:.1f}, depth y {min(e[1] for e in r):.1f} to {max(e[1] for e in r):.1f}, {np.median([e[4] for e in r]):+.0f} dB over limit | " + "; ".join(f"{n} [{v[1]}] {v[0]}/{len(r)}" for n, v in sorted(c.items(), key=lambda t: -t[1][0]) if v[0] * 2 >= len(r)))
    for e in bad:
        c = causes(V, S, All, float(u[e[0]]), e[1]); N += 1; NONE += not c
        for n in c: TOT[n] = TOT.get(n, 0) + 1
        for y in rng.uniform(1.2, depth - 1.2, 40):
            for n in causes(V, S, All, float(u[e[0]]), float(y)): LUCK[n] = LUCK.get(n, 0) + 1 / 40
print(f"== all three, {N * .1:.1f} m (a metre can have several) | nothing named: {NONE * .1:.1f} m")
for n in sorted(set(TOT) | set(LUCK), key=lambda n: -TOT.get(n, 0)): print(f"  {n}: {TOT.get(n, 0) * .1:.1f} m, chance {LUCK.get(n, 0) * .1:.1f} m")

# second reading, added after the first: is it a real wall drawn too deep or too shallow? (the nearest wall running along the lane, doorway spans and both floors included)
print("== nearest wall along the lane, from the drawing side (+ = line lies farther from that man than the wall)")
rows = []; luck = []
for h in ("G503", "G501", "G504"):
    with contextlib.redirect_stdout(io.StringIO()):
        S, V, bad, All = bad_list(h)
    u = S[0][1]["u"]; depth = next(w["at"] for w in V.WALLS if w["name"] == "back")
    def off(x, p, s):
        c = [((p - w["at"]) * (-1 if s == "back" else 1), w["name"], any(a <= x <= b for a, b in w["doors"])) for w in V.WALLS if w["axis"] == "x" and w["a"] - .1 <= x <= w["b"] + .1]
        return min(c, key=lambda t: abs(t[0]))
    for e in bad:
        s = "front" if "front" in e[3] else "back"; x = float(u[e[0]]); d, name, door = off(x, e[1], s); rows.append((h, d, name, door))
        luck += [off(x, float(y), s)[0] for y in rng.uniform(1.2, depth - 1.2, 40)]
for lo, hi, label in ((.3, .5, "0.30 to 0.50 m too deep"), (.5, .8, "0.50 to 0.80 m too deep"), (-.5, -.3, "0.30 to 0.50 m too shallow"), (-.8, -.5, "0.50 to 0.80 m too shallow")):
    n = [r for r in rows if lo < r[1] <= hi]; lk = np.mean([lo < d <= hi for d in luck]) * len(rows)
    by = {}
    for h, d, name, door in n: by[f"{h} {name}{' doorway lane' if door else ''}"] = by.get(f"{h} {name}{' doorway lane' if door else ''}", 0) + 1
    print(f"  {label}: {len(n) * .1:.1f} m, chance {lk * .1:.1f} m | " + ", ".join(f"{k} {v * .1:.1f}" for k, v in sorted(by.items(), key=lambda t: -t[1])[:6]))
print(f"  farther than 0.8 m from any wall along the lane: {sum(abs(r[1]) > .8 for r in rows) * .1:.1f} m, chance {np.mean([abs(d) > .8 for d in luck]) * len(rows) * .1:.1f} m; within 0.3 m (wall of a doorway or another floor): {sum(abs(r[1]) <= .3 for r in rows) * .1:.1f} m")
