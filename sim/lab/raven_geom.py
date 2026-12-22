"""Raven: a garden model built only from the tape measure distances (garden wall g, neighbour n), not from the traced echo. G502 east and west, 1.0 m.
Flat faces seen in the house mirror, with and without a ground bounce. One complex strength per part and per standing place, fitted on echoes 1.3 to 12 m behind the outer wall.
rich = 6 distances x 2 (ground) x 2 depth taps; small = g and n only, with and without ground. Then a twin test: 5 mm bow and a gate 10 cm deeper."""
import sys
sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_p1_score4 as S4, raven_fitted as R
C = R.C; A0 = R.A0; N = R.N; G = R.GN = {"east": (2.08, 4.15), "west": (2.49, 5.65)}; INFO = {}
def echo(a, d, ground):  # d = distance of the object from the house wall, scalar or per pair
    t, r = a["tx"], a["rx"]; L = np.sqrt((r[:, 0] - t[:, 0]) ** 2 + (2 * (d + A0)) ** 2 + ((r[:, 2] + t[:, 2]) if ground else (r[:, 2] - t[:, 2])) ** 2)
    return np.exp(-2j * np.pi * a["freqs"][None] * L[:, None] / C) / L[:, None]
def run(s, kind):
    a, b = np.load(R.D % (s, "none")), np.load(R.D % (s, "noext")); A = a["H_hollow"].astype(complex); B = b["H_hollow"].astype(complex); cur = 10 ** (-float(kind.split(":")[1]) / 20) if ":" in kind else 1.; kd = kind.split(":")[0]; Y = (A - B) * cur; A = B + Y; f = a["freqs"]; r = R.rng_of(a); g, n = G[s]
    deps = [g - A0, g, n, g + n, n - A0, 2 * g] if kd == "rich" else [g, n]; taps = (0., .05) if kd == "rich" else (0.,)
    T = [echo(a, d + t, gr) for d in deps for gr in (False, True) for t in taps]; Tg = [R.gate(t, r, A0 + 1.3, A0 + 12) for t in T]; Ag = R.gate(A, r, A0 + 1.3, A0 + 12)
    u = np.round(a["tx"][:, 0], 2); model = np.zeros_like(A)
    for p in np.unique(u):
        m = u == p; X = np.stack([t[m].ravel() for t in Tg], 1); M = X.conj().T @ X; c = np.linalg.solve(M + 1e-3 * np.real(np.trace(M)) / len(T) * np.eye(len(T)), X.conj().T @ Ag[m].ravel())
        model[m] = sum(ci * t[m] for ci, t in zip(c, T))
    if kd == "zero": model = 0 * model
    out = A - model; win = np.hanning(len(f)); e = lambda z: (np.abs(np.fft.ifft(z * win, N, axis=1))[:, (r > A0 + 1.3) & (r < A0 + 9)] ** 2).sum()
    x, d, M = R.focus(s, a, out); ref = R.walls(s, *R.focus(s, a, B)); got = R.walls(s, x, d, M); INFO.setdefault(kind, {})[s] = (10 * np.log10(e(Y) / e(Y - model)), {k: ref[k] - got[k] for k in ref})
    return x, d, M
if __name__ == "__main__":
    if sys.argv[1:]:
        for k in sys.argv[1:]:
            S4.score(run, k)
            for s, (rem, lost) in INFO[k].items(): print(f"  {k} {s}: traced outside removed {rem:.1f} dB; wall level lost: " + ", ".join(f"{n} {v:+.1f}" for n, v in lost.items()), flush=True)
        sys.exit()
    for k in ("small", "rich"):
        S4.score(run, k)
        for s, (rem, lost) in INFO[k].items(): print(f"  {k} {s}: traced outside removed {rem:.1f} dB; wall level lost: " + ", ".join(f"{n} {v:+.1f}" for n, v in lost.items()), flush=True)
    a = np.load(R.D % ("west", "none")); g = G["west"][0]; mid = (a["tx"][:, 0] + a["rx"][:, 0]) / 2; u = np.round(a["tx"][:, 0], 2); f = a["freqs"]
    base = lambda d: echo(a, d, False) + echo(a, d, True); dl = np.arange(-.1, .1001, .0005); S = np.exp(-4j * np.pi * np.outer(dl, f) / C)
    cases = {"bow 5 mm": g + .005 * np.sin(np.pi * np.clip(mid, 0, 11.4) / 11.4), "bow 20 mm": g + .02 * np.sin(np.pi * np.clip(mid, 0, 11.4) / 11.4), "gate 1 m wide, 10 cm deeper": np.where((mid > 5) & (mid < 6), g + .1, g)}
    model = base(g)  # the model is the flat straight wall
    for name, d in cases.items():
        truth = base(d); fit = np.zeros_like(truth)
        for p in np.unique(u):
            m = u == p; q = model[m]; i = int(np.argmax(np.real(S.conj() @ (q.conj() * truth[m]).sum(0)))); Mi = q * S[i][None]; fit[m] = max(np.real(np.vdot(Mi, truth[m])) / np.real(np.vdot(Mi, Mi)), 0) * Mi
        db = lambda m: 10 * np.log10(np.sum(np.abs(truth[m]) ** 2) / np.sum(np.abs((truth - fit)[m]) ** 2)); near = (u > 4.4) & (u < 6.6)
        print(f"twin, {name}: removed {db(slice(None)):.1f} dB over the walk, {db(near):.1f} dB within 0.6 m of the gate place")
