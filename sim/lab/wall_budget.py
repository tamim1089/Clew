"""Why are the inner walls so weak? Expected echo of each first-in-line inner wall under the outer wall's echo, from the wall formulas (flat slabs, straight in, no clutter), by frequency. Calculated; loss tables of the villa itself (villa_real/villa_hard).
RESULT 13:22: outer wall 19 to 22 dB for each pass (block 14 to 16 dB plus damp and the jump at both faces), so the first inner wall is 37 to 43 dB under the outer wall's echo and the second 52 to 62 dB, before spreading.
CAUTION for the lower bands: hb_sigma is a fit for 1.6 to 4.8 GHz. Measured block walls do not get much better below 2 GHz: NIST CB1 11.5 dB at 1 GHz, 11.3 at 2, 15.0 at 3, 14.9 at 5 (A_hardware.md); Aalborg cavity block 12.4 to 13.2 dB mean over 0.4 to 2.7 GHz. So the gains printed for 0.4 to 1.6 GHz are too high."""
import os, numpy as np, villa as V
E0 = 8.854e-12; C = 299792458.
def slab(f, e, s, t):
    """reflection and transmission of a flat slab, straight in"""
    ec = e - 1j * s / (2 * np.pi * f * E0); n = np.sqrt(ec); k = 2 * np.pi * f / C; r = (1 - n) / (1 + n); p = np.exp(-1j * k * n * t); d = 1 - r * r * p * p; return r * (1 - p * p) / d, (1 - r * r) * p / d
db = lambda x: 10 * np.log10(np.mean(abs(x) ** 2)); I = V.HARD_INFO; g = lambda k: (V.HB_EPS * V.EPSF.get(k, 1.), float(V.HB_SIG[k]))
if __name__ == "__main__":
    print(os.environ["VILLA"], {k: (round(v, 2) if isinstance(v, float) else v) for k, v in I.items() if isinstance(v, (int, float, str))})
    print("  outer wall eps %.2f sigma %.3f, inner wall eps %.2f sigma %.3f" % (*g("out"), *g("in")))
    for a, b in ((.6e9, 1.2e9), (1.0e9, 1.6e9), (1.6e9, 2.4e9), (2.4e9, 3.2e9), (3.2e9, 4.8e9)):
        f = np.linspace(a, b, 161); (ro, to), (ri, ti) = slab(f, *g("out"), .2), slab(f, *g("in"), .1); print(f"  {a / 1e9:.1f} to {b / 1e9:.1f} GHz: through the outer wall once {db(to):6.1f} dB, inner wall echo {db(ri):5.1f}, through an inner wall once {db(ti):5.1f} | first inner wall under the outer wall's echo {db(to * to * ri) - db(ro):6.1f} dB, second {db(to * to * ti * ti * ri) - db(ro):6.1f} dB (spreading to 4 and 8 m more: -10, -15)")
    print("  with the villa's own loss curve (hb_sigma, scaled so that 3.2 GHz stays as above):")
    for a, b in ((.4e9, .9e9), (.6e9, 1.2e9), (.9e9, 1.6e9), (1.6e9, 2.9e9), (2.9e9, 4.8e9)):
        f = np.linspace(a, b, 161); q = np.array([V.hb_sigma(x) / V.hb_sigma(3.2e9) for x in f]); (ro, to), (ri, ti) = [slab(f, g(k)[0], g(k)[1] * q, t) for k, t in (("out", .2), ("in", .1))]; print(f"    {a / 1e9:.1f} to {b / 1e9:.1f} GHz: outer wall once {db(to):6.1f}, inner wall echo {db(ri):5.1f}, inner wall once {db(ti):5.1f} | first inner wall {db(to * to * ri) - db(ro):6.1f} dB under the outer wall's echo, second {db(to * to * ti * ti * ri) - db(ro):6.1f} dB")
