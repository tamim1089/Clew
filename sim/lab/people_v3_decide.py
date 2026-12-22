"""Second half of the people detector: height of every mark, person or low (cat, or a bounce near the floor), and the grade sure or possible. Simulated.
Height: distances of the FIRST echo at the row at 2.0 m (e1) and the row at 0.6 m (e2) give e1^2 - e2^2 = (2.0 - z)^2 - (0.6 - z)^2. Bounces come later than the body, so they spoil it less. Read twice (first echo over
0.3 of the strongest, and the strongest itself), joined with the old high-against-low number by a logistic rule fitted on G41 to G43 only. Breathing rate and strength are NOT used.
Grade: sure = heard from two standing places or more, or from one with 1000 log units or more; possible = the rest (a bounce often looks like that).
Usage: python people_v3_decide.py <in .jsonl> <out .jsonl> | fit <files>     fields as people_sep.py; found = [x, y, evidence over the limit (log units), second best stop, person mark: 1 or more = person], plus height_m, kind, grade"""
import sys, json, os, numpy as np
import people_v3_kind as K
W = [float(x) for x in os.environ.get("KW", "-3.32,1.77,2.85,0.63").split(",")]; KCUT = float(os.environ.get("KCUT", -0.5)); near = K.near


def height(i, fr, floor=10):
    """Middle value over the stops, each weighted by its strength over distance squared; None if no stop hears the body at both rows."""
    out = []
    for s, l in i["lead"].items():
        if not l: continue
        rr = l[0] + np.arange(-.9, .91, .02); e = []
        for q in (np.array(l[1]), np.array(l[2])):
            t = max(fr * q.max(), floor); k = [j for j in range(1, len(q) - 1) if q[j] >= t and q[j] >= q[j - 1] and q[j] >= q[j + 1]]
            if not k: break
            e.append(rr[k[0]])
        if len(e) == 2:
            z = (3.64 - (e[0] ** 2 - e[1] ** 2)) / 2.8
            if -0.3 < z < 2.0: out.append((z, min(i["own"][int(s)], 100) / l[0] ** 2))
    if not out: return None
    z = np.array(sorted(out)); c = np.cumsum(z[:, 1]); return float(z[np.searchsorted(c, c[-1] / 2), 0])


def feat(f, i, villa): z = [height(i, q) for q in (0.3, 1.0)]; return z, [0.65 if q is None else float(np.clip(q, 0, 1.3)) for q in z] + [K.feats(f, i, 11.0)[0]]


def decide(r):
    F, H, N, G, I = [], [], [], [], []
    for f, i in zip(r["found"], r["info"]):
        z, x = feat(f, i, r["villa"]); s = W[0] + float(np.dot(W[1:], x)) - KCUT; F.append(f[:4] + [round(1 + s, 2)]); H.append(None if z[0] is None else round(z[0], 2)); N.append("person" if s >= 0 else "low"); q = sorted(i["ev"]); G.append("sure" if q[-2] > 2.5 or q[-1] >= 1000 else "possible")
        I.append(dict(rate=i["rate"], ev=i["ev"], own=i["own"], old=f[4], grade=G[-1], **{"from": i.get("from")}))
    return dict({k: v for k, v in r.items() if k not in ("found", "info", "own")}, found=F, height_m=H, kind=N, grade=G, info=I, own=r.get("own"))


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        X, y, v = [], [], []
        for fn in sys.argv[2:]:
            for l in open(fn):
                r = json.loads(l)
                for f, i in zip(r["found"], r["info"]):
                    p, c = any(near(f, q) for q in r["people"]), near(f, r["cat"])
                    if p != c: X.append(feat(f, i, r["villa"])[1]); y.append(int(p)); v.append(r["villa"])
        X, y, v = np.array(X), np.array(y), np.array(v); s = np.zeros(len(y))
        for q in set(v): s[v == q] = K.score(X[v == q], K.fit(X[v != q], y[v != q], .1))
        print(len(y), "marks; one villa left out:", {t: f"people {(s[y == 1] > t).mean():.2f}, cats called person {(s[y == 0] > t).mean():.2f}" for t in (-1, -.5, 0, .5)}, "weights", ",".join(map(str, K.fit(X, y, .1).round(2))))
    else:
        with open(sys.argv[2], "w") as fh:
            for l in open(sys.argv[1]): fh.write(json.dumps(decide(json.loads(l))) + "\n")
