"""damp_hollow.py with the wall plus ground echo in it: does the loss reader for hollow blocks survive it? Calculated, no scan. Walls and learner of damp_hollow.py, case "loss", echo error -30 dB, ground echo -25 dB (0.056) with the wall's own spectrum and a free phase within 0.4 rad, walk 1.83 m off.
Reader sees strength per tone. Ways: no ground at all; ground only where it is read, not where it learned; ground in both. Same height in learning and reading.
Usage: python sim/lab/damp_hollow_ground.py [number of blocks]"""
import sys; from damp_hollow import *
n = int(sys.argv[1]) if len(sys.argv) > 1 else 120; r = np.random.default_rng(5); q = [wall(r, "loss") for _ in range(n)]; E = np.array([a[1] for a in q]); y = -10 * np.log10((np.abs(np.array([a[2] for a in q])) ** 2).mean(1)); m = np.random.default_rng(9)
N = np.array([sum((m.normal() + 1j * m.normal()) * np.exp(-4j * np.pi * f * a / C0) for a in m.uniform(-.1, .5, 12)) for _ in E]); N *= 10 ** (-30 / 20) * np.sqrt((np.abs(E) ** 2).mean() / (np.abs(N) ** 2).mean()); lv = lambda Z: 20 * np.log10(np.abs(Z) + 1e-3)
def mixed(A, B, k=10):
    """learn on A, read B, same folds as learn()"""
    i = np.random.default_rng(0).permutation(len(y)) % k; out = np.zeros(len(y))
    for g in range(k): X = np.where((i == g)[:, None], B, A); out[i == g] = learn(X, y, k)[i == g]
    return out
rep = lambda p: f"{np.median(np.abs(p - y)):.1f} / {np.percentile(np.abs(p - y), 90):.1f}"
print(f"{n} walls, loss {y.min():.0f} to {y.max():.0f} dB; guessing the mean misses {rep(np.full(n, y.mean()))}; no ground echo {rep(learn(lv(E + N), y))} dB (middle / one in ten)", flush=True)
for h in (.35, .65, 1.5, 1.8, 2.0, 2.3):
    D = np.hypot(1.83, h) - 1.83; G = E * .056 * np.exp(1j * m.uniform(-.4, .4, n))[:, None] * np.exp(-4j * np.pi * f * D / C0)
    print(f"height {h}, ground {D:.2f} m behind: not known to the reader {rep(mixed(lv(E + N), lv(E + N + G)))}; learned with it {rep(learn(lv(E + N + G), y))} dB", flush=True)
