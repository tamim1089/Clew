"""Where Ant's and Otter's delay numbers part: outer passage alone, inner block's own echo, and both as one pulse (Otter's chain). Block dimensions only, no scans. Calculated.
Run: ... ant_delay_split.py <G5xx>"""
import os, sys; v_ = sys.argv[1]; os.environ.update(VILLA=v_, HARD="1", SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, villa as V, hollow as H, block_shape as B
from scipy.signal.windows import blackmanharris, hann
c0 = 299792458.; F = np.linspace(1.6e9, 4.8e9, 401); fs = F[::4]; L = np.arange(-.3, 1.0, .002); E = np.exp(2j * np.pi * np.outer(L, F) / c0)
removed = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.)) - 1)
def block(kind):
    lay, p = H.draw(kind, v_, float(V.HARD_INFO.get("damp_db", 0.))); tt = p["t"] + 2 * p["plaster"]
    r = np.array([B.layers([(t, [(w, e(q)) for w, e in cc]) for t, cc in lay], q, p["period"], 0., N=6) for q in fs]).conj(); r[:, 1] *= np.exp(2j * np.pi * fs * tt / c0)
    up = lambda c: np.interp(F, fs, c.real) + 1j * np.interp(F, fs, c.imag); return up(r[:, 0]), up(r[:, 1]), p
(_, To, po), (Ri, _, pi) = block("out"), block("in")
for name, win in (("Blackman-Harris", blackmanharris(401)), ("Hann", hann(401))):
    peak = lambda x: L[np.abs(E @ (win * x)).argmax()]; back = np.exp(2j * np.pi * F * 2 * removed / c0)
    a = peak(To ** 2 * back) / 2; e = peak(Ri) / 2; ch = peak(To ** 2 * Ri * back) / 2
    print(f"{v_} {name:15s}: removed {100*removed:.1f} | outer passage left over {100*a:+.1f} | inner block's own echo {100*e:+.1f} | one-pulse chain {100*ch:+.1f} cm")
