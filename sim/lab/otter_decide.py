"""Otter: decide test rows from stored G502 scans. Simulated. A: outside echo = REAL minus SHELL profiles (old standing distance). B: two-face slab. C: thin pipes. D: 4 element null."""
import os, sys
os.environ.update(HARD="1", VILLA="G502", SIDE="front"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V
D = "results/oneside/around/profile_shell/"; dO = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.)) - 1)
print("gates", V.BOUNDARY.get("gates"))
def load(s):
    R, X = np.load(D + f"REAL_hollow_G502_{s}.npz"), np.load(D + f"SHELL_fair_hollow_G502_{s}.npz"); x, d = R["x"], R["d"] - dO
    out = (np.abs((R["S"] - X["S"]).sum(3)) ** 2).mean(0); tot = (np.abs(R["S"].sum(3)) ** 2).mean(0); p0 = np.nanmedian(tot[:, np.abs(d) < .25].max(1)); return x, d, 10 * np.log10(out / p0 + 1e-30), float(R["dist"])
def at(x, d, M, depth, spans, cut=()):
    s = np.zeros(len(x), bool)
    for a, b in spans: s |= (x > a) & (x < b)
    for a, b in cut: s &= ~((x > a) & (x < b))
    v = M[s][:, np.abs(d - depth) <= .25].max(1); return np.median(v), int(s.sum())
gates = [(5.51, 10.36), (13.72, 14.72)]
x, d, M, a = load("front"); g = V.GAPS["front"]; W = [(w[0], w[1]) for w in next(w for w in V.WALLS if w["name"] == "facade")["windows"] if w[2] < 2]; door = [(2.6, 3.73)]
print(f"A front, stand {a:.2f} m, garden wall {g} m")
print("  blank wall, gate behind us   %.1f dB (%d places)" % at(x, d, M, g, gates, W + door))
print("  blank wall, block behind us  %.1f dB (%d)" % at(x, d, M, g, [(.6, 5.4), (10.5, 13.6)], W + door))
print("  coated window, block behind  %.1f dB (%d)" % at(x, d, M, g, [(10.2, 12.9)], []))
x, d, M, a = load("back"); g = V.GAPS["back"]; W = [(w[0], w[1]) for w in next(w for w in V.WALLS if w["name"] == "back")["windows"] if w[2] < 2]
print(f"A back, garden wall {g} m: blank {at(x, d, M, g, [(.6, 14.4)], W)}, windows {at(x, d, M, g, W)}")
for s, nw in (("west", [(4.565, 6.367)]), ("east", [(2.083, 3.0), (7.942, 8.758)])):
    x, d, M, a = load(s); N = V.OUT["neighbours"][s]; span = [(max(.3, N["a"]), N["b"])]
    print(f"A {s} neighbour at {N['d']} m: in front of its windows {at(x, d, M, N['d'], nw)}, its blank wall {at(x, d, M, N['d'], span, nw)}")
F = np.linspace(1.6e9, 4.8e9, 401); from scipy.signal.windows import blackmanharris; w = blackmanharris(401); n = 1 << 15; dz = 3e8 / (2 * n * (F[1] - F[0]))
print("B 20 cm smooth two-face slab, peaks against the front face; HB_EPS", V.HB_EPS, "optical thickness %.2f m" % (V.EXT_T * np.sqrt(V.HB_EPS)))
for loss in (0., 6.):                      # extra one way loss of the block in dB
    r = (1 - np.sqrt(V.HB_EPS)) / (1 + np.sqrt(V.HB_EPS)); ph = np.exp(-2j * 2 * np.pi * F / 3e8 * V.EXT_T * np.sqrt(V.HB_EPS)) * 10 ** (-2 * loss / 20)
    h = np.abs(np.fft.ifft((r - r * ph) / (1 - r * r * ph) * w, n)); z = np.arange(n) * dz; T = V.EXT_T * np.sqrt(V.HB_EPS)
    print(f"  extra loss {loss:.0f} dB:", " ".join(f"echo{k} {20 * np.log10(h[np.abs(z - k * T) < .05].max() / h[np.abs(z) < .05].max()):.0f}" for k in (1, 2, 3, 4)), "dB")
print("C long thin cylinder against a mirror at the same distance, sqrt(a/(a+r)); beam 12(angle/65)^2 dB")
for name, rad, extra in (("pipe 3 cm at wall foot", .015, 0.), ("wet hose 2 cm", .01, -3.)):
    for h_ in (2.0, 2.3):
        dist = np.hypot(1.0, h_); ang = np.degrees(np.arctan2(h_, 1.0)); wall = 1.0
        lv = 20 * np.log10(np.sqrt(rad / (rad + dist))) - 20 * np.log10(dist / wall) - 12 * (ang / 65) ** 2 + extra + 10
        print(f"  {name}, row {h_} m: shows {dist - 1:.2f} m inside at {lv:.0f} dB against the outer wall (wall reflection -10 dB)")
print("D 4 elements 8.75 cm, main beam level, null 63 deg down, errors 1 dB and 10 deg per element (200 draws)")
rng = np.random.default_rng(0); pos = np.arange(4) * .0875
for f in (1.6e9, 3.2e9, 4.8e9):
    k = 2 * np.pi * f / 3e8; st = lambda t: np.exp(1j * k * pos * np.sin(np.radians(t))); a0, an = st(0), st(-63)
    wv = a0 - an * (an.conj() @ a0) / 4
    res = []
    for _ in range(200):
        e = 10 ** (rng.normal(0, 1, 4) / 20) * np.exp(1j * np.radians(rng.normal(0, 10, 4))); res.append(20 * np.log10(abs((wv.conj() * e) @ an) / abs((wv.conj() * e) @ a0) + 1e-12))
    print(f"  {f / 1e9} GHz: null median {np.median(res):.0f} dB, 90 % of draws under {np.percentile(res, 90):.0f} dB; level loss on the wall {20 * np.log10(abs(wv.conj() @ a0) / 4):.1f} dB")
