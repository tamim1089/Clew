"""Splits the loss of lines5_plain_zero.py into its three changes. A: true walls left out, windows and plain apart, 95 % line per depth. B: as A, windows and plain together. C: as B, one fixed distance to the 95 % line. D: blind zero. Plan used only to compare. Usage: VILLA=G502 python lines5_plain_split.py"""
from lines5_plain import *
from collections import Counter
place = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q, front=lambda q: q); dI = .1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1); inn = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]; W_, C_ = [], []; KEYS = "ABCD"
for row in ("main", "foot"):
    for side in SIDES:
        m = side_map(side, row); x, G = m["x"], m["G"]; ax = "x" if side in ("back", "front") else "y"; FW = [(w, place[side](w["at"])) for w in inn if w["axis"] == ax]; has = np.array([(x > w["a"]) & (x < w["b"]) for w, p in FW]); P = np.array([p for w, p in FW]); seen = P[:, None] + dO + dI * np.array([(has & (P[:, None] < p - .02)).sum(0) for p in P]); B, K = best(m["M"]), best(m["pk"]); Z, sp, cop = zero(m, B); free = lambda D: ~(has & (np.abs(seen - D) < .45)).any(0); pw = m["plain"] | m["win"]
        r = {k: np.full((len(G), 2), np.nan) for k in ("plain", "win", "both")}
        for j, D in enumerate(G):
            for k, s in (("plain", m["plain"]), ("win", m["win"]), ("both", pw)):
                o = s & m["use"] & free(D)
                if o.sum() >= 10: r[k][j] = np.median(B[o, j]), np.percentile(B[o, j], 95)
        sb = np.nanmedian(r["both"][:, 1] - r["both"][:, 0])
        def put(w, name, i, D):
            j = int(np.argmin(np.abs(G - D))); a = r["plain" if m["plain"][i] else "win"][j]; b = r["both"][j]; o = []
            for z, h in ((a[0], a[1]), (b[0], b[1]), (b[0], b[0] + sb), (Z[j], Z[j] + sp)): ok = m["use"][i] and np.isfinite(z); o.append(None if not ok else K[i, j] - z if K[i, j] >= max(h, -70) else -999.)
            w.append((row, side, name, round(float(x[i]), 1), bool(cop[j]), *o))
        for n, (w, p) in enumerate(FW):
            for i in np.flatnonzero(has[n] & ~near(x, w["doors"], 0) & pw):
                if .4 < seen[n][i] < G[-1] - .5: put(W_, w["name"], i, seen[n][i])
        for D in np.arange(.6, G[-1] - .5, .3):
            for i in np.flatnonzero(free(D) & pw): put(C_, round(float(D), 1), i, D)
for q in (.03, .01, .003):
    o = []
    for n, k in enumerate(KEYS):
        c = 5 + n; lim = {r: max(np.quantile([t[c] for t in C_ if t[0] == r and t[c] is not None], 1 - q / 2), 0) for r in ("main", "foot")}; real = {(t[2], t[3]) for t in W_}; hit = {(t[2], t[3]) for t in W_ if t[c] is not None and t[c] > lim[t[0]]}; o.append(f"{k} {len(hit) / len(real):.2f} (limits {lim['main']:.1f}, {lim['foot']:.1f} dB)")
        if q == .01:
            f = [t for t in C_ if t[c] is not None and t[c] > lim[t[0]]]; print(f"  {k}: {len(f)} false places at 1 %, at known copy depths {np.mean([t[4] for t in f]):.2f}; most at", Counter((t[0], t[1], t[2]) for t in f).most_common(6))
    print(f"false {q:.1%}:", " | ".join(o))
