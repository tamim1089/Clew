"""Which material makes the calculated block fit Stone's dry block (NISTIR 6055, one layer of 194 mm, through, 1 ns gate)? Rows: permittivity, columns: loss tangent. Middle difference and scatter, dB, at 1.6, 1.8, 2.0, 3.0 ... 4.8 GHz."""
import numpy as np, block_shape as B
P = lambda c, g: sum(a * g ** i for i, a in enumerate(c)); g = np.array([1.6, 1.8, 2.0, 3.0, 3.4, 3.8, 4.2, 4.6, 4.8]); m = np.where(g <= 2, P([-17.808, 89.222, -255.09, 309.65, -185.10, 53.652, -6.0], g), P([-25.922, 11.336, -5.2156, 1.3617, -.20058, .014936, -4.3635e-4], g))
def gated(e, tan):
    c = B.eps(e, tan); L = [(.034, [(1., c)]), (.126, [(.0695 / .1975, c), (.128 / .1975, B.air)]), (.034, [(1., c)])]; o = []
    for lo, hi in ((.5e9, 2e9), (3e9, 8e9)):
        f = np.arange(lo, hi + 1, .05e9); t = np.array([B.layers([(a, [(w, q(x)) for w, q in b]) for a, b in L], x, .1975, N=7)[1] for x in f]).conj(); T = np.arange(-1.5e-9, 3e-9, .02e-9); E = np.exp(2j * np.pi * np.outer(T, f)); T0 = T[abs(E @ (t * np.hanning(len(f) + 2)[1:-1])).argmax()]; x = (T - T0) / .5e-9; w = np.where(abs(x) < 1, np.i0(6 * np.sqrt(np.clip(1 - x ** 2, 0, 1))) / np.i0(6), 0); G = np.exp(-2j * np.pi * np.outer(f, T)) @ ((E @ t) * .05e9 * .02e-9 * w); o += [float(np.interp(q * 1e9, f, 20 * np.log10(abs(G)))) for q in g if lo <= q * 1e9 <= hi]
    return np.array(o) - m
if __name__ == "__main__":
    print("eps  loss: " + "".join(f"{t:14.2f}" for t in (.03, .04, .05, .06, .07, .08)))
    for e in (4.5, 5., 5.5, 6., 6.5, 7.): D = [gated(e, t) for t in (.03, .04, .05, .06, .07, .08)]; print(f"{e:4.1f}      " + "".join(f"{d.mean():+7.1f} ({d.std():.1f})" for d in D), flush=True)
