"""SOLID HERE: wall or shut door. A separate claim with its own mark, never mixed with the wall exam. SIMULATED. Truth only scores; prints numbers only, nothing about the plan.
Lines: exactly what sim/lab/raven_house.py (a2422d2e) draws. A line is right within 0.3 m of a wall or a shut door leaf of its own floor (one line, one place); an open doorway stays wrong. Shown (0.2 m) is over walls and shut leaves.
Mark per house: shown >= 0.30, wrong <= 0.30, moved 1 m < 0.05. Claim: 2 of 3 unseen houses (G901 to G903). 'Open doorway drawn as solid': open doorway places in view with a line within 0.3 m that stands on no solid.
  slot.sh .venv/bin/python sim/lab/otter_solid.py <villa>"""
import sys, io, os, contextlib, hashlib, importlib, json, warnings; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
h = sys.argv[1]; sys.argv = sys.argv[:2]
base = open("sim/lab/raven_house.py").read(); assert hashlib.sha256(base.encode()).hexdigest()[:8] == "a2422d2e", "raven_house changed"
exec(base.split("def work():")[0])          # plan, pairs, readers, METHOD, RING, unchanged

def work():
    import numpy as np, crane_own_height as C
    one, pieces = readers(C); read = {"reader": one, "rule C": C.O.lines}
    Q = {"ground": [], "up": []}; missing = []
    for s in ("front", "back"):
        p, tag = C.row41(h, s)
        if p: q = C.load(p); q["lim"] = C.UP_LIMIT; Q["up"].append(q)
        else: missing.append(f"{s} 4.1 m")
        if os.path.exists(C.path(h, s, "over")): Q["ground"].append(C.load(C.path(h, s, "over")))
        else: missing.append(f"{s} over")
    os.environ.update(VILLA=h, HARD="1", SIDE="front"); import villa; importlib.reload(villa)
    leaves = {}
    for x in villa.FURNITURE:
        if x["name"].startswith("door_"): leaves.setdefault("_".join(x["name"].split("_")[1:-1]), []).append(x["box"])
    shut = lambda w, a, b: any(l[0] < (a + b) / 2 < l[1] for l in leaves.get(w["name"], []))
    rng = np.random.default_rng(1); tot = {x: np.zeros(8) for x in ("lines", "chance")}; per = []; men = []
    for fl, label in (("ground", "ground"), ("up", "upstairs")):
        m = METHOD[fl]; sides = [(q, read[m](q)) for q in Q[fl]]
        if not sides: continue
        men.append(len(sides)) if fl == "ground" else None
        D = plan(sides, RING if m != "rule C" else 0.); q0 = sides[0][0]; W = C.O.walls(q0, (fl,))
        solid = [dict(w, doors=[(a, b) for a, b in w["doors"] if not shut(w, a, b)]) for w in W]
        open_ = [(w["at"], a, b) for w in W for a, b in w["doors"] if not shut(w, a, b)]
        seen_at = lambda z, shift=0.: any(not C.O.strip(q, z - shift) for q, _ in sides)
        view = lambda z: any(1.2 <= C.O.V.from_face(q, z) <= q["deep"] - .6 and not C.O.strip(q, z) for q, _ in sides)
        def score(Dx):
            """[hit, places, wrong, judged, moved hit, moved places, open doorway places drawn, open doorway places in view]"""
            out = np.zeros(8)
            for shift in (0., 1.):
                T = C.R.places(dict(q0, W=solid), shift)
                for k, w in enumerate(T):
                    d = Dx.get(k, []); seen = [z for z in w if seen_at(z, shift)]; hid = [z for z in w if z not in seen]
                    ok = {i for i, _ in pairs(d, seen, .3)}; drop = {i for i, p in enumerate(d) if i not in ok and any(abs(p - z) <= .3 for z in hid)}
                    if shift: out[4] += len(pairs(d, seen, .2)); out[5] += len(w); continue
                    out[0] += len(pairs(d, seen, .2)); out[1] += len(w); out[2] += len(d) - len(ok) - len(drop); out[3] += len(d) - len(drop)
                    free = [p for i, p in enumerate(d) if i not in ok]; x = q0["u"][k]
                    for at, a, b in open_:
                        if a <= x <= b and view(at): out[7] += 1; out[6] += any(abs(p - at) <= .3 for p in free)
            return out
        a = score(D); ch = sum(score({k: list(rng.uniform(1.2, q0["deep"] - .6, len(d))) for k, d in D.items()}) for _ in range(50)) / 50
        tot["lines"] += a; tot["chance"] += ch; per.append((label, a, ch, len(sides)))
    return per, tot, missing, len(men) == 1 and men[0] == 2

def show(label, what, a, mark=False, note=""):
    sh, wr, mv = a[0] / max(a[1], 1), a[2] / max(a[3], 1), a[4] / max(a[5], 1); met = sh >= .3 and wr <= .3 and mv < .05
    print(f"   {label:8s} {what:26s} shown {sh:.2f} of {a[1] * .1:.1f} m, wrong {wr:.2f} of {a[3] * .1:.1f} m, moved {mv:.2f} | open doorway drawn as solid {a[6] * .1:.1f} of {a[7] * .1:.1f} m = {a[6] / max(a[7], 1):.2f}" + (f"  {'met' if met else 'not met'}" if mark else "") + note)
    return bool(met)

try:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): per, tot, missing, both = work()
except Exception as e:
    print(f"{h}: failed, {type(e).__name__} (details withheld, they could name the plan)"); sys.exit(1)
print(f"== {h}  SOLID (wall or shut door)   missing: {', '.join(missing) or 'nothing'}")
for label, a, ch, n in per: show(label, "lines", a, True, "" if n == 2 else "  (one man, a look)"); show(label, "random depths", ch)
met = show("HOUSE", "lines", tot["lines"], True, "" if both else "  (a ground man missing, a look)"); show("HOUSE", "random depths", tot["chance"])
if h in ("G901", "G902", "G903") and both:
    f = "docs/debate/agents/otter/solid.json"; K = json.load(open(f)) if os.path.exists(f) else {}; K[h] = met; json.dump(K, open(f, "w"))
    U = list(K.values()); print(f"   unseen houses: {sum(U)} of {len(U)} met -> {'CLAIM MET' if sum(U) >= 2 else 'CLAIM NOT MET' if len(U) - sum(U) >= 2 else 'open'}")
