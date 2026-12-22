"""Free door leaf at angles outside the table: full field against the tracer, now and with the door switch (TAG). In front of the leaf (-1.2 m) the leaf without end is taken off first, in both. Limits 3 dB along, 5 across. Simulated."""
import os, numpy as np; S = os.environ["TMPDIR"]; F = np.linspace(1.6e9, 4.8e9, 401); C = 299792458.; w = np.hanning(401); R = np.arange(.3, 5.2, .01); Z = np.exp(2j * np.pi * np.outer(R, F) * 2 / C) / w.sum(); RX = np.linspace(.1, .9, 9)
rd = lambda p, n, g="": np.load(f"{S}/{p}_{n.replace(' ', '_')}{g}.npy"); m_ = lambda q, k: (q * w) @ Z.T * k; one = 1.; two = np.sqrt(2 * R); ref = 20 * np.log10(np.sqrt((abs(m_(rd("fld", "plain wall"), 1.)[:, abs(R - 1.8) < .3]).max(1) ** 2).mean()))
for t in ("", ", field across"):
    for a in (-1.2, .35, .5, 1.0, 2.2):
        n = f"door leaf (wood 2 cm skins) end, {'angle test ' if a in (-1.2, .35, 2.2) else ''}{a} m{t}"; b = f"door leaf (wood 2 cm skins) without end, sender -1.2 m{t}"
        try: g = [rd("fld", n)] + [rd("trc", n, x) for x in ("", "_door")]; g = [q - (rd(p, b) if a < 0 else 0) for q, p in zip(g, ("fld", "trc", "trc"))]
        except FileNotFoundError as x: print(n, "missing", x.filename[-60:]); continue
        r0 = (np.hypot(a, 1.8) + np.hypot(a + RX, 1.8)) / 2; M = abs(R[None] - r0[:, None]) < .35; e = [np.array([(abs(m_(q, k)[i, M[i]]) ** 2).mean() for i in range(9)]) for q, k in zip(g, (1., two, two))]; db = [10 * np.log10(q.mean()) - ref for q in e]; s = 10 * np.log10(e[2] / e[0])
        print(f"{n:72s} full {db[0]:6.1f}  now {db[1] - db[0]:+5.1f}  door switch {db[2] - db[0]:+5.1f} [{s.min():+5.1f} {s.max():+5.1f}] {'pass' if abs(db[2] - db[0]) <= (5 if t else 3) else 'FAIL'}")
