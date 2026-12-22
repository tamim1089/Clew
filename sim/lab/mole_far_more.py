"""Mole: four test rows settled by sums at 20 m (27 m from the wall): arched doorway, 10 cm niche, stone tile on concrete, height cell. Calculated, flat faces, no noise."""
import numpy as np
exec(open("sim/lab/mole_far_rows.py").read().split('fmt = lambda')[0])
fmt = lambda v: " ".join(f"{x:5.1f}" for x in v)
for h in ROWS:
    pass
sq = dips()
arch = []
x = np.arange(-0.45, 0.451, 0.0375); top = 1.65 + np.sqrt(0.45 ** 2 - x ** 2)          # round head, crown 2.1 m
for h in ROWS:
    solid = P.R_IN * col(0, 3.5, h, R); vals = []
    for t in (top[len(top) // 2], np.mean(top)):
        vals.append(db(peak(solid) / peak(solid - P.R_IN * col(0, t, h, R))))
    arch.append(vals)
print("rows", ROWS); print("square opening 2.1 m       ", fmt(sq))
print("arch, crown 2.1 m (middle) ", fmt([a[0] for a in arch])); print("arch, mean head height     ", fmt([a[1] for a in arch]))
niche = []
for h in ROWS:
    solid = P.R_IN * col(0, 3.5, h, R); tot = np.exp(1j * np.outer(gate, 2 * k)) @ (W * (solid - P.R_IN * col(0, 2.1, h, R))) + np.exp(1j * np.outer(gate - 0.10, 2 * k)) @ (W * P.R_IN * col(0, 2.1, h, R))
    niche.append(db(peak(solid) / np.abs(tot).max()))
print("10 cm niche, 0.9 x 2.1 m   ", fmt(niche))
e0 = 8.854e-12


def stack(layers):
    """reflection of layers (eps, sigma S/m, thickness m) in air on a concrete half space"""
    n = lambda e, s: np.sqrt(e - 1j * s / (2 * np.pi * F * e0))
    nc = n(5.24, 0.0462 * (F / 1e9) ** 0.7822); ns = [n(e, s) for e, s, _ in layers] + [nc]
    all_n = [np.ones_like(F)] + ns; r = (all_n[-2] - all_n[-1]) / (all_n[-2] + all_n[-1])
    for i in range(len(layers) - 1, -1, -1):
        r0 = (all_n[i] - all_n[i + 1]) / (all_n[i] + all_n[i + 1]); q = np.exp(-2j * (2 * np.pi * F / C) * all_n[i + 1] * layers[i][2])
        r = (r0 + r * q) / (1 + r0 * r * q)
    return r


rms = lambda x: np.sqrt(np.sum(W * np.abs(x) ** 2))
bare = stack([])
for name, lay in (("1 cm marble on concrete", [(7.0, 0.01, 0.01)]), ("2 cm marble on concrete", [(7.0, 0.01, 0.02)]), ("thick marble", [(7.0, 0.01, 0.5)])):
    print(f"{name:25s} {db(rms(stack(lay)) / rms(bare)):+.1f} dB against bare concrete")
for span, what in ((1.6, "rows 1.2 to 2.8 m"), (4.8, "rows 1.2 to 6 m with a drone")):
    print(f"height cell at 27 m, {what}: {0.0937 * 27 / (2 * span):.2f} m")
