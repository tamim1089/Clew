"""Second version of the near side check: a side whose background is too full to judge at that depth (dull at half of the antenna heights or more) has no vote. The first version (nearside.py) counted that as not heard and lost 13 m of real wall in G47 to G52.
The near side check, on top of the frozen version 4 or 5 wall rule. A wall that stands 2.3 to 7 m from one side has to be heard by that side: at least LEAST evidence per metre in its soft map, else it is dropped,
also when it comes from the strict map, which versions 4 and 5 take over unchecked. The background is first scaled to how full this house's map is (fullness.py).
Usage: PYTHONPATH=sim:sim/lab python nearside.py practice   |   nearside.py <villa:soft folder:cache folder> ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, lines4 as Q, fullness as W
LEAST, FROM, TO = 10.0, 2.3, 7.0
def check(V, R, tab=None):
    """Walls that pass, and the ones dropped, both {axis: [[at, from, to, marks], ...]}."""
    Es, per = Q.evidence(V, tab or W.scaled(V, 1.0), dict(W.o, front=1)); keep, gone = dict(x=[], y=[]), dict(x=[], y=[])
    for ax, pq in dict(x=("front", "back"), y=("west", "east")).items():
        for r in R[ax]:
            at, a, b = r[:3]; i0 = int(a / Q.DX); i1 = max(int(b / Q.DX), i0 + 1); near = min(((float(V.across(s, at)), s) for s in pq if s in Es), default=None)
            if near is None or not FROM <= near[0] <= TO: keep[ax].append(r); continue
            j = int(near[0] / Q.DY); e = max(float(E[i0:min(i1, len(E)), max(j - 3, 0):j + 4].sum(0).max()) for E in Es[near[1]]) / max(b - a, .1); dull = np.mean([(q[i0:min(i1, len(q)), max(j - 3, 0):j + 4] == 0).all() for q in per[near[1]].values()]); (keep if e >= LEAST or dull >= .5 else gone)[ax].append(r)
    return keep, gone
if __name__ == "__main__":
    J = [(v, Q.SOFT, Q.CACHE) for v in Q.PRACTICE] if sys.argv[1] == "practice" else [w.split(":") for w in sys.argv[1:]]; S = []
    for v, s, c in J:
        Q.SOFT = s; V = Q.Villa(v, c); R = Q.final(V, W.tab, W.o); K, G = check(V, R); f = lambda r: [round(float(q), 2) for q in Q.Y.score(r, V.T)]; S.append((f(R), f(K)))
        if sys.argv[1] != "practice": print(v, s.split("/")[-1], "[shown, real, drawn, wrong] version 4", S[-1][0], "with near side check", S[-1][1], flush=True)
    A = np.array(S); print(len(S), "villas; mean shown, wrong metres of drawn:", *["%s %.3f, %.1f of %.0f |" % (n, np.mean(A[:, i, 0] / A[:, i, 1]), A[:, i, 3].sum(), A[:, i, 2].sum()) for i, n in enumerate(("version 4", "with check"))])
