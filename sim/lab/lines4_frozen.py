"""One frozen learned wall rule (both passes and the background) for scans it has never seen. Simulated. In two steps, each under two minutes on one laptop core.
Usage: python lines4_frozen.py fit1 <cache folder> <rule.pkl> <villas left out, with commas>
       python lines4_frozen.py fit2 <cache folder> <rule.pkl>
       python lines4_frozen.py use <rule.pkl> <cache folder> <chance limit> <out json> <villa> ...
Only load rule files made here: a pickle can run code."""
import sys, json, os, pickle, hashlib, numpy as np, lines4 as Q, lines4_learn as L, lines4_plan as W, lines4_close as C


def names(cache): return sorted({f[:-4] for f in os.listdir(cache) if f[0] == "G"}, key=lambda v: int(v[1:]))


def load(cache, tr):
    V = {v: L.Villa(v, cache) for v in tr}; T = Q.shares(V.values()); return V, {v: L.first(V[v], Q.table(T, v)) for v in tr}, Q.table(T)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "fit1":
        cache, f, no = sys.argv[2:5]; tr = [v for v in names(cache) if v not in no.split(",")]; V, D, tab = load(cache, tr); inner = {}
        for k in range(5): te = tr[k::5]; m = L.model(*L.flat(D, [v for v in tr if v not in te]), seed=k); inner.update({v: L.guess(m, {a: D[v][a][0] for a in "xy"}) for v in te})
        pickle.dump(dict(train=tr, left_out=no, table=tab, m1=L.model(*L.flat(D, tr)), inner=inner), open(f, "wb")); print("pass 1 fitted on", len(tr), "villas")
    elif what == "fit2":
        cache, f = sys.argv[2:4]; R = pickle.load(open(f, "rb")); V, D, _ = load(cache, R["train"]); S = {v: {a: (x, D[v][a][1]) for a, x in L.second(V[v], D[v], R["inner"].pop(v)).items()} for v in R["train"]}
        R["m2"] = [L.model(*L.flat(S, R["train"]), seed=k) for k in range(3)]; R.pop("inner"); pickle.dump(R, open(f, "wb")); print("pass 2 fitted, rule", hashlib.sha256(open(f, "rb").read()).hexdigest()[:16])
    else:
        f, cache, lim, out = sys.argv[2:6]; R = pickle.load(open(f, "rb")); J = {}; Z = []
        for v in sys.argv[6:]:
            if v in R["train"]: print(v, "was used to fit this rule, skipped"); continue
            V = L.Villa(v, cache); D = L.first(V, R["table"]); X = L.second(V, D, L.guess(R["m1"], {a: D[a][0] for a in "xy"})); g = [L.guess(m, X) for m in R["m2"]]; P = {a: np.mean([h[a] for h in g], 0) for a in "xy"}; P = {a: P[a].astype(np.float32) for a in P}
            w = W.solve(V, P, float(lim)); s = [float(q) for q in Q.Y.score(w, V.T)]; c = C.parts(w, V.T, V.W, V.DEPTH); Z.append(c); o = Q.Y.tidy({a: Q.Y.runs(V.D3[a]) for a in "xy"}, V.W, V.DEPTH)[0]; o3 = [float(q) for q in Q.Y.score(o, V.T)]
            J[v] = dict(score=s, twice=float(C.twice(w)), parts={k: [float(x) for x in q] for k, q in c.items()}, v3_tidy=o3, walls={a: [[float(x) for x in r] for r in w[a]] for a in w}); print(f"{v} shown {s[0]:.1f} of {s[1]:.1f} m, wrong {s[3]:.1f} of {s[2]:.1f} m | version 3 with tidy: {o3[0]:.1f} shown, {o3[3]:.1f} of {o3[2]:.1f} m wrong")
        s = np.array([[*q["score"], q["twice"]] for q in J.values()]).sum(0); print(f"ALL shown {s[0] / s[1]:.3f}, wrong {s[3]:.1f} of {s[2] - s[4]:.0f} m ({s[3] / max(s[2] - s[4], 1e-9):.4f}) |", C.text(Z)); json.dump(J, open(out, "w"))
