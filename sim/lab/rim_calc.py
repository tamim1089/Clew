# Two sheets in one plane (wall a, pane or door b). Right factor of the straight-through part at their common rim: T_b - T_a. What seams.py leaves: (1 - T_a) (R_a - R_b) / R_a of the stronger sheet a.
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]; os.environ.update(VILLA="G501", HARD="1")
import numpy as np, villa as V
try: import villa_real
except Exception: pass
import walk as W
def slab(eps, sig, d, f, pol="te", th=0.):
    lam = 299792458. / f; e = eps - 1j * sig / (2 * np.pi * f * 8.854e-12); c = np.cos(th); s = np.sqrt(e - np.sin(th) ** 2)
    r = (c - s) / (c + s) if pol == "te" else (e * c - s) / (e * c + s); q = 2 * np.pi * d / lam * s; p = np.exp(-2j * q)
    return r * (1 - p) / (1 - r * r * p), (1 - r * r) * np.exp(-1j * q) / (1 - r * r * p) * np.exp(1j * 2 * np.pi * d / lam * c)
print("block eps", V.HB_EPS, "custom", {k: v for k, v in V.CUSTOM.items() if any(w in k for w in ("glass", "door", "wood", "rc", "win"))})
F = np.linspace(1.6e9, 4.8e9, 65)
sheets = {"block 20 cm": (V.HB_EPS, lambda f: V.hb_sigma(f), .2), "block 10 cm": (V.HB_EPS, lambda f: V.hb_sigma(f), .1)}
for k, v in V.CUSTOM.items():
    if any(w in k for w in ("glass", "door", "wood")): sheets[k] = (v[0], (lambda s: (lambda f: s(f) if callable(s) else s))(v[1]), v[2])
sheets.setdefault("glass 6 mm", (6.31, lambda f: .0036 * (f / 1e9) ** 1.3394, .006)); sheets.setdefault("wood 4 cm", (1.99, lambda f: .0047 * (f / 1e9) ** 1.0718, .04))
RT = {k: np.array([slab(e, s(f), d, f) for f in F]) for k, (e, s, d) in sheets.items()}
for a in ("block 20 cm", "block 10 cm"):
    for b in RT:
        if b.startswith("block"): continue
        (Ra, Ta), (Rb, Tb) = RT[a].T, RT[b].T; swap = np.abs(Rb) > np.abs(Ra); R1, T1, R2 = np.where(swap, Rb, Ra), np.where(swap, Tb, Ta), np.where(swap, Ra, Rb)
        right = np.where(swap, Ta - Tb, Tb - Ta); ours = (1 - T1) * (R1 - R2) / R1
        print(f"{a} beside {b:14s} |T| {np.abs(Ta).mean():.2f} and {np.abs(Tb).mean():.2f}, |R| {np.abs(Ra).mean():.2f} and {np.abs(Rb).mean():.2f}: right {np.abs(right).mean():.2f}, ours {np.abs(ours).mean():.2f}, error {np.abs(right - ours).mean():.2f} of the free field")
