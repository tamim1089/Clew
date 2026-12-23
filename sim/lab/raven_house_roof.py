"""RULE, written 2026-12-23 before any score of it. A LOOK at seen houses only; nothing here is unseen. Simulated.
ONE change to the frozen method: before a man's map is read, the depths where the ROOF EDGE (H = 7.0 m, from the scene) must appear are blanked, for each antenna row height z of his scan, R = his distance to the face:
  (a) one leg over the ground   (hypot(R, H - z) + hypot(R, H + z)) / 2 - R
  (b) both legs over the ground  hypot(R, H + z) - R
  (c) the edge straight          hypot(R, H - z) - R
each +-0.12 m (half the pulse width). A true wall inside a blanked strip counts as not shown.
NOT per row before joining: the stored reading focuses both rows into ONE map, so splitting them would be a second change. Both rows' strips are blanked in that one map (stricter: neither row can see there).
The frozen reader (ground) and rule C (upstairs, 4.1 m row) then run unchanged on the blanked map; plan and strict count are raven_house's own text, not changed. Seed and random-depth draws as there.
  slot.sh python sim/lab/raven_house_roof.py <villa>"""
import os, sys, io, contextlib, warnings; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
import numpy as np
h = sys.argv[1]; assert h in ("G501", "G502", "G503", "G504", "G901", "G902", "G903")
H, HALF = 7.0, .12
hs = open("sim/lab/raven_house.py").read(); F_ = {}; exec(hs[hs.index("def pairs("):hs.index("def readers(C):")], F_); pairs, plan, strict = F_["pairs"], F_["plan"], F_["strict"]

def blank(q, f):
    d = np.load(f); R = float(d["dist"]); zs = np.unique(np.round(d["tx"][:, 2], 2))
    cut = [x for z in zs for x in ((np.hypot(R, H - z) + np.hypot(R, H + z)) / 2 - R, np.hypot(R, H + z) - R, np.hypot(R, H - z) - R)]
    own = q["deep"] - q["v"] if q["flip"] else q["v"]; kill = np.zeros(len(own), bool)
    for c in cut: kill |= np.abs(own - c) <= HALF
    return dict(q, Az=np.array([np.where(kill, -200., a) for a in q["Az"]]))

out = {}
with contextlib.redirect_stdout(io.StringIO()):
    import crane_own_height as C
    rns = {}; exec(open("sim/lab/raven_reader.py").read().split("\ndef show(")[0], rns)
    G, U, missing = [], [], []
    for s in ("front", "back"):
        if os.path.exists(C.path(h, s, "over")): G.append((C.load(C.path(h, s, "over")), C.path(h, s, "over")))
        else: missing.append(s + " over")
        p, tag = C.row41(h, s)
        if p: q = C.load(p); q["lim"] = C.UP_LIMIT; U.append((q, p))
        else: missing.append(s + " 4.1 m")

def score(D, sides, fl):
    a = strict(C, sides, D, fl) + strict(C, sides, D, fl, 1.)[:2]; return np.array(a, float)

res = {}; lines_new = {}
for kind in ("old", "new"):
    tot = np.zeros(6); tch = np.zeros(6); rng = np.random.default_rng(1)
    for fl, L, read, ring in (("ground", G, rns["read"], .6), ("up", U, C.O.lines, 0.)):
        if not L: continue
        sides = []
        for q, f in L:
            qq = blank(q, f) if kind == "new" else q; sides.append((qq, read(qq)))
        D = plan(sides, ring); v = score(D, sides, fl); ch = np.zeros(6)
        for _ in range(50): ch += score({k: list(rng.uniform(1.2, sides[0][0]["deep"] - .6, len(d))) for k, d in D.items()}, sides, fl)
        res[kind, fl] = v, ch / 50; tot += v; tch += ch / 50; lines_new[kind, fl] = (sides, D)
    res[kind, "house"] = tot, tch
fm = lambda c: f"{c[0] / max(c[1], 1):.2f}/{c[2] / max(c[3], 1):.2f}"
print(f"== {h} missing: {', '.join(missing) or 'nothing'}")
for fl in ("ground", "up", "house"):
    if ("old", fl) in res:
        o, n = res["old", fl], res["new", fl]; print(f"   {fl:6s} shown/wrong old {fm(o[0])} new {fm(n[0])} | random old {fm(o[1])} new {fm(n[1])} | moved new {n[0][4] / max(n[0][5], 1):.2f} | drawn new {n[0][3] * .1:.1f} m")
for fl in ("ground", "up"):
    if ("new", fl) not in lines_new: continue
    sides, D = lines_new["new", fl]; q0 = sides[0][0]; T = C.R.places(dict(q0, W=C.O.walls(q0, (fl,))), 0.); bad = []
    for k, w in enumerate(T):
        d = D.get(k, []); seen = [z for z in w if any(not C.O.strip(q, z) for q, _ in sides)]; hid = [z for z in w if z not in seen]; ok = {i for i, _ in pairs(d, seen, .3)}
        bad += [(p, k) for i, p in enumerate(d) if i not in ok and not any(abs(p - z) <= .3 for z in hid)]
    groups = []
    for p, k in sorted(bad):
        for g in groups:
            if abs(p - g[-1][0]) <= .12 and min(abs(k - b) for _, b in g) <= 3: g.append((p, k)); break
        else: groups.append([(p, k)])
    if groups:
        u = q0["u"]; print(f"   false {fl} pieces (m @ y):", " ".join(f"{len(g) * .1:.1f}@{np.median([p for p, _ in g]):.2f}" for g in sorted(groups, key=len, reverse=True)[:5])); g = max(groups, key=len); print(f"   largest false {fl}: {len(g) * .1:.1f} m at y {np.median([p for p, _ in g]):.2f}, u {u[min(k for _, k in g)]:.1f}..{u[max(k for _, k in g)]:.1f} (all false {len(bad) * .1:.1f} m)")
    if h in ("G902", "G903") and fl == "ground":
        for w in C.O.walls(q0, ("ground",)):
            v = []
            for kind in ("old", "new"):
                S, Dk = lines_new[kind, fl]; ks = [k for k, x in enumerate(S[0][0]["u"]) if w["a"] < x < w["b"] and not any(a <= x <= b for a, b in w["doors"])]
                v.append(sum(any(abs(p - w["at"]) <= .2 for p in Dk.get(k, [])) for k in ks) * .1)
            print(f"   wall {w['name']} at {w['at']:.2f}: shown old {v[0]:.1f} new {v[1]:.1f} of {len(ks) * .1:.1f} m")
