"""Step 1 of lines5_plain.py: how far is the blind zero level from the one that leaves out the places of true walls, and what does it cost in the echo count of wall_foot_zone.py? Uses the plan only to compare. Usage: VILLA=G502 python lines5_plain_zero.py"""
from lines5_plain import *
place = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q, front=lambda q: q); dI = .1 * (np.sqrt(V.HB_EPS * V.EPSF["in"]) - 1); inn = [w for w in V.WALLS if w["z"][0] < .1 and w.get("grp") == "in"]; W_, C_, dif = [], [], []
for row in ("main", "foot"):
    for side in SIDES:
        m = side_map(side, row); x, G = m["x"], m["G"]; ax = "x" if side in ("back", "front") else "y"; FW = [(w, place[side](w["at"])) for w in inn if w["axis"] == ax]; has = np.array([(x > w["a"]) & (x < w["b"]) for w, p in FW]); P = np.array([p for w, p in FW]); seen = P[:, None] + dO + dI * np.array([(has & (P[:, None] < p - .02)).sum(0) for p in P]); B, K = best(m["M"]), best(m["pk"]); Z, sp, cop = zero(m, B); free = lambda D: ~(has & (np.abs(seen - D) < .45)).any(0)
        r = {k: np.full((len(G), 2), np.nan) for k in ("plain", "win")}
        for j, D in enumerate(G):
            for k in r:
                o = m[k] & m["use"] & free(D)
                if o.sum() >= 10: r[k][j] = np.median(B[o, j]), np.percentile(B[o, j], 95)
        s = (G > .6) & (G < G[-1] - .5); e = (Z - r["plain"][:, 0])[s]; ok = np.isfinite(e); wd = np.min(np.abs(G[None] - np.median(seen, 1)[:, None]), 0)[s] < .15; c = cop[s]; md = lambda q: f"{np.median(q):+5.1f} ({np.percentile(q, 10):+.1f} to {np.percentile(q, 90):+.1f})" if len(q) > 3 else "-"
        print(f"{row} {side:5s}: blind minus true, dB, middle (10 to 90 %): all depths {md(e[ok])} | at depths of true walls {md(e[ok & wd])} | at known copies {md(e[ok & c])} | copies take {c.mean():.2f} of the depths", flush=True); dif += list(e[ok])
        for t, w in ((True, W_), (False, C_)):
            for n in range(len(FW)) if t else range(1):
                D_ = [None] if t else np.arange(.6, G[-1] - .5, .3)
                for D in D_:
                    if t: gap = near(x, FW[n][0]["doors"], 0); on = np.flatnonzero(has[n] & ~gap & (m["plain"] | m["win"])); dd = seen[n]
                    else: on = np.flatnonzero(free(D) & (m["plain"] | m["win"])); dd = np.full(len(x), D)
                    for i in on:
                        if not .4 < dd[i] < G[-1] - .5: continue
                        j = int(np.argmin(np.abs(G - dd[i]))); k = "plain" if m["plain"][i] else "win"; a, b = r[k][j]; can = m["use"][i]; w.append((row, side, FW[n][0]["name"] if t else round(float(D), 1), round(float(x[i]), 1), K[i, j] - a if can and np.isfinite(a) and K[i, j] >= max(b, -70) else (-999. if can and np.isfinite(a) else None), K[i, j] - Z[j] if can and K[i, j] >= max(Z[j] + sp, -70) else (-999. if can else None)))
dif = np.array(dif); print(f"all sides and rows: {np.median(dif):+.1f} dB, within 3 dB {np.mean(np.abs(dif) <= 3):.2f} of the depths")
def count(c, q, wall=False):
    lim = {r: max(np.quantile([t[c] for t in C_ if t[0] == r and t[c] is not None], 1 - q / 2), 0) for r in ("main", "foot")}; real = {(t[2], t[3]) for t in W_}; hit = {(t[2], t[3]) for t in W_ if t[c] is not None and t[c] > lim[t[0]]}; one = {(t[1], t[2], t[3]) for t in W_}; h1 = {(t[1], t[2], t[3]) for t in W_ if t[c] is not None and t[c] > lim[t[0]]}; return len(hit) / len(real), len(h1) / len(one), lim, {n: round(np.mean([(w, x_) in hit for w, x_ in real if w == n]), 2) for n in sorted({w for w, _ in real})}
for q in (.03, .01, .003, .001): a, b = count(4, q), count(5, q); print(f"false {q:.1%} per side and depth, wall metres from at least one side: true zero {a[0]:.2f}, blind zero {b[0]:.2f} | each side counted {a[1]:.2f}, {b[1]:.2f} | limits blind {b[2]['main']:.1f}, {b[2]['foot']:.1f} dB\n     per wall, blind: {b[3]}")
