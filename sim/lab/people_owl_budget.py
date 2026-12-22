"""Owl (people helper): signal budget and lever sums from the saved detector runs. Simulated inputs, calculated levers. Reads only per-body echo
(`own`), found marks and positions from results/oneside/around/people/v4/s3/echo; the pair-test field `pairs` is deleted on load and never read.
Usage: python sim/lab/people_owl_budget.py <dir with G501.json G502.json walls> [report]"""
import sys, json, glob, numpy as np
sys.path.insert(0, "sim/lab"); import people_v3_decide as DE
R = "results/oneside/around/people/v4/s3/echo"; GEO = {v: json.load(open(f"{sys.argv[1]}/{v}.json")) for v in ("G501", "G502")}
STOPS = np.load("results/oneside/around/people/v4/s3/cover_G501_0.npz")["stops"]; F1 = 3.5
NQ = {0: 15.0, 1: 15.0, 2: None, 3: None}
def places(v):
    """antenna centre and inward normal of the 32 standing places (house frame)"""
    g = GEO[v]; D = g["DEPTH"]; d = g["DISTS"]; out = []
    for side, q in STOPS:
        side = int(side)
        if side == 0: out.append(((q, -d["front"]), (0, 1), "front"))
        elif side == 1: out.append(((q, D + d["back"]), (0, -1), "back"))
        elif side == 2: out.append(((-d["west"], q * D / D), (1, 0), "west"))
        else: out.append(((15 + d["east"], q), (-1, 0), "east"))
    return out
def walls_between(v, fl, p, a):
    """inner walls crossed by the straight line from body p to antenna a (2D): (solid walls, door leaves)"""
    n = nd = 0
    for w in GEO[v]["walls"]:
        if w["grp"] != "in" or not (w["z"][0] <= fl * F1 + 1.2 <= w["z"][1]): continue
        i = 0 if w["axis"] == "y" else 1; j = 1 - i; da, db = p[i] - w["at"], a[i] - w["at"]
        if da * db >= 0: continue
        x = p[j] + (a[j] - p[j]) * da / (da - db)
        if not (w["a"] <= x <= w["b"]): continue
        if any(d0 <= x <= d1 for d0, d1 in w["doors"]): nd += 1
        else: n += 1
    return n, nd
def element_db(dx, dy, dz, nrm):
    """TR 38.901 element gain (dB, max 8) towards a direction, boresight = inward normal, horizontal"""
    bx, by = nrm; fwd = dx * bx + dy * by; side = dx * by - dy * bx; phi = np.degrees(np.arctan2(side, fwd)); th = np.degrees(np.arccos(dz / np.sqrt(dx * dx + dy * dy + dz * dz)))
    ah = min(12 * (phi / 65) ** 2, 30); av = min(12 * ((th - 90) / 65) ** 2, 30); return 8 - min(ah + av, 30)
def dist_gain(v, fl, pos, post, dnew):
    """per place: echo power ratio when the antennas stand dnew from the house wall instead of the old distance (spreading R^-4 and element pattern both ways)"""
    z = fl * F1 + (0.2 if post == "lying" else 1.2); za = fl * F1 + 1.3; out = []
    for (a, nrm, side) in places(v):
        old = np.array(a, float); new = old.copy()
        if side == "front": new[1] = -dnew
        elif side == "back": new[1] = GEO[v]["DEPTH"] + dnew
        elif side == "west": new[0] = -dnew
        else: new[0] = 15 + dnew
        r = []
        for q in (old, new):
            dx, dy, dz = pos[0] - q[0], pos[1] - q[1], z - za; rr = np.sqrt(dx * dx + dy * dy + dz * dz); r.append(-40 * np.log10(rr) + 2 * element_db(dx, dy, dz, nrm))
        out.append(10 ** ((r[1] - r[0]) / 10))
    return np.array(out)
def load():
    B, FL = [], []
    for f in sorted(glob.glob(R + "/own_G50?_*.jsonl")):
        for l in open(f):
            r = json.loads(l); r.pop("pairs", None); v = r["villa"]
            ok = [y for y, (m, i) in enumerate(zip(r["found"], r["info"])) if DE.W[0] + float(np.dot(DE.W[1:], DE.feat(m, dict(i, **r["full"][y]), v)[1])) >= DE.KCUT]
            M = r["found"]; used_p, used_m, pair = set(), set(), {}
            for q, x, y in sorted((np.hypot(p[0] - M[y][0], p[1] - M[y][1]), x, y) for x, p in enumerate(r["people"]) for y in ok):
                if q <= 1 and x not in used_p and y not in used_m: used_p.add(x); used_m.add(y); pair[x] = (y, q)
            for x in range(3):
                pos = r["people"][x]; B.append(dict(v=v, fl=r["floor"], draw=r["draw"], post=r["post"][x], pos=pos, own=np.array(r["own"][x]), found=x in pair, mark=M[pair[x][0]][:2] if x in pair else None, err=pair[x][1] if x in pair else None))
            FL.append(dict(v=v, fl=r["floor"], draw=r["draw"], people=r["people"], cat=r["cat"], marks=[M[y] for y in ok], matched=used_m, ok=ok, rec=r))
    return B, FL
EDGES = [0, 10, 20, 40, 80, 160, 1e30]
def curve(B):
    """share found against summed echo, measured in these same runs, and a smooth logistic fit in log10"""
    S = np.array([b["own"].sum() for b in B]); h = np.array([b["found"] for b in B], float)
    x = np.log10(S + 0.1); w = np.zeros(2); X = np.c_[np.ones_like(x), x]
    for _ in range(60):
        p = 1 / (1 + np.exp(-X @ w)); H = (X * (p * (1 - p))[:, None]).T @ X + 1e-6 * np.eye(2); w = w + np.linalg.solve(H, X.T @ (h - p))
    return S, h, w
P = lambda s, w: 1 / (1 + np.exp(-(w[0] + w[1] * np.log10(np.asarray(s) + 0.1))))
def main():
    B, FL = load(); S, h, w = curve(B)
    print(f"bodies {len(B)}, found {int(h.sum())}; per posture:", {p: f"{sum(b['found'] for b in B if b['post']==p)}/{sum(b['post']==p for b in B)}" for p in ('standing','sitting','lying')})
    print("found per summed-echo bin", [f"{int(h[(S>=a)&(S<b)].sum())}/{int(((S>=a)&(S<b)).sum())}" for a, b in zip(EDGES[:-1], EDGES[1:])], "logistic fit: half found at summed echo", round(10 ** (-w[0] / w[1]), 1), "slope per decade", round(w[1], 2))
    print("fit check (predicted against counted):", {p: (round(float(P([b['own'].sum() for b in B if b['post']==p], w).mean()), 3), round(np.mean([b['found'] for b in B if b['post']==p]), 3)) for p in ('standing','sitting','lying')})
    SPOTS = {4: [4, 13, 21, 28], 8: [2, 6, 11, 15, 19, 23, 26, 30], 16: list(range(0, 32, 2)), 32: list(range(32))}   # front 0-8, back 9-17, west 18-24, east 25-31
    post = ('standing', 'sitting', 'lying'); idx = {p: [i for i, b in enumerate(B) if b['post'] == p] for p in post}
    DG = {d: [dist_gain(b['v'], b['fl'], b['pos'], b['post'], d) for b in B] for d in (1.0, 0.5)}
    old = {p: np.median([S[i] for i in idx[p]]) for p in post}
    for d in (1.0, 0.5):
        for p in post:
            g = [10 * np.log10((B[i]['own'] * DG[d][i]).sum() / S[i]) for i in idx[p] if S[i] > 1]
            print(f"distance {d} m: summed echo gain for {p} (bodies with echo > 1), dB median {np.median(g):.1f}, 10/90 % {np.quantile(g,.1):.1f} / {np.quantile(g,.9):.1f}, n {len(g)}")
    def share(gain_db=0, d=None, tgain=1.0, k=None):
        q = SPOTS[k] if k else slice(None)
        out = []
        for p in post:
            s = [np.atleast_1d(B[i]['own'] * (DG[d][i] if d else 1))[q].sum() * 10 ** (gain_db / 10) * tgain for i in idx[p]]
            out.append(float(P(s, w).mean()))
        allv = sum(o * len(idx[p]) for o, p in zip(out, post)) / len(B)
        return f"standing {out[0]:.2f} sitting {out[1]:.2f} lying {out[2]:.2f} all {allv:.2f}"
    L = [("as simulated (32 places x 120 s, 1 receiver at a time)", {}),
         ("1.0 m from the wall", dict(d=1.0)), ("0.5 m from the wall", dict(d=0.5)),
         ("4 receivers of the sending row at once (+6.0 dB)", dict(gain_db=6.02)), ("all 8 receivers at once (+9.0 dB)", dict(gain_db=9.03)),
         ("2x2 patch at each receiver (+5 dB, narrower view)", dict(gain_db=5.0)),
         ("480 s, breathing stays in step (x4 energy)", dict(tgain=4.0)), ("480 s, energy detector (x2)", dict(tgain=2.0)),
         ("1.0 m + 4 receivers", dict(d=1.0, gain_db=6.02)), ("1.0 m + 8 receivers", dict(d=1.0, gain_db=9.03)),
         ("1.0 m + 8 receivers + 480 s (x2)", dict(d=1.0, gain_db=9.03, tgain=2.0)),
         ("1.0 m + 8 receivers + 2x2 patches + 480 s (x2)", dict(d=1.0, gain_db=14.0, tgain=2.0)),
         ("0.5 m + 8 receivers + 2x2 patches + 480 s (x4)", dict(d=0.5, gain_db=14.0, tgain=4.0)),
         ("1.0 m + 480 s (x2), 1 receiver", dict(d=1.0, tgain=2.0)), ("1.0 m + 2x2 patches + 480 s (x2), 1 receiver", dict(d=1.0, gain_db=5.0, tgain=2.0))]
    print("\nexpected share found (same threshold rule; false marks not modelled here):")
    for name, k in L: print(f"  {name:55s} {share(**k)}")
    print("\nplans two radars could run at 1.0 m, one analyser each (the fitted curve, then with the lower noise of fewer spots allowed):")
    for name, k, tg, mins in (("4 spots x 8 min", 4, 2.0, 16), ("8 spots x 2 min", 8, 1.0, 8), ("16 spots x 2 min", 16, 1.0, 16), ("32 spots x 2 min", 32, 1.0, 32), ("32 spots x 8 min", 32, 2.0, 128)):
        easy = 10 * np.log10(np.sqrt(32 / k))
        print(f"  {name:18s} {mins:4d} min  {share(d=1.0, tgain=tg, k=k)}   | allowed: {share(d=1.0, tgain=tg, k=k, gain_db=easy)}")
        print(f"  {'  with 8 chains':18s} {'':8s} {share(d=1.0, tgain=tg, k=k, gain_db=9.03)}   | allowed: {share(d=1.0, tgain=tg, k=k, gain_db=9.03 + easy)}")
    print("\nsame, but every gain added as plain dB (no distance geometry):", "  ".join(f"+{g} dB: {share(gain_db=g)}" for g in (10, 15, 20, 25, 30)))
    for p in post:
        need = []
        for target in (0.5, 0.9, 0.99):
            lo, hi = -20.0, 80.0
            for _ in range(60):
                m = (lo + hi) / 2; v_ = float(P([S[i] * 10 ** (m / 10) for i in idx[p]], w).mean()); lo, hi = (m, hi) if v_ < target else (lo, m)
            need.append(round(lo, 1) if lo < 79 else '>79')
        print(f"  dB needed for {p}: 50 % {need[0]}, 90 % {need[1]}, 99 % {need[2]} (the 90 and 99 % figures lean on the fitted tail)")
    print("\nsummed echo (10/50/90 %):", {p: np.quantile([S[i] for i in idx[p]], [.1, .5, .9]).round(1).tolist() for p in post})
if __name__ == "__main__": main()
