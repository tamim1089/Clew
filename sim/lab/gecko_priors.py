"""Gecko: house habits scored as guesses on stored wall marks. Simulated. Truth only scores. No plan of the house is read by any habit.
  gecko_priors.py near <house> <we|fb>      1.0 m scans, method test (claude_wall_rule marks)
  gecko_priors.py far <far20 pole file>     20 m, only under 6 m depth (crane_far_c rule C)
  gecko_priors.py table                     totals
A guess is true when a wall stands within 0.2 m that no seen mark covers, false when no wall stands within 0.3 m, else neither."""
import sys, os, json, glob; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
OUT = "docs/debate/agents/gecko/priors_marks"; NEAR, FAR_ = .2, .3

def runs(M):
    R = []
    for k, p in sorted((int(k), float(p)) for k, p in M):
        r = next((r for r in R if 0 < k - r[-1][0] <= 2 and abs(p - r[-1][1]) <= .1), None)
        r.append((k, p)) if r else R.append([(k, p)])
    return [dict(a=r[0][0], b=r[-1][0], p=float(np.median([p for _, p in r]))) for r in R]

def gaps(R, lanes):
    out = []
    for r in R:
        if r["b"] - r["a"] < 2: continue
        nxt = [s for s in R if s["b"] - s["a"] >= 2 and s["a"] > r["b"] and abs(s["p"] - r["p"]) <= .2]
        if not nxt: continue
        s = min(nxt, key=lambda s: s["a"]); n = s["a"] - r["b"] - 1
        if 0 < n <= lanes: out += [(k, (r["p"] + s["p"]) / 2) for k in range(r["b"] + 1, s["a"])]
    return out

HABITS = {"fill gaps to 1 m": lambda R, n: gaps(R, 10), "fill gaps to 2 m": lambda R, n: gaps(R, 20),
          "run ends on 1 m": lambda R, n: [(k, r["p"]) for r in R if r["b"] - r["a"] >= 4 for k in list(range(r["a"] - 10, r["a"])) + list(range(r["b"] + 1, r["b"] + 11)) if 0 <= k < n],
          "wall across the whole side": lambda R, n: [(k, r["p"]) for r in R if r["b"] - r["a"] >= 14 for k in range(n) if not r["a"] <= k <= r["b"]]}

def places(u, W):
    """per lane: depths of true wall, doorway lanes left out"""
    return [[w["at"] for w in W if w["a"] < x < w["b"] and not any(a <= x <= b for a, b in w["doors"])] for x in u]

def covered(k, p, got): return any(abs(p - q) <= NEAR for q in got.get(k, []))

def judge(guess, P, got):
    t = f = 0
    for k, p in guess:
        d = [abs(z - p) for z in P[k]]
        if not d or min(d) > FAR_: f += 1
        else: t += any(abs(z - p) <= NEAR and not covered(k, z, got) for z in P[k])
    return t, f

def tidy(guess, got):
    seen = {}
    for k, p in guess:
        if not covered(k, p, got) and not covered(k, p, seen): seen.setdefault(k, []).append(p)
    return [(k, p) for k, v in seen.items() for p in v]

def chance(guess, P, got, lo, hi, rng, reps=300):
    T = F = 0
    for r in runs(guess):
        n = r["b"] - r["a"] + 1
        for _ in range(reps):
            k0 = int(rng.integers(0, max(len(P) - n, 0) + 1)); p = rng.uniform(lo, hi)
            t, f = judge(tidy([(k, p) for k in range(k0, min(k0 + n, len(P)))], got), P, got); T += t; F += f
    return T / reps, F / reps

def doors(R, u, W):
    """habit: a 0.9 m door starts 0.3 m from one end of a seen piece. Right when 5 of its 9 lanes are a real doorway of a wall at that depth."""
    D = [[w["at"] for w in W if any(a <= x <= b for a, b in w["doors"])] for x in u]
    ok = lambda s, p: sum(any(abs(z - p) <= FAR_ for z in D[k]) for k in range(s, s + 9)) >= 5
    hit = n = base = 0.
    for r in R:
        if r["b"] - r["a"] < 14: continue
        for s in (r["a"] + 3, r["b"] - 11): hit += ok(s, r["p"]) / 2
        base += np.mean([ok(s, r["p"]) for s in range(r["a"], r["b"] - 7)]); n += 1
    return float(hit), float(base), n

def score(name, u, M, W, lo, hi, upper=None):
    M = [(int(k), float(p)) for k, p in M]; got = {}
    for k, p in M: got.setdefault(k, []).append(p)
    R = runs(M); P = places(u, W); rng = np.random.default_rng(7); res = {}; keep = dict(seen=M)
    for h, f in HABITS.items():
        g = tidy(f(R, len(u)), got); res[h] = [x / 10 for x in (*judge(g, P, got), *chance(g, P, got, lo, hi, rng), len(g))]; keep["guessed: " + h] = g
    if upper is not None:
        PU = places(u, upper); g = tidy(M, {}); res["copy ground walls upstairs"] = [x / 10 for x in (*judge(g, PU, {}), *chance(g, PU, {}, lo, hi, rng), len(g))]
    res["door near one end"] = doors(R, u, W)
    os.makedirs(OUT, exist_ok=True); json.dump(dict(u=[round(float(x), 2) for x in u], marks={k: [[a, round(b, 2)] for a, b in v] for k, v in keep.items()}, result=res), open(f"{OUT}/{name}.json", "w"), separators=(",", ":"))
    print(name, {h: [round(x, 1) for x in v] for h, v in res.items()})

def walls(house, axis, upper=False):
    import crane_controls as C
    W = C.plan(house)
    if upper:
        import villa as V; W = [w for w in V.WALLS if w.get("grp") == "in" and w["z"][0] > 3]
    return [w for w in W if w["axis"] == axis]

if __name__ == "__main__":
    assert not any(a.startswith("G4") for a in sys.argv[1:])
    if sys.argv[1] == "near":
        h, pair = sys.argv[2:4]
        import claude_wall_rule as R
        if pair == "we":
            import claude_own_level as O; u, v, a, b = O.maps(h); axis = "y"
        else:
            import claude_wall_rule_fb as FB; u, v, a, b = FB.maps(h); axis = "x"
        M = R.draw(u, v, a, b)[1]
        score(f"near_{h}_{pair}", u, M, walls(h, axis), float(v[0]), float(v[-1]), walls(h, axis, True))
    elif sys.argv[1] == "far":
        import crane_far_c as K
        q = K.load(sys.argv[2]); depth = lambda p: q["deep"] - p if q["flip"] else p
        M = [(k, p) for k, p in K.lines(q, "C") if depth(p) < 6]
        W = [w for w in q["W"] if depth(w["at"]) < 6]
        lo, hi = sorted((depth(.6), depth(6.0)))
        score(f"far_{q['h']}_{q['side']}", q["u"], M, W, lo, hi)
    else:
        for kind in ("near", "far"):
            files = sorted(glob.glob(f"{OUT}/{kind}_*.json")); Q = [json.load(open(f))["result"] for f in files]
            print(f"\n{kind}: {len(files)} maps\n| habit | guessed m | true m | false m | true m at random | false m at random | maps where true share beats random |\n|---|---|---|---|---|---|---|")
            for h in Q[0]:
                if h == "door near one end":
                    n = sum(q[h][2] for q in Q); print(f"| {h} | {n:.0f} doors | {sum(q[h][0] for q in Q):.1f} right | | {sum(q[h][1] for q in Q):.1f} right | | |"); continue
                V = np.array([q[h] for q in Q if h in q]); t, f, rt, rf, n = V.sum(0)
                sh = lambda a, b: a / max(a + b, 1e-9)
                wins = sum(v[4] > 0 and v[0] / v[4] > v[2] / v[4] for v in V); used = sum(v[4] > 0 for v in V)
                print(f"| {h} | {n:.1f} | {t:.1f} | {f:.1f} | {rt:.1f} | {rf:.1f} | {wins} of {used} |")
