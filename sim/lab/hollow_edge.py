"""How wrong is the hollow field at rims of block walls? It multiplies the solid wall's edge echo by R_hollow / R_solid; the edge needs (T_b - T_a) S + (R_a - R_b) M with the hollow wall's own R and T. Echo straight back to the sender, wave 10 to 40 degrees off the wall's normal, field upright, power mean over 1.6 to 4.8 GHz. Calculated."""
import os, sys; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; os.environ.setdefault("SIDE", "back"); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk as K, hollow as H
Q = H.ratios(K); f = K.FREQS; db = lambda v: 10 * np.log10(np.mean(np.abs(v) ** 2)); seen = {}
for kind, name in (("out", "20 cm outer wall"), ("in", "10 cm inner wall")):
    rR, rT, R, T, R0, T0 = Q[kind]
    for a in (10, 25, 40):
        i = int(np.argmin(abs(H.ANG - a))); c = int(np.argmin(abs(f - K.FC))); Rs, Ts = R0[c, i], T0[c, i]                  # what the simulator uses: one tone
        for side in (1, -1):
            for bn, Tb, Rb in (("free rim", 1., 0.), ("beside glass", None, None), ("beside wood door", None, None)):
                if Tb is None:
                    e, s, t = (6.31, .0036 * 3.2 ** 1.3394, .006) if "glass" in bn else (*K.V.CUSTOM["door_wood"][:2], .02); Rb, Tb = (v.reshape(-1)[0] for v in H.slab(e, s, t, np.array([K.FC]), K.FC, np.array([float(a)])))
                M = side / np.sin(np.radians(a)); true = (Tb - T[:, i]) + (R[:, i] - Rb) * M; used = rR[:, i] * ((Tb - Ts) + (Rs - Rb) * M); seen.setdefault((name, bn), []).append((db(used - true) - db(true), db(used) - db(true)))
for k, v in seen.items(): v = np.array(v); print(f"{k[0]:17s} {k[1]:17s} error against the right rim echo: middle {np.median(v[:, 0]):+.0f} dB, {v[:, 0].min():+.0f} to {v[:, 0].max():+.0f} | strength off by {np.median(v[:, 1]):+.1f} dB, {v[:, 1].min():+.1f} to {v[:, 1].max():+.1f}")
print("20 cm |T| hollow / solid at 3.2 GHz", *(round(abs(Q[k][3][c, 0]), 3) for k in ("out", "in")), "/", *(round(abs(Q[k][5][c, 0]), 3) for k in ("out", "in")))
