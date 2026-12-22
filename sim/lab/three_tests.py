"""Three tests fixed in 8_wall_behind_wall.md (reality agent, 15:23) with the lead's two extra rows (15:25). Simulated scans at home (profile, even slabs), 2.0/2.3 m rows. Written before any run; no variant after the numbers.
FOAM: level and lines as both_rows.py ('main', nothing known about the inside). Copy depths: g, 2g, g-a, 2g-a, n, n+g, n-a, 2n-a, n-2a, n+g-a, 2n-g-2a, and by the ground sqrt((a+g)^2+h^2)-a, sqrt(a^2+h^2)-a. Lines within 0.20 m of such a depth are lowered by 5 / 9 / 14 / 19 dB in the four band parts (screen_behind.py, back side), taken together with the weights of the level. EXCEPTION THAT USES THE TRUTH: lines within 0.30 m of a true wall are left alone, so every row but the first is a best case.
Rows: as scanned | JUDGED foam on all listed depths | a) garden wall and neighbour copies gone | b) ground copies gone too.  Judge: wrong share at 0.30 shown, stop over 0.50.
SLOPE: runs of peaks over -55 dB under the outer wall (linking as edge_count.py), cut in pieces of 1.5 m; judged when the outer wall's echo at the piece changes by 6 dB or more; kept when the line's level rises by less than 1 dB per dB. True = half of the piece or more within 0.20 m of a true wall, false = nothing within 0.30 m.
WITNESS: places of those runs; a peak over -55 dB within 0.20 m of the matching depth from the opposite side at the same place along the wall; control: opposite side moved by 0.5, 1, 1.5, 2 m either way.
Usage: VILLA=G502 python sim/lab/three_tests.py"""
from both_rows import *
import both_rows as R
def copies(s, h=2.15):
    a, g = V.DISTS[s], V.GAPS[s]; n = (V.OUT["neighbours"].get(s) or {}).get("d"); back = [g, 2 * g, g - a, 2 * g - a] + ([n, n + g, n - a, 2 * n - a, n - 2 * a, n + g - a, 2 * n - g - 2 * a] if n else []); return [q for q in back if q > .3], [np.sqrt((a + g) ** 2 + h * h) - a, np.sqrt(a * a + h * h) - a]
def foam():
    LV = {s: level(s, "main") for s in SIDES}; w = np.hanning(6)[1:-1]; drop = -20 * np.log10((w * 10 ** (-np.array([5, 9, 14, 19]) / 20)).sum() / w.sum()); TT = np.arange(-75, -10, .25); Q = {k: [] for k in ("as scanned", "JUDGED foam", "a) back copies gone", "b) ground copies gone too", "ground copies gone alone")}; tot = 0; print(f"foam lowers a listed line by {drop:.1f} dB")
    for s in SIDES:
        x, G, M, L = LV[s]; has, at = truth(s, x); tot += has.sum() * .1; pk = peaks(M); b, gr = copies(s); win = lambda c: np.any([np.abs(G - q) <= .20 for q in c], 0); safe = np.any(has[:, :, None] & (np.abs(at[:, :, None] - G) <= .30), 0); B, Z = win(b)[None] & ~safe, win(gr)[None] & ~safe; print(f"  {s}: back copies at {np.round(sorted(q for q in b if q < G[-1]), 2)}, ground {np.round(gr, 2)}; listed windows cover {(win(b) | win(gr)).mean():.2f} of the depths")
        for k, m, p in (("as scanned", M, pk), ("JUDGED foam", M - drop * (B | Z), pk), ("a) back copies gone", M, pk & ~B), ("b) ground copies gone too", M, pk & ~B & ~Z), ("ground copies gone alone", M, pk & ~Z)): Q[k].append((m, p, has, at, G))
    for k, q in Q.items():
        C = np.array([np.sum([lines(M, pk, T, has, at, G) for M, pk, has, at, G in q], 0) for T in TT]); sh, dr, wr = C.T; w_ = wr / np.maximum(dr, 1e-9); ok = sh >= .30 * tot; i = np.argmin(np.where(ok, w_, 9)); low = w_[dr >= 2].min(); b_ = lambda lim: sh[(w_ <= lim) & (dr > 0)].max() / tot if ((w_ <= lim) & (dr > 0)).any() else 0.
        print(f"  {k:26s} least wrong share at 0.30 shown or more {w_[i]:.2f} ({dr[i]:.0f} m drawn) | shown at 0.50 / 0.20 / 0.01 wrong {b_(.5):.2f} / {b_(.2):.2f} / {b_(.01):.2f} | least wrong with 2 m drawn {low:.2f}")
    print(f"  {tot:.1f} m of wall, each side counted")
def scan(s):
    q = np.load(f"results/oneside/around/profile/{v}_{dict(front='boom').get(s, s)}.npz"); z = q["z"].astype(float); x, d = q["x"], q["d"]; L = 15. if s in ("back", "front") else Dp; A = 10 * np.log10((np.abs(q["S"][z.max(1) < 2.5]) ** 2).mean((0, -1)) + 1e-24); O = A[:, np.abs(d) < .15].max(1); use = (x > 1) & (x < L - 1); M = A - np.median(O[use]); pk = np.zeros(M.shape, bool); far = (Dp if s in ("back", "front") else 15.) - .7
    for j in range(4, len(d) - 4):
        if .7 < d[j] < far: pk[:, j] = (M[:, j] > -55) & (M[:, j] == M[:, j - 4:j + 5].max(1))
    pk &= use[:, None]; runs = []
    for a in np.where(use)[0]:
        for j in np.where(pk[a])[0]:
            for u in runs:
                if 0 < a - u[-1][0] <= 2 and abs(j - u[-1][1]) <= 2: u.append((a, j)); break
            else: runs.append([(a, j)])
    return x, d, M, O, pk, runs, *truth(s, x)
def kind(a, D, has, at): r = np.where(has[:, a], np.abs(at[:, a] - D), 9.).min() if len(has) else 9.; return 1 if r <= .20 else 0 if r <= .30 else -1
def slope(Z):
    P = []
    for s, (x, d, M, O, pk, runs, has, at) in Z.items():
        for u in runs:
            for i in range(0, len(u) - 11, 15):
                p = u[i:i + 15]; a = np.array([q[0] for q in p]); j = np.array([q[1] for q in p]); t = np.array([kind(q, d[r], has, at) for q, r in p]); k = 1 if (t == 1).mean() >= .5 else -1 if (t == -1).all() else 0; o = O[a]; P.append((k, np.ptp(o), np.polyfit(o, M[a, j], 1)[0] if np.ptp(o) > .5 else np.nan, len(p) * .1, s))
    K = np.array([p[:4] for p in P], float); on = K[:, 1] >= 6; f = lambda k: K[on & (K[:, 0] == k)]; g = lambda q: (q[q[:, 2] < 1, 3].sum() / max(q[:, 3].sum(), 1e-9), q[:, 3].sum(), np.round(np.nanquantile(q[:, 2], [.25, .5, .75]), 2) if len(q) else None)
    print(f"slope: judged {K[on, 3].sum() / K[:, 3].sum():.2f} of {K[:, 3].sum():.0f} m in pieces | true kept %.2f of %.1f m, slopes 25/50/75 %% %s | false kept %.2f of %.1f m, slopes %s" % (*g(f(1)), *g(f(-1))))
def witness(Z):
    opp = dict(west="east", east="west", back="front", front="back"); n = {1: np.zeros(3), -1: np.zeros(3)}
    for s, (x, d, M, O, pk, runs, has, at) in Z.items():
        x2, d2, _, _, pk2, *_ = Z[opp[s]]; W = Dp if s in ("back", "front") else 15.; m = min(len(x), len(x2)); assert np.allclose(x[:m], x2[:m])
        for u in runs:
            for a, j in u:
                k = kind(a, d[j], has, at)
                if k == 0 or a >= m: continue
                q = W - (d[j] - dO) + dO; D = d2[pk2[a]]; hit = lambda y: bool(len(D)) and np.abs(D - y).min() <= .20; mv = [hit(q + e) for e in (-2, -1.5, -1, -.5, .5, 1, 1.5, 2) if .7 < q + e < W - .7]
                if .7 < q < W - .7 and mv: n[k] += (.1, .1 * hit(q), .1 * np.mean(mv))
    print("witness: " + " | ".join(f"{t} {n[k][1] / max(n[k][0], 1e-9):.2f}, opposite side moved {n[k][2] / max(n[k][0], 1e-9):.2f} ({n[k][0]:.0f} m)" for t, k in (("true", 1), ("false", -1))))
if __name__ == "__main__": print(v, "simulated, even slabs"); foam(); Z = {s: scan(s) for s in SIDES}; slope(Z); witness(Z)
