"""How many sender places does the judge of cross_judge.py need? Same made-up data (straight rays, error as measured), 20 draws, only the lines that start at N sender places spread evenly over all four sides, receivers every 0.3 m on the three other sides. For setting up the full-field test before its result is known.
Usage: COR=1 VILLA=G501|G502 ... python cross_senders.py  (saves), then: python cross_senders.py table"""
import sys, os, numpy as np; NS = (9, 18, 27, 36, 54); O = "/tmp/claude-1000/s/314614984985/scratchpad/senders_"
if sys.argv[1:] == ["table"]:
    a, b = (np.load(f"{O}{v}.npz") for v in ("G501", "G502")); print("sender places | G501: true kept (5 % false) | G502, same limit: true kept, false kept | range of true kept over draws")
    for n in NS: T = np.percentile(a[f"x{n}"][~a[f"t{n}"]], 95); x, t, k = b[f"x{n}"], b[f"t{n}"], b[f"k{n}"]; d = [np.mean(x[(k == i) & t] > T) for i in range(20)]; print(f"{n:5d}  T {T:4.1f} dB  {np.mean(a[f'x{n}'][a[f't{n}']] > T):.2f}   | {np.mean(x[t] > T):.2f}  {np.mean(x[~t] > T):.2f} | {np.percentile(d, 10):.2f} to {np.percentile(d, 90):.2f}")
    sys.exit()
import cross_judge as J; X = J.X; from scipy.optimize import nnls
P = np.concatenate([np.array(X.S[s]) for s in ("front", "east", "back", "west")]); P[len(X.S["front"]) + len(X.S["east"]):] = P[len(X.S["front"]) + len(X.S["east"]):][::-1]; out = {}
for n in NS:
    C = P[((np.arange(n) + .5) * len(P) / n).astype(int)]; near = lambda q: (np.hypot(q[:, None, 0] - C[None, :, 0], q[:, None, 1] - C[None, :, 1]) < .01).any(1); m = near(X.R[:, :2]) | near(X.R[:, 2:]); xs, ts, ks = [], [], []
    for k in range(20):
        rng = np.random.default_rng(500 + k); Q = J.propose(rng); M = np.c_[np.stack([J.col(*q[:4]) for q in Q], 1), J.OFF, -J.OFF][m]; x = nnls(M.T @ M + 1e-3 * np.eye(M.shape[1]), M.T @ (J.Y0 + X.err(5.5))[m])[0][:len(Q)]; xs.append(x); ts.append(np.array([q[4] for q in Q], bool)); ks.append(np.full(len(Q), k))
    out.update({f"x{n}": np.concatenate(xs), f"t{n}": np.concatenate(ts), f"k{n}": np.concatenate(ks)}); print(n, int(m.sum()), "lines", flush=True)
np.savez(f"{O}{X.v}.npz", **out)
