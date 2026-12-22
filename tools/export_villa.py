"""Data for app/villa.html: one simulated villa, as the radar drew it and as it really is. No radar rule runs here: every part comes from the files named in tools/villa_sources.tsv, and only the scores and the real villa are worked out.
Usage: python tools/export_villa.py G113 [G114 ...]     writes app/villas/<villa>.json      | selftest
found: wall runs [at, from, to]. filled: the stretch of up to 2 m between two runs on one line, which the radar did not see. wall_score: metres of real inner wall found, metres of real wall, metres drawn, metres drawn where no wall stands.
shell: the outer walls with their openings, as anyone sees them from the street; taken from the villa's plan, not from the radar."""
import os, sys, json, subprocess, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); AROUND = os.path.join(ROOT, "results", "oneside", "around")
sys.path[:0] = [os.path.join(ROOT, "sim"), os.path.join(ROOT, "sim", "lab")]
import numpy as np


def in_ranges(n, text):
    return any(int(a) <= n <= int(b or a) for a, b in re.findall(r"G(\d+)(?:-G(\d+))?", text))


def sources(v, table=None):
    """part -> dict(file, rule, tested, result): the first line of the table whose file exists."""
    out = {}
    for l in table or open(os.path.join(ROOT, "tools", "villa_sources.tsv")):
        if l.startswith("#") or not l.strip(): continue
        part, f, rule, on, result = (l.rstrip("\n").split("\t") + [""] * 5)[:5]; f = os.path.join(AROUND, f.format(v=v, n=v[1:]))
        if part not in out and os.path.exists(f): out[part] = dict(file=f, rule=rule, tested=in_ranges(int(v[1:]), on), result=result)
    return out


def walls_of(f, TY):
    if f.endswith(".npz"): return {a: [list(map(float, r[:3])) for r in TY.runs(q, gap=0.35)] for a, q in np.load(f).items() if a in "xy"}
    return {a: [r[:3] for r in q] for a, q in json.load(open(f))["walls"].items()}


def doors_of(f):
    J = json.load(open(f)); return [d["gap"] + [d["kind"]] for d in J["doorway_detail"]] if "doorway_detail" in J else J.get("doorways")      # None: nobody looked


def boxes_of(f):
    """[x0, x1, y0, y1, height or None, name or None]. A name is passed on only when the rule calls it sure. Tall and at most 0.65 m wide: 'upright', because half of these were a standing person in practice."""
    J = json.load(open(f)); out = []
    for b in J["box_detail"] if "box_detail" in J else [dict(box=q[:4], height=q[4] if len(q) > 4 else None) for q in J.get("boxes") or []]:
        h, w = b["height"], max(b["box"][1] - b["box"][0], b["box"][3] - b["box"][2]); up = b.get("person_size", bool(h and h > 1.4 and w <= .65)); out.append([*b["box"], h, "upright" if up else b.get("name") if b.get("name_sure") else None])
    return out


def door_score(G, doors):
    g = [next((i for i, t in enumerate(doors) if t["axis"] == a and abs(t["at"] - at) < .35 and abs((t["a"] + t["b"] - p - q) / 2) < .5), -1) for a, at, p, q, _ in G]; got = {i for i in g if i >= 0}
    return dict(marks=len(G), right=sum(i >= 0 for i in g), open=sum(not t["shut"] for t in doors), open_found=sum(not doors[i]["shut"] for i in got), shut=sum(t["shut"] for t in doors), shut_found=sum(doors[i]["shut"] for i in got))


def thing_score(B, pieces, other):
    """A box is right when its middle is within 0.4 m of a real piece; other: it stands on the stairs, a person or the cat."""
    hit = lambda b, L: {i for i, (x0, x1, y0, y1) in enumerate(L) for x, y in [((b[0] + b[1]) / 2, (b[2] + b[3]) / 2)] if np.hypot(max(x0 - x, x - x1, 0), max(y0 - y, y - y1, 0)) < .4}
    h = [hit(b, pieces) for b in B]; return dict(n_things=len(pieces), found=len(set().union(*h)) if h else 0, blobs=len(B), right=sum(map(bool, h)), other=sum(not a and bool(hit(b, other)) for a, b in zip(h, B)))


def people_of(f):
    """Draw 0 of the houses with 3 people, a cat and a shoe; 120 s of listening per place. Only found, kind and grade are drawn."""
    r = min((json.loads(l) for l in open(f)), key=lambda q: q["draw"]); near = lambda q, t: any(np.hypot(q[0] - p[0], q[1] - p[1]) <= 1 for p in t); mark = list(zip(r["found"], r["kind"], r["grade"])); who = [q[:2] + [g] for q, k, g in mark if k == "person"]
    return dict(people=who, bodies=[q[:2] for q, k, _ in mark if k != "person"], people_score=dict(people=len(r["people"]), found=sum(near(x, who) for x in r["people"]), wrong=sum(not near(q, r["people"]) for q in who))), dict(people=r["people"], cat=r["cat"])


def export(v):
    import house_plan as H, tidy as TY, villa_gen as VG
    P, V = H.P, H.V; S = sources(v); G = VG.make(int(v[1:])); rnd = lambda q: [round(float(z), 2) for z in q]; stairs = rnd((*G["STAIRS"]["x"], VG.STAIR_Y0, VG.STAIR_Y1, 0.0, 3.5)); floors = []
    link = lambda R: [[round(p[0], 2), round(p[2], 2), round(q[1], 2)] for i, p in enumerate(R) for q in R[i + 1:] if abs(p[0] - q[0]) < 0.05 and 0 < q[1] - p[2] <= 2.0]      # wider gaps are open floor as far as the radar knows
    for fl, part in ((0, "walls"), (1, "upper")):
        if part not in S: break
        z0 = 3.5 * fl; own = "f_" if fl else "g_"; W = {a: sorted(r) for a, r in walls_of(S[part]["file"], TY).items()}; inner = lambda w: w["name"].startswith(("g_", "f_"))
        real = [dict(axis=w["axis"], at=w["at"], pieces=[[*rnd(p[:2]), round(max(p[2] - z0, 0), 2), round(p[3] - z0, 2)] for p in V.wall_pieces(w) if p[2] < z0 + 3.4 and p[3] > z0 + .01], outer=not inner(w)) for w in V.WALLS if w["name"].startswith(own) or not inner(w)]
        here = [f for f in V.FURNITURE if z0 <= f["box"][4] < z0 + 2.4 and f["box"][5] < z0 + 3 and f["box"][2] > 0]; pieces = [f["box"][:4] for f in here if "door" not in f["name"] and f["box"][4] < z0 + 1 and f["box"][5] - f["box"][4] > .1]
        F = dict(found={a: [rnd(r) for r in W[a]] for a in "xy"}, filled={a: link(W[a]) for a in "xy"}, shell=[{k: w[k] for k in ("axis", "at", "pieces")} for w in real if w["outer"]],
                 truth=dict(walls=real, things=[dict(box=[round(float(q) - (z0 if i > 3 else 0), 2) for i, q in enumerate(f["box"])], cls="door" if "door" in f["name"] else "thing", name=f["name"]) for f in here]),
                 wall_score=[round(float(q), 1) for q in TY.score(W, {a: [(float(w["at"]), [tuple(map(float, p[:2])) for p in V.wall_pieces(w) if p[2] <= P.ZT + z0 <= p[3]]) for w in V.WALLS if w["axis"] == a and w["name"].startswith(own)] for a in "xy"})])
        if not fl:
            F["truth"]["stairs"] = stairs
            if "doors" in S and doors_of(S["doors"]["file"]) is None: del S["doors"]
            if "doors" in S:
                doors = [d for d in doors_of(S["doors"]["file"]) if any(abs(q[0] - d[1]) < .2 and q[1] < d[3] and q[2] > d[2] for q in W[d[0]])]      # only doorways in a wall that is drawn
                F.update(doors=doors, door_score=door_score(doors, [dict(axis=w["axis"], at=w["at"], a=a, b=b, shut=any(f["name"] == f"door_{w['name']}_{i}" for f in V.FURNITURE)) for w in V.WALLS if w["name"].startswith("g_") for i, (a, b) in enumerate(w["doors"])]))
            if "people" in S: marks, true = people_of(S["people"]["file"]); F.update(marks); F["truth"].update(true)
            else: F["truth"]["still"] = [rnd(q["box"]) for q in G["PEOPLE"] if q["name"] != "cat" and q["box"][4] < 3]      # who stood or lay in the house during the wall scans
            if "floor_seen" in S: F["unseen"] = json.load(open(S["floor_seen"]["file"])).get("unseen")
        k = "upper_furniture" if fl else "furniture"
        if k in S: B = boxes_of(S[k]["file"]); F.update(boxes=B, thing_score=thing_score(B, pieces, [] if fl else [stairs[:4]] + [q["box"][:4] for q in G["PEOPLE"] if q["box"][4] < .4]))
        floors.append(F)
    json.dump(dict(status="simulated", villa=v, set="test" if all(q["tested"] for p, q in S.items() if p != "floor_seen") else "practice", rules={p: {k: q[k] for k in ("rule", "tested", "result")} for p, q in S.items()}, width=P.A.W, depth=P.A.DEPTH, floors=floors), open(os.path.join(ROOT, "app", "villas", v + ".json"), "w"))
    print(v, *[f"{p}: {q['rule']};" for p, q in S.items()])


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        assert in_ranges(113, "G48-G54 G111-G120") and in_ranges(47, "G47") and not in_ranges(55, "G48-G54")
        assert sources("G113", ["walls\tnone/{v}\ta\t\t\n", "walls\t../../../tools/export_villa.py\tb\tG113\tx\n"])["walls"]["rule"] == "b"
        s = door_score([["x", 5.0, 1.0, 2.0, "open"], ["y", 5.0, 1.0, 2.0, "shut"]], [dict(axis="x", at=5.1, a=1.1, b=2.1, shut=True)]); assert (s["marks"], s["right"], s["shut_found"], s["open"]) == (2, 1, 1, 0)
        s = thing_score([[0, 1, 0, 1], [5, 6, 5, 6]], [[1, 2, 0, 1]], [[5, 6, 5, 6]]); assert (s["found"], s["right"], s["other"]) == (0, 0, 1)
        print("selftest ok")
    elif len(sys.argv) == 2 and os.environ.get("VILLA") == sys.argv[1]: export(sys.argv[1])
    else:
        for v in sys.argv[1:]: subprocess.run([sys.executable, "-W", "ignore", __file__, v], env=dict(os.environ, VILLA=v, HARD="1", OMP_NUM_THREADS="1", PYTHONPATH=os.pathsep.join(sys.path[:2])), check=True)      # the villa modules read VILLA when they load
