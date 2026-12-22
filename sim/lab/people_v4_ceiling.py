"""Ceiling and number of places, from cover_<villa>_<floor>.npz (person -7 dBsm at the traced spots, every spot counts once). Simulated. No detector here.
Usage: python people_v4_ceiling.py <files>      prints for 10, 16, 24, 32 evenly spread places and 60 or 120 s a place: share with echo over noise 60 or more summed over the places (the old ceiling), and share with 25 or more from two places"""
import sys, os, numpy as np
def choose(side, n):
    out = []
    for sd in range(4): k = np.flatnonzero(side == sd); m = max(1, int(round(n * len(k) / len(side)))); out += [k[j] for j in np.unique(np.round((np.arange(m) + .5) * len(k) / m - .5).astype(int))]          # as people_v4_run.choose
    return out
Z = [np.load(f) for f in sys.argv[1:]]; M = [z["R"][0][:, range(z["R"].shape[2]), range(z["R"].shape[2])] / float(z["T"]) for z in Z]; floor = [int(f.split("_")[-1][0]) for f in sys.argv[1:]]; name = [os.path.basename(f)[6:-4] for f in sys.argv[1:]]
for T in (60, 120):
    for n in (10, 16, 24, 32):
        a = [((m[:, choose(z["stops"][:, 0], n)] * T).sum(1) >= 60) for z, m in zip(Z, M)]; b = [((m[:, choose(z["stops"][:, 0], n)] * T >= 25).sum(1) >= 2) for z, m in zip(Z, M)]; g = lambda q, k: np.concatenate([x for x, f in zip(q, floor) if k is None or f == k] or [np.array([np.nan])]).mean()
        print(f"{T} s x {n} places = {T * n / 60:.0f} min: sum 60+ {g(a, None):.3f} (ground {g(a, 0):.3f}, upper {g(a, 1):.3f}) | two places 25+ {g(b, None):.3f} (ground {g(b, 0):.3f}, upper {g(b, 1):.3f}) |", " ".join(f"{q} {x.mean():.2f}/{y.mean():.2f}" for q, x, y in zip(name, a, b)))
print("spots:", dict(zip(name, map(len, M))))
