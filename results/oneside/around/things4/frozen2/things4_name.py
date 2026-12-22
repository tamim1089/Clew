"""Can a found face be named? Softmax on width, depth where seen, height level drop, echo level, own depth and walls between; each villa left out of its own fit. Practice, simulated.
Limit: the villa generator gives every bed, sofa and fridge the same size in every villa, so a good score here is easier than real homes. Usage: python things4_name.py <store>"""
import sys
import numpy as np, things4 as T4
G = dict(bed_down="bed", sofa_long="sofa", sofa_side="sofa", wardrobe="cupboard", bookshelf="cupboard", fridge="fridge", washer="small metal thing", chair_metal="small metal thing")


def clue(C, f):
    import things4_house as H
    x = f["x"]; w = f["b"] - f["a"]; g = T4.depth_at_corner(C, f); d = g[0] if g else 0.; h = H.hx(C, f); s = [w, d] if g else [w, 0.]
    return [w, min(w, 1.5), float(abs(w - 2) < .35), float(abs(w - .8) < .2), d, float(g is not None), h[0], h[1], x[19], x[19] * float(f["own"] < 3), f["own"], x[7]]


def softmax_fit(X, y, k, lam=2., n=400, rate=.5):
    W = np.zeros((X.shape[1], k)); Y = np.eye(k)[y]
    for _ in range(n): Z = X @ W; P = np.exp(Z - Z.max(1, keepdims=True)); P /= P.sum(1, keepdims=True); W -= rate * (X.T @ (P - Y) + lam * W) / len(y)
    return W


SAY, SURE = ("fridge", "small metal thing"), 0.6


def model(rows):
    """rows: (clues, name). Softmax with its scaling, as plain lists."""
    names = sorted(set(G.values())); X = np.array([r[0] for r in rows]); y = np.array([names.index(r[1]) for r in rows]); mu, sd = X.mean(0), X.std(0) + 1e-9; return dict(names=names, mu=mu.tolist(), sd=sd.tolist(), W=softmax_fit(np.c_[np.ones(len(X)), (X - mu) / sd], y, len(names)).tolist())


def say(M, x):
    """The name when it is one of the two that can be told and the model is surer than SURE, else None."""
    z = np.r_[1, (np.array(x) - M["mu"]) / M["sd"]] @ np.array(M["W"]); e = np.exp(z - z.max()); e /= e.sum(); k = int(e.argmax()); return M["names"][k] if e[k] > SURE and M["names"][k] in SAY else None


if __name__ == "__main__":
    CS = T4.load(sys.argv[1]); T = T4.table(CS.values()); X, y, v = [], [], []; names = sorted(set(G.values()))
    for u, C in CS.items():
        for f in T4.faces(C, T):
            i = T4.owner(C, f)
            if i >= 0 and (n := C["truth"]["pieces"][i]["name"]) in G: X.append(clue(C, f)); y.append(names.index(G[n])); v.append(u)
    X, y, v = np.array(X), np.array(y), np.array(v); p = np.zeros((len(y), len(names)))
    for u in np.unique(v): k = v != u; mu, sd = X[k].mean(0), X[k].std(0) + 1e-9; Z = lambda q: np.c_[np.ones(len(q)), (q - mu) / sd]; W = softmax_fit(Z(X[k]), y[k], len(names)); z = Z(X[~k]) @ W; e = np.exp(z - z.max(1, keepdims=True)); p[~k] = e / e.sum(1, keepdims=True)
    g = p.argmax(1); print(len(y), "faces,", len(np.unique(v)), "villas; right", round((g == y).mean(), 2), "commonest name", round(np.bincount(y).max() / len(y), 2)); M = np.zeros((len(names),) * 2, int); np.add.at(M, (y, g), 1); print("rows true, columns said", names); print(M)
    for th in (.5, .6, .7, .8): k = p.max(1) > th; print(f"said only when surer than {th}: {k.sum()} of {len(y)}, right {(g == y)[k].mean() if k.any() else 0:.2f}", {names[c]: f"{((y == c) & (g == c) & k).sum()}/{((g == c) & k).sum()}" for c in range(len(names))})
