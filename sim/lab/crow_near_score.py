"""Crow: scorer for the people_near scan (simulated). Sealed plan: docs/debate/agents/crow/near_test.md. Pair fields are deleted on load and never read.
Usage: python sim/lab/crow_near_score.py prove            equal time on the saved old-distance records; must give 73/109, 12/107, 3/108
       python sim/lab/crow_near_score.py near <folder>    folder = the job's out/ plus the extra runs of crow_near_extra.sh"""
import sys, json, glob, numpy as np
sys.path[:0] = ["sim/lab"]; import people_v3_decide as DE
LIMIT, SURE, NSUS, PER = 6.0, 30.0, 2, 2          # limit of today (log units); a mark over SURE needs no stay; 2 suspects, 2 places each, 4 x 480 s
TOL = 0.29                                        # second rule, frozen: metres
SIDES = {v: np.load(f"results/oneside/around/people/v4/s3/cover_{v}_0.npz")["stops"][:, 0].astype(int) for v in ("G501", "G502")}
def opposite(own, lead, villa):
    """second rule: two opposite sides place the echo within TOL of the mark's distance (side: 0 front, 1 back, 2 west, 3 east)"""
    grid = np.arange(-.9, .91, .02); off = {s: [] for s in range(4)}; mid = {}
    for k, v in (lead or {}).items():
        if v: off[SIDES[villa][int(k)]].append((float(grid[int(np.argmax(np.maximum(v[1], v[2])))]), min(float(own[int(k)]), 100.0)))
    for s, q in off.items():
        if q: q = np.array(sorted(q)); c = np.cumsum(q[:, 1]); mid[s] = float(q[np.searchsorted(c, c[-1] / 2), 0])
    return any(a in mid and b in mid and abs(mid[a]) <= TOL and abs(mid[b]) <= TOL for a, b in ((0, 1), (2, 3)))
POSTS = ("standing", "sitting", "lying"); d = lambda a, b: float(np.hypot(a[0] - b[0], a[1] - b[1]))
def load(pat):
    out = []
    for f in sorted(glob.glob(pat)):
        for l in open(f): r = json.loads(l); r.pop("pairs", None); out.append(r)
    return out
def info(r, y): return dict(r["info"][y], **r["full"][y]) if "full" in r else r["info"][y]
def is_person(m, i, villa): return DE.W[0] + float(np.dot(DE.W[1:], DE.feat(m, i, villa)[1])) >= DE.KCUT
def equal(r): return [(m[0], m[1], opposite(info(r, y)["own"], info(r, y).get("lead"), r["villa"])) for y, m in enumerate(r["found"]) if m[2] + r.get("low", LIMIT) > LIMIT - 1e-9 and is_person(m, info(r, y), r["villa"])]
def near_mark(r, p):
    q = [(d(m, p), y) for y, m in enumerate(r["found"]) if d(m, p) <= 1] if r else []
    return min(q)[1] if q else None
def suspects(r1):
    """the 4 places to stay at, chosen from round 1 only"""
    tot = [m[2] + r1["low"] for m in r1["found"]]; order = sorted(range(len(tot)), key=lambda y: -tot[y]); sus = [y for y in order if tot[y] <= SURE][:NSUS]; place = []
    rank = lambda y: [int(p) for p in np.argsort(r1["info"][y]["ev"])[::-1]]
    for y in sus: place += [p for p in rank(y) if p not in place][:PER]
    for y in sus + order: place += [p for p in rank(y) if p not in place][: max(0, NSUS * PER - len(place))]
    place += [p for p in (0, 8, 16, 24) if p not in place][: max(0, NSUS * PER - len(place))]
    return place[:NSUS * PER]
def two(r1, r2, copies):
    """score of a round-1 mark = its evidence + what the 4 parked places add. copies = 1: one 480 s listen (breathing steady); 4: four unrelated 120 s listens (not steady)"""
    place = suspects(r1); out = []
    for y, m in enumerate(r1["found"]):
        z = near_mark(r2, m); s = m[2] + r1["low"] + (copies * sum(r2["info"][z]["ev"][p] for p in place) if z is not None else 0.0)
        if s > LIMIT and is_person([m[0], m[1], s - LIMIT, m[3], m[4]], info(r2, z) if z is not None else info(r1, y), r1["villa"]):
            own, lead = list(r1["info"][y]["own"]), dict(info(r1, y).get("lead") or {})
            if z is not None:          # only the 4 parked places may bring anything from round 2
                l2 = info(r2, z).get("lead") or {}
                for p in place: own[p] = r2["info"][z]["own"][p]; lead[str(p)] = l2.get(str(p))
            out.append((m[0], m[1], opposite(own, lead, r1["villa"])))
    return out
def score(recs, marks):
    """one row per body (found or not), false and cat marks per floor"""
    B, F = [], []
    for r, M in zip(recs, marks):
        u, w = set(), set()
        for q, x, y in sorted((d(p, m), x, y) for x, p in enumerate(r["people"]) for y, m in enumerate(M)):
            if q <= 1 and x not in u and y not in w: u.add(x); w.add(y)
        rest = [m for y, m in enumerate(M) if y not in w]; cat = [m for m in rest if d(m, r["cat"]) <= 1]; F.append((len(rest) - len(cat), int(bool(cat))))
        for x, p in enumerate(r["people"]): B.append((r["post"][x], x in u, (r["villa"], r["floor"], round(p[0], 1), round(p[1], 1))))
    return B, np.array(F)
def report(name, recs, marks):
    one_report("rule 1 | " + name, recs, marks)
    for v in ("G501", "G502"):
        k = [j for j, r in enumerate(recs) if r["villa"] == v]
        if k: one_report(f"rule 2 'person' | {name} | {v}" + (" (half fair: rule came from G501)" if v == "G501" else " (fair)"), [recs[j] for j in k], [[m for m in marks[j] if m[2]] for j in k])
    one_report("rule 2 'person' | " + name + " | both", recs, [[m for m in M if m[2]] for M in marks])
def one_report(name, recs, marks):
    B, F = score(recs, marks); spots = sorted({b[2] for b in B}); G = [[b for b in B if b[2] == s] for s in spots]; rng = np.random.default_rng(1); out = []
    for p in POSTS:
        n = sum(b[0] == p for b in B); k = sum(b[1] for b in B if b[0] == p); boot = []
        for _ in range(3000):
            v = [b[1] for g in rng.integers(0, len(G), len(G)) for b in G[g] if b[0] == p]; boot.append(np.mean(v) if v else np.nan)
        lo, hi = np.nanquantile(boot, [.025, .975]); out.append(f"{p} {k}/{n} = {k / max(n, 1):.2f} [{lo:.2f},{hi:.2f}]")
    ff = F[:, 0].mean(); boot = [F[rng.integers(0, len(F), len(F)), 0].mean() for _ in range(3000)]; lo, hi = np.quantile(boot, [.025, .975])
    print(f"{name}: " + ", ".join(out) + f"\n    false people {int(F[:, 0].sum())} on {len(F)} floors = {2 * ff:.2f} per house of two floors [{2 * lo:.2f},{2 * hi:.2f}]; cat floors {int(F[:, 1].sum())}; spots {len(spots)}")
def pair_up(a, b):
    k = {(r["villa"], r["floor"], r["draw"]): r for r in b}; out = [k[(r["villa"], r["floor"], r["draw"])] for r in a]
    for r, q in zip(a, out): assert r["people"] == q["people"], "runs do not hold the same bodies"
    return out
def main():
    if sys.argv[1] == "prove":
        R = load("results/oneside/around/people/v4/s3/echo/own_*.jsonl"); report("saved records, old distances, 32 places x 120 s", R, [equal(r) for r in R]); return
    D = sys.argv[2]
    for tag, b in (("no extra gain", ""), ("+10 dB, stand-in for 8 receivers", "b10_")):
        print(f"\n== 1.0 m, {tag} ==")
        e120, r1, e480 = load(f"{D}/near_{b}120_*.jsonl"), load(f"{D}/near_{b}r1_60_*.jsonl"), load(f"{D}/near_{b}480_*.jsonl")
        if e120: report("equal time, 32 x 120 s", e120, [equal(r) for r in e120])
        else: print("near_%s120 missing" % b)
        if r1 and e480: report("MAIN two rounds, steady breathing (32 x 60 s + 4 x 480 s)", r1, [two(x, y, 1) for x, y in zip(r1, pair_up(r1, e480))])
        else: print("two rounds, steady: runs missing, NOT SCORED")
        if r1 and e120: report("two rounds, breathing not steady (parked places = 4 unrelated 120 s)", r1, [two(x, y, 4) for x, y in zip(r1, pair_up(r1, e120))])
        else: print("two rounds, not steady: runs missing, NOT SCORED")
    print("\n== houses with no person ==")
    for f in sorted(glob.glob(f"{D}/empty_*.jsonl")):
        t = [r["top"] for r in load(f)]; print(f"noise only {f.split('/')[-1]}: {sum(x > LIMIT for x in t)} of {len(t)} floors over the limit, highest {max(t):.1f}")
    M = load(f"{D}/moving_120_*.jsonl")
    if M:
        for v in ("G501", "G502"):
            E = [equal(r) for r in M if r["villa"] == v]
            for name, n in (("rule 1", sum(map(len, E))), ("rule 2 'person'", sum(m[2] for e in E for m in e))):
                if E: print(f"fan and curtain moving, nobody, {v}, {name}: {n} false on {len(E)} floors = {2 * n / len(E):.2f} per house")
    else: print("fan and curtain: NOT RUN, so the false-people kill line cannot be passed")
if __name__ == "__main__": main()
