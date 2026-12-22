"""How far must everything that is not an inner wall fall, G502, simulated? Uses the truth on purpose: a target number, not a result. Level and lines of both_rows.py, main rows. Second part: what stands at the wrong lines left after row b) of three_tests.py at the limit that shows 0.30. Usage: VILLA=G502 python sim/lab/need_db.py"""
from three_tests import *
from bare_house_score import label
LV = {s: level(s, "main") for s in SIDES}; TT = np.arange(-90, -10, .5); Q = []; tot = 0
for s in SIDES: x, G, M, L = LV[s]; has, at = truth(s, x); tot += has.sum() * .1; Q.append((s, x, G, M, peaks(M), has, at, np.any(has[:, :, None] & (np.abs(at[:, :, None] - G) <= .30), 0)))
for X in range(0, 41, 5):
    C = np.array([np.sum([lines(M - X * ~safe, pk, T, has, at, G) for s, x, G, M, pk, has, at, safe in Q], 0) for T in TT]); sh, dr, wr = C.T; w_ = wr / np.maximum(dr, 1e-9); print(f"all other lines {X:2d} dB lower: wrong share at 0.30 / 0.60 / 0.90 shown " + " / ".join(f"{w_[sh >= t * tot].min():.2f}" if (sh >= t * tot).any() else "not reached" for t in (.3, .6, .9)) + f" | shown at 0.01 wrong {max([q for q, w in zip(sh, w_) if w <= .01 and q > 0], default=0) / tot:.2f}")
P2 = []
for s, x, G, M, pk, has, at, safe in Q:
    b, gr = copies(s); win = np.any([np.abs(G - q) <= .20 for q in b + gr], 0); P2.append(pk & ~(win[None] & ~safe))
C = np.array([np.sum([lines(q[3], p, T, q[5], q[6], q[2]) for q, p in zip(Q, P2)], 0) for T in TT]); ok = C[:, 0] >= .3 * tot; i = np.argmin(np.where(ok, C[:, 2] / np.maximum(C[:, 1], 1e-9), 9)); n = {}
for (s, x, G, M, pk, has, at, safe), p in zip(Q, P2):
    for a, j in zip(*np.nonzero(p & (np.nan_to_num(M, nan=-999.) > TT[i]) & ~safe)): k = label(s, a, G[j], x, G); n[k] = n.get(k, 0) + .1
print(f"left after b) at limit {TT[i]:.1f} dB:", {k: round(q, 1) for k, q in sorted(n.items(), key=lambda q: -q[1])})
