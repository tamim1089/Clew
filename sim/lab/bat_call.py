"""Bat: call-and-listen. Energy of the changing echo (mean removed) for quiet breathing over 120 s against a time-locked startle movement in a 5 s window. CALCULATED, point scatterer, 3.2 GHz, noise equal per second."""
import numpy as np
lam = 3e8 / 3.2e9; fs = 25.0
def energy(d): z = np.exp(4j * np.pi * d / lam); return np.sum(np.abs(z - z.mean()) ** 2)
t = np.arange(0, 120, 1 / fs); br = energy(2e-3 * np.sin(2 * np.pi * 0.25 * t))
u = np.arange(0, 5, 1 / fs)
for move in (0.005, 0.01, 0.02, 0.05):
    d = move * np.clip((u - 1) / 1.5, 0, 1)
    for n in (1, 6):
        print(f"move {100*move:4.1f} cm, {n} call(s): {10*np.log10(n*energy(d)/br):+5.1f} dB against 120 s of breathing (2 mm peak)")
