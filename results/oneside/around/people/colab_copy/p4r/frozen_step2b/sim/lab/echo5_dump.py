"""Everything echo5.clean needs, small enough to take home: per antenna height pair the summed echo per 0.1 m of walk and 0.04 m of way (complex). Simulated.
Usage: python echo5_dump.py <in.npz> <out.npz>"""
import sys, numpy as np, echo5 as E
z = np.load(sys.argv[1]); H, tx, rx, f = z["H"], z["tx"].astype(float), z["rx"].astype(float), z["freqs"]; d = float(-np.median(tx[:, 1])); H, mv = E.align(H, tx, rx, f, d)
zz = np.round(np.c_[tx[:, 2], rx[:, 2]], 2); out = dict(LG=E.LG.astype(np.float32), d=d, f=f, status="simulated")
for i, key in enumerate(np.unique(zz, axis=0)):
    s = np.flatnonzero((zz == key).all(1)); mid = (tx[s, 0] + rx[s, 0]) / 2; off2 = np.round((tx[s] - rx[s]) ** 2 @ np.ones(3), 5); xb = np.round(mid / E.XB).astype(int); x0 = xb.min(); xb -= x0; V = np.zeros((xb.max() + 1, len(E.LG)), complex); c = np.zeros(len(V))
    for o in np.unique(off2): k = off2 == o; np.add.at(V, xb[k], H[s[k]] @ E.basis(f, o, 1.0).T * np.sqrt(E.LG ** 2 + o)); np.add.at(c, xb[k], 1)
    out[f"V{i}"] = (V / np.maximum(c, 1)[:, None]).astype(np.complex64); out[f"z{i}"] = key; out[f"x{i}"] = (np.arange(len(V)) + x0) * E.XB
np.savez(sys.argv[2], **out)
