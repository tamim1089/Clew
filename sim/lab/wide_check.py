"""H villas (sim/villa_wide.py) beside G villas and the 13 real plans: spread, and what share of the inner wall on the ground floor is first in line from some side (counted as in firstline.py: straight through, door openings let you pass, inner walls only). Plans only, no radar.
Usage: python wide_check.py  -> table;  python wide_check.py picture out.png  -> 12 random ground floors of H600 to H799 and the two copied plans"""
import sys, csv, os, numpy as np; sys.path[:0] = ["sim", "sim/lab"]; import villa_gen as G, villa_wide as X
from scipy.ndimage import label, find_objects
P5 = lambda x: "  ".join(f"{v:6.1f}" for v in (*np.percentile(x, [0, 5, 50, 95, 100]), np.std(x)))

def line(v):
    L = [w for w in v["WALLS"][4:] if w["z"][0] == 0]; n = np.zeros(6); own = lambda w, q: any(a <= q <= b for a, b in w["doors"])
    for w in L:
        for q in np.arange(w["a"] + .025, w["b"], .05):
            if own(w, q): continue
            n[min(5, min(sum(1 for o in L if o is not w and o["axis"] == w["axis"] and o["a"] <= q <= o["b"] and (o["at"] - w["at"]) * s > .02 and not own(o, q)) for s in (-1, 1)))] += .05
    return n

def rooms(v, z, g=.05):
    X_, D = v["OUT"]["width"], v["OUT"]["depth"]; M = np.ones((int(X_ / g), int(D / g)), bool)
    for w in v["WALLS"]:
        if w["z"][0] <= z <= w["z"][1]: h = max(w["t"] / 2, g); s = [slice(max(int((a - h) / g), 0), int(np.ceil((b + h) / g))) for a, b in ((w["at"], w["at"]), (w["a"], w["b"]))]; M[tuple(s if w["axis"] == "y" else s[::-1])] = False
    k = np.bincount(label(M)[0].ravel())[1:] * g * g; return k[k > .8]

def table():
    S = {"G600 to G799": [G.make(n) for n in range(600, 800)], "H600 to H799": [X.make(n) for n in range(600, 800)]}; R = list(csv.DictReader(open("docs/research/one-side/real_villa_plans.csv"))); print("                                   least     5 %   middle    95 %    most  spread")
    for k, f in (("width m", lambda v: v["OUT"]["width"]), ("depth m", lambda v: v["OUT"]["depth"])):
        for n, L in S.items(): print(f"{k:22s} {n:12s}", P5([f(v) for v in L]))
        print(f"{k:22s} {'13 plans':12s}", P5([float(r[dict(w="house_w_m", d="house_d_m")[k[0]]]) for r in R]))
    for n, L in S.items():
        q = [rooms(v, z) for v in L for z in (1., 4.5)]; I = [[w for w in v["WALLS"][4:] if w["z"][0] == 0] for v in L]
        print(f"{'closed areas a floor':22s} {n:12s}", P5([len(a) for a in q])); print(f"{'area of each m2':22s} {n:12s}", P5(np.concatenate(q))); print(f"{'inner wall m, ground':22s} {n:12s}", P5([sum(w["b"] - w["a"] for w in a) for a in I]))
        print(f"{'stairs from street m':22s} {n:12s}", P5([v["STAIRS"]["y0"] for v in L])); print(f"{'hall wall from street':22s} {n:12s}", P5([w["at"] for a in I for w in a if "hall" in w["name"] and w["axis"] == "x"])); print(f"{'':22s} {n:12s} halls from street to back: {np.mean([any('_y_hall' in w['name'] and 'end' not in w['name'] for w in a) for a in I]):.2f} of villas; voids {np.mean([bool(v['OUT'].get('void')) for v in L]):.2f}; windows a villa {np.mean([sum(len(w['windows']) for w in v['WALLS'][:4]) for v in L]):.1f}")
    print("\nFIRST IN LINE, ground floor, share of the metres"); say = lambda n, A: print(f"  {n:34s} {A.sum():7.0f} m  first {A[0] / A.sum():.3f}  at most one in front {A[:2].sum() / A.sum():.3f}  two {A[2] / A.sum():.3f}  three or more {A[3:].sum() / A.sum():.3f}")
    say("G501 to G510 (check)", sum(line(G.make(n)) for n in range(501, 511))); LG = np.array([line(v) for v in S["G600 to G799"]]); LH = np.array([line(v) for v in S["H600 to H799"]]); say("G600 to G799", LG.sum(0)); say("H600 to H799", LH.sum(0)); r = np.random.default_rng(0)
    for n, A in (("G", LG), ("H", LH)): B = [A[r.integers(0, 200, 200)].sum(0) for _ in range(4000)]; print(f"  {n}: 95 % range over villas, first {np.round(np.percentile([b[0] / b.sum() for b in B], [2.5, 97.5]), 3)}, at most one {np.round(np.percentile([b[:2].sum() / b.sum() for b in B], [2.5, 97.5]), 3)}")
    a = np.array([v["OUT"]["width"] * v["OUT"]["depth"] for v in S["H600 to H799"]])
    for lo, hi in ((0, 200), (200, 300), (300, 400), (400, 700)): k = (a >= lo) & (a < hi); say(f"H, {lo} to {hi} m2 a floor ({k.sum()} villas)", LH[k].sum(0))
    for n in X.COPIES: say(f"H{n} {X.COPIES[n]['name']}", line(X.make(n)))
    keep = X.ROOM
    for q in ((8., 30.), (20., 70.)): X.ROOM = q; say(f"H with rooms cut at {q[0]:.0f} to {q[1]:.0f} m2", sum(line(X.make(n)) for n in range(600, 800)))
    X.ROOM = keep

def picture(out):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; plt.rcParams["font.family"] = "serif"; ns = [*sorted(int(n) for n in np.random.default_rng(1).choice(np.arange(600, 800), 12, False)), *X.COPIES]; f, A = plt.subplots(3, 5, figsize=(20, 13)); A = A.ravel()
    for ax, n in zip(A, ns):
        v = X.make(n); O = v["OUT"]
        for w in v["WALLS"]:
            if w["z"][0] > 0: continue
            e = [w["a"], *[q for d in w["doors"] for q in d], w["b"]]
            for a, b in zip(e[::2], e[1::2]): ax.plot(*(((a, b), (w["at"],) * 2) if w["axis"] == "x" else ((w["at"],) * 2, (a, b))), color="k", lw=3 if w["t"] > .15 else 1.6, solid_capstyle="butt")
            for a, b, z, *_ in w["windows"]:
                if z < 3: ax.plot(*(((a, b), (w["at"],) * 2) if w["axis"] == "x" else ((w["at"],) * 2, (a, b))), color="deepskyblue", lw=3, solid_capstyle="butt")
        s = v["STAIRS"]; ax.add_patch(plt.Rectangle((s["x"][0], s["y0"]), s["x"][1] - s["x"][0], s["n"] * s["run"], fc="orange", ec="k", hatch="--", lw=.6))
        for q in v["FURNITURE"]:
            b = q["box"]
            if b[4] < 3: ax.add_patch(plt.Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fc="0.8", ec="0.4", lw=.5))
        if O["void"]: q = O["void"]; ax.add_patch(plt.Rectangle((q[0], q[2]), q[1] - q[0], q[3] - q[2], fc="none", ec="red", ls="--", lw=1.4))
        ax.set_aspect("equal"); ax.set_xlim(-1, 29); ax.set_ylim(-1, 25); ax.set_title(f"H{n}  {O['width']:.1f} x {O['depth']:.1f} m" + (f"\n{O['source']['name']}" if O["source"] else ""), fontsize=12)
    A[-1].axis("off"); A[-1].text(0, .3, "ground floor, street below\nblack: wall, gap: inner or outer door\nblue: window, orange: stairs\ngrey: furniture\nred dashed: void in the floor above\nmade-up houses except the two named", fontsize=12); f.tight_layout(); f.savefig(out, dpi=75)

if __name__ == "__main__": picture(sys.argv[2]) if sys.argv[1:2] == ["picture"] else table()
