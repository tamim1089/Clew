"""Table for wall_ceiling_band.py: the limit T (dB over the middle, and over the 95 % line) is set for each choice of band parts so that the wanted share of depths without a wall comes out, over G501, G502 and G504 together; then the share of wall metres that comes out."""
import pickle, numpy as np
P = "/tmp/claude-1000/s/314614984985/scratchpad/wcb_"; V_ = ("G501", "G502", "G504")
for q in (.03, .003):
    print(f"false share per depth {q:.1%}, plain outer wall\n  band parts   T dB   all    first  second further | G501  G502  G504")
    for b in ("0123", "0", "1", "2", "3", "01", "23"):
        W, C = [], []
        for v in V_: w, c = pickle.load(open(f"{P}{v}_{b}.pkl", "rb")); W += [(v, *t) for t in w if t[3] == "plain" and t[5]]; C += [t for t in c if t[3] == "plain" and t[5]]
        g = lambda t: t[4] - t[5][0] if t[4] >= t[5][1] else -999.; e = np.array([g(t) for t in C]); T = np.quantile(e, 1 - q); y = np.array([g(t[1:]) for t in W]) > max(T, 0); k = np.array([t[3] for t in W]); vi = np.array([t[0] for t in W]); m = lambda z: y[z].mean()
        print(f"  {b:10s} {T:6.1f}   {y.mean():.2f}   {m(k == 0):.2f}   {m(k == 1):.2f}   {m(k > 1):.2f}    | " + "  ".join(f"{m(vi == v):.2f}" for v in V_))
