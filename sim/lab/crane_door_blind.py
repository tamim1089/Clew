"""BLIND door finder: nobody tells it where the walls are. Simulated. Truth only scores. Mark in docs/debate/NIGHT.md, written first.
Lines: the upper floor plan raven_house.py (a2422d2e) draws from the 4.1 m row (rule C at -32 dB, both men's lines joined by its own plan()). Each drawn line is read by the nearer man with 8 m of walk, pieces under 2 m
apart at one depth are joined and each end reaches 1.2 m further. Depth: -0.20 to +1.20 m behind the line, picked on the drawn part. A 0.7 m piece 6 dB or more under the drawn part's middle level is marked
'doorway here (open or shut)', strongest first, marks at least 1.0 m apart. Prints counts only, never a position.
  python sim/lab/crane_door_blind.py <villa>"""
import sys, io, os, json, contextlib, warnings, hashlib; sys.path[:0] = ["sim", "sim/lab"]; warnings.filterwarnings("ignore")
h = sys.argv[1]; L, DROP, HALF, APART = 8., 6., .35, 1.0; KEEP = "docs/debate/agents/crane/door_blind.json"; UNSEEN = ("G901", "G902", "G903")

def work():
    import numpy as np, crane_own_height as C, crane_focus as F
    R = open("sim/lab/raven_house.py").read(); assert hashlib.sha256(R.encode()).hexdigest()[:8] == "a2422d2e", "raven_house changed"
    ns = {}; exec(R[R.index("def pairs("):R.index("def strict(")], ns)      # its own pairs() and plan(), unchanged
    men, missing = [], []
    for side in ("front", "back"):
        p, tag = C.row41(h, side)
        if not p: missing.append(f"{side} 4.1 m"); continue
        q = C.load(p); q["lim"] = C.UP_LIMIT; men.append((q, C.O.lines(q), F.Scan(p)))
    if not men: return None, missing
    u = men[0][0]["u"]; D = ns["plan"]([(q, M) for q, M, _ in men], 0.)
    pts = sorted((p, k) for k, d in D.items() for p in d); runs = []      # one line: places at one depth (0.15 m), gaps under 2 m joined
    for p, k in sorted(pts, key=lambda x: x[1]):
        near = [r for r in runs if abs(r[-1][0] - p) <= .15 and 0 < k - r[-1][1] <= 20]
        if near: min(near, key=lambda r: abs(r[-1][0] - p)).append((p, k))
        else: runs.append([(p, k)])
    runs = [r for r in runs if len(r) >= 5]; marks, lanes_of = [], []
    for r in runs:
        p = float(np.median([x[0] for x in r])); q, M, s = min(men, key=lambda m: m[2].depth(p)); drawn = sorted(k for _, k in r)
        lo, hi = max(drawn[0] - 12, 0), min(drawn[-1] + 12, len(u) - 1); depths = s.depth(p) + np.arange(-.2, 1.201, .03)
        A = np.array([s.level(4.1, u[k], depths, (L,))[:, 0] for k in drawn]); j = int(np.median(A, 0).argmax()); mid = np.median(A[:, j])
        lev = {k: s.level(4.1, u[k], depths[j:j + 1], (L,))[0, 0] for k in range(lo, hi + 1)}; lanes = [k for k in lev]
        dip = sorted(((20 * np.log10((mid + 1e-30) / (np.median([lev[i] for i in lanes if abs(u[i] - u[k]) <= HALF + 1e-9]) + 1e-30)), float(u[k])) for k in lanes if lo + 3 <= k <= hi - 3), reverse=True)
        mine = []
        for d, x in dip:
            if d >= DROP and all(abs(x - y) >= APART for y in mine) and not any(abs(x - y) < APART and abs(p - z) <= .3 for y, z, *_ in marks): mine.append(x); marks.append((x, p, len(lanes_of)))
        lanes_of.append((p, [float(u[k]) for k in lanes]))
    # ---- truth, only to score ----
    s0 = men[0][2]; W = [w for w in s0.W if w["z"][0] > 3]
    def first(w, a, b, s): return np.mean([any(o is not w and o["a"] < x < o["b"] and not any(c <= x <= e for c, e in o["doors"]) and s.depth(o["at"]) < s.depth(w["at"]) - .2 for o in W) for x in np.arange(a, b + .01, .1)]) < .5
    doors = [(w["at"], (a + b) / 2, any(first(w, a, b, s) for _, _, s in men)) for w in W for a, b in w["doors"] if u[0] <= (a + b) / 2 <= u[-1]]
    def score(marks_):
        found, wrong = set(), 0; right = []
        for x, p, *_ in marks_:
            ok = [i for i, (at, c, _) in enumerate(doors) if i not in found and abs(c - x) <= .5 and abs(at - p) <= .3]
            if ok: found.add(min(ok, key=lambda i: abs(doors[i][1] - x))); right.append((x, p))
            else: wrong += 1
        return sum(doors[i][2] for i in found), len(found), wrong, right
    got = score(marks); rng = np.random.default_rng(1); luck = np.zeros(3)
    for _ in range(200): luck += score([(float(rng.choice(lanes_of[n][1])), p, n) for x, p, n in marks])[:3]
    wall = lambda x, p: any(w["a"] < x < w["b"] and abs(w["at"] - p) <= .3 and not any(c <= x <= e for c, e in w["doors"]) for w in W)
    lines = [(float(u[k]), p) for k, d in D.items() for p in d]; bad = [(x, p) for x, p in lines if not wall(x, p)]
    under = lambda L_, M_: sum(any(abs(x - y) <= HALF + 1e-9 and abs(p - z) <= .3 for y, z, *_ in M_) for x, p in L_) * .1
    c = dict(men=len(men), lines=len(runs), first=sum(d[2] for d in doors), doors=len(doors), found_first=got[0], found=got[1], marks=len(marks), wrong=got[2], luck_first=float(luck[0] / 200), luck_wrong=float(luck[2] / 200),
             wrong_m=len(bad) * .1, cut_right=under(bad, got[3]), cut_all=under(bad, marks), true_lost=under([x for x in lines if wall(*x)], marks), drawn_m=len(lines) * .1)
    return c, missing

try:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): c, missing = work()
except Exception as e:
    print(f"{h}: failed, {type(e).__name__} (details withheld, they could name the plan)"); sys.exit(1)
print(f"== {h}   missing: {', '.join(missing) or 'nothing'}")
if c is None: sys.exit("   no 4.1 m file home")
print(f"   {c['men']} man/men, {c['lines']} drawn lines ({c['drawn_m']:.1f} m) | first-wall doorways in view {c['first']}, found {c['found_first']} (all doorways {c['doors']}, found {c['found']})")
print(f"   marks {c['marks']}, wrong {c['wrong']} | random marks on the same lines: found {c['luck_first']:.1f} first-wall doorways, wrong {c['luck_wrong']:.1f}")
print(f"   look only: wrong wall metres {c['wrong_m']:.1f}; cut at right marks {c['cut_right']:.1f} m, at all marks {c['cut_all']:.1f} m (true wall lost {c['true_lost']:.1f} m)")
K = json.load(open(KEEP)) if os.path.exists(KEEP) else {}; K[h] = c; json.dump(K, open(KEEP, "w"), indent=0)
for name, group in (("seen houses", ("G501", "G502", "G503", "G504")), ("UNSEEN, the mark", UNSEEN)):
    X = [K[x] for x in group if x in K]
    if not X: continue
    t = {k: sum(x[k] for x in X) for k in X[0]}; fr = t["found_first"] / max(t["first"], 1); wr = t["wrong"] / max(t["marks"], 1)
    end = "not decided" if t["first"] < 5 or (group == UNSEEN and len(X) < 3) else "MET" if fr >= .4 and wr <= .4 and t["found_first"] >= 2 * t["luck_first"] else "NOT MET"
    print(f"POOL {name}, {len(X)} house(s): found {t['found_first']} of {t['first']} ({fr:.2f}), marks wrong {t['wrong']} of {t['marks']} ({wr:.2f}), luck finds {t['luck_first']:.1f} -> {end}" + ("" if group == UNSEEN else " (a look, not the mark)"))
