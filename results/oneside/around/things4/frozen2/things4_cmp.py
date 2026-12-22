"""Frozen things_fit clues against the things4 clues on the same villas, same left-out way, same score (middle of the block within 0.4 m of a real piece; stairs and tables not counted as pieces). Practice, simulated. Usage: python things4_cmp.py <store>"""
import sys
import numpy as np, things4 as T4


def loo(rows, lam):
    vs = sorted({r[0] for r in rows}); p = np.zeros(len(rows)); X = np.array([r[1] for r in rows], float); y = np.array([float(r[2]) for r in rows]); v = np.array([r[0] for r in rows])
    for u in vs: p[v == u] = T4.prob(X[v == u], T4.learn(X[v != u], y[v != u], lam))
    return p


if __name__ == "__main__":
    CS = T4.load(sys.argv[1]); T = T4.table(CS.values()); N = sum(sum(p["name"] != "stairs" for p in C["truth"]["pieces"]) for C in CS.values()); print(len(CS), "villas,", N, "pieces")
    def report(tag, rows, p, cs):
        for th in cs:
            k = [(r, q) for r, q in zip(rows, p) if q > th]; got = {(r[0], i) for r, _ in k for i in r[3] if r[4][i] != "stairs"}; print(f"  {tag:34} over {th}: {len(k):3d} blocks, right {np.mean([any(r[4][i] != 'stairs' for i in r[3]) for r, _ in k]) if k else 0:.2f} (stairs too {np.mean([len(r[3]) > 0 for r, _ in k]) if k else 0:.2f}), pieces {len(got)} of {N}, luck {np.mean([r[5] for r, _ in k]) if k else 0:.2f}")
    def row(C, x, box, y=None):
        h = T4.old_right(C, box); nm = [q["name"] for q in C["truth"]["pieces"]]; W, D = C["W"], C["DEPTH"]; m = [T4.old_right(C, b) for b in ([W - box[1], W - box[0], box[2], box[3]], [box[0], box[1], D - box[3], D - box[2]], [W - box[1], W - box[0], D - box[3], D - box[2]])]; return (C["villa"], x, len(h) > 0 if y is None else y, h, nm, float(np.mean([len(q) > 0 for q in m])))
    old = [row(C, f["x"], f["box"]) for C in CS.values() for f in C["F"]]; report("frozen clues", old, loo(old, 1.0), (.4, .5, .6))
    F = {v: T4.faces(C, T) for v, C in CS.items()}; al = [(CS[v], f) for v in CS for f in F[v]]
    for tag, y in (("face on a piece", True), ("middle near a piece", False)):
        for lam in (3., 10., 30.): rows = [row(C, f["x"], T4.rect(C, f), T4.owner(C, f) >= 0 if y else None) for C, f in al]; report(f"things4, {tag}, lam {lam:.0f}", rows, loo(rows, lam), (.3, .4, .5, .6))
    names = T4.CLUES; pick = [names.index(n) for n in ("foot evidence", "strength foot", "own depth", "width", "walls between", "weakest row", "foot rows seen", "above 2.5 m seen", "weaker edge contrast", "stronger edge contrast", "plateau", "flat", "raw width", "first metre")]
    for lam in (3., 10.): rows = [row(C, np.array(f["x"])[pick], T4.rect(C, f), T4.owner(C, f) >= 0) for C, f in al]; report(f"fewer clues, lam {lam:.0f}", rows, loo(rows, lam), (.3, .4, .5, .6))
