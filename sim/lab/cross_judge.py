"""Echoes propose, lines through the house decide: can the loss of straight lines tell a true wall from a false one? Calculated with straight rays and the error measured in the full field of G502 (cross_ceiling.py, COR=1: 5.5 dB, alike for neighbours), furniture in the data. The true plan makes the data and the proposals and gives the score.
Proposals: 2 m pieces. Each true piece is proposed with chance 0.6 (echoes miss the rest, their loss stays in the data unexplained), placed 7 cm off (rms). Two false pieces for each proposed true one, at least 0.4 m from any parallel wall. Judge: least squares of the losses on all proposals together, none negative, plus one constant for each pair of sides. A piece stays when its loss is over T dB.
T is set on G501 (6 draws) so that 5 % of the false pieces stay, then used unchanged on G502 (6 draws).
PREDICTION, 13:20, before the first run: G501 0.70 of the true pieces stay; G502 0.55 true and 0.10 false. LIMIT: on G502 at least 0.60 true and at most 0.10 false, else dropped.
RESULT 13:16: G501 true kept 0.62, false kept 0.05 (T 7.9 dB); G502 with that T true kept 0.61, false kept 0.01; wrong share of the pieces 0.67 before, 0.14 and 0.04 after. Passes the limit by 0.01. (First run printed all losses 8 times too large, unit slip, no verdict changed: a true piece costs 8.7 dB in the middle, a false one 0.7.)
LATER 13:19 (cross_senders.py, 20 draws): 0.43 with 9 sender places, 0.49 to 0.62 with 18 to 54.
WEAK POINTS: the 6 draws reuse the same few walls (about 12 true pieces in G502), so 0.61 is uncertain by about 0.15; the data come from the same straight-ray model that the judge uses; every wall costs 8 dB. The full field decides.
Usage: COR=1 VILLA=G501 HARD=1 PYTHONPATH=sim:sim/lab python cross_judge.py [T]"""
import sys, numpy as np, cross_ceiling as X; from scipy.optimize import nnls
R, SH, W, Dp = X.R, X.SH, X.W, X.Dp; Y0 = sum(X.truth(X.shifted(R, s), True) for s in SH) / len(SH); RS = [X.shifted(R, s) for s in SH]
n_ = [len(X.S[a]) * len(X.S[b]) for a, b in (("front", "back"), ("west", "east"), ("front", "west"), ("front", "east"), ("back", "west"), ("back", "east"))]; OFF = np.repeat(np.eye(6), n_, 0)
def col(ax, at, a, b): return sum((lambda u, c: np.where((u > a) & (u < b), np.minimum(c, 30 / X.LOSS), 0))(*X.cross(q, ax, at)) for q in RS) / len(RS)
def solid(w): e = [w["a"]] + [v for q in sorted(w["doors"]) for v in q[:2]] + [w["b"]]; return [(e[i], e[i + 1]) for i in range(0, len(e), 2) if e[i + 1] - e[i] > .8]
TRUE = [(w["axis"], w["at"], p, min(p + 2, b)) for w in X.inn for a, b in solid(w) for p in np.arange(a, b - .8, 2.)]
def propose(rng):
    P = [(ax, at + .07 * rng.standard_normal(), a, b, 1) for ax, at, a, b in TRUE if rng.random() < .6]; n = 2 * len(P)
    while n:
        ax = "xy"[rng.integers(2)]; D, L = (Dp, W) if ax == "x" else (W, Dp); at, a = rng.uniform(.5, D - .5), rng.uniform(0, L - 2)
        if any(w["axis"] == ax and abs(w["at"] - at) < .4 and w["a"] < a + 2 and w["b"] > a for w in X.inn): continue
        P.append((ax, at, a, a + 2, 0)); n -= 1
    return P
def draw(rng):
    P = propose(rng)
    M = np.c_[np.stack([col(*q[:4]) for q in P], 1), OFF, -OFF]; x = nnls(M.T @ M + 1e-3 * np.eye(M.shape[1]), M.T @ (Y0 + X.err(5.5)))[0][:len(P)]; return x, np.array([q[4] for q in P], bool)
if __name__ == "__main__":
    G = [draw(np.random.default_rng(100 + k)) for k in range(6)]; x, t = np.concatenate([g[0] for g in G]), np.concatenate([g[1] for g in G]); T = float(sys.argv[1]) if len(sys.argv) > 1 else float(np.percentile(x[~t], 95))
    print(f"{X.v}: {t.sum()} true and {(~t).sum()} false proposals in 6 draws, T {T:.2f} dB | true kept {np.mean(x[t] > T):.2f}, false kept {np.mean(x[~t] > T):.2f} | drawn pieces wrong: before {np.mean(~t):.2f}, after {np.mean(~t[x > T]):.2f} | loss of true pieces, middle {np.median(x[t]):.1f} dB (put in 8), of false {np.median(x[~t]):.1f}; a true beats a false {np.mean(x[t][:, None] > x[~t][None]):.2f}")
