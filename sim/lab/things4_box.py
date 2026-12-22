"""Box of a found face: width from the face, depth from the far side or from the scan at right angles, height class from the highest antenna row that sees it. Measured on practice villas. Simulated. Usage: python things4_box.py measure <store>"""
import sys, glob, pickle
import numpy as np, things4 as T4
DX, DY = .1, .05


def house(C, side, a, b, o):
    """(fixed axis, front position in house coordinates, extent along)"""
    return ("y", C["DEPTH"] - o) if side == "back" else ("x", o if side == "west" else C["W"] - o)


def far_edge(C, E, f, a, b, lo=.3, hi=3.2):
    """Depth of the piece behind the face [m] and its evidence, from the opposite side's own echo of the far face (west and east only)."""
    s = f["side"]; best = (0., 0.)
    if s in ("west", "east"):
        q = "east" if s == "west" else "west"
        if q in E:
            e, own = E[q]; i, j = int(round(a / DX)), int(round(b / DX))
            for k in range(e.shape[1]):
                d = C["W"] - own[k] - f["own"]
                if lo < d < hi:
                    v = float(e[i:j, k].sum()); best = max(best, (v, d))
    return best


def cross(C, E, f, a, b, lo=.3, hi=3.2):
    """Depth from the scan at right angles: its face starts at this face's front, ends at the piece's far edge, and lies on the near end of this face."""
    s = f["side"]; best = (0., 0.)
    if s in ("west", "east") and "back" in E:
        e, own = E["back"]; x = f["own"] if s == "west" else C["W"] - f["own"]
        for k in range(e.shape[1]):
            if abs(C["DEPTH"] - own[k] - b) > .25: continue
            c = np.r_[0, np.cumsum(e[:, k])]; i = int(round(x / DX))
            for m in range(int(lo / DX), int(hi / DX)):
                p, q = (i, i + m) if s == "west" else (i - m, i)
                if p < 0 or q >= len(c): continue
                v = float(c[q] - c[p]); best = max(best, (v, m * DX))
    elif s == "back":
        y = C["DEPTH"] - f["own"]
        for q, at in (("west", a), ("east", C["W"] - b)):
            if q not in E: continue
            e, own = E[q]
            for k in np.flatnonzero(np.abs(own - at) <= .25):
                c = np.r_[0, np.cumsum(e[:, k])]; i = int(round(y / DX))
                for m in range(int(lo / DX), int(hi / DX)):
                    if i - m < 0 or i >= len(c): continue
                    v = float(c[i] - c[i - m]); best = max(best, (v, m * DX))
    return best


def tall(f): r = f["rows"]; return float(np.mean(r[3:5])), float(np.mean(r[0:3]))


if __name__ == "__main__":
    CS = T4.load(sys.argv[2]); T = T4.table(CS.values()); R = []
    for v, C in CS.items():
        E = {s: T4.evidence(C, T, s, T4.FOOT) for s in C["M"]}
        for f in T4.faces(C, T):
            i = T4.owner(C, f)
            if i < 0: continue
            p = C["truth"]["pieces"][i]; b = p["box"]; w, d = (b[1] - b[0], b[3] - b[2]) if f["side"] == "back" else (b[3] - b[2], b[1] - b[0]); e0, e1 = f['a'], f['b']; t, foot = tall(f); R.append(dict(v=v, i=i, name=p["name"], h=b[5], w=w, d=d, w0=f["raw"][1] - f["raw"][0], w1=e1 - e0, far=far_edge(C, E, f, e0, e1), cr=cross(C, E, f, e0, e1), t=t, foot=foot, lf=T4.contrast(C, f, e0, e1, T4.FOOT)[2], lm=T4.contrast(C, f, e0, e1, (1.5, 1.65))[2], cm=T4.contrast(C, f, e0, e1, (1.5, 1.65))[1], two=f["rows"][6:9], ev=f["ev"], n=len([z for z in C["M"][f["side"]]])))
    print("faces joined from two sides:"); er = []; n1 = n2 = 0
    for v, C in CS.items():
        for box, g in T4.join(C, T4.faces(C, T)):
            ii = [T4.owner(C, f) for f in g]
            if len(g) == 2: n2 += 1; ok = ii[0] >= 0 and ii[0] == ii[1]; n1 += ok
            if len(g) == 2 and max(ii) >= 0: p = C["truth"]["pieces"][max(ii)]; b = p["box"]; er.append((ok, abs(box[1] - box[0] - b[1] + b[0]), abs(box[3] - box[2] - b[3] + b[2]))); print("  ", v, p["name"], "both sides right" if ok else "one side right", "true", [round(q, 1) for q in b[:4]], "got", [round(q, 1) for q in box], [f["side"] for f in g])
    print(n2, "pairs,", n1, "of one real piece; size error of those", np.round(np.median([e[1:] for e in er if e[0]], 0), 2) if n1 else "")
    A = lambda k: np.array([r[k] for r in R]); print(len(CS), "villas,", len(R), "real faces"); print("width error, median m: as found", round(np.median(np.abs(A("w0") - A("w"))), 2), " trimmed", round(np.median(np.abs(A("w1") - A("w"))), 2), " bias", round(np.median(A("w1") - A("w")), 2), " luck (one fixed width)", round(np.median(np.abs(np.median(A("w")) - A("w"))), 2))
    print("depth, fixed 0.5 m:", round(np.median(np.abs(.5 - A("d"))), 2), " best fixed", min((round(np.median(np.abs(q - A("d"))), 2), round(q, 2)) for q in np.arange(.3, 2.2, .1)))
    for k in ("far", "cr"):
        for th in (3, 6, 10, 15, 25): z = [r for r in R if r[k][0] > th]; print(f"  depth from {k:4} evidence over {th}: {len(z)} faces, median error {np.median([abs(r[k][1] - r['d']) for r in z]) if z else 0:.2f} m, within 0.3 m {np.mean([abs(r[k][1] - r['d']) < .3 for r in z]) if z else 0:.2f}, fixed 0.8 there {np.median([abs(.8 - r['d']) for r in z]) if z else 0:.2f}")
    y = A("h") > 1.4; print("tall pieces", y.sum(), "of", len(y))
    for nm, c in (("door rows", A("t")), ("door over foot", A("t") - A("foot")), ("level at 1.5 and 1.65 m under foot level", A("lm") - A("lf")), ("level at 1.5, 1.65", A("lm")), ("edge contrast at 1.5, 1.65", A("cm")), ("2.0 row", np.array([r["two"][0] for r in R]))):
        g = [(float(np.mean((c > q) == y)), round(float(q), 2)) for q in np.r_[np.arange(-1, 1.01, .05), np.arange(-60, 40, 1.)]]; print("  height by", nm, "AUC", round(float((c[y][:, None] > c[~y][None]).mean() + .5 * (c[y][:, None] == c[~y][None]).mean()), 2), "best cut", max(g), "luck", round(max(y.mean(), 1 - y.mean()), 2))
    print("one line per piece: name, height, share seen at foot and at 1.5/1.65 m, level difference")
    for r in sorted(R, key=lambda r: (r["h"], r["lm"] - r["lf"])): print(f"  {r['v']} {r['name']:12} h {r['h']:.2f} foot {r['foot']:.2f} door {r['t']:.2f} level {r['lf']:.0f} {r['lm']:.0f} diff {r['lm'] - r['lf']:.0f} width {r['w']:.1f} got {r['w1']:.1f} depth {r['d']:.1f} far {r['far'][0]:.0f}:{r['far'][1]:.1f} cross {r['cr'][0]:.0f}:{r['cr'][1]:.1f}")
