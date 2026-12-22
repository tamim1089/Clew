"""Copy subtraction when the walking distance wobbles. Wobble is added to the small scan copies: the outer wall, inner walls and the copy at d move with it, the copy at d - a does not. Wobble inside the half metre that is summed is not covered. Simulated."""
import os, sys; os.environ.setdefault("VILLA", "G501"); os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
from up_subtract import *
def move(S, d, F, dl): return pic(spec(S, d, F) * np.exp(-4j * np.pi * F * dl[:, None, None] / C0), d, F)      # dl per place, metres; cut windows only
def read(S, d, F):
    """Wobble per place from the outer wall echo, against the middle of all places."""
    g = np.abs(d) < .3; T = spec(S[:, :, g], d[g], F); c = np.arange(-.04, .0401, .0005); E = np.exp(4j * np.pi * F[None] * c[:, None, None] / C0); est = np.zeros(T.shape[1]); r = np.median(T.real, 1) + 1j * np.median(T.imag, 1)
    for _ in range(6):
        A = np.einsum("zptb,ztb,ctb->pc", T, r.conj(), E).real; est = c[A.argmax(1)]; est = est - np.median(est); r = (T * np.exp(4j * np.pi * F * est[:, None, None] / C0)).mean(1)
    return est
for side in ("back", "east"):
    S, x, d, f, a = load(side); F = tones(f); nb = V.OUT["neighbours"][side]; n = nb["d"]; L = 15. if side == "back" else V.OUT["depth"]; ok = (x > .5) & (x < L - .5) & (x > nb["a"] + .3) & (x < nb["b"] - .3)
    print(side, "wobble already in the scan, mm rms:", round(1e3 * read(S, d, F)[ok].std(), 2))
    for rms in (0, 1, 3, 10):
        res = {}
        for seed in range(4 if rms else 1):
            w = np.random.default_rng(seed).normal(size=len(x)); w = np.convolve(w, np.hanning(7), "same"); w = w / w.std() * rms * 1e-3; g = d < 1.3; Z = np.zeros_like(S); Z[:, :, g] = move(S[:, :, g], d[g], F, w); h = read(Z, d, F)
            for nm, D in (("d-a", n - a), ("d", n)):
                k = np.abs(d - D) < .45; M = subtract(S, x, d, f, D, 1, 0, (0,)); Q = Z.copy(); Q[:, :, k] = (M[:, :, k] + move((S - M)[:, :, k], d[k], F, w)) if nm == "d-a" else move(S[:, :, k], d[k], F, w); C = Q.copy(); C[:, :, g] = move(Q[:, :, g], d[g], F, -h)
                if nm == "d": C[:, :, k] = move(Q[:, :, k], d[k], F, -h)
                nn = np.abs(d - D) < .12; e = lambda A: 20 * np.log10(np.median(np.sqrt((np.abs(A[:, :, nn]) ** 2).sum(-1).mean(0)).max(1)[ok]))
                res.setdefault(nm, []).append((e(Q) - e(Q - subtract(Q, x, d, f, D, 1, 0, (0,))), e(Q) - e(C - subtract(C, x, d, f, D, 1, 0, (0,))), 1e3 * np.std((h - w)[ok])))
        print(f"  wobble {rms:2d} mm:", "; ".join(f"copy {k}: falls {np.mean(v, 0)[0]:.0f} dB as is, {np.mean(v, 0)[1]:.0f} dB corrected" for k, v in res.items()), f"| wobble read to {np.mean(res['d'], 0)[2]:.1f} mm", flush=True)
