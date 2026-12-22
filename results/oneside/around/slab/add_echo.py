"""Stress test: give every echo of a scan the front and back face of a 10 cm block wall. The simulator works out a wall's reflection at 3.2 GHz only, so its walls have one face.
H(f) -> H(f) * R(f) / R(3.2 GHz), R = reflection of a 10 cm hollow-block slab at normal incidence. Right for inner walls seen straight on; too harsh for furniture and outer walls. Simulated.
Usage: python add_echo.py <raw npz> <out npz>"""
import sys, os
os.environ.setdefault("HARD", "1")
import numpy as np, villa as V
C0 = 299792458.0
def R(f, t=0.10):
    n = np.sqrt(V.HB_EPS - 1j * V.hb_sigma(f) / (2 * np.pi * f * 8.854e-12)); g = (1 - n) / (1 + n); p = np.exp(-2j * 2 * np.pi * f / C0 * n * t); return g * (1 - p) / (1 - g * g * p)
z = dict(np.load(sys.argv[1], allow_pickle=True)); q = R(z["freqs"]) / R(np.array([3.2e9])); z["H"] = (z["H"] * q).astype(np.complex64); np.savez(sys.argv[2], **z)
print("gain over the band, dB: %.1f to %.1f" % (20 * np.log10(abs(q)).min(), 20 * np.log10(abs(q)).max()))
