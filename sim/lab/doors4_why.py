"""Why the frozen open-doorway rule loses each open doorway: every condition checked at the true place, one line per doorway and side. Diagnosis only, uses the truth. Simulated. Usage: python doors4_why.py <store> [villas]"""
import sys, pickle, os
import numpy as np
LOW, TOP = (0.35, .5, .65, 1.5, 1.65), (2.55, 2.67, 2.8)
def prof(d, o, n, tol=.12):
    k = np.abs(d[:, 1] - o) < tol; p = np.zeros(n); np.maximum.at(p, (d[k, 0] / .1).astype(int).clip(0, n - 1), d[k, 2]); return p * 60
if __name__ == "__main__":
    for v in sys.argv[2:]:
        C = pickle.load(open(f"{sys.argv[1]}/{v}.pkl", "rb"))
        for t in C["truth"]["doors"]:
            if t["shut"]: continue
            ax = t["axis"]; near = [r for r in C["R"][ax] if abs(r[0] - t["at"]) < .35]; far = C["DEPTH"] if ax == "x" else C["W"]; n = int(np.ceil((C["W"] if ax == "x" else C["DEPTH"]) / .1)); wl = [w for w in C["truth"]["walls"] if w[1] == ax and abs(w[2] - t["at"]) < .01][0]
            print(f"{v} {ax} at {t['at']:.2f} door {t['a']:.2f}-{t['b']:.2f} wall {wl[3]:.1f}-{wl[4]:.1f} runs", [(round(r[0], 2), round(r[1], 1), round(r[2], 1)) for r in near])
            for s in (("back",) if ax == "x" else ("west", "east")):
                at = max(near, key=lambda r: r[2] - r[1])[0] if near else t["at"]; o = at if s == "west" else far - at; i, j = int(round(t["a"] / .1)), int(round(t["b"] / .1)); f = lambda z: prof(C["M0"][s][z], o, n)
                L = np.array([f(z) for z in LOW]); Tt = np.array([f(z) for z in TOP]); ref = np.array([[np.median(q[(q > 0) & (np.abs(np.arange(n) - m) <= 20)]) if ((q > 0) & (np.abs(np.arange(n) - m) <= 20)).any() else 0 for m in range(n)] for q in L]); gone = ((L == 0) | (L < ref - 6)) & (ref > 0); g = gone.mean(0) >= .8; a = i
                m = (i + j) // 2; a = b = m
                while a > 0 and g[a - 1] and g[m]: a -= 1
                while b < n and g[b] and g[m]: b += 1
                lf = (~gone[:, max(0, a - 8):max(a - 1, 0)]).mean() if a > 2 else 0; rt = (~gone[:, b + 1:b + 9]).mean() if b < n - 2 else 0; show = lambda q: "".join("." if z == 0 else "#" for z in (q[:, max(i - 12, 0):j + 12] > 0).mean(0) >= .5)
                print(f"   {s:5} own {o:5.2f} seen low {(np.median(L, 0) > 0).mean():.2f}  gap {a/10:.1f}-{b/10:.1f} w {(b-a)/10:.1f}  sides {lf:.2f} {rt:.2f}  top {(Tt[:, i:j] > 0).any(0).mean():.2f}  gone/row", [round(float(x), 1) for x in gone[:, i:j].mean(1)], "ref>0", [int(x) for x in (ref[:, m] > 0)])
                print("        low", show(L), " top", show(Tt), f" (door from {min(i, 12)} to {min(i, 12) + j - i})")
