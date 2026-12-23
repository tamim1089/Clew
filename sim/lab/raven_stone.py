"""Our block solver against Stone's measured dry block (NISTIR 6055, 194 mm, vertical polarisation = field along the webs) in 0.5 to 1.5 GHz. CALCULATED against measured by others.
  /home/hex/ai-bridge/slot.sh python sim/lab/raven_stone.py"""
import sys, os, io, contextlib, importlib; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, block_shape as B
lo = [-17.808, 89.222, -255.09, 309.65, -185.10, 53.652, -6.0]; hi = [-25.922, 11.336, -5.2156, 1.3617, -.20058, .014936, -4.3635e-4]; P = lambda c, g: sum(a * g ** i for i, a in enumerate(c))
def block(c): s = (.034, [(1., c)]); return [s, (.126, [(.0695 / .1975, c), (.128 / .1975, B.air)]), s]
def tone(L, f, per=.1975): return np.array([B.layers([(a, [(w, q(x)) for w, q in b]) for a, b in L], x, per, N=6)[1] for x in f]).conj()
def gated(L, f, per=.1975):
    t = tone(L, f, per); T = np.arange(-1.5e-9, 3e-9, .02e-9); E = np.exp(2j * np.pi * np.outer(T, f)); T0 = T[abs(E @ (t * np.hanning(len(f) + 2)[1:-1])).argmax()]
    x = (T - T0) / .5e-9; w = np.where(abs(x) < 1, np.i0(6 * np.sqrt(np.clip(1 - x ** 2, 0, 1))) / np.i0(6), 0); G = np.exp(-2j * np.pi * np.outer(f, T)) @ ((E @ t) * (f[1] - f[0]) * .02e-9 * w); return 20 * np.log10(abs(G))
db = lambda t: 20 * np.log10(abs(t)); power = lambda t: 10 * np.log10(np.mean(abs(t) ** 2))
g = np.array([.6, .8, 1., 1.25, 1.5]); wide = np.arange(.5e9, 2.001e9, .025e9); band = np.arange(.5e9, 1.501e9, .025e9)
print("GHz                                ", g, "| 0.5-1.5 power mean")
print(f"Stone measured (his curve), dB      {np.round(P(lo, g), 1)} | {10 * np.log10(np.mean(10 ** (P(lo, band / 1e9) / 10))):.1f}")
def itu(f): return 5.24 + 1j * .0462 * (f / 1e9) ** .7822 / (2 * np.pi * f * B.E0)
for name, c in (("eps 5, tan .03", B.eps(5., .03)), ("eps 5, tan .08", B.eps(5., .08)), ("eps 6, tan .10", B.eps(6., .1)), ("ITU concrete (conductivity)", itu)):
    L = block(c); G = gated(L, wide); t = tone(L, g * 1e9); tb = tone(L, band)
    print(f"{name:28s} gate   {np.round(np.interp(g * 1e9, wide, G), 1)}\n{'':28s} 1 tone {np.round(db(t), 1)} | {power(tb):.1f}  (tones from {db(tb).min():.1f} to {db(tb).max():.1f})")
# the drawn blocks of the four houses, garden wall plus house wall, one way, 0.5-1.5 GHz power mean
import villa as V
st = -10 * np.log10(np.mean(10 ** (P(lo, band / 1e9) / 10))); sth = np.r_[-P(lo, np.arange(1.6, 2.001, .1)), -P(hi, np.arange(3., 4.81, .1))].mean()
print(f"Stone one wall, mean: {st:.1f} dB in 0.5-1.5 GHz; {sth:.1f} dB in 1.6-2.0 and 3.0-4.8 GHz (2 to 3 GHz not measured)")
for h in ("G501", "G502", "G503", "G504"):
    os.environ.update(HARD="1", VILLA=h, SIDE="west"); importlib.reload(V)
    import hollow as Q
    tot = 0; gt = 0; txt = []
    for k in ("bnd", "out"):
        L, p = Q.draw(k, h, V.HARD_INFO.get("damp_db", 0.)); a = -power(tone(L, band, p["period"])); G = gated(L, wide, p["period"]); b = -10 * np.log10(np.mean(10 ** (G[wide <= 1.5e9] / 10))); tot += a; gt += b; txt.append(f"{k} {a:.1f} (gated {b:.1f})")
    print(f"{h}: our solver {', '.join(txt)}: both walls there and back {2 * tot:.0f} dB, read with his gate {2 * gt:.0f} dB | Stone's numbers {4 * st:.0f} dB low band, {4 * sth:.0f} dB high band | low band saves {4 * (sth - st):.0f} dB if Stone holds")
