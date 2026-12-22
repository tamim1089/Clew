"""Things a real villa has and the simulated one lacks: extra two-way loss and extra depth, by the slab formula / block solver, 1.6 to 4.8 GHz straight on. Calculated; material numbers are assumptions unless said."""
import os, sys; os.environ.update(VILLA="G503", HARD="1", SIDE="west"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, hollow as H, block_shape as B
c0 = 299792458.; F = np.linspace(1.6e9, 4.8e9, 81); L = np.arange(-.4, 1.2, .004); E = np.exp(2j * np.pi * np.outer(L, F) / c0); win = np.hanning(81)
def T(lay, per, air): t = np.array([B.layers([(a, [(w, e(q)) for w, e in cc]) for a, cc in lay], q, per, 0., N=3)[1] for q in F]).conj(); return t * np.exp(2j * np.pi * F * air / c0)
loss = lambda t: -10 * np.log10(np.mean(np.abs(t) ** 4)); late = lambda t: 100 * L[np.abs(E @ (win * t ** 2)).argmax()] / 2
p = H.draw("out", "G503", 0.)[1]; tt = p["t"] + 2 * p["plaster"]
def blk(k_e=1., dl=0.): return T(B.hollow(p["shell"], p["web"], p["period"], p["plaster"], B.eps(p["eps"] * k_e, p["loss"] + dl), B.eps(p["plaster_eps"] * k_e, .03 + dl), p["t"]), p["period"], tt)
base = blk(); l0, d0 = loss(base), late(base); print(f"G503 outer block dry: loss two ways {l0:.1f} dB, late {d0:.1f} cm")
for name, k, dl in (("damp light (eps x1.15, tan +0.015)", 1.15, .015), ("damp heavy (eps x1.5, tan +0.05)", 1.5, .05)):
    t = blk(k, dl); print(f"{name}: extra loss {loss(t) - l0:+.1f} dB two ways, extra depth {late(t) - d0:+.1f} cm")
for name, e, tan, d in (("stone cladding 3 cm, dry (eps 7, tan .02)", 7., .02, .03), ("stone cladding 3 cm, wet (eps 9, tan .08)", 9., .08, .03)):
    s = T([(d, [(1., B.eps(e, tan))])], .2, d); t = base * s; print(f"{name}: extra loss {loss(t) - l0:+.1f} dB, extra depth {late(t) - d0:+.1f} cm (no air gap, no anchors)")
w = 2 * np.pi * F; sig, th = 3.5e7, 9e-6; Zs = 1 / (sig * th); tf = 2 * Zs / (2 * Zs + 376.73); print(f"aluminium foil 9 um: extra loss {loss(base * tf) - l0:+.0f} dB two ways (sheet formula)")
for n, f_ in (("rebar grid 19 mm at 14 cm, NIST 2.8 dB at 3.2 GHz one way", 5.6),): print(f"{n}: about {f_:.1f} dB two ways, only over column and beam area")
