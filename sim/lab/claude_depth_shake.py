"""Claude: how well must two men know their distance to the house, for walls from 20 m? Aimed G502 scans, frozen far rule (crane_far_v4). Simulated, one house, truth only scores.
Every antenna place gets a random error TOWARDS the house that the focusing does not know: the echo itself is shifted (both legs). Raven's shake (raven_now.py) moved the stored positions, whose distance to the house the focusing never reads.
  raw     = nothing done about it        aligned = every shot moved so that the house face's own echo (loudest within +-0.6 m of path of where the face should be) sits in place, delay and phase
Pass mark for 'aligned', written before the first run: at 100 mm, all 3 draws and both sides, shown at least 0.9 of the unshaken scan's and wrong at most 0.05 more. Control: walls moved 1 m must stay under 0.05.
  python sim/lab/claude_depth_shake.py <west|front> <mm,mm,..>"""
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
    p = f"mem/raw_hollow_G502_{side}_far20_pole_shake.npz"; MEM.clear(); MEM[p] = dict(z, H_hollow=G.astype(np.complex64))
    with contextlib.redirect_stdout(io.StringIO()): q = V4._load(p); q["lim"] = -32.; M = V4.lines(q, "C")
    s, w, t, d = R.score(q, M); print(f"{side:5s} {name:26s} shown {s:.2f} wrong {w:.2f} of {d:5.1f} m drawn | walls moved 1 m {R.score(q, M, 1.)[0]:.2f}, 2.5 m {R.score(q, M, 2.5)[0]:.2f}", flush=True)
if len(sys.argv) > 3: run(H, "not shaken, raw"); run(aligned(H)[0], "not shaken, aligned")
for mm in map(float, sys.argv[2].split(",")):
    for seed in (1, 2, 3):
        g = np.random.default_rng(seed); e = np.zeros(len(H))
        for P in (tx, rx): u, inv = np.unique(P.round(3), axis=0, return_inverse=True); e += g.normal(0, mm * 1e-3, len(u))[inv.ravel()]
        S = H * np.exp(-2j * np.pi * f * e[:, None] / C0); run(S, f"{mm:g} mm draw {seed}, raw"); G, o = aligned(S); run(G, f"{mm:g} mm draw {seed}, aligned")
