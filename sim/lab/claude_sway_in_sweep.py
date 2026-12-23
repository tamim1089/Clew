"""Claude: the pole sways WHILE the radio steps through its 401 tones. Aimed G502 scans from 20 m, frozen far rule (crane_far_v4). Simulated, one house, truth only scores. Follows claude_depth_shake.py (error that stands still during a sweep).
Every sweep starts at a random moment of a sine sway towards the house (period 1.5 s, all tones evenly spaced over the sweep time). Sender and listener of a pair hang on the same pole and move together.
  raw = nothing done    aligned = one delay and phase per sweep, from the house face's own echo    ruler = also the change of the face echo's phase from tone to tone (smooth curve, order 4) taken out
Pass mark for 'ruler', written before the first run: sway 16 mm rms, sweep 0.5 s, all 3 draws and both sides: shown at least 0.9 of the unshaken scan's, wrong at most 0.05 more. Control: walls moved 1 m under 0.05.
  python sim/lab/claude_sway_in_sweep.py <west|front> <sway mm rms> <sweep s>"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
with contextlib.redirect_stdout(io.StringIO()): import crane_far_v4 as V4
R = V4.R; side = sys.argv[1]; MEM = {}; _load, _savez = np.load, np.savez; C0 = 299792458.
np.load = lambda p, *a, **k: dict(MEM[p]) if isinstance(p, str) and p in MEM else _load(p, *a, **k)
np.savez = lambda p, *a, **k: MEM.__setitem__(p, k) if isinstance(p, str) and ("late_" in p or p.startswith("mem/")) else _savez(p, *a, **k)
z = dict(_load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz")); H, f, tx, rx, a = z["H_hollow"].astype(complex), z["freqs"].astype(float), z["tx"].astype(float), z["rx"].astype(float), float(z["dist"])
L0 = np.sqrt(((rx - tx)[:, [0, 2]]**2).sum(1) + (2 * a)**2); fold = C0 / (f[1] - f[0])
def aligned(H):
    n = 16384; dL = fold / n; off = np.arange(-.6, 1.2, .002); P = np.fft.ifft(H * np.blackman(len(f)), n=n, axis=1); at = ((L0[:, None] + off) / dL) % n; i = at.astype(int); w = at - i
    A = np.abs((1 - w) * np.take_along_axis(P, i % n, 1) + w * np.take_along_axis(P, (i + 1) % n, 1)); o = off[A.argmax(1)]; mid = np.median(o)
    G = H * np.exp(2j * np.pi * f * (o - mid)[:, None] / C0); s = (G * np.blackman(len(f)) * np.exp(2j * np.pi * f * (L0 + mid)[:, None] / C0)).sum(1); return G * np.exp(-1j * np.angle(s))[:, None], np.std(o)
def run(G, name):
    p = f"mem/raw_hollow_G502_{side}_far20_pole_sway.npz"; MEM.clear(); MEM[p] = dict(z, H_hollow=G.astype(np.complex64))
    with contextlib.redirect_stdout(io.StringIO()): q = V4._load(p); q["lim"] = -32.; M = V4.lines(q, "C")
    s, w, t, d = R.score(q, M); print(f"{side:5s} {name:26s} shown {s:.2f} wrong {w:.2f} of {d:5.1f} m drawn | walls moved 1 m {R.score(q, M, 1.)[0]:.2f}, 2.5 m {R.score(q, M, 2.5)[0]:.2f}", flush=True)
def ruler(H):
    G, _ = aligned(H); n = 8192; dL = fold / n; rel = ((np.arange(n) * dL - L0[:, None] + n * dL / 2) % (n * dL)) - n * dL / 2; x = np.linspace(-1, 1, len(f))
    for half in (.7, .45):                                                       # metres of path each side of the face echo that are kept
        gate = np.clip((half + .15 - np.abs(rel - .1)) / .15, 0, 1); F = np.fft.fft(np.fft.ifft(G, n=n, axis=1) * gate, axis=1)[:, :len(f)] * np.exp(2j * np.pi * f * L0[:, None] / C0)
        T = (F / np.abs(F).mean(1, keepdims=True)).sum(0); D = F * T.conj(); fix = np.empty_like(x * G[:, :].real)
        for k, d in enumerate(D):
            w = np.abs(d); fix[k] = np.polyval(np.polyfit(x, np.unwrap(np.angle(np.convolve(d, np.ones(9), "same"))), 4, w=w / w.max()), x)
        G = G * np.exp(-1j * fix)
    return G
mm, T_ = float(sys.argv[2]), float(sys.argv[3])
if mm == 0: run(H, "still, raw"); run(ruler(H), "still, ruler")
for seed in (1, 2, 3) if mm else ():
    g = np.random.default_rng(seed); _, sweep = np.unique(np.c_[tx, rx].round(3), axis=0, return_inverse=True); ph = g.uniform(0, 2 * np.pi, sweep.max() + 1)[sweep.ravel()]
    y = mm * 1e-3 * np.sqrt(2) * np.sin(ph[:, None] + 2 * np.pi * np.linspace(0, T_, len(f)) / 1.5); S = H * np.exp(4j * np.pi * f * y / C0); n_ = f"{mm:g} mm, {T_:g} s, draw {seed}"
    run(S, n_ + ", raw"); run(aligned(S)[0], n_ + ", aligned"); run(ruler(S), n_ + ", ruler")
