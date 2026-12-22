"""Test: the strict map is no longer taken over unchecked. Its marks are left out and every wall has to come from the soft evidence of version 4 (settings and background as frozen), then the gap and tidy rules as before.
Usage: PYTHONPATH=sim:sim/lab python softonly.py practice | <villa:soft folder:cache folder> ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, lines4 as Q, fullness as W
def walls(V, tab=None):
    keep = V.D0; V.D0 = dict(x=np.zeros((0, 2)), y=np.zeros((0, 2)))
    try: return Q.final(V, tab or W.scaled(V, 1.0), W.o)
    finally: V.D0 = keep
if __name__ == "__main__":
    J = [(v, Q.SOFT, Q.CACHE) for v in Q.PRACTICE] if sys.argv[1] == "practice" else [w.split(":") for w in sys.argv[1:]]; S = []; f = lambda r, V: [round(float(q), 2) for q in Q.Y.score(r, V.T)]
    for v, s, c in J:
        Q.SOFT = s; V = Q.Villa(v, c); a, b = f(Q.final(V, W.tab, W.o), V), f(walls(V), V); S.append((a, b))
        if sys.argv[1] != "practice": print(v, s.split("/")[-1], "[shown, real, drawn, wrong] version 4", a, "soft evidence only", b, flush=True)
    A = np.array(S); print(len(S), "villas; mean shown, wrong metres of drawn:", *["%s %.3f, %.1f of %.0f |" % (n, np.mean(A[:, i, 0] / A[:, i, 1]), A[:, i, 3].sum(), A[:, i, 2].sum()) for i, n in enumerate(("version 4", "soft only"))])
