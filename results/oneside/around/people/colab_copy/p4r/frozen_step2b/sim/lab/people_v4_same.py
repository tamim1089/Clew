"""Is a path with the same surfaces and the same delay the same path, with the same strength, in two runs? Usage: python people_v4_same.py <a.npz> <b.npz>"""
import sys, numpy as np
A, B = (np.load(f) for f in sys.argv[1:3]); print(*sys.argv[1:3])
for nm, z in (("a", A), ("b", B)):
    o = np.lexsort((z["tau"].real, z["h"], z["L"])); L, h, t, p = z["L"][o], z["h"][o], z["tau"].real[o] * 299792458.0, np.abs(z["a"][o]) ** 2; same = (L[1:] == L[:-1]) & (h[1:] == h[:-1]); d = np.diff(t)[same]; r = np.maximum(p[1:], p[:-1])[same] / np.minimum(p[1:], p[:-1])[same]
    print(nm, "paths", len(L), "| neighbours in one run with the same surfaces", int(same.sum()), "| their distance apart, share under 0.1, 1, 3, 10 mm", [round(float(np.mean(d < x)), 3) for x in (1e-4, 1e-3, 3e-3, 1e-2)], "| power ratio, middle, 90 %, of those under 3 mm", np.round(np.quantile(r[d < 3e-3], [.5, .9]), 2).tolist() if (d < 3e-3).any() else "none")
# only surfaces lists that occur once in each run for a link: no doubt about the match
def single(z):
    k = np.rec.fromarrays([z["L"], z["h"]]); u, i, n = np.unique(k, return_index=True, return_counts=True); return u[n == 1], i[n == 1]
(ua, ia), (ub, ib) = single(A), single(B); _, x, y = np.intersect1d(ua, ub, return_indices=True, assume_unique=True); x, y = ia[x], ib[y]
dt = np.abs(A["tau"].real[x] - B["tau"].real[y]) * 299792458.0; db = 20 * np.log10(np.abs(B["a"][y]) / np.abs(A["a"][x])); w = A["walls"].ravel()[A["L"][x]]; pw = np.abs(A["a"][x]) ** 2
print("once in each run:", len(x), "| delay differs by, middle, 90, 99 % (mm)", np.round(np.quantile(dt, [.5, .9, .99]) * 1e3, 3).tolist(), "| strength differs, dB, 1, 10, 50, 90, 99 %", np.round(np.quantile(db, [.01, .1, .5, .9, .99]), 2).tolist())
near = dt < 1e-3; print("   of those within 1 mm:", int(near.sum()), "| share differing by more than 0.5 dB", round(float(np.mean(np.abs(db[near]) > .5)), 4), "| weighted by power", round(float(pw[near & (np.abs(db) > .5)].sum() / pw[near].sum()), 5)); c = A["c"][x]
for n in range(1, 13):
    k = near & (c == n)
    if k.sum() > 20: print(f"   {n} touches: {int(k.sum())} paths, more than 0.5 dB apart {np.mean(np.abs(db[k]) > .5):.4f}, second minus first, 10, 50, 90 %: {np.round(np.quantile(db[k], [.1, .5, .9]), 2).tolist()} dB")
