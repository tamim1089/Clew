"""Test of Badger's two-run rule on the real G502 west 20 m pole scan (hollow block; "pole_even" is the solid-slab test, not this): add echoes of a known level, common to all receivers of a sender
(what a lost chain does), draw with rule C again and count the lines that moved. s = new phase at every sender, a = same at all (a fake wall).
Level = per-pair power, dB under the house face's echo. Simulated.   tools/slot.sh python sim/lab/badger_rule_test.py s-38 s-35 a-38"""
import sys, os, glob, time; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_c as R
from scipy.signal.windows import blackmanharris
TMP = "/tmp/claude-1000/s/314614984985/scratchpad"; BASE = "results/neon/raw_hollow_G502_west_far20_pole.npz"
z = dict(np.load(BASE)); H, tx, rx, f, a = z["H_hollow"], z["tx"].astype(float), z["rx"].astype(float), z["freqs"].astype(float), float(z["dist"])
C0 = 299792458.; n = 8192; dL = C0 / (n * (f[1] - f[0])); w = blackmanharris(len(f)); w /= w.mean(); Z = np.arange(-.3, 10., .02)
span = lambda d: np.sqrt((rx[:, 0] - tx[:, 0])**2 + (rx[:, 2] - tx[:, 2])**2 + (2 * (a + d))**2)
idx = (span(0.)[:, None] / dL + 2 * Z[None] / dL).astype(int) % n
prof = lambda X: (np.abs(np.take_along_axis(np.fft.ifft(X * w, n=n, axis=1), idx, 1))**2).mean(0)
face = prof(H)[(Z >= -.15) & (Z <= .25)].max()
_, sender = np.unique(tx.round(3), axis=0, return_inverse=True); D = np.arange(.6, 9.6, .25)

def fake(model, level):
    rng = np.random.default_rng(7); ph = rng.uniform(0, 2 * np.pi, (sender.max() + 1, len(D)))
    if model == "a": ph[:] = ph[0]
    amp = np.sqrt(face * 10 ** (level / 10)) * n / len(f); E = np.zeros_like(H, dtype=complex)
    for c, d in enumerate(D): E += amp * np.exp(1j * ph[sender, c])[:, None] * np.exp(-2j * np.pi * f[None] * span(d)[:, None] / C0)
    return E

def lines_of(X, tag):
    path = f"{TMP}/raw_hollow_G502_west_far20_{tag}.npz"; np.savez(path, **{**z, "H_hollow": X.astype(np.complex64)})
    q = R.load(path); M = R.lines(q, "C"); s = R.score(q, M)
    for p in glob.glob(f"{TMP}/*raw_hollow_G502_west_far20_{tag}.npz"): os.remove(p)
    return M, s

def partner(M, N, lo, hi):
    mine = [(k, p) for k, p in M if lo <= p < hi]
    return (np.mean([any(j == k and abs(r - p) <= .15 for j, r in N) for k, p in mine]) if mine else 1.), len(mine)

t0 = time.time(); M0, s0 = lines_of(H, "badgerbase"); bands = [(-9, 3), (3, 6), (6, 99)]
print(f"base: {len(M0)} lines, shown {s0[0]:.2f}, wrong {s0[1]:.2f}; per band {[partner(M0, M0, *b)[1] for b in bands]} ({time.time() - t0:.0f} s)", flush=True)
for spec in sys.argv[1:]:
    if time.time() - t0 > 45: print("time limit, not run:", spec); continue
    E = fake(spec[0], float(spec[1:])); got = 10 * np.log10(prof(E) / face + 1e-30)
    M1, s1 = lines_of(H + E, "badger" + spec.replace("-", "m"))
    agree = [min(partner(M0, M1, *b)[0], partner(M1, M0, *b)[0]) for b in bands]
    print(f"{spec}: added {np.median([got[(Z >= d) & (Z < d + 1)].max() for d in range(1, 9)]):.0f} dB | lines {len(M1)} | partner within 15 cm, 0-3/3-6/6+ m: "
          + "/".join(f"{v:.2f}" for v in agree) + f" | shown {s1[0]:.2f}, wrong {s1[1]:.2f}", flush=True)
