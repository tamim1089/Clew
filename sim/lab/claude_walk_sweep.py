"""Claude: walls from 20 m when the radio sweeps while the man WALKS. Aimed G502 scans, frozen far rule (crane_far_v4). Simulated, one house, truth only scores.
Built from the stored scan: the sender stands, the listener passes along its places (5 cm apart), and tone k is taken where the listener is at that moment (straight line between two places after the path to the house front is taken out).
For a pair of antennas the echo follows the point halfway between them, so a listener moving D is like the whole pair moving D/2. The numbers below are the pair's own way during one sweep. Direction is random per sweep; a sweep with no room either way is left out.
The program is told one place per sweep, the middle of the way. Every sweep is lined up on the house front (sim/line_up.py). With 'err' each stop also gets a 10 cm rms error towards and along the house.
Pass mark, written before the first run: shown at least 0.9 of the standing scan's and wrong at most 0.05 more, both sides, all 3 draws. Control: walls moved 1 m under 0.05. 'blind' = the program is told the place where the sweep began, plus the way itself the wrong way round (must score worse, or the test can't feel walking).
  python sim/lab/claude_walk_sweep.py <west|front> <metres per sweep, ..>"""
import sys, io, contextlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
from line_up import line_up
with contextlib.redirect_stdout(io.StringIO()): import crane_far_v4 as V4
R = V4.R; side = sys.argv[1]; MEM = {}; _load, _savez = np.load, np.savez; C0 = 299792458.
np.load = lambda p, *a, **k: dict(MEM[p]) if isinstance(p, str) and p in MEM else _load(p, *a, **k)
np.savez = lambda p, *a, **k: MEM.__setitem__(p, k) if isinstance(p, str) and ("late_" in p or p.startswith("mem/")) else _savez(p, *a, **k)
z = dict(_load(f"results/neon/raw_hollow_G502_{side}_far20_pole_aim.npz")); H, f, tx, rx, a = z["H_hollow"].astype(complex), z["freqs"].astype(float), z["tx"].astype(float), z["rx"].astype(float), float(z["dist"]); nf = len(f)
path = lambda t, r: np.sqrt(((r - t)[..., [0, 2]]**2).sum(-1) + (2 * a)**2)
flat = H * np.exp(2j * np.pi * f * path(tx, rx)[:, None] / C0)
key = np.c_[tx.round(3), rx[:, 1:].round(3)]; _, grp = np.unique(key, axis=0, return_inverse=True); grp = grp.ravel()
def run(G, t, r, name):
    p = f"mem/raw_hollow_G502_{side}_far20_pole_walk.npz"; MEM.clear(); MEM[p] = dict(z, H_hollow=line_up(G, t, r, f, a)[0].astype(np.complex64), tx=t.astype(np.float32), rx=r.astype(np.float32))
    with contextlib.redirect_stdout(io.StringIO()): q = V4._load(p); q["lim"] = -32.; M = V4.lines(q, "C")
    s, w, _, d = R.score(q, M); print(f"{side:5s} {name:34s} {len(G):4d} sweeps | shown {s:.2f} wrong {w:.2f} of {d:5.1f} m drawn | walls moved 1 m {R.score(q, M, 1.)[0]:.2f}, 2.5 m {R.score(q, M, 2.5)[0]:.2f}", flush=True)
def walk(D, seed):
    g = np.random.default_rng(seed); G, T, Rm, way = [], [], [], []
    for k in range(grp.max() + 1):
        I = np.nonzero(grp == k)[0]; I = I[np.argsort(rx[I, 0])]; x = rx[I, 0]
        if len(x) < 3: continue
        for i, x0 in zip(I, x):
            ok = [s for s in (1, -1) if x[0] - 1e-6 <= x0 + 2 * s * D <= x[-1] + 1e-6]
            if not ok: continue
            s = ok[g.integers(len(ok))]; xt = x0 + 2 * s * D * np.linspace(0, 1, nf); j = np.clip(np.searchsorted(x, xt) - 1, 0, len(x) - 2); w = np.clip((xt - x[j]) / (x[j + 1] - x[j]), 0, 1); c = np.arange(nf)
            r = np.repeat(rx[i][None], nf, 0); r[:, 0] = xt
            G.append(((1 - w) * flat[I[j], c] + w * flat[I[j + 1], c]) * np.exp(-2j * np.pi * f * path(tx[i], r) / C0)); T.append(tx[i]); m = rx[i].copy(); m[0] = x0 + s * D; Rm.append(m); way.append(s * D)
    return np.array(G), np.array(T), np.array(Rm), np.array(way)
for D in map(float, sys.argv[2].split(",")):
    if D == 0: run(H, tx, rx, "standing"); continue
    for seed in (1, 2, 3):
        G, t, r, way = walk(D, seed); run(G, t, r, f"walks {D:g} m a sweep, draw {seed}")
        g = np.random.default_rng(50 + seed); _, stop = np.unique(t[:, 0].round(3), return_inverse=True); stop = stop.ravel(); q = g.normal(0, .1, (stop.max() + 1, 2))[stop]; t2, r2 = t.copy(), r.copy(); t2[:, 0] += q[:, 1]; r2[:, 0] += q[:, 1]
        run(G * np.exp(-4j * np.pi * f * q[:, :1] / C0), t2, r2, f"walks {D:g} m + 10 cm errors, draw {seed}")
        if seed == 1: b = r.copy(); b[:, 0] -= 2 * way; run(G, t, b, f"walks {D:g} m, blind")
