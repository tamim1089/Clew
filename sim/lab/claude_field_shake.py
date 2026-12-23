"""Claude: all handling errors of two men with light poles at once, walls from 20 m. Aimed G502 scans, frozen far rule (crane_far_v4). Simulated, one house, truth only scores.
Per antenna place: 100 mm rms towards the house, 100 mm rms along it, 10 mm rms in height, none of it known. The pole sways 45 mm rms (period 1.5 s) during a 0.5 s sweep. Receiver noise of a 1 microwatt radio is in the echoes BEFORE they are lined up.
  raw = nothing done    aligned = one delay and one phase per sweep, from the house face's own echo
Pass mark for 'aligned', written before the first run: all 5 draws and both sides, shown at least 0.9 of the unshaken scan's and wrong at most 0.05 more. Control: walls moved 1 m under 0.05.
Not in it: a random phase after each retune of the radio (needs a cable loop), a slow walk during a sweep, a second house.
  With 'bar': both antennas sit on one stiff bar, so each STOP gets one error (100 mm towards the house, along it; 10 mm in height) shared by sender and listener. Same pass mark, written before its first run.
  With 'rows' as last word: the program is told the intended height of each antenna (2.3 or 2.8 m) and not the shaken one, because it groups antennas by height rounded to 1 cm. A 1 cm height error changes the path by about 0.1 mm at this distance (calculated) and is left out of the echo. Same pass mark.
  python sim/lab/claude_field_shake.py <west|front> <bar|loose> [mm along the wall, default 100] [rows]"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
with contextlib.redirect_stdout(io.StringIO()): import crane_far_v4 as V4
R = V4.R; side = sys.argv[1]; MEM = {}; _load, _savez = np.load, np.savez; C0 = 299792458.
np.load = lambda p, *a, **k: dict(MEM[p]) if isinstance(p, str) and p in MEM else _load(p, *a, **k)
np.savez = lambda p, *a, **k: MEM.__setitem__(p, k) if isinstance(p, str) and ("late_" in p or p.startswith("mem/")) else _savez(p, *a, **k)
z = dict(_load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz")); H, f, tx, rx, a = z["H_hollow"].astype(complex), z["freqs"].astype(float), z["tx"].astype(float), z["rx"].astype(float), float(z["dist"])
TX, RX = tx.copy(), rx.copy(); L0 = None; fold = C0 / (f[1] - f[0])
def aligned(H):
    n = 16384; dL = fold / n; off = np.arange(-.6, 1.2, .002); P = np.fft.ifft(H * np.blackman(len(f)), n=n, axis=1); at = ((L0[:, None] + off) / dL) % n; i = at.astype(int); w = at - i
    A = np.abs((1 - w) * np.take_along_axis(P, i % n, 1) + w * np.take_along_axis(P, (i + 1) % n, 1)); o = off[A.argmax(1)]; mid = np.median(o)
    G = H * np.exp(2j * np.pi * f * (o - mid)[:, None] / C0); s = (G * np.blackman(len(f)) * np.exp(2j * np.pi * f * (L0 + mid)[:, None] / C0)).sum(1); return G * np.exp(-1j * np.angle(s))[:, None], np.std(o)
def run(G, name):
    p = f"mem/raw_hollow_G502_{side}_far20_pole_field.npz"; MEM.clear(); MEM[p] = dict(z, H_hollow=G.astype(np.complex64), tx=tx.astype(np.float32), rx=rx.astype(np.float32))
    with contextlib.redirect_stdout(io.StringIO()): q = V4._load(p); q["lim"] = -32.; M = V4.lines(q, "C")
    s, w, t, d = R.score(q, M); print(f"{side:5s} {name:26s} shown {s:.2f} wrong {w:.2f} of {d:5.1f} m drawn | walls moved 1 m {R.score(q, M, 1.)[0]:.2f}, 2.5 m {R.score(q, M, 2.5)[0]:.2f}", flush=True)
AL = float(sys.argv[3]) / 1e3 if len(sys.argv) > 3 else .1; HZ = 0. if 'rows' in sys.argv else .1; NAME = ('stiff bar' if 'bar' in sys.argv else 'all loose') + (', by row' if 'rows' in sys.argv else '')
KT = 1.380649e-23 * 290; t_tone = (128 / 8 / 1.2) / (len(TX) / (np.ptp(TX[:, 0]) + .4)) / len(f); sigma = np.sqrt(KT * 10**.6 / (t_tone * 1e-6 * 10**.6))     # same budget as neon_hood_reconstruct
_, sweep = np.unique(np.c_[TX, RX].round(3), axis=0, return_inverse=True); sweep = sweep.ravel()
for seed in range(1, 6):
    g = np.random.default_rng(100 + seed); tx, rx = TX.copy(), RX.copy(); e = np.zeros(len(H))
    if "bar" in sys.argv:
        u, inv = np.unique(TX[:, 0].round(3), return_inverse=True); q_ = g.normal(0, .1, (len(u), 3))[inv.ravel()]; e = 2 * q_[:, 0]
        for P in (tx, rx): P[:, 0] += AL * 10 * q_[:, 1]; P[:, 2] += HZ * q_[:, 2]
    else:
        for P in (tx, rx):
            u, inv = np.unique(P.round(3), axis=0, return_inverse=True); inv = inv.ravel(); q_ = g.normal(0, .1, (len(u), 3)); e += q_[inv, 0]; P[:, 0] += AL * 10 * q_[inv, 1]; P[:, 2] += HZ * q_[inv, 2]
    y = .045 * np.sqrt(2) * np.sin(g.uniform(0, 2 * np.pi, sweep.max() + 1)[sweep][:, None] + 2 * np.pi * np.linspace(0, .5, len(f)) / 1.5)
    S = H * np.exp(-2j * np.pi * f * (e[:, None] - 2 * y) / C0) + (g.standard_normal(H.shape) + 1j * g.standard_normal(H.shape)) * sigma / np.sqrt(2)
    L0 = np.sqrt(((rx - tx)[:, [0, 2]]**2).sum(1) + (2 * a)**2); run(S, f"{NAME}, {AL*1e3:g} mm along, draw {seed}, raw"); run(aligned(S)[0], f"{NAME}, {AL*1e3:g} mm along, draw {seed}, aligned")
