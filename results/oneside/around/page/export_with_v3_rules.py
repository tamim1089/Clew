"""Data for app/villa.html: one simulated villa, as the radar drew it and as it really is. Nothing is guessed between the two.
Usage: VILLA=G41 HARD=1 PYTHONPATH=sim:sim/lab python tools/export_villa.py <front maps> <side maps> [soft maps]     writes app/villas/<villa>.json
found: wall runs from the marks (gaps up to 0.35 m joined, marks within 0.15 m in depth drawn as one wall), tidied by tidy.py. wall_score: metres of real inner wall found, metres of real wall, metres drawn, metres drawn where no wall stands. shell: the outer walls with their openings, as anyone sees them from the street; taken from the villa's plan, not from the radar. filled: the stretch between runs on the same line, which the radar did not see."""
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


AROUND = os.path.join(ROOT, "results", "oneside", "around")
def frozen(*names):
    """The first of these result files that is there, read; else None."""
    f = next((p for n in names if os.path.exists(p := os.path.join(AROUND, n))), None); return json.load(open(f)) if f else None


def things4(J, W, doors, pieces, other):
    """Boxes and doorways written by things4_house.py, with the same scores as there: a box is right when its middle is within 0.4 m of a real piece, a doorway when its middle is within 0.5 m of a real one on the same wall.
    A box that is tall and at most 0.65 m wide is kept apart (upright): in practice half of these were a standing person, so it is not called furniture."""
    B = [dict(b, person_size=b.get("person_size", b["height"] > 1.4 and min(b["box"][1] - b["box"][0], b["box"][3] - b["box"][2]) <= .65 and max(b["box"][1] - b["box"][0], b["box"][3] - b["box"][2]) <= .65)) for b in J["box_detail"]]
    hit = lambda b, L: {i for i, (x0, x1, y0, y1) in enumerate(L) for x, y in [((b[0] + b[1]) / 2, (b[2] + b[3]) / 2)] if np.hypot(max(x0 - x, x - x1, 0), max(y0 - y, y - y1, 0)) < .4}
    h = [hit(b["box"], pieces) for b in B]; o = [bool(hit(b["box"], other)) for b in B]; G = [d["gap"] + [d["kind"]] for d in J["doorway_detail"] if any(abs(q[0] - d["gap"][1]) < .2 and q[1] < d["gap"][3] and q[2] > d["gap"][2] for q in W[d["gap"][0]])]      # only doorways in a wall that is drawn
    g = [next((i for i, t in enumerate(doors) if t["axis"] == a and abs(t["at"] - at) < .35 and abs((t["a"] + t["b"] - p - q) / 2) < .5), -1) for a, at, p, q, _ in G]; got = {i for i in g if i >= 0}
    return dict(blocks=[b["box"] + [b["height"]] for b in B if not b["person_size"]], upright=[b["box"] + [b["height"]] for b in B if b["person_size"]], doors=G,
                door_score=dict(marks=len(G), right=sum(i >= 0 for i in g), open=sum(not t["shut"] for t in doors), open_found=sum(not doors[i]["shut"] for i in got), shut=sum(t["shut"] for t in doors), shut_found=sum(doors[i]["shut"] for i in got)),
                thing_score=dict(n_things=len(pieces), found=len(set().union(*h)) if h else 0, blobs=len(B), right=sum(bool(q) for q in h), other=sum(not a and b for a, b in zip(h, o))))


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
    import villa_gen as VG; G = VG.make(int(v[1:])); stairs = [round(float(q), 2) for q in (*G["STAIRS"]["x"], VG.STAIR_Y0, VG.STAIR_Y1, 0.0, 3.5)]
    for fl in (0, 1):
        ready = soft and all(os.path.exists(f"{soft}/spray_{v}_h_{q}{'up' if fl else ''}_cf0.3_rep.bin") for q in ("west", "east", "back")); z0 = 3.5 * fl; own = "f_" if fl else "g_"
        boxes = None if fl else frozen(f"things4/v2/{v}.json", f"things4/v1/{v}.json", f"things4/page/{v}.json")      # walls stay version 3 (version 4 drew no less wrong wall on new villas); boxes and doorways: rule 2, else rule 1, else rule 2 with this practice villa left out of the fit
        up = next((p for q in ("test", "plan4") if fl and os.path.exists(p := os.path.join(AROUND, "up4", q, v + ".npz"))), None)      # upper floor version 4 (up4.py save)
        if fl and not up and 111 <= int(v[1:]) <= 120: break                   # its one test is not done yet
        D = {a: q for a, q in np.load(up).items()} if up else (LU.plan_up(sys.argv[1], sys.argv[2], soft) if fl else LN.plan(sys.argv[1], sys.argv[2], soft, LN.TH, 0)) if ready else (H3 if fl else H).plan(sys.argv[1], sys.argv[2], fl)
        if fl and not len(D["x"]) + len(D["y"]): break                       # upper floor not scanned
        W = {a: TY.runs(D[a], gap=0.35) for a in "xy"}; feet = not fl and ready and all(os.path.exists(f"{soft}/spray_{v}_h_{q}foot_cf0.3_rep.bin") for q in ("west", "east", "back")); strict = dict(H.plan(sys.argv[1], sys.argv[2], 0)) if feet else None; W = FC.floor_check(W, strict, soft)[0] if feet else W; W, free = TY.tidy(W, P.A.W, P.A.DEPTH) if ready and not fl else (W, []); link = lambda R: [[round(p[0], 2), round(p[2], 2), round(q[1], 2)] for i, p in enumerate(R) for q in R[i + 1:] if abs(p[0] - q[0]) < 0.05 and 0 < q[1] - p[2] <= 2.0]     # wider gaps are open floor as far as the radar knows
        S = {a: sorted(W[a]) for a in W}; (sx, fx), (sy, fy) = (([[round(q, 2) for q in r[:3]] for r in S[a]], link(S[a])) for a in "xy"); low = lambda b: z0 <= b[4] < z0 + 2.4 and b[5] < z0 + 3.0 and b[2] > 0
        walls = [dict(axis=w["axis"], at=w["at"], pieces=[[round(float(p[0]), 2), round(float(p[1]), 2), round(max(p[2] - z0, 0), 2), round(p[3] - z0, 2)] for p in V.wall_pieces(w) if p[2] < z0 + 3.4 and p[3] > z0 + 0.01], outer=not w["name"].startswith(("g_", "f_")))
                 for w in V.WALLS if w["name"].startswith(own) or not w["name"].startswith(("g_", "f_"))]
        things = [dict(box=[round(float(q) - (z0 if i > 3 else 0), 2) for i, q in enumerate(f["box"])], cls="door" if "door" in f["name"] else "thing", name=f["name"]) for f in V.FURNITURE if low(f["box"])]
        M = OD.load(soft, strict) if feet and not boxes else {}; gap = [[*g[:4], "open"] for g in OD.doorways(TY.tidy(FC.floor_check({a: TY.runs(D[a]) for a in "xy"}, strict, soft)[0], P.A.W, P.A.DEPTH)[0], M)] if M else []; low_scan = not fl and any(DR.low(sys.argv[2], s) is not None for s in FU.SIDES); hard = [dict(box=b["box"], strong=1.0) for b in boxes["box_detail"]] if boxes else FU.blobs(sys.argv[1], sys.argv[2]) if low_scan else []
        if low_scan and ready and not boxes and all(os.path.exists(f"{soft}/spray_{v}_h_{q}foot_cf0.3_rep.bin") for q in ("west", "east", "back")):      # version 3 of the furniture rule
            K = json.load(open(os.path.join(ROOT, "results/oneside/around/v3/things.json"))); sure = lambda f: 1 / (1 + np.exp(-np.dot(K["w"], np.r_[1, (np.array(f["x"]) - K["mu"]) / K["sd"]])))
            hard = [dict(box=f["box"], strong=1.0) for f in TF.clues(D, soft, sys.argv[2], sys.argv[1]) if sure(f) > 0.5]
        for a, at, p, q, _ in free:                                          # a short wall that touches nothing is a piece of furniture seen from the front (tidy.py)
            b = [p, q, at - .25, at + .25] if a == "x" else [at - .25, at + .25, p, q]
            if low_scan and not boxes and not any(min(b[1], h["box"][1]) > max(b[0], h["box"][0]) and min(b[3], h["box"][3]) > max(b[2], h["box"][2]) for h in hard): hard.append(dict(box=[round(float(z), 2) for z in b], strong=1.0))
        clear = SH.extra(sys.argv[1], sys.argv[2], hard)[1] if low_scan else None      # shadow boxes failed on new villas (2 of 7 right): only the clear floor is used
        extra = dict(doors=gap, blocks=[b["box"] for b in hard], unseen=rects(~clear), low=low_scan, door_score=OD.score(gap) if M else None, thing_score={k: q for k, q in FU.score(hard).items() if k != "things"}) if low_scan else dict(doors=[], blocks=[], low=False)
        if boxes and low_scan:
            real = [f["box"][:4] for f in V.FURNITURE if "door" not in f["name"] and f["box"][4] < 1 and f["box"][5] < 3 and f["box"][2] > 0 and f["box"][5] - f["box"][4] > .1]
            extra.update(things4(boxes, W, [dict(axis=w["axis"], at=w["at"], a=a, b=b, shut=any(f["name"] == f"door_{w['name']}_{i}" for f in V.FURNITURE)) for w in V.WALLS if w["name"].startswith("g_") for i, (a, b) in enumerate(w["doors"])], real, [stairs[:4]] + [q["box"][:4] for q in G["PEOPLE"] if q["box"][4] < .4]))
        extra.update(wall_rule=4 if up else 3)
        floors.append(dict(extra, shell=[{k: w[k] for k in ("axis", "at", "pieces")} for w in walls if w["outer"]], found=dict(x=sx, y=sy), filled=dict(x=fx, y=fy), truth=dict(walls=walls, things=things), wall_score=[round(q, 1) for q in TY.score(W, {a: [(float(w["at"]), [(float(p[0]), float(p[1])) for p in V.wall_pieces(w) if p[2] <= P.ZT + z0 <= p[3]]) for w in V.WALLS if w["axis"] == a and w["name"].startswith(own)] for a in "xy"})]))
    floors[0]["truth"].update(stairs=stairs); floors[0]["set"] = "test" if 111 <= int(v[1:]) <= 120 or 48 <= int(v[1:]) <= 60 else "practice"
    R = []
    for q in (f"{v}.people", f"b8/h_{v[1:]}.d"):                                                # people version 3: 120 s of listening per place; draw 0 of the houses with 3 people, a cat and a shoe
        f = os.path.join(AROUND, "people", "v3", q)
        if not R and os.path.exists(f): R = [json.loads(l) for l in open(f)]
    if R:
        r = min(R, key=lambda q: q["draw"]); near = lambda q, t: any(np.hypot(q[0] - x, q[1] - y) <= 1 for x, y, *_ in t); mark = list(zip(r["found"], r["kind"], r["grade"])); who = [q[:2] + [g] for q, k, g in mark if k == "person"]
        floors[0].update(people=who, bodies=[q[:2] for q, k, _ in mark if k != "person"], people_score=dict(people=len(r["people"]), found=sum(near(x, who) for x in r["people"]), wrong=sum(not near(q, r["people"]) for q in who))); floors[0]["truth"].update(people=r["people"], cat=r["cat"])
    else: floors[0]["truth"]["still"] = [[round(float(z), 2) for z in q["box"]] for q in G["PEOPLE"] if q["name"] != "cat" and q["box"][4] < 3]      # the people who stood or lay in the house during the wall scans
    json.dump(dict(status="simulated", villa=v, rule=3 if soft and os.path.exists(f"{soft}/spray_{v}_h_back_cf0.3_rep.bin") else 2, width=P.A.W, depth=P.A.DEPTH, floors=floors), open(os.path.join(ROOT, "app", "villas", v + ".json"), "w")); print(v, len(floors), "floor(s),", *[f"{len(f['found']['x'])}+{len(f['found']['y'])} runs" for f in floors])
