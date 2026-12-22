"""The 24 outer block recipes (as sim/lab/block_drawn.py draws them), dry and damp, with and without render: echo offset left after the focusing (one-pulse chain, Otter's method) and two-way loss. Calculated.
Damp is ASSUMED: concrete and plaster permittivity x1.5, loss tangent +0.05. Run: ... ant_recipes.py <dry|damp>"""
import os, sys, time; os.environ.update(VILLA="G502", HARD="1", SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V, hollow as H, block_shape as B
from scipy.signal.windows import blackmanharris
wet = sys.argv[1] == "damp"; k_e, k_l = (1.5, .05) if wet else (1., 0.)
c0 = 299792458.; F = np.linspace(1.6e9, 4.8e9, 81); L = np.arange(-.4, 1.2, .004); E = np.exp(2j * np.pi * np.outer(L, F) / c0); win = blackmanharris(81)
removed = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.)) - 1); back = np.exp(2j * np.pi * F * 2 * removed / c0)
def block(p, render, t):
    pl = p["plaster"] if render else 0.; tt = p["t"] + 2 * pl
    lay = B.hollow(p["shell"], p["web"], p["period"], pl, B.eps(p["eps"] * k_e, p["loss"] + k_l), B.eps(p["plaster_eps"] * k_e, .03 + k_l), p["t"])
    r = np.array([B.layers([(a, [(w, e(q)) for w, e in cc]) for a, cc in lay], q, p["period"], 0., N=3) for q in F]).conj(); r[:, 1] *= np.exp(2j * np.pi * F * tt / c0); return r[:, 0], r[:, 1]
pk = lambda x: np.abs(E @ (win * x)); t0 = time.time()
for n in range(24):
    po, pi = H.draw("out", f"test{n}", 0.)[1], H.draw("in", f"test{n}", 0.)[1]
    for render in (1, 0):
        Ro, To = block(po, render, .2); Ri, _ = block(pi, render, .1); ch = pk(To ** 2 * Ri * back); off = L[ch.argmax()] / 2
        loss = -10 * np.log10(np.mean(np.abs(To) ** 4)); rel = 20 * np.log10(ch.max() / pk(Ro).max())
        print(f"{n} {'render' if render else 'bare'} {sys.argv[1]} offset {100 * off:.1f} loss2 {loss:.1f} rel {rel:.1f}", flush=True)
    if time.time() - t0 > 80: break
