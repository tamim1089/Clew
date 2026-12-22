"""Score of a blind guess: the same scorer as the radar maps (villas20_score.py), but the dots come from a guessed plan, no radar (simulated villas).

A guessed wall is drawn as dots every 5 cm along its length at the scoring height of its floor (3.2 m ground, 4.8 m first), like a radar map
that shows the wall in full. Only street-facing walls are guessed, as the radar only maps those. A guessed wall across a door counts as dots there.
  a  facade only
  b  facade + back wall at 11.4 m (the middle of the generator's depth range 10.5 to 12.3 m)
  c  best single fixed plan: facade, optional back wall and inner walls (greedy search, one fixed plan for all villas) chosen on seeds 1001 to 1200
     by the largest mean (facing_shown - ghost), scored on fresh seeds 2001 to 2200. Candidates: full-width walls every 0.2 m of depth on each floor,
     back wall every 0.2 m; walls on one floor at least 0.5 m apart. Cost of a candidate comes from the real score_floor, summed over walls.
  d  facade + back wall + inner walls of another generated villa (seed 4000 + test seed), i.e. random plans drawn by the generator's own rules
Villa selection: sim/villa.py reads the environment variable VILLA at import. VILLA=G7 loads villa_gen.make(7), VILLA=A and VILLA=B the two hand-made villas.
Here os.environ["VILLA"] is set and villa is reloaded, which is the same code path. Seeds 1 to 20 (the blind test) are refused.
Usage: python sim/lab/blind_baseline.py       -> results/oneside/blind_baseline.json
       python sim/lab/blind_baseline.py selftest
"""
import os, sys, json, importlib, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, oneside as O, villa as V, villa_gen as G, villas20_score as S

ZT = {"ground": 3.2, "first": 4.8}
KEYS = ("facing_shown", "inner_shown", "all_wall_shown", "ghost", "false_walls")


def use(name):
    """Select a villa the way sim/villa.py does: through the environment, then reload."""
    if isinstance(name, int):
        assert name > 20, "seeds 1 to 20 are the blind test"
        name = f"G{name}"
    os.environ["VILLA"] = name; importlib.reload(V)


def dots(plan):
    """plan: {floor: [(y, x0, x1)]} -> float32 dots (x, y, z, level, kind)."""
    rows = [(S.XC[i], y, ZT[f], 1.0, 0.0) for f, ws in plan.items() for y, a, b in ws for i in S.INSIDE if a <= S.XC[i] <= b]
    return np.array(rows, np.float32).reshape(-1, 5)


def plan_of(facade=True, back=None, inner=()):
    """inner: [(floor, y, x0, x1)]"""
    p = {f: ([(0.0, 0.0, 15.0)] if facade else []) + ([(back, 0.0, 15.0)] if back else []) for f in ZT}
    for f, y, a, b in inner:
        p[f].append((y, a, b))
    return p


def random_inner(seed):
    """Inner facing walls and back wall depth of another generated villa (its own rules)."""
    ws = G.make(seed)["WALLS"]
    return ws[1]["at"], [("ground" if w["z"][0] == 0 else "first", w["at"], w["a"], w["b"]) for w in ws[4:] if w["axis"] == "x"]


def table(seeds, ys_in, ys_back):
    """Per villa and candidate: shown steps, inner shown, ghost dots, inside dots, from the real score_floor on that candidate's dots alone."""
    cands = [("in", f, y) for f in ZT for y in ys_in] + [("back", None, y) for y in ys_back]
    T = np.zeros((len(cands), len(seeds), 4)); C = np.zeros((len(seeds), 3))      # C: facade shown, steps all, steps inner
    for v, s in enumerate(seeds):
        use(s); fl = {f: S.FLOORS[f] for f in ZT}
        fac = {f: S.score_floor(dots({f: [(0.0, 0.0, 15.0)]}), *fl[f]) for f in ZT}
        W = [w for f in ZT for w in fac[f]["walls"]]
        C[v] = (sum(w["shown"] for w in W), sum(w["steps"] for w in W), sum(w["steps"] for w in W if w["name"][:2] in ("g_", "f_")))
        for c, (kind, f, y) in enumerate(cands):
            for ff in ([f] if f else list(ZT)):
                r = S.score_floor(dots({ff: [(y, 0.0, 15.0)]}), *fl[ff])
                T[c, v] += (sum(w["shown"] for w in r["walls"]), sum(w["shown"] for w in r["walls"] if w["name"][:2] in ("g_", "f_")), r["ghost"], r["deep"])
        if v % 50 == 0:
            print("table villa", s, time.strftime("%H:%M:%S"), flush=True)
    return cands, T, C


def greedy(cands, T, C):
    """Add the candidate with the best mean (facing_shown - ghost) until none helps. Back wall: at most one."""
    def J(sel):
        sh = C[:, 0] + sum((T[c, :, 0] for c in sel), 0); gh = sum((T[c, :, 2] for c in sel), 0); dp = sum((T[c, :, 3] for c in sel), 0)
        return float(np.mean(sh / C[:, 1] - gh / np.maximum(1, dp)))
    sel, cur, trail = [], J([]), []
    while True:
        best = None
        for c, (kind, f, y) in enumerate(cands):
            if c in sel or any(cands[k][0] == kind == "back" or (cands[k][0] == kind == "in" and cands[k][1] == f and abs(cands[k][2] - y) < 0.5) for k in sel):
                continue
            j = J(sel + [c])
            if j > cur + 1e-6 and (best is None or j > best[0]):
                best = (j, c)
        if best is None:
            return sel, trail
        sel.append(best[1]); cur = best[0]; trail.append((cands[best[1]], round(cur, 4)))


def summary(rows):
    out = {}
    for k in KEYS:
        v = np.array([r[k] for r in rows], float); out[k] = dict(mean=round(float(v.mean()), 3), sd=round(float(v.std()), 3), min=round(float(v.min()), 3), max=round(float(v.max()), 3))
    out["inner_found"] = round(float(np.mean([r["inner_found"] for r in rows])), 2); out["inner_total"] = round(float(np.mean([r["inner_total"] for r in rows])), 2)
    out["dots_inside"] = round(float(np.mean([r["dots_inside"] for r in rows])), 0)
    return out


def run():
    t0 = time.time(); train, test = list(range(1001, 1201)), list(range(2001, 2201))
    depth = float(np.mean([G.make(s)["WALLS"][1]["at"] for s in train])); print("mean depth of seeds 1001 to 1200:", round(depth, 3), "m (rule midpoint 11.4)")
    cands, T, C = table(train, [round(y, 1) for y in np.arange(3.0, 10.01, 0.2)], [round(y, 1) for y in np.arange(10.4, 12.41, 0.2)])
    sel, trail = greedy(cands, T, C); inner = [(f, y, 0.0, 15.0) for k, f, y in (cands[c] for c in sel) if k == "in"]
    back_c = [y for k, f, y in (cands[c] for c in sel) if k == "back"]; plan_c = plan_of(True, back_c[0] if back_c else None, inner)
    print("plan c:", plan_c, trail, flush=True)
    res = {k: [] for k in "abcd"}; trainc = []
    for s in train:
        use(s); trainc.append(S.score(dots(plan_c)))
    for s in test:
        use(s); rb, rin = random_inner(4000 + s)
        for k, p in (("a", plan_of()), ("b", plan_of(back=11.4)), ("c", plan_c), ("d", plan_of(back=rb, inner=rin))):
            res[k].append(S.score(dots(p)))
    ref = {}
    for name in ("A", "B"):
        use(name); ref[name] = {k: {m: S.score(dots(p))[m] for m in KEYS + ("inner_found", "inner_total")} for k, p in (("a", plan_of()), ("b", plan_of(back=11.4)), ("c", plan_c))}
    out = dict(status="simulated", test_seeds="2001 to 2200", train_seeds="1001 to 1200", scorer="sim/lab/villas20_score.py score(), unchanged",
               mean_depth_train_m=round(depth, 3), plan_c=dict(floors={f: [round(y, 2) for ff, y, a, b in inner if ff == f] for f in ZT}, back_y=back_c[0] if back_c else None,
                                                                     greedy_steps=[[list(c), j] for c, j in trail]),
               a_facade_only=summary(res["a"]), b_facade_back=summary(res["b"]), c_best_fixed_plan=summary(res["c"]), c_on_training_seeds=summary(trainc),
               d_random_inner_walls=summary(res["d"]), villas_A_B_for_reference=ref, runtime_s=round(time.time() - t0),
               note="ghost share is 0 when no dot is drawn behind the facade (facade only), so compare it with the other columns, not alone")
    json.dump(out, open(os.path.join(O.RES, "blind_baseline.json"), "w"), indent=1)
    for k in ("a_facade_only", "b_facade_back", "c_best_fixed_plan", "c_on_training_seeds", "d_random_inner_walls"):
        print(k, {m: (v["mean"], v["sd"]) if isinstance(v, dict) else v for m, v in out[k].items()})
    print("A,B reference", ref, f"{time.time() - t0:.0f} s")


def selftest():
    use(1001); assert V.WALLS == G.make(1001)["WALLS"], "VILLA=G1001 must load villa_gen.make(1001)"
    a = S.score(dots(plan_of()))
    assert a["ghost"] == 0 and a["inner_shown"] == 0 and a["false_walls"] == 0 and 0.1 < a["facing_shown"] < 0.6, a
    true = [("ground" if w["z"][0] == 0 else "first", w["at"], w["a"], w["b"]) for w in V.WALLS[4:] if w["axis"] == "x"]
    t = S.score(dots(plan_of(back=V.WALLS[1]["at"], inner=true)))
    assert t["inner_shown"] > 0.85 and t["facing_shown"] > 0.85, t
    try:
        use(7); assert False
    except AssertionError as e:
        assert "blind test" in str(e)
    use("A"); assert len(V.WALLS) == 12
    print("blind_baseline selftest ok: facade only", {k: a[k] for k in KEYS}, "| true plan", {k: t[k] for k in KEYS})


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["selftest"] else run()
