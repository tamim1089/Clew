"""Test: judge a mark by how full this house's own map is. The learned background (75th percentile of the clean practice villas, per antenna height and depth) is multiplied by how much fuller this map is than usual, never below 1.
Usage: PYTHONPATH=sim:sim/lab python fullness.py <strength> <villa:soft folder:cache folder> ...    strength 0 = frozen version 4"""
import sys, json, numpy as np, lines4 as Q
D = Q.ROOT + "/results/oneside/around/v4"; o = json.load(open(D + "/settings.json")); o["p1"] = tuple(o["p1"]); tab = {}
with np.load(D + "/background4.npz") as z:
    for k in z.files: s, a = k.split(); tab.setdefault(s, {})[float(a)] = z[k]
A, B = int(1 / Q.DY), int(8.5 / Q.DY)
def fuller(V, t0=tab):
    """{side group: {height: how much fuller than the learned background}}, median over depth, mean over the sides that share a table."""
    r = {}
    for side, g in V.G.items():
        for a, q in g.items():
            t = t0["front" if side == "front" else "side"].get(a); n = min(B, q.shape[1])
            if t is not None: r.setdefault("front" if side == "front" else "side", {}).setdefault(a, []).append(float(np.median(q.mean(0)[A:n]) / max(np.median(t[A:n]), .02)))
    return r
def scaled(V, k): r = fuller(V); return {s: {a: np.minimum(q * max(1, np.mean(r[s][a])) ** k if a in r.get(s, {}) else q, .8) for a, q in t.items()} for s, t in tab.items()}
if __name__ == "__main__":
    for w in sys.argv[2:]:
        v, soft, cache = w.split(":"); Q.SOFT = soft; V = Q.Villa(v, cache); f = fuller(V); sc = lambda R: [round(float(q), 2) for q in Q.Y.score(R, V.T)]
        print(v, soft.split("/")[-1], "fullness of side maps %.2f" % np.mean([np.mean(x) for a, x in f["side"].items() if a > 1]), "| strict part alone", sc(Q.Y.runs(V.D0["x"]) and {a: Q.Y.runs(V.D0[a]) for a in "xy"}), "|", *[f"strength {k}: {sc(Q.final(V, scaled(V, float(k)), o))}" for k in sys.argv[1].split(",")], flush=True)
