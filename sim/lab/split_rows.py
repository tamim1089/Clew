"""Split a walk file into one file per pass, so each antenna height gets its own facade window check (O.facade_statics
averages over all pairs in a file; mixing heights lets upstairs windows relabel the ground-floor wall, 2026-12-16).
Usage: python sim/lab/split_rows.py <in.npz> <suffix>    walk_X.npz -> walk_X_p1.1<suffix>.npz, _p3.0, _p4.6"""
import sys, numpy as np
d = np.load(sys.argv[1]); suf = sys.argv[2] if len(sys.argv) > 2 else ""; z = np.round(d["tx"][:, 2], 2); n = 0
base = sys.argv[1][:-4][: -len(suf) or None] if suf else sys.argv[1][:-4]
zs = np.unique(z)
for lo, hi in zip(zs[::2], zs[1::2]):              # rows come in pairs; pairs may sit close together (2.6/2.85 and 3.0/3.4)
    m = (z == lo) | (z == hi); n += m.sum()
    np.savez(f"{base}_p{lo:.1f}{suf}.npz", H=d["H"][m], tx=d["tx"][m], rx=d["rx"][m], freqs=d["freqs"], split_from=sys.argv[1])
assert n == len(z), (n, len(z))
