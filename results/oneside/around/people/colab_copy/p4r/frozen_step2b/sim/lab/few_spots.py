"""Side walls from only a few standing spots, read from the evidence that duplex_map.py saved for every spot (no new trace).
Change against the frozen 21-spot rule: a cell counts when at least NMIN spots light it (the frozen rule needs 4).
Usage: VILLA=A few_spots.py <out suffix of the map> <spots x,x,..> <nmin> <threshold>     prints one JSON line"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, oneside as O, duplex_map as DM


def soft(A, nmin, along=5):
    n = np.isfinite(A).sum(0); Z = np.nanmean(np.clip(A, -6, 20), 0) * np.sqrt(n); Z[n < nmin] = np.nan; k = along // 2
    p = np.pad(Z, ((0, 0), (k, k)), constant_values=np.nan); Z = np.nanmean(np.stack([p[:, i:i + Z.shape[1]] for i in range(along)]), 0)
    Z = Z - np.nanmedian(Z, 0); return Z / (1.4826 * np.nanmedian(np.abs(Z), 0) + 1e-9)


def draw(tag, out, spots, nmin, T):
    J = json.load(open(os.path.join(O.RES, f"duplex_{tag}{out}.json"))); rows = [tuple(float(v) for v in q.split(":")) for q in J.get("rows", DM.auto_rows()).split(",")]; segs = []; DM.SOFT_T = T
    for k, r in enumerate(rows):
        d = np.load(os.path.join(O.DATA, f"duplex_{tag}{out}_{r[0]}.npz")); m = np.array([spots is None or min(abs(w - s) for s in spots) < 0.01 for w in np.atleast_2d(d["who"])[:, 0]])
        if not m.any(): continue
        segs += DM.soft_segments(d["yc"], soft(d["A"][m], nmin), 0 if k == 0 or rows[k - 1][1:] else rows[k - 1][0])
    return segs, [tuple(t) for t in J["truth"]]


if __name__ == "__main__":
    import pauli
    v, out = os.environ["VILLA"], sys.argv[1]; spots = None if sys.argv[2] == "all" else [float(q) for q in sys.argv[2].split(",")]
    s, tr = draw(v, out, spots, int(sys.argv[3]), float(sys.argv[4])); print(json.dumps(dict(status="simulated", villa=v, spots=sys.argv[2], nmin=int(sys.argv[3]), T=float(sys.argv[4]), segments=s, **pauli.score(s, tr))))
