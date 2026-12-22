"""Lynx: rule C frozen (crane_far_c) on the two aimed G502 scans with parts of the band left out. Simulated. Truth only scores.
No scan copy goes to disk: np.load / np.savez are redirected to memory for the cut file and the scorer's late_ copy.
  python sim/lab/lynx_holes_aim.py <west|front>      runs the cases not yet in holes_aim_runs.txt, one line each"""
import sys, io; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings, crane_far_c as C; warnings.filterwarnings("ignore")
side = sys.argv[1]; OUT = "docs/debate/agents/lynx/holes_aim_runs.txt"; MEM = {}
_load, _savez = np.load, np.savez
np.load = lambda p, *a, **k: dict(MEM[p]) if isinstance(p, str) and p in MEM else _load(p, *a, **k)
def savez(p, *a, **k):
    if isinstance(p, str) and ("late_" in p or p.startswith("mem/")): MEM[p] = k
    else: _savez(p, *a, **k)
np.savez = savez
z = dict(_load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz")); H, f = z["H_hollow"], z["freqs"]; F = f / 1e6
MOB = ((1710, 1785), (1805, 1880), (1920, 2200), (2300, 2400), (2496, 2690), (3300, 3800))      # UAE 15 (mobile)
AIR = ((2690, 2900), (4200, 4400))                                                              # no transmitting 2690-2700, radar, altimeters
out = lambda holes: ~np.any([(F > a - 1) & (F < b + 1) for a, b in holes], 0)
band = lambda a, b: (F >= a) & (F <= b)
CASES = {"full 1.6-4.8": (np.ones(401, bool), 0), "1.6-4.4": (band(1600, 4400), 0), "2.0-4.4": (band(2000, 4400), 0),
         "mobile out, zeros": (out(MOB) & band(1600, 4400), 0), "mobile out, filled .02": (out(MOB) & band(1600, 4400), .02), "mobile out, filled .003": (out(MOB) & band(1600, 4400), .003),
         "mobile+aircraft out, zeros": (out(MOB + AIR) & band(1600, 4400), 0), "mobile+aircraft out, filled .02": (out(MOB + AIR) & band(1600, 4400), .02), "mobile+aircraft out, filled .003": (out(MOB + AIR) & band(1600, 4400), .003),
         "1.6-2.4 + 3.4-4.2, zeros": (band(1600, 2400) | band(3400, 4200), 0), "1.6-2.4 + 3.4-4.2, filled .003": (band(1600, 2400) | band(3400, 4200), .003),
         "3.8-4.8": (band(3800, 4800), 0), "16 MHz steps": (np.arange(401) % 2 == 0, 0), "32 MHz steps": (np.arange(401) % 4 == 0, 0),
         "random third": (np.isin(np.arange(401), np.random.default_rng(1).choice(401, 134, replace=False)), 0)}
def filled(keep, lam_f):
    X = np.where(keep[None, :], H, 0).astype(np.complex64)
    if not lam_f: return X
    N = 2048; fwd = lambda x: np.fft.fft(x, axis=1)[:, :401]; back = lambda y: np.fft.ifft(y, n=N, axis=1) * N
    for a in range(0, len(X), 300):                                  # few echoes (l1) fitted to the kept tones
        y = X[a:a + 300]; x = np.zeros((len(y), N), np.complex64); v = x.copy(); t = 1.0; lam = lam_f * np.abs(back(y)).max(1, keepdims=True)
        for it in range(150 if lam_f > .01 else 300):
            g = (v + back(np.where(keep, y - fwd(v), 0)) / N).astype(np.complex64); m = np.abs(g); xn = g * np.maximum(1 - lam / N / np.maximum(m, 1e-30), 0).astype(np.float32)
            tn = (1 + np.sqrt(1 + 4 * t * t)) / 2; v = xn + np.float32((t - 1) / tn) * (xn - x); x, t = xn, tn
        X[a:a + 300] = np.where(keep, y, fwd(x)).astype(np.complex64)
    return X
try: done = open(OUT).read()
except FileNotFoundError: done = ""
for name, (keep, lam) in CASES.items():
    tag = f"{side:5s} | {name} |"
    if tag in done: continue
    p = f"mem/raw_hollow_G502_{side}_far20_pole_aimlynx.npz"; MEM.clear(); MEM[p] = dict(z, H_hollow=filled(keep, lam))
    q = C.load(p); M = C.lines(q, "C"); s, w, t, d = C.score(q, M)
    line = f"{tag} tones {keep.sum():3d} | shown {s:.2f} wrong {w:.2f} of {d:.1f} m drawn | walls moved 1 m {C.score(q, M, 1.)[0]:.2f} | walls cut {len(C.lines(q, 'C', cut=C.walls_cut(q))) * .1:.1f} m"
    print(line, flush=True); open(OUT, "a").write(line + "\n")
