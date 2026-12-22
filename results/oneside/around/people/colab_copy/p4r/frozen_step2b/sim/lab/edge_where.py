"""Where along the depth do two scans of the same places differ? Power of the difference and of the first scan per 0.5 m behind the outer wall, dB of the strongest. Simulated. Usage: edge_where.py <normal> <again> <full>"""
import sys, numpy as np
Z = [np.load(q) for q in sys.argv[1:]]; f = Z[0]["freqs"]; d = float(-np.median(Z[0]["tx"][:, 1])); w = np.hanning(len(f) + 2)[1:-1]; y = np.arange(-1, 13, .05); P = np.exp(2j * np.pi * np.outer(f, 2 * (y + d)) / 299792458.0); a = Z[0]["H"]; p = lambda h: (abs((h * w) @ P) ** 2).sum(0)
s = p(a); D = [p(z["H"] - a) for z in Z[1:]]; top = s.max(); z = Z[0]["tx"][:, 2]
for k in np.arange(-1, 13, .5): m = (y >= k) & (y < k + .5); print(f"{k:5.1f} m  signal {10 * np.log10(s[m].mean() / top):6.1f}  differences", *[f"{10 * np.log10(q[m].mean() / top):6.1f}" for q in D])
print("per antenna height, inside 0.5 to 11 m, difference in dB of the signal:"); m = (y > .5) & (y < 11)
for h in np.unique(z.round(2)): k = z.round(2) == h; g = lambda x: (abs((x[k] * w) @ P[:, m]) ** 2).sum(); print(f"  {h:.2f} m", *[f"{10 * np.log10(g(q['H'] - a) / g(a)):.1f}" for q in Z[1:]])
