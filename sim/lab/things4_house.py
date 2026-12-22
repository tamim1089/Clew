"""All furniture boxes and doorways of one villa for the page, and their score. Simulated.
fit <store> <model.json> [villas]        fits everything on practice villas and prints the left-out result
house <store> <model.json> <out folder> <villa>    writes one JSON: boxes [x0, x1, y0, y1, height], doorways [axis, at, from, to], details beside them; the truth is not read
score <store> <out folder> <villas...>   compares written files with the truth"""
import sys, os, json, glob, pickle
import numpy as np, things4 as T4, things4_name as NM
from things4_cmp import loo
PART = float(os.environ.get("PART", 1.0)); LAM, TH, DTH = 3.0, float(os.environ.get("TTH", .4)), float(os.environ.get("DTH", .4)); LOWH, TALLH = 0.8, 1.9; TALL = 1.4


def hx(C, f):
    """Clues for the height class: level at 1.5 and 1.65 m under the level at foot height, its edge contrast there, and the share of steps seen there."""
    a, b = f["a"], f["b"]; lf, m = T4.contrast(C, f, a, b, T4.FOOT), T4.contrast(C, f, a, b, (1.5, 1.65)); return [float(np.clip(m[2] - lf[2], -20, 10)), float(np.clip(m[0], -5, 20)), float(np.mean(f["rows"][3:5]))]


def clip(C, f, b):
    """A box whose depth was not seen ends before the next found wall behind its face."""
    w, far, m = T4.frame(C, f["side"]); q = m[(m[:, 0] > f["a"]) & (m[:, 0] < f["b"]), 1]; q = q[q > f["own"] + .15]; return T4.rect(C, f, float(np.clip(q.min() - f["own"] - .05, .2, T4.DEEP))) if len(q) else b


def boxes(C, F, K, th, KN=None):
    """F: faces with p. Joined faces to boxes with a height class; near doubles dropped."""
    out = []
    for b, g in sorted(T4.join(C, [f for f in F if f["p"] > PART * th]), key=lambda q: -max(f["p"] for f in q[1])):
        if max(f["p"] for f in g) <= th: continue
        if any(min(b[1], q["box"][1]) - max(b[0], q["box"][0]) > .1 and min(b[3], q["box"][3]) - max(b[2], q["box"][2]) > .1 for q in out): continue
        pt = float(np.mean(T4.prob(np.array([hx(C, f) for f in g]), K))); f = g[0]; seen = len(g) > 1 or "read" in f; b = b if seen else clip(C, f, b); w = [b[1] - b[0], b[3] - b[2]]; wide = max(w) if len(g) > 1 or "read" in f else f["b"] - f["a"]; tall = pt >= .5; size = ("tall, wide" if wide >= 1.2 else "tall, narrow") if tall else ("low, wide" if wide >= 1.2 else "low, narrow")
        out.append(dict(box=[round(float(np.clip(q, 0, m)), 2) for q, m in zip(b, (C["W"], C["W"], C["DEPTH"], C["DEPTH"]))], height=TALLH if tall else LOWH, p=round(max(f["p"] for f in g), 2), p_tall=round(pt, 2), sides=[f["side"] for f in g], width_axis="x" if f["side"] == "back" else "y", depth_seen=len(g) > 1 or "read" in f, kind=size, person_size=bool(tall and wide <= .65), name=NM.say(KN, NM.clue(C, f)) if KN else None))
    return out


def judge(C, B):
    """One row per box: hit piece or -1, errors."""
    R = []
    for b in B:
        h = T4.old_right(C, b["box"]); q = [i for i in h if C["truth"]["pieces"][i]["name"] not in T4.OTHER]; s = [i for i in h if i not in q]; x = b["box"]; r = dict(v=C["villa"], hit=q, said=b.get("name"), said_right=any(NM.G.get(C["truth"]["pieces"][i]["name"]) == b.get("name") for i in q), stairs=bool(s) and not q, other=C["truth"]["pieces"][s[0]]["name"] if s and not q else None, ps=b.get("person_size"), seen=b["depth_seen"])
        if q:
            ov = lambda i: max(0, min(x[1], C["truth"]["pieces"][i]["box"][1]) - max(x[0], C["truth"]["pieces"][i]["box"][0])) * max(0, min(x[3], C["truth"]["pieces"][i]["box"][3]) - max(x[2], C["truth"]["pieces"][i]["box"][2])); i = max(q, key=ov); t = C["truth"]["pieces"][i]["box"]; dx, dy = abs(x[1] - x[0] - t[1] + t[0]), abs(x[3] - x[2] - t[3] + t[2]); wx = b["width_axis"] == "x"; tw = max(t[1] - t[0], t[3] - t[2]) if b["depth_seen"] else (t[1] - t[0] if wx else t[3] - t[2]); a = ov(i); u = (x[1] - x[0]) * (x[3] - x[2]) + (t[1] - t[0]) * (t[3] - t[2]) - a
            r.update(name=C["truth"]["pieces"][i]["name"], w=dx if wx else dy, d=dy if wx else dx, tw=t[1] - t[0] if wx else t[3] - t[2], td=t[3] - t[2] if wx else t[1] - t[0], tall=t[5] > TALL, got_tall=b["height"] > TALL, iou=a / u, kind=b["kind"], true_kind=("tall, " if t[5] > TALL else "low, ") + ("wide" if tw >= 1.2 else "narrow"))
        R.append(r)
    return R


def summary(R, N, tag):
    k = [r for r in R if r["hit"]]; n = len(R)
    if not k: print(tag, "nothing found"); return
    got = {(r["v"], i) for r in k for i in r["hit"]}; tl = np.array([r["tall"] for r in k]); ok = np.array([r["tall"] == r["got_tall"] for r in k]); m = lambda key, s=k: np.median([r[key] for r in s]); two = [r for r in k if r["seen"]]
    sd = [r for r in R if r['said']]; nm = "; names said " + ", ".join(f"{w} {sum(r['said_right'] for r in sd if r['said'] == w)} of {sum(r['said'] == w for r in sd)} right" for w in NM.SAY) if sd else ""
    print(f"{tag}: {n} boxes, right {len(k) / n:.2f} (with stairs {np.mean([bool(r['hit']) or r['other'] == 'stairs' for r in R]):.2f}, with people and cat too {np.mean([bool(r['hit']) or r['stairs'] for r in R]):.2f}; person-size boxes {sum(bool(r['ps']) for r in R)}, a person {sum(bool(r['ps']) and r['other'] == 'person' for r in R)}, people boxed {sum(r['other'] == 'person' for r in R)}), pieces {len(got)} of {N}; width error {m('w'):.2f} m (always the middle width: {np.median([abs(r['tw'] - np.median([q['tw'] for q in k])) for r in k]):.2f}), depth error {m('d'):.2f} m; seen from two sides {len(two)}" + (f": {m('w', two):.2f} by {m('d', two):.2f} m" if two else "") + f"; height class right {ok.sum()} of {len(ok)} = {ok.mean():.2f} (always the commoner one: {max(tl.mean(), 1 - tl.mean()):.2f}); size kind right {np.mean([r['kind'] == r['true_kind'] for r in k]):.2f}{nm}")


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        CS = T4.load(sys.argv[2]); T = T4.table(CS.values()); F = {v: T4.faces(C, T) for v, C in CS.items()}; vs = list(CS); H = []
        for v in vs:
            for f in F[v]: i = T4.owner(CS[v], f); f["i"] = i; f["v"] = v; f["h"] = hx(CS[v], f)
        P = CS; N = sum(sum(p["name"] not in T4.OTHER for p in C["truth"]["pieces"]) for C in CS.values())
        def models(us): fs = [f for u in us for f in F[u]]; real = [f for f in fs if f["i"] >= 0 and CS[f["v"]]["truth"]["pieces"][f["i"]]["name"] not in T4.OTHER]; return T4.learn(np.array([f["x"] for f in fs]), np.array([float(f["i"] >= 0) for f in fs]), LAM), T4.learn(np.array([f["h"] for f in real]), np.array([float(CS[f["v"]]["truth"]["pieces"][f["i"]]["box"][5] > TALL) for f in real]), 1.0), NM.model([(NM.clue(CS[f["v"]], f), NM.G[n]) for f in real if (n := CS[f["v"]]["truth"]["pieces"][f["i"]]["name"]) in NM.G])
        KH = {}; KN = {}
        for v in vs: K, KH[v], KN[v] = models([u for u in vs if u != v]); [f.__setitem__("p", float(p)) for f, p in zip(F[v], T4.prob(np.array([f["x"] for f in F[v]]), K))]
        print(len(vs), "practice villas, each left out of its own fit")
        for th in (.3, .35, .4, .45, .5, .6): summary([r for v in vs for r in judge(CS[v], boxes(CS[v], F[v], KH[v], th, KN[v]))], N, f"score over {th}")
        K, Kh, Kn = models(vs); json.dump(dict(status="simulated", villas=vs, face=K, height=Kh, name=Kn, table={str(k): t.tolist() for k, t in T.items()}, th=TH, clues=T4.CLUES), open(sys.argv[3], "w"))
    elif sys.argv[1] == "house":
        import doors4_find as D4
        v = sys.argv[5]; C = pickle.load(open(f"{sys.argv[2]}/{v}.pkl", "rb")); C.pop("truth"); T4.walls4(C); K = json.load(open(sys.argv[3])); T = {float(k): np.array(t) for k, t in K["table"].items()}; F = T4.faces(C, T); P = T4.prob(np.array([f["x"] for f in F]), K["face"]); [f.__setitem__("p", float(p)) for f, p in zip(F, P)]; B = boxes(C, F, K["height"], K["th"]); D = []
        if "door" in K and any(len(C["M0"][s].get(1.65, [])) for s in C["M0"]): cs = D4.cands(C, T); D = [dict(gap=k["gap"], kind="open" if D4.is_open(K["door"]["kind"], k) >= .5 else "shut", p=round(k["p"], 2)) for k in D4.pick(cs, D4.score(np.array([c["x"] for c in cs]), K["door"]), K["door"]["th"])]
        os.makedirs(sys.argv[4], exist_ok=True); json.dump(dict(status="simulated", villa=v, boxes=[b["box"] + [b["height"]] for b in B], doorways=[d["gap"] for d in D], box_detail=B, doorway_detail=D, fitted_on="villas " + " ".join(K["villas"]) + (", this villa left out" if v not in K["villas"] else ", THIS VILLA AMONG THEM"), note="Found by the radar rules only. Depth is measured when depth_seen is true, else drawn as 0.6 m. Height is a class: low 0.8 m, tall 1.9 m."), open(f"{sys.argv[4]}/{v}.json", "w")); print(v, len(B), "boxes,", len(D), "doorways")
    else:
        import doors4_find as D4
        R = []; N = 0; dm = dr = 0; f = {0: set(), 1: set()}; tot = {0: 0, 1: 0}; kd = []; we = []; lk = []
        for v in sys.argv[4:]:
            C = T4.load(sys.argv[2], low=False)[v]; J = json.load(open(f"{sys.argv[3]}/{v}.json")); r = judge(C, J["box_detail"]); R += r; n = sum(p["name"] not in T4.OTHER for p in C["truth"]["pieces"]); N += n; summary(r, n, v); T = C["truth"]["doors"]; G = D4.label(C, [dict(k) for k in J["doorway_detail"]]); q = set()
            for t in T: tot[int(t["shut"])] += 1
            for g in G:
                dm += 1; lk.append(D4.luck(g, T, C["W"] if g["gap"][0] == "x" else C["DEPTH"]))
                if g["hit"] >= 0: t = T[g["hit"]]; dr += 1; f[int(t["shut"])].add((v, g["hit"])); kd.append((g["kind"] == "shut") == t["shut"]); we.append(abs(g["gap"][3] - g["gap"][2] - t["b"] + t["a"])); q.add(g["hit"])
            print(f"    doorways: {len(G)} marks, {sum(g['hit'] >= 0 for g in G)} right, found {len(q)} of {len(T)}")
        summary(R, N, "ALL"); print(f"ALL doorways: {dm} marks, {dr / max(dm, 1):.2f} right (luck {np.mean(lk) if lk else 0:.2f}), open {len(f[0])} of {tot[0]}, shut {len(f[1])} of {tot[1]}, open or shut told right {np.mean(kd) if kd else 0:.2f}, width error {np.median(we) if we else 0:.2f} m")
