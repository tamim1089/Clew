"""Known openings of the facing outer wall (test written in docs/debate/NIGHT.md before the run). Simulated; houses seen; a look. Truth only scores, except the openings themselves, which the tool is given.
  python sim/lab/crane_openings.py"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_over as O
F, R, V = O.F, O.R, O.V

def openings(h, side):
    R.S.walls_of(h, "front"); import villa as H
    w = next(x for x in H.WALLS if x["name"] == ("facade" if side == "front" else "back"))
    return [(a, b) for a, b in w["doors"]] + [(x[0], x[1]) for x in w.get("windows", [])]

def mask(q, op, shift=0.):
    e = np.random.default_rng(1).uniform(-.2, .2, (len(op), 2))
    m = np.zeros(len(q["u"]), bool)
    for (a, b), (x, y) in zip(op, e): m |= (q["u"] >= a + x + shift) & (q["u"] <= b + y + shift)
    return m

def read(q, m, how):
    if how == "plain" or not m.any() or m.all(): return O.lines(q)
    if how == "grey": return [(k, p) for k, p in O.lines(q) if not m[k]]
    A = q["Az"].copy(); med = lambda s: np.median(A[s][A[s] > -900]); A[m] = np.where(A[m] > -900, A[m] - (med(m) - med(~m)), A[m])
    return O.lines(dict(q, Az=A))

def score(sides):
    a, mv = O.union(sides), O.union(sides, shift=1.)
    return a[0] / a[1], a[2] / max(a[3], 1), mv[0] / max(mv[1], 1), a[2] * .1, a[3] * .1

def wrong_lines(sides):
    """union lines scored wrong, as runs of neighbouring lanes: (side index, depth, lanes)"""
    All = R.places(sides[0][0]); pool = []
    for i, (q, M) in enumerate(sides):
        for k, p in M:
            if not any(abs(z - p) <= .3 for z in All[k]) and not any(e[1] == k and abs(e[2] - p) <= .3 for e in pool): pool.append((i, k, p))
    runs = []
    for i, k, p in sorted(pool, key=lambda e: (e[0], e[1])):
        r = next((r for r in runs if r[0] == i and 0 < k - r[2][-1] <= 2 and abs(p - r[1]) <= .15), None)
        if r: r[2].append(k)
        else: runs.append([i, p, [k]])
    return runs

def cause(h, q, side, p, ks, op):
    """first cause, by position only, that fits"""
    import villa as H
    x = float(np.median(q["u"][ks])); D = next(w["at"] for w in H.WALLS if w["name"] == "back"); face = lambda y: y if side == "front" else D - y
    d = face(p); inner = [w for w in q["W"]]; depths = [face(w["at"]) for w in inner if w["a"] < x < w["b"]]
    if any(abs(w["at"] - p) <= .3 and any(a <= x <= b for a, b in w["doors"]) for w in inner): return "door leaf or doorway"
    if any(f["cls"] != "door" and f["box"][0] - .2 <= x <= f["box"][1] + .2 and min(abs(f["box"][2] - p), abs(f["box"][3] - p)) <= .3 for f in H.FURNITURE): return "furniture"
    if any(abs(d - (z + n * q["gap"])) <= .25 for z in [0.] + depths for n in (1, 2)): return "garden wall copy"
    if any(abs(d - (a + b)) <= .25 for a in depths for b in depths): return "repeat between walls"
    if any(min(abs(x - a), abs(x - b)) <= .3 for a, b in op): return "window or door frame"
    return "none of these"

def types(q, f, rule):
    t, mh, ms = F.colour(f); t = "hollow" if rule and abs(mh - ms) < 1. else q["type"]
    return dict(q, type=t, lim=F.LIMIT[t]), abs(mh - ms)

if __name__ == "__main__":
    Q = {}
    for h in ("G501", "G502", "G504", "G503", "G505"):
        for s in ("front", "back") if h in ("G501", "G502", "G504") else ("front",):
            f = f"results/neon/raw_hollow_{h}_{s}_far20_pole_back10_over.npz"; q = O.load(h, s); Q[h, s] = {r: types(q, f, r)[0] for r in (False, True)}
            print(f"{h} {s}: margin {types(q, f, False)[1]:.2f} dB, type read {q['type']}, with the 1 dB rule {Q[h, s][True]['type']}")
    res = {}
    for rule in (False, True):
        print(f"=== wall type {'with the 1 dB rule' if rule else 'as read'}")
        for h in ("G501", "G502", "G504", "G503", "G505"):
            S = [s for s in ("front", "back") if (h, s) in Q]; out = []
            for name, how, shift in (("plain", "plain", 0.), ("main", "main", 0.), ("main, openings off 1.5 m", "main", 1.5), ("grey", "grey", 0.), ("grey, openings off 1.5 m", "grey", 1.5)):
                sides = [(Q[h, s][rule], read(Q[h, s][rule], mask(Q[h, s][rule], openings(h, s), shift), how)) for s in S]
                sh, wr, mv, wm, dm = score(sides); res[rule, h, name] = (sh, wr, mv); out.append(f"{name} {sh:.2f}/{wr:.2f} ({mv:.2f})")
            print(f"{h} {'union' if len(S) == 2 else 'street only'}, shown/wrong (walls moved 1 m): " + " | ".join(out))
        for name in ("main", "grey"):
            ok = [h for h in ("G501", "G502", "G504") if res[rule, h, name][0] >= .3 and res[rule, h, name][1] <= .3 and res[rule, h, name][2] < .05]
            print(f"  mark, {name} reading: met on {len(ok)} of 3 {ok}")
    for how in ("plain", "main"):
        C = {}
        for h in ("G501", "G502", "G504"):
            sides = [(Q[h, s][False], read(Q[h, s][False], mask(Q[h, s][False], openings(h, s)), how)) for s in ("front", "back")]
            for i, p, ks in wrong_lines(sides):
                s = ("front", "back")[i]; c = cause(h, sides[i][0], s, p, ks, openings(h, s)); C[c] = C.get(c, 0) + 1
        print(f"wrong lines by first fitting cause, {how} reading, G501+G502+G504 union, type as read (counts of lines):", C)
