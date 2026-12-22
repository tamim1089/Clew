"""Doorway cases of field_cases.py: level of the doorway echo in the full field and in the tracer, shut, open and with the leaf standing open. Simulated.
Level = mean over 9 receivers of the energy from 0.35 m before the nearest to 0.35 m after the farthest part of the doorway, dB under the plain 20 cm wall peak. 1 m beside the doorway the sender stands in front of the wall: there the same wall without doorway is taken off first, in both, or its echo would cover the doorway."""
import os, sys, json, numpy as np; S = os.environ["TMPDIR"]; F = np.linspace(1.6e9, 4.8e9, 401); C = 299792458.; w = np.hanning(401); R = np.arange(.3, 5.2, .01); Z = np.exp(2j * np.pi * np.outer(R, F) * 2 / C) / w.sum(); RX = np.linspace(.1, .9, 9); TAG = os.environ.get("TAG", ""); D = 1.8
rd = lambda p, n, g="": np.load(f"{S}/{p}_{n.replace(' ', '_')}{g}.npy"); f_ = lambda n: rd("fld", n); t_ = lambda n: rd("trc", n, TAG); mf, mt = (lambda q: (q * w) @ Z.T), (lambda q: (q * w) @ Z.T * np.sqrt(2 * R)); ref = np.sqrt((abs(mf(f_("plain wall"))[:, abs(R - 1.8) < .3]).max(1) ** 2).mean()); out = {}
def lev(q, a0, far):
    e = []
    for i, u in enumerate(RX):
        r = [(np.hypot(a0 - x, D + y) + np.hypot(a0 + u - x, D + y)) / 2 for x, y in ([(-.47, 0), (.47, 0)] + ([(0., 0)] if a0 == 0 else []) + ([(-.45, 1.)] if far else []))]; m = (R > min(r) - .35) & (R < max(r) + .35); e.append((abs(q[i, m]) ** 2).mean())
    return np.array(e)
db = lambda e: 10 * np.log10(e.mean()) - 20 * np.log10(ref)
for t in ("", ", field across"):
    for u, a0 in (("in front", 0.), ("1 m beside", 1.47)):
        L = {}
        for far in (0, 1):
            for k in ("shut", "open") if not far else ("open", "with the leaf standing open"):
                n = f"doorway {k}, {u}{t}"
                try: f, h = f_(n), t_(n); b = (f_("doorway none, plain 10 cm wall" + t), t_("doorway none, plain 10 cm wall" + t)) if a0 else (0, 0)
                except FileNotFoundError: continue
                x, y = lev(mf(f - b[0]), a0, far), lev(mt(h - b[1]), a0, far); q = 10 * np.log10(y / x); L[k, far] = (db(x), db(y)); lim = 5 if t else 3
                print(f"{n:62s} full {db(x):6.1f}  tracer {db(y):6.1f}  error {db(y) - db(x):+5.1f}  single receivers {q.min():+5.1f} to {q.max():+5.1f}  {'within' if abs(db(y) - db(x)) <= lim else 'OVER'}"); out[n + (" (long window)" if far else "")] = [round(float(v), 1) for v in L[k, far]]
        for a, b_, far in (("shut", "open", 0), ("with the leaf standing open", "open", 1)):
            if (a, far) in L and (b_, far) in L: print(f"      {a} minus open: full {L[a, far][0] - L[b_, far][0]:+5.1f}  tracer {L[a, far][1] - L[b_, far][1]:+5.1f}")
json.dump(out, open(f"results/oneside/around/profile/doorway_table{TAG}.json", "w"))
