"""Raven: the false lines of G903, both floors (seen after scoring). Frozen method (raven_house's plan and strict, read, not changed); truth only explains."""
import sys, io, contextlib, warnings; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
import numpy as np
h = "G903"; hs = open("sim/lab/raven_house.py").read(); F_ = {}
exec(hs[hs.index("def pairs("):hs.index("def readers(C):")], F_); pairs, plan, strict = F_["pairs"], F_["plan"], F_["strict"]
with contextlib.redirect_stdout(io.StringIO()):
    import crane_own_height as C
    rns = {}; exec(open("sim/lab/raven_reader.py").read().split("\ndef show(")[0], rns)
    G = [C.load(C.path(h, s, "over")) for s in ("front", "back")]
    U = []
    for s in ("front", "back"):
        q = C.load(C.row41(h, s)[0]); q["lim"] = C.UP_LIMIT; U.append(q)
    gm = [rns["read"](q) for q in G]; um = [C.O.lines(q) for q in U]
import villa as H
info = getattr(H, "HARD_INFO", {}); deep = G[0]["deep"]; u = G[0]["u"]
print("garden g %.2f / %.2f, wall %.2f, ceiling %.2f, deep %.2f" % (G[0]["gap"], G[1]["gap"], info.get("garden_wall_m"), info.get("ceiling_m"), deep))
for q in (G[0], U[0]):
    z = np.load(C.path(h, "front", "over")); 
print("ground antennas", sorted(set(np.round(z["tx"][:, 2], 2).tolist())))
W = G[0]["W"]
boxes = []
for src in (H.FURNITURE, H.CUSTOM):
    for n, x in (src.items() if isinstance(src, dict) else enumerate(src)):
        try:
            x0, x1, y0, y1, z0, z1 = [float(v) for v in (x.get("box") if isinstance(x, dict) else x)[:6]]
            if x1 - x0 >= 1.0: boxes.append((str(n), x0, x1, (y0 + y1) / 2, z0, z1))
        except Exception: pass
def surfaces(x, floor):
    out = [("front face", 0., "both"), ("back face", deep, "both")]
    for w in W:
        if w["a"] < x < w["b"] and not any(a <= x <= b for a, b in w["doors"]): out.append((w["name"], w["at"], "up" if w["z"][0] > 3 else "ground"))
    out += [("box " + n, y, "up" if z0 > 3 else "ground") for n, x0, x1, y, z0, z1 in boxes if x0 < x < x1]
    return out
for floor, sides_q, M, ring in (("ground", G, gm, .6), ("up", U, um, 0.)):
    sides = list(zip(sides_q, M)); D = plan(sides, ring); q0 = sides_q[0]; T = C.R.places(dict(q0, W=C.O.walls(q0, (floor,))), 0.)
    res = strict(C, sides, D, floor); bad = []
    for k, w in enumerate(T):
        d = D.get(k, []); seen = [z for z in w if any(not C.O.strip(q, z) for q, _ in sides)]; hid = [z for z in w if z not in seen]
        ok = {i for i, _ in pairs(d, seen, .3)}
        for i, p in enumerate(d):
            if i not in ok and not any(abs(p - z) <= .3 for z in hid): bad.append((k, p))
    print(f"== {floor}: hit {res[0]} of {res[1]}, false {res[2]*.1:.1f} of {res[3]*.1:.1f} m")
    groups = []
    for k, p in sorted(bad, key=lambda t: (t[1], t[0])):
        for g in groups:
            if abs(p - g[-1][1]) <= .12 and min(abs(k - a) for a, _ in g) <= 3: g.append((k, p)); break
        else: groups.append([(k, p)])
    short = 0
    for g in sorted(groups, key=len, reverse=True):
        if len(g) < 4: short += len(g); continue
        p = float(np.median([b for _, b in g])); ks = [a for a, _ in g]
        who = [s for s, (q, m) in zip(("street", "garden"), sides) if sum(any(j == k and abs(r - p) <= .3 for j, r in m) for k in ks) > len(ks) / 2]
        near = {}
        for k in ks:
            S = surfaces(u[k], floor)
            for tag, pool in (("own", [s for s in S if s[2] in (floor, "both")]), ("other", [s for s in S if s[2] not in (floor, "both")])):
                if pool: n, at, _ = min(pool, key=lambda s: abs(s[1] - p)); near.setdefault(tag, []).append((n, round(p - at, 2)))
        txt = []
        for tag, L in near.items():
            names = [n for n, _ in L]; n = max(set(names), key=names.count); txt.append("%s floor %s %+.2f (%d%% of lanes)" % (tag, n, np.median([o for m_, o in L if m_ == n]), 100 * names.count(n) / len(ks)))
        print("  %.1f m at y %.2f, u %.1f..%.1f, from %s (own depth %s) | %s" % (len(g) * .1, p, u[min(ks)], u[max(ks)], "+".join(who) or "merged",
              "/".join("%.2f" % (deep - p if s == "garden" else p) for s in who), " | ".join(txt)))
    print(f"  pieces under 0.4 m together: {short*.1:.1f} m")
    for s, q in zip(("street", "garden"), sides_q):
        d = np.arange(0., 2.21, .2); at = deep - d if q["flip"] else d
        A = np.array([np.interp(at, q["v"], np.maximum(c, -80.)) for c in q["Az"]]).mean(0)
        print("  ", s, "level behind own face, 0 to 2.2 m, limit %.1f:" % q["lim"], " ".join(f"{a:.0f}" for a in A))
rns["OFFSET"] = 0.
sides = [(q, rns["read"](q)) for q in G]; D = plan(sides, .6); r = strict(C, sides, D, "ground")
print("LOOK offset 0, ground strict: shown %.2f wrong %.2f of %.1f m" % (r[0] / r[1], r[2] / max(r[3], 1), r[3] * .1))
