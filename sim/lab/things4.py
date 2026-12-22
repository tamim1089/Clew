"""Furniture as boxes with a true width, a depth and a height class, from the shared store of doors4.py. Simulated.
Faces are found at foot height (0.35 to 0.65 m) and at door height (1.5 to 1.8 m) from three sides. Faces of one piece from several sides are joined: the opposite side gives the far edge, the back gives the other direction.
An antenna gets the straight echo of an upright face only when the face reaches the antenna's height, so the highest row that sees it gives the height class: low (under 1 m) or tall (1.5 m or more).
Usage: python things4.py fit <store> [out.json]     python things4.py find <store> <model.json> <villa>"""
import sys, os, json, glob, pickle
import numpy as np
from things_fit import fit
DX, DY = .1, .05; GAP, C1 = 2.0, None; FOOT, MID, TOPR = (.35, .5, .65), (1.5, 1.65, 1.8), (2.0, 2.15, 2.3)


def frame(C, s):
    """(length along, length across) and the wall marks of the same direction in the side's own frame."""
    ax = "x" if s == "back" else "y"; w, far = (C["W"], C["DEPTH"]) if s == "back" else (C["DEPTH"], C["W"]); m = C["D"][ax]; o = m[:, 1] if s == "west" else far - m[:, 1]; return w, far, np.c_[m[:, 0], o] if len(m) else np.zeros((0, 2))


def grid(d, w, D):
    nx, ny = int(np.ceil(w / DX)), int(np.ceil(D / DY)); d = d[(d[:, 0] > 0) & (d[:, 0] < w) & (d[:, 1] > .3) & (d[:, 1] < D - .3)]; G = np.zeros((nx, ny), bool); i, j = (d[:, 0] / DX).astype(int).clip(0, nx - 1), np.floor(d[:, 1] / DY).astype(int)
    for q in (-1, 0, 1): ok = (j + q >= 0) & (j + q < ny); G[i[ok], (j + q)[ok]] = True
    return G


def shares(C): return {(s, z): grid(C["M"][s][z], *frame(C, s)[:2]).mean(0) for s in C["M"] for z in FOOT + MID if len(C["M"][s][z])}


def table(stores):
    S = [shares(C) for C in stores]; T = {}
    for z in FOOT + MID:
        q = [x[k] for x in S for k in x if k[1] == z]
        if q: n = 220; T[z] = np.median([np.pad(a, (0, max(0, n - len(a))))[:n] for a in q], 0)
    return T


XB, DULL, SEP, C1 = .05, .3, .35, 0.174
CLUES = ("foot evidence", "door-height evidence", "strength foot", "strength door height", "own depth", "width", "wall behind", "walls between", "weakest row", "foot rows seen", "door-height rows seen", "two-metre rows seen", "above 2.5 m seen", "marks from another side", "near a wall behind", "second face behind", "wide", "weaker edge contrast", "stronger edge contrast", "plateau", "flat", "door height: weaker edge", "stronger edge", "plateau", "flat", "raw width", "leak past the front", "first metre", "both", "depth seen at the corner")


def stretches(E, th, least, most):
    S = []
    for j in range(E.shape[1]):
        e = E[:, j].copy()
        while True:
            c = np.r_[0, np.cumsum(e)]; lo = np.minimum.accumulate(c); b = int(np.argmax(c - lo)); v = c[b] - lo[b]
            if v < th: break
            a = int(np.argmin(c[:b + 1])); S.append((float(v), j, a, b)); e[a:b] = -1e6
    S.sort(reverse=True); keep = []
    for v, j, a, b in S:
        if not least <= (b - a) * DX <= most: continue
        if any(abs(k - j) * DY < SEP and min(b, q) - max(a, p) > .3 * (b - a) for _, k, p, q in keep): continue
        keep.append((v, j, a, b))
    return keep


def evidence(C, T, s, zs):
    w, D, m = frame(C, s); E = np.zeros((int(np.ceil(w / DX)), int(np.ceil(D / DY))))
    for z in zs:
        if z not in C["M"][s] or not len(C["M"][s][z]): continue
        G = grid(C["M"][s][z], w, D); ny = G.shape[1]; y = np.arange(ny); share = G.mean(0); p0 = np.array([np.median(share[(np.abs(y - c) * DY > .15) & (np.abs(y - c) * DY < 1.2)]) for c in y]).clip(.03, .45); b = np.zeros(ny); b[:min(ny, 220)] = T[z][:ny]; p0 = np.maximum(p0, b); dull = p0 > DULL; p0 = np.minimum(p0, .8); p1 = np.maximum(.5, p0 + .15); e = np.where(G, np.log(p1 / p0), np.log((1 - p1) / (1 - p0))); e[:, dull] = 0; E += e
    own = (np.arange(E.shape[1]) + .5) * DY; E[:, (own < .3) | (own > D - .4)] = 0; X = (np.arange(E.shape[0]) + .5) * DX; known = []
    for v in np.unique(np.round(m[:, 1], 1)):
        k = np.abs(m[:, 1] - v) < .08
        if k.sum() * XB > 1: known.append((float(np.median(m[k, 1])), int(m[k, 0].min() / DX), int(m[k, 0].max() / DX) + 1))
    for i, x in enumerate(X):
        for q in m[np.abs(m[:, 0] - x) < .15, 1]: E[i, np.abs(own - q) < .3] = -3
    for o, p, q in known:
        for c in (o + GAP, o + GAP - .1, 2 * o, 2 * o - C1): k = np.abs(own - c) < .12; E[max(p, 0):q, k] = np.minimum(E[max(p, 0):q, k], 0)
    return E, own


def rowseen(C, s, zs, a, b, o, tol=.12):
    """Share of the face's steps with a mark, and the median strength, per antenna row."""
    r = []; st = []; n = max(int(round((b - a) / DX)), 1)
    for z in zs:
        d = C["M"][s].get(z, np.zeros((0, 3))); k = (d[:, 0] >= a) & (d[:, 0] < b) & (np.abs(d[:, 1] - o) < tol); r.append(len(np.unique(((d[k, 0] - a) / DX).astype(int))) / n); st.append(float(np.median(d[k, 2])) if k.any() else 0.)
    return r, st


DROP = 6.0; FLOOR = -57.0          # the maps end 60 dB under the scan's strongest echo: a face at the end of the scale has no edges


def level(C, s, o, zs, tol=.12):
    """Mean level per 0.1 m step along one depth, dB (the rows' strongest marks, -60 dB without a mark)."""
    w = frame(C, s)[0]; n = int(np.ceil(w / DX)); q = []
    for z in zs:
        d = C["M"][s][z]; k = (np.abs(d[:, 1] - o) < tol) & (d[:, 0] > 0) & (d[:, 0] < w); p = np.zeros(n); np.maximum.at(p, (d[k, 0] / DX).astype(int), d[k, 2]); q.append(p)
    return np.median(q, 0) * 60 - 60


def edges(C, f, drop=None, extra=.6, zs=None):
    """Extent of the face where its echo stays within drop dB of its plateau: at the edge of a flat plate the straight echo is 6 dB down, because half of it is missing."""
    p = level(C, f["side"], f["own"], zs or FOOT); p = np.convolve(np.r_[p[0], p, p[-1]], (.25, .5, .25), "valid"); i, j = int(round(f["a"] / DX)), int(round(f["b"] / DX)); m = int(extra / DX); c = i + int(np.argmax(p[i:j])); top = np.median(np.sort(p[i:j])[-max(3, (j - i) // 3):]) - (drop or DROP); a = b = c
    while a > max(0, i - m) and (p[a - 1] >= top or (a > 1 and p[a - 2] >= top)): a -= 1
    while b < min(len(p) - 1, j + m) and (p[b + 1] >= top or (b < len(p) - 2 and p[b + 2] >= top)): b += 1
    return a * DX, (b + 1) * DX


def contrast(C, f, a, b, zs):
    """Plateau over what lies 0.2 to 0.6 m past each edge, dB: (weaker edge, stronger edge, plateau, share of the face within 6 dB of it)."""
    p = level(C, f["side"], f["own"], zs); i, j = int(round(a / DX)), max(int(round(b / DX)), int(round(a / DX)) + 1); q = p[i:j]; top = float(np.median(np.sort(q)[-max(2, len(q) // 2):])); l, r = p[max(0, i - 6):max(0, i - 2)], p[j + 2:j + 6]; e = sorted((top - (l.mean() if len(l) else -60), top - (r.mean() if len(r) else -60))); return e[0], e[1], top, float((q > top - 6).mean())


def leak(C, f):
    """Level on the street side of the house front (y from -0.7 to 0.1) at this face's depth, against the face, dB: the metal air-conditioning units outside smear into the first metre."""
    if f["side"] == "back": return -60.
    q = -60.
    for z in FOOT + MID:
        d = C["M"][f["side"]][z]; k = (d[:, 0] < .15) & (np.abs(d[:, 1] - f["own"]) < .45)
        if k.any(): q = max(q, float(np.sort(d[k, 2])[-3:].mean()) * 60 - 60)
    return q - f["x"][19]


def clean(C, F):
    """Two known causes of false faces, found by looking at the strongest ones: copies of a stronger face at the same place along the wall (once more to the house wall: twice the depth; once more to the plot wall: + 2.0 m),
    and metal outside the front that smears round the corner. Copies are dropped, the leak becomes a clue."""
    out = []; F = sorted([f for f in F if max(f["x"][19], f["x"][23]) > FLOOR], key=lambda f: -f["x"][19])
    for f in F:
        cp = 0; o = f["own"]
        for g in F:
            if g is f or g["side"] != f["side"] or g["x"][19] < f["x"][19] + 3: continue
            ov = min(f["b"], g["b"]) - max(f["a"], g["a"]); p = g["own"]
            if ov > .5 * min(f["b"] - f["a"], g["b"] - g["a"]) and p < o - .15 and min(abs(o - 2 * p), abs(o - p - GAP), abs(o - p - GAP + .1), abs(o - 2 * p - GAP)) < .13: cp = 1
        dup = any(g["side"] == f["side"] and abs(g["own"] - o) < .3 and min(f["b"], g["b"]) - max(f["a"], g["a"]) > .5 * (f["b"] - f["a"]) for g in out)
        f["copy"] = cp; l = leak(C, f); f["x"] += [float(np.clip(l, -20, 20)), float(f["side"] != "back" and f["a"] < .8), float(f["side"] != "back" and f["a"] < 1.3 and l > 0)]
        g = depth_at_corner(C, f); f["x"] += [min(g[1], 20.) if g else 0.]
        if not cp and not dup and not (f["side"] != "back" and f["b"] < 1.0 and l > 0): out.append(f)
    return out


def faces(C, T, th=12.):
    out = []
    for s in C["M"]:
        w, D, m = frame(C, s); Ef, own = evidence(C, T, s, FOOT); Em, _ = evidence(C, T, s, MID); found = []
        for E, tag in ((Ef, "foot"), (Ef + Em, "all")):
            for v, j, a, b in stretches(E, th, .4, 3.4): found.append((v, j, a, b, tag))
        found.sort(reverse=True); keep = []
        for v, j, a, b, tag in found:
            if any(abs(k[1] - j) * DY < SEP and min(b, k[3]) - max(a, k[2]) > .5 * min(b - a, k[3] - k[2]) for k in keep): continue
            keep.append((v, j, a, b, tag))
        for v, j, a, b, tag in keep:
            o, a0, b0 = float(own[j]), a * DX, b * DX; f = lambda E: float(E[a:b, max(j - 1, 0):j + 2].sum(0).max()); wl = m[np.abs(m[:, 0] - (a0 + b0) / 2) < .3, 1]; wl = np.unique(np.round(wl, 1)); wl = wl[np.r_[True, np.diff(wl) > .25]] if len(wl) else wl; rf, sf = rowseen(C, s, FOOT, a0, b0, o); rm, sm = rowseen(C, s, MID, a0, b0, o); rt, _ = rowseen(C, s, TOPR, a0, b0, o); rh, _ = rowseen(C, s, (2.55, 2.67, 2.8), a0, b0, o)
            raw = (a0, b0); hold = dict(side=s, own=o, a=a0, b=b0); a0, b0 = edges(C, hold); cf = contrast(C, hold, a0, b0, FOOT); cm = contrast(C, hold, a0, b0, MID)
            back = [float(Ef[a:b, k].sum()) for k in range(j + 7, min(j + 45, Ef.shape[1]))]
            two = 0.
            al, ac = ((a0 + b0) / 2, o + .3) if s == "back" else (o + .3 if s == "west" else C["W"] - o - .3, (a0 + b0) / 2)              # middle of the piece in house coordinates (x, y)
            if s == "back": x, y = al, C["DEPTH"] - ac
            else: x, y = al, ac
            for q in C["M"]:
                if q == s: continue
                l, dd = (x, C["DEPTH"] - y) if q == "back" else (y, x if q == "west" else C["W"] - x); two = max(two, np.mean([len(np.unique((d[k, 0] / DX).astype(int))) / 8 for z in FOOT if len(d := C["M"][q][z]) for k in [(np.abs(d[:, 0] - l) < .4) & (np.abs(d[:, 1] - dd) < .5)]] or [0]))
            behind = wl[wl > o + .3]
            out.append(dict(side=s, own=o, a=a0, b=b0, raw=raw, ev=v, tag=tag, rows=[round(float(z), 2) for z in rf + rm + rt + rh], x=[np.sign(f(Ef)) * np.log1p(abs(f(Ef))), np.sign(f(Em)) * np.log1p(abs(f(Em))), float(np.median(sf)), float(np.median(sm)), o, b0 - a0, float(len(behind) > 0), float((wl < o - .3).sum()), min(rf), float(np.mean(rf)), float(np.mean(rm)), float(np.mean(rt)), float(np.mean(rh)), two, float(len(behind) > 0 and behind[0] - o < .9), float(max(back or [0]) > 10), float(b0 - a0 > 2.6), *cf, *cm, raw[1] - raw[0]]))
    return clean(C, out)


def rect(C, f, deep=.6):
    """A face as a box in house coordinates [x0, x1, y0, y1], drawn deep metres into the room."""
    o0, o1 = f["own"], f["own"] + deep
    return [f["a"], f["b"], C["DEPTH"] - o1, C["DEPTH"] - o0] if f["side"] == "back" else [o0, o1, f["a"], f["b"]] if f["side"] == "west" else [C["W"] - o1, C["W"] - o0, f["a"], f["b"]]


OTHER = ("stairs", "person", "cat")          # real things that are not furniture: counted apart


def walls4(C):
    """Doorways are looked for in the version 4 walls when WALLS4 names a folder of lines4_run.py files, else in the version 3 walls of the store."""
    w = os.environ.get("WALLS4")
    if w: C["R"] = {a: [list(r) for r in q] for a, q in json.load(open(f"{w}/{C['villa']}.json"))["walls"].items()}
    return C


def load(folder, low=True):
    """All stores with door-height scans; the stairs join the list of real things (a staircase is a hard thing one can walk into, the old score did not count it)."""
    import villa_gen as VG
    CS = {}
    for p in sorted(glob.glob(folder + "/G*.pkl")):
        C = pickle.load(open(p, "rb"))
        if low and any(1.65 not in M or not len(M[1.65]) for M in C["M"].values()): continue
        walls4(C)
        st = VG.make(int(C["villa"][1:]))["STAIRS"]; C["truth"]["pieces"].append(dict(name="stairs", cls="stairs", box=(st["x"][0], st["x"][1], VG.STAIR_Y0, VG.STAIR_Y1, 0.0, 3.5))); C["truth"]["pieces"] += [dict(name="cat" if p["name"] == "cat" else "person", cls=p["cls"], box=p["box"]) for p in VG.make(int(C["villa"][1:]))["PEOPLE"] if p["box"][4] < .4]; CS[C["villa"]] = C
    return CS


def depth_at_corner(C, f, least=6.0):
    """things4_depth.py: depth read in the scan at right angles, (m, contrast dB) or None."""
    from things4_depth import read
    g = read(C, f, least); return g if g and .25 < g[0] < 3.3 else None


def join(C, F):
    """Faces of one piece from several sides, joined: [box, faces]. A side face and a back face belong together when they meet in a corner; west and east faces when they stand 0.3 to 3.2 m apart over the same stretch."""
    used = set(); out = []; R = [rect(C, f, .05) for f in F]; order = sorted(range(len(F)), key=lambda i: -F[i].get("p", F[i]["x"][19]))
    for i in order:
        if i in used: continue
        f = F[i]; grp = [i]; r = R[i]; box = None; best = (9, None)
        for j in order:
            if j == i or j in used or F[j]["side"] == f["side"]: continue
            g = F[j]; q = R[j]
            if "back" in (f["side"], g["side"]):
                b, s, w = (r, q, g) if f["side"] == "back" else (q, r, f); x = s[0] if w["side"] == "west" else s[1]; e = abs((b[0] if w["side"] == "west" else b[1]) - x) + abs(b[3] - s[3])       # corner nearest to both radars
                if abs((b[0] if w["side"] == "west" else b[1]) - x) < .4 and abs(b[3] - s[3]) < .4 and e < best[0]: best = (e, j)
            else:
                a, b = (r, q) if f["side"] == "west" else (q, r); d = b[1] - a[0]; ov = min(r[3], q[3]) - max(r[2], q[2]); e = abs(r[2] - q[2]) + abs(r[3] - q[3])
                if .3 < d < 3.2 and ov > .6 * max(r[3] - r[2], q[3] - q[2]) and e < best[0]: best = (e, j)
        if best[1] is not None:
            j = best[1]; q = R[j]; grp.append(j); s = {f["side"]: r, F[j]["side"]: q}
            if "back" in s: b = s["back"]; w = s.get("west") or s.get("east"); box = [min(b[0], w[0]) if "west" in s else b[0], max(b[1], w[1]) if "east" in s else b[1], w[2], max(b[3], w[3])]
            else: box = [s["west"][0], s["east"][1], (r[2] + q[2]) / 2, (r[3] + q[3]) / 2]
        if box is None:
            g = depth_at_corner(C, f)
            if g: box = rect(C, f, g[0]); f["read"] = round(g[0], 2)
        used.update(grp); out.append((box or rect(C, f, DEEP), [F[k] for k in grp]))
    return out


DEEP = 0.6


def owner(C, f, tol=.3):
    """The real piece whose face this is: the face lies on or in it (its near edge within tol) and overlaps half of the shorter width."""
    r = rect(C, f, .05); best = (-1, 0)
    for i, p in enumerate(C["truth"]["pieces"]):
        b = p["box"]; near = b[0] if f["side"] == "west" else b[1] if f["side"] == "east" else b[3]; at = r[0] if f["side"] == "west" else r[1] if f["side"] == "east" else r[3]; lo, hi = (b[0], b[1]) if f["side"] == "back" else (b[2], b[3]); ov = min(hi, f["b"]) - max(lo, f["a"])
        if abs(near - at) < tol and ov > .5 * min(hi - lo, f["b"] - f["a"]) and ov > best[1]: best = (i, ov)
    return best[0]


def prob(X, K): return 1 / (1 + np.exp(-(np.c_[np.ones(len(X)), (X - np.array(K["mu"])) / np.array(K["sd"])] @ np.array(K["w"]))))


def learn(X, y, lam=3.0): mu, sd = X.mean(0), X.std(0) + 1e-6; return dict(mu=mu.tolist(), sd=sd.tolist(), w=fit(np.c_[np.ones(len(X)), (X - mu) / sd], y, lam=lam).tolist())


def old_right(C, box):
    x, y = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2; return [i for i, p in enumerate(C["truth"]["pieces"]) if np.hypot(max(p["box"][0] - x, x - p["box"][1], 0), max(p["box"][2] - y, y - p["box"][3], 0)) < .4]


if __name__ == "__main__" and sys.argv[1] == "fit":
    CS = load(sys.argv[2]); T = table(CS.values()); F = {v: faces(C, T) for v, C in CS.items()}
    for v, C in CS.items():
        for f in F[v]: f["own_i"] = owner(C, f)
    names = sorted({p["name"] for C in CS.values() for p in C["truth"]["pieces"]}); N = sum(len(C["truth"]["pieces"]) for C in CS.values()); al = [(v, f) for v in F for f in F[v]]; print(len(CS), "villas,", N, "pieces,", len(al), "faces,", sum(f["own_i"] >= 0 for _, f in al), "on a piece")
    print("best any rule could do:", len({(v, f["own_i"]) for v, f in al if f["own_i"] >= 0}), {n: sum(any(C["truth"]["pieces"][f["own_i"]]["name"] == n for f in F[v] if f["own_i"] >= 0) for v, C in CS.items()) for n in names})
    X = lambda vs: np.array([f["x"] for v in vs for f in F[v]]); Y = lambda vs: np.array([float(f["own_i"] >= 0) for v in vs for f in F[v]]); vs = list(CS)
    for v in vs: K = learn(X([u for u in vs if u != v]), Y([u for u in vs if u != v])); P = prob(X([v]), K); [f.__setitem__("p", float(p)) for f, p in zip(F[v], P)]
    for t in (.3, .4, .5, .6, .7):
        k = [(v, f) for v, f in al if f["p"] > t]; print(f"faces over {t}: {len(k)}, on a piece {np.mean([f['own_i'] >= 0 for _, f in k]) if k else 0:.2f}, pieces {len({(v, f['own_i']) for v, f in k if f['own_i'] >= 0})} of {N}")
    print({n: round(w, 2) for n, w in zip(CLUES, learn(X(vs), Y(vs))["w"][1:])})
    print("rows that see a real face, share per antenna height, by piece:")
    for n in names:
        q = [f["rows"] for v, f in al if f["own_i"] >= 0 and CS[v]["truth"]["pieces"][f["own_i"]]["name"] == n]; print(f"  {n[2:] if n[:2] == 'g_' else n:14} {len(q):3d}", np.round(np.mean(q, 0), 2) if q else "")
