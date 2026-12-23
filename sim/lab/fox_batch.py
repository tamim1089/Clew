"""Fox round 3: one pass over stored street scans, many rows. SIMULATED, frozen rule of crane_far_v4.py, truth only scores.
  fox_batch.py one <file>      score one house, writes a small json in docs/debate/agents/fox/batch/
  fox_batch.py all             pool the json files and print one line per row (run "one" for each file first; _over files are taken too)"""
import sys, os, json, glob, contextlib, io, warnings; warnings.filterwarnings("ignore"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np
D = "docs/debate/agents/fox/batch"; os.makedirs(D, exist_ok=True)
if sys.argv[1] == "one":
    import crane_far_v4 as F; R = F.R; f = sys.argv[2]
    with contextlib.redirect_stdout(io.StringIO()): q, M = F.V.face(f)   # the frozen rule, with its "face not heard, draw nothing" test
    got = {}
    for k, z in M: got.setdefault(k, []).append(z)
    u, v, A = q["u"], q["v"], q["Az"]; step = u[1] - u[0]
    near = lambda k, z: any(abs(z - p) <= .2 for p in got.get(k, []))
    out = dict(h=q["h"], kind=q["kind"], front={}, short=[0, 0], long=[0, 0], door=[0, 0], solid=[0, 0], up=[0, 0], upmoved=[0, 0], all=[0, 0], moved=[0, 0], firsts=[])
    def add(c, ok): c[0] += int(ok); c[1] += 1
    ground = [w for w in q["W"] if w["z"][0] < 3]; upper = [w for w in q["W"] if w["z"][0] > 3]
    for k, x in enumerate(u):
        zs = sorted(w["at"] for w in ground if w["a"] < x < w["b"] and not any(d0 < x < d1 for d0, d1 in w["doors"]))
        for i, z in enumerate(zs):
            add(out["front"].setdefault(str(min(i, 2)), [0, 0]), near(k, z)); add(out["all"], near(k, z)); add(out["moved"], near(k, z + 2.5))
        for w in ground:
            if w["a"] < x < w["b"]: add(out["door"] if any(d0 < x < d1 for d0, d1 in w["doors"]) else out["solid"], near(k, w["at"]))
        for w in upper:
            if w["a"] < x < w["b"] and not any(d0 < x < d1 for d0, d1 in w["doors"]): add(out["up"], near(k, w["at"])); add(out["upmoved"], near(k, w["at"] + 2.5))
    for w in ground:
        edges = [w["a"]] + [e for d in sorted(w["doors"]) for e in d] + [w["b"]]
        for a, b in zip(edges[::2], edges[1::2]):
            for k in np.flatnonzero((u > a) & (u < b)) if b - a >= .15 else []: add(out["short" if b - a < 1.5 else "long"], near(k, w["at"]))
    first = min((w["at"] for w in ground), default=None)
    if first is not None:
        h = [near(k, w["at"]) for w in ground if w["at"] == first for k in np.flatnonzero((u > w["a"]) & (u < w["b"]))]; out["firsts"] = [float(first), int(sum(h)), len(h)]
    # P1.7.15: mean map level along a plan's walls; decoys keep each wall's span and draw its depth at random
    col = np.where(A > -900, A, -70.)
    def value(ats):
        s = []
        for w, at in zip(ground, ats):
            j = int(np.argmin(np.abs(v - at))); ks = np.flatnonzero((u > w["a"]) & (u < w["b"])); s += list(col[ks, max(j - 3, 0):j + 4].max(1))
        return float(np.mean(s))
    r = np.random.default_rng(5); true = value([w["at"] for w in ground]); dec = [value(r.uniform(v.min(), v.max(), len(ground))) for _ in range(100)]
    out["rank"] = 1 + int(sum(d >= true for d in dec))
    json.dump(out, open(f"{D}/{q['h']}_{q['kind']}.json", "w")); print(q["h"], q["kind"], "done")
else:
    for kind in sorted({os.path.basename(p)[5:-5] for p in glob.glob(f"{D}/*.json")}):
        J = [json.load(open(p)) for p in sorted(glob.glob(f"{D}/*_{kind}.json"))]; hs = [j["h"] for j in J]
        sh = lambda c: c[0] / c[1] if c[1] else float("nan")
        pool = lambda get: [sum(get(j)[0] for j in J), sum(get(j)[1] for j in J)]
        print(f"== {kind}: {len(J)} houses {hs}")
        print("ALL ground wall places shown / walls moved 2.5 m: " + ", ".join(f"{j['h']} {sh(j['all']):.2f}/{sh(j['moved']):.2f}" for j in J))
        fr = {n: pool(lambda j: j["front"].get(n, [0, 0])) for n in "012"}
        print("P1.2.2 shown with 0 / 1 / 2+ walls in front: " + " / ".join(f"{sh(fr[n]):.2f} of {fr[n][1]}" for n in "012"))
        s, l = pool(lambda j: j["short"]), pool(lambda j: j["long"]); print(f"P1.2.7 pieces under 1.5 m {sh(s):.2f} of {s[1]} places, longer {sh(l):.2f} of {l[1]}")
        d, so = pool(lambda j: j["door"]), pool(lambda j: j["solid"]); print(f"P1.2.8 marked at doorway places {sh(d):.2f} of {d[1]}, at solid places {sh(so):.2f} of {so[1]}")
        print("P1.2.13 upstairs wall places shown / moved: " + ", ".join(f"{j['h']} {sh(j['up']):.2f}/{sh(j['upmoved']):.2f}" for j in J))
        print(f"P1.7.15 rank of the true plan among 101 (1 is best): " + ", ".join(f"{j['h']} {j['rank']}" for j in J) + f"; median {np.median([j['rank'] for j in J]):.0f}")
        print("P1.8.11 the nearest inner wall, depth and share: " + ", ".join(f"{j['h']} {j['firsts'][0]:.2f} m {j['firsts'][1] / max(j['firsts'][2], 1):.2f}" for j in J))
