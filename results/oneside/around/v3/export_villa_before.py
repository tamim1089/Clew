"""Data for app/villa.html: one simulated villa, as the radar drew it and as it really is. Nothing is guessed between the two.
Usage: VILLA=G41 HARD=1 PYTHONPATH=sim:sim/lab python tools/export_villa.py <front maps> <side maps> [soft maps]     writes app/villas/<villa>.json
found: wall runs from the marks (gaps up to 0.35 m joined, marks within 0.15 m in depth drawn as one wall), tidied by tidy.py. wall_score: metres of real inner wall found, metres of real wall, metres drawn, metres drawn where no wall stands. filled: the stretch between runs on the same line, which the radar did not see."""
import os, sys, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "sim"), os.path.join(ROOT, "sim", "lab")]
import numpy as np


def rects(m, g=0.1):
    """A yes/no grid as few rectangles [x0, x1, y0, y1], in metres."""
    m = m.copy(); out = []
    for i, j in np.argwhere(m):
        if not m[i, j]: continue
        b = j
        while b < m.shape[1] and m[i, b]: b += 1
        a = i
        while a < m.shape[0] and m[a, j:b].all(): a += 1
        m[i:a, j:b] = False; out.append([round(float(q) * g, 2) for q in (i, a, j, b)])
    return out


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        t = np.random.default_rng(1).random((30, 20)) > 0.4; u = np.zeros_like(t, int)
        for x0, x1, y0, y1 in rects(t, 1): u[int(x0):int(x1), int(y0):int(y1)] += 1
        assert (u == t).all()
        print("selftest ok"); sys.exit()
    import house_plan as H, doors as DR, furniture as FU, shadows as SH
    P, V = H.P, H.V; v = os.environ["VILLA"]; floors = []; soft = sys.argv[3] if len(sys.argv) > 3 else ""      # soft maps: version 3 of the wall rule (lines.py)
    os.environ.setdefault("UPCUT", "1")
    import lines as LN, house_plan3 as H3, things_fit as TF, tidy as TY, lines_up as LU, floor_check as FC, open_doors as OD
    for fl in (0, 1):
        ready = soft and all(os.path.exists(f"{soft}/spray_{v}_h_{q}{'up' if fl else ''}_cf0.3_rep.bin") for q in ("west", "east", "back")); z0 = 3.5 * fl; own = "f_" if fl else "g_"
        D = (LU.plan_up(sys.argv[1], sys.argv[2], soft) if fl else LN.plan(sys.argv[1], sys.argv[2], soft, LN.TH, 0)) if ready else (H3 if fl else H).plan(sys.argv[1], sys.argv[2], fl)
        if fl and not len(D["x"]) + len(D["y"]): break                       # upper floor not scanned
        W = {a: TY.runs(D[a], gap=0.35) for a in "xy"}; feet = not fl and ready and all(os.path.exists(f"{soft}/spray_{v}_h_{q}foot_cf0.3_rep.bin") for q in ("west", "east", "back")); strict = dict(H.plan(sys.argv[1], sys.argv[2], 0)) if feet else None; W = FC.floor_check(W, strict, soft)[0] if feet else W; W, free = TY.tidy(W, P.A.W, P.A.DEPTH) if ready and not fl else (W, []); link = lambda R: [[round(p[0], 2), round(p[2], 2), round(q[1], 2)] for i, p in enumerate(R) for q in R[i + 1:] if abs(p[0] - q[0]) < 0.05 and 0 < q[1] - p[2] <= 2.0]     # wider gaps are open floor as far as the radar knows
        S = {a: sorted(W[a]) for a in W}; (sx, fx), (sy, fy) = (([[round(q, 2) for q in r[:3]] for r in S[a]], link(S[a])) for a in "xy"); low = lambda b: z0 <= b[4] < z0 + 2.4 and b[5] < z0 + 3.0 and b[2] > 0
        walls = [dict(axis=w["axis"], at=w["at"], pieces=[[round(float(p[0]), 2), round(float(p[1]), 2), round(max(p[2] - z0, 0), 2), round(p[3] - z0, 2)] for p in V.wall_pieces(w) if p[2] < z0 + 3.4 and p[3] > z0 + 0.01], outer=not w["name"].startswith(("g_", "f_")))
                 for w in V.WALLS if w["name"].startswith(own) or not w["name"].startswith(("g_", "f_"))]
        things = [dict(box=[round(float(q) - (z0 if i > 3 else 0), 2) for i, q in enumerate(f["box"])], cls="door" if "door" in f["name"] else "thing", name=f["name"]) for f in V.FURNITURE if low(f["box"])]
        M = OD.load(soft, strict) if feet else {}; gap = [[*g[:4], "open"] for g in OD.doorways(TY.tidy(FC.floor_check({a: TY.runs(D[a]) for a in "xy"}, strict, soft)[0], P.A.W, P.A.DEPTH)[0], M)] if M else []; low_scan = not fl and any(DR.low(sys.argv[2], s) is not None for s in FU.SIDES); hard = FU.blobs(sys.argv[1], sys.argv[2]) if low_scan else []
        if low_scan and ready and all(os.path.exists(f"{soft}/spray_{v}_h_{q}foot_cf0.3_rep.bin") for q in ("west", "east", "back")):      # version 3 of the furniture rule
            K = json.load(open(os.path.join(ROOT, "results/oneside/around/v3/things.json"))); sure = lambda f: 1 / (1 + np.exp(-np.dot(K["w"], np.r_[1, (np.array(f["x"]) - K["mu"]) / K["sd"]])))
            hard = [dict(box=f["box"], strong=1.0) for f in TF.clues(D, soft, sys.argv[2], sys.argv[1]) if sure(f) > 0.5]
        for a, at, p, q, _ in free:                                          # a short wall that touches nothing is a piece of furniture seen from the front (tidy.py)
            b = [p, q, at - .25, at + .25] if a == "x" else [at - .25, at + .25, p, q]
            if low_scan and not any(min(b[1], h["box"][1]) > max(b[0], h["box"][0]) and min(b[3], h["box"][3]) > max(b[2], h["box"][2]) for h in hard): hard.append(dict(box=[round(float(z), 2) for z in b], strong=1.0))
        clear = SH.extra(sys.argv[1], sys.argv[2], hard)[1] if low_scan else None      # shadow boxes failed on new villas (2 of 7 right): only the clear floor is used
        extra = dict(doors=gap, blocks=[b["box"] for b in hard], unseen=rects(~clear), low=low_scan, door_score=OD.score(gap) if M else None, thing_score={k: q for k, q in FU.score(hard).items() if k != "things"}) if low_scan else dict(doors=[], blocks=[], low=False)
        floors.append(dict(extra, found=dict(x=sx, y=sy), filled=dict(x=fx, y=fy), truth=dict(walls=walls, things=things), wall_score=[round(q, 1) for q in TY.score(W, {a: [(float(w["at"]), [(float(p[0]), float(p[1])) for p in V.wall_pieces(w) if p[2] <= P.ZT + z0 <= p[3]]) for w in V.WALLS if w["axis"] == a and w["name"].startswith(own)] for a in "xy"})]))
    f = os.path.join(ROOT, f"results/oneside/around/people/{v}.sep60")
    if os.path.exists(f):                                                    # one draw: 3 people, a cat and a shoe standing in this villa, 60 s of listening per place
        r = min((json.loads(l) for l in open(f)), key=lambda q: q["draw"]); mark = [q for q in r["found"] if q[2] >= 0]; near = lambda q, t: any(np.hypot(q[0] - x, q[1] - y) <= 1 for x, y in t); who = [q[:2] for q in mark if q[4] >= 1]
        floors[0].update(people=who, bodies=[q[:2] for q in mark if q[4] < 1], people_score=dict(people=3, found=sum(near(x, who) for x in r["people"]), wrong=sum(not near(q, r["people"]) for q in who))); floors[0]["truth"].update(people=r["people"], cat=r["cat"])
    json.dump(dict(status="simulated", villa=v, rule=3 if soft and os.path.exists(f"{soft}/spray_{v}_h_back_cf0.3_rep.bin") else 2, width=P.A.W, depth=P.A.DEPTH, floors=floors), open(os.path.join(ROOT, "app", "villas", v + ".json"), "w")); print(v, len(floors), "floor(s),", *[f"{len(f['found']['x'])}+{len(f['found']['y'])} runs" for f in floors])
