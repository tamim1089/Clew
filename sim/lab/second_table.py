"""Second test of the door switch and of the wall table: doorways of other width, distance and place (cases 'second doorway' of field_cases.py). The wall without doorway is taken off in both. Limits 3 dB along, 5 across, not more than 2 dB worse than now. Simulated.
Usage: python second_table.py <tag of the version to judge>"""
import os, sys, numpy as np; S = os.environ["TMPDIR"]; F = np.linspace(1.6e9, 4.8e9, 401); C = 299792458.; w = np.hanning(401); R = np.arange(.3, 6.5, .01); Z = np.exp(2j * np.pi * np.outer(R, F) * 2 / C) / w.sum(); RX = np.linspace(.1, .9, 9); tag = sys.argv[1]
rd = lambda p, n, g="": np.load(f"{S}/{p}_{n.replace(' ', '_')}{g}.npy"); m_ = lambda q: (q * w) @ Z.T; bad = n_ = 0
ref = 20 * np.log10(np.sqrt((abs(m_(rd("fld", "plain wall"))[:, abs(R - 1.8) < .3]).max(1) ** 2).mean()))
for t in ("", ", field across"):
    for wd, ds, a in ((.74, 1.8, .10), (.74, 1.8, .97), (1.24, 2.6, 1.22), (1.24, 2.6, 2.42)):
        L = {}
        for k in ("shut", "open"):
            nm = lambda q: f"second doorway {q} {wd} m, antennas at {ds} m, sender {a} m{t}"
            try: q = [m_(rd("fld", nm(k)) - rd("fld", nm("none")))] + [m_(rd("trc", nm(k), g) - rd("trc", nm("none"), g)) * np.sqrt(2 * R) for g in ("", tag)]
            except FileNotFoundError as x: print(nm(k), "missing", x.filename[-40:]); continue
            r = np.array([[(np.hypot(a - x, ds) + np.hypot(a + u - x, ds)) / 2 for x in (-wd / 2, wd / 2, np.clip(a, -wd / 2, wd / 2))] for u in RX]); M = (R[None] > r.min(1)[:, None] - .35) & (R[None] < r.max(1)[:, None] + .35)
            f, o, e = (10 * np.log10(np.mean([(abs(x[i, M[i]]) ** 2).mean() for i in range(9)])) - ref for x in q); L[k] = f, o, e; ok = abs(e - f) <= (5 if t else 3) and abs(e - f) <= abs(o - f) + 2; n_ += 1; bad += not ok
            print(f"{nm(k)[16:]:62s} full {f:6.1f}  now {o - f:+6.2f}  {tag[1:]} {e - f:+6.2f}  {'pass' if ok else 'FAIL'}")
        if len(L) == 2: print("      shut minus open: full {:+.1f}  now {:+.1f}  new {:+.1f}".format(*(x - y for x, y in zip(L["shut"], L["open"]))))
print(f"{tag}: {n_ - bad} of {n_} pass")
