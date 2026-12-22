"""Raven: the same wall score, printed twice: all walls, and only g_y_back0 (11.34 m), the wall no garden copy falls on (Gecko). Both at the same limit, the one that gives the most wall at 20 % wrong.
Usage: PAIRS=west python raven_score2.py fit|geom <case>...   or   lines   (the no radar control: plain lines at the copy depths 13.21 and 8.77 m)"""
import sys, inspect
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_p1_score4 as S4
src = inspect.getsource(S4.score)
a = "C[m][t] += ("; assert a in src
src = src.replace(a, "PW.__setitem__(t, np.array([np.sum(np.array(list(h), bool)) * .1 for h in hit])) if m == 0. else None; " + a)
b = "    k = np.argmin("; assert b in src
src = src.replace(b, """    h, d, w, q = C[0.].T; ok = (w <= .2 * np.maximum(d, 1e-9)) & (d >= 1)
    if ok.any():
        t = int(np.flatnonzero(ok)[np.argmax(h[ok])]); print(f"TWICE {kind:18s} at 20 % wrong: all walls {h[t] / tot:.2f} | only g_y_back0 {PW[t][NAMES.index('g_y_back0')] / LEN['g_y_back0']:.2f}", flush=True)
    else: print(f"TWICE {kind:18s} at 20 % wrong: all walls 0.00 | only g_y_back0 0.00", flush=True)
""" + b)
src = src.replace("tot += has.sum() * .1", "tot += has.sum() * .1; NAMES.extend(w['name'] for w in W); LEN.update({w['name']: h.sum() * .1 for w, h in zip(W, has)})")
ns = dict(S4.__dict__); exec(src, ns)
def score(get, kind):
    ns.update(PW={}, NAMES=[], LEN={}); ns["score"](get, kind)
def lines(s, kind):  # flat map with two ridges, in each side's own depth
    x = np.arange(-.5, 12., .1); d = np.arange(0, 16, .01); at = [13.21, 8.77]; own = at if s == "west" else [15. - v for v in at]
    M = -60. + 40 * np.max([np.exp(-((d - v) / .05) ** 2) for v in own], 0); return x, d, np.tile(M, (len(x), 1))
if __name__ == "__main__":
    if sys.argv[1] == "lines": score(lines, "lines at copies")
    else:
        import raven_fitted, raven_geom
        for k in sys.argv[2:]: score({"fit": raven_fitted.run, "geom": raven_geom.run}[sys.argv[1]], k)
