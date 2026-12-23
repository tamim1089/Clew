"""WHOLE HOUSE, one frozen script (sha and mark in docs/debate/NIGHT.md). Simulated. Truth only scores; prints numbers only, nothing about the plan.
Ground floor: both men's _over scans. Upper floor: the 4.1 m row ALONE (Crane's row41), rule C at -32 dB. ONE plan per floor, made without truth.
Mark: one drawn line explains one wall of its own floor. Old count and random depths printed beside.
  slot.sh python sim/lab/raven_house.py <villa>              the frozen method
  slot.sh python sim/lab/raven_house.py <villa> --choose     variants side by side, seen houses G501 to G504 only"""
import sys, io, contextlib, os, json, hashlib, warnings; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
METHOD = dict(ground="reader", up="rule C"); RING = 0.6
src = open("sim/lab/raven_reader.py").read(); assert hashlib.sha256(src.encode()).hexdigest()[:12] == "eb17d3d19be4", "reader changed"
assert hashlib.sha256(open("sim/lab/crane_own_height.py", "rb").read()).hexdigest()[:16] == "359b50305dc04f1f", "row reader changed"
h = sys.argv[1]; choose = "--choose" in sys.argv
assert not choose or h in ("G501", "G502", "G503", "G504"), "--choose is for seen houses only"

def pairs(A, B, tol):
    out, ua, ub = [], set(), set()
    for d, i, j in sorted((abs(a - b), i, j) for i, a in enumerate(A) for j, b in enumerate(B) if abs(a - b) <= tol + 1e-9):
        if i not in ua and j not in ub: out.append((i, j)); ua.add(i); ub.add(j)
    return out

def plan(sides, ring):
    """{lane: depths} drawn, no truth. Of one man's lines in a lane within `ring` m only the nearest to him stays (ring 0: only repeats go). The two men's lines within 0.3 m become one, at the middle."""
    lanes = {}
    for q, M in sides:
        own = {}
        for k, p in M: own.setdefault(k, []).append(p)
        for k, L in own.items():
            keep = []
            for p in sorted(L, reverse=bool(q["flip"])):
                if not keep or abs(p - keep[-1]) > ring: keep.append(p)
            lanes.setdefault(k, ([], []))[1 if q["flip"] else 0].extend(keep)
    D = {}
    for k, (A, B) in lanes.items():
        P = pairs(A, B, .3); D[k] = [(A[i] + B[j]) / 2 for i, j in P] + [a for i, a in enumerate(A) if i not in {x for x, _ in P}] + [b for j, b in enumerate(B) if j not in {y for _, y in P}]
    return D

def strict(C, sides, D, fl, shift=0.):
    """[shown, places, wrong, judged]: one drawn line explains one wall of this floor only"""
    q0 = sides[0][0]; T = C.R.places(dict(q0, W=C.O.walls(q0, (fl,))), shift); hit = wrong = judged = 0
    for k, w in enumerate(T):
        d = D.get(k, []); seen = [z for z in w if any(not C.O.strip(q, z - shift) for q, _ in sides)]; hid = [z for z in w if z not in seen]
        hit += len(pairs(d, seen, .2)); ok = {i for i, _ in pairs(d, seen, .3)}; out = {i for i, p in enumerate(d) if i not in ok and any(abs(p - z) <= .3 for z in hid)}
        wrong += len(d) - len(ok) - len(out); judged += len(d) - len(out)
    return [hit, sum(map(len, T)), wrong, judged]

def readers(C):
    """the frozen reader, and the same with one change: pieces at one depth are allowed when they do not overlap along the house"""
    ns, ns2 = {}, {}; head = src[:src.index("\ndef show(")]; exec(head, ns)
    for a, b in (("if any(abs(d[j] - x) <= ONE for x in taken): continue", "if any(abs(d[j] - x) <= ONE and i < v1 and i + WIN > u1 for x, u1, v1 in taken): continue"), ("taken.append(d[j]); dd", "taken.append((d[j], a, b)); dd")):
        assert head.count(a) == 1; head = head.replace(a, b)
    exec(head, ns2); return ns["read"], ns2["read"]

def work():
    import numpy as np, crane_own_height as C
    one, pieces = readers(C); read = {"reader": one, "pieces": pieces, "rule C": C.O.lines}
    Q = {"ground": [], "up": []}; missing = []
    for s in ("front", "back"):
        p, tag = C.row41(h, s)
        if p: q = C.load(p); q["lim"] = C.UP_LIMIT; Q["up"].append(q)
        else: missing.append(f"{s} 4.1 m")
        if os.path.exists(C.path(h, s, "over")): Q["ground"].append(C.load(C.path(h, s, "over")))
        else: missing.append(f"{s} over")
    out = []
    variants = [("reader", "reader", 0.), ("reader ring", "reader", RING), ("pieces", "pieces", 0.), ("pieces ring", "pieces", RING), ("rule C", "rule C", 0.)] if choose else [("frozen", None, None)]
    rng = np.random.default_rng(1)
    for name, meth, ring in variants:
        tot = {x: np.zeros(6) for x in ("strict", "old", "chance")}; men = []
        for fl, label in (("ground", "ground"), ("up", "upstairs")):
            m = meth or METHOD[fl]; r = ring if ring is not None else (RING if m != "rule C" else 0.)
            sides = [(q, read[m](q)) for q in Q[fl]]
            if not sides: continue
            D = plan(sides, r); v = {"strict": np.array(strict(C, sides, D, fl) + strict(C, sides, D, fl, 1.)[:2], float), "old": np.array(C.count(sides, fl, True), float)}
            ch = np.zeros(6)
            for _ in range(50):
                Z = {k: list(rng.uniform(1.2, sides[0][0]["deep"] - .6, len(d))) for k, d in D.items()}
                ch += strict(C, sides, Z, fl) + strict(C, sides, Z, fl, 1.)[:2]
            v["chance"] = ch / 50; men.append(len(sides))
            for x in tot: tot[x] += v[x]; out.append((name, label, x, list(v[x]), len(sides)))
        for x in tot: out.append((name, "HOUSE", x, list(tot[x]), min(men) if len(men) == 2 else 0))
    return out, missing

try:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): out, missing = work()
except Exception as e:
    print(f"{h}: failed, {type(e).__name__} (details withheld, they could name the plan)"); sys.exit(1)
print(f"== {h}   missing: {', '.join(missing) or 'nothing'}")
names = {"strict": "one line one wall (MARK)", "old": "old count", "chance": "random depths, same lines"}
for name, label, x, c, n in out:
    sh, wr, mv = c[0] / max(c[1], 1), c[2] / max(c[3], 1), c[4] / max(c[5], 1); met = sh >= .3 and wr <= .3 and mv < .05
    print(f"   {name:12s} {label:8s} {names[x]:26s} shown {sh:.2f}, wrong {wr:.2f}, moved {mv:.2f}" + (f"  {'met' if met else 'not met'}" if x == "strict" else "") + ("" if n == 2 else "  (one man or none, a look)"))
    if name == "frozen" and label == "HOUSE" and x == "strict" and not missing:
        f = "docs/debate/agents/raven/house.json"; K = json.load(open(f)) if os.path.exists(f) else {}; K[h] = bool(met); json.dump(K, open(f, "w"))
        U = [K[y] for y in ("G901", "G902", "G903") if y in K]
        if U: print(f"   unseen houses: {sum(U)} of {len(U)} met -> {'CLAIM MET' if sum(U) >= 2 else 'CLAIM NOT MET' if len(U) - sum(U) >= 2 else 'open'}")
