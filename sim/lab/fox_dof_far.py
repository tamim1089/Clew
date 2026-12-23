"""Fox: mode count of a 1.2 x 1.2 m patch from a 20 m walk 27 m away (fox_dof.py's point model moved out), and depth sigma of a wall from noise alone. CALCULATED."""
import numpy as np
c = 3e8; g = np.arange(-.6, .6, .028); X, Y = np.meshgrid(g, g); P = np.c_[X.ravel(), Y.ravel()]
u = np.arange(-10, 10.01, .06); A = np.c_[u, np.full_like(u, -27.)]; R = np.linalg.norm(A[:, None] - P[None], axis=2); G = 0
for f in np.linspace(1.6e9, 4.8e9, 65):
    M = (np.exp(-4j * np.pi * f / c * R) / R ** 2).astype(np.complex64); G = G + M.conj().T @ M
ev = np.maximum(np.linalg.eigvalsh(G)[::-1], 0); ev /= ev[0]
print("P1.6.7 modes above -10/-20/-30/-40 dB:", [int((ev > 10 ** (-d / 10)).sum()) for d in (10, 20, 30, 40)])
for k, snr in ((0, 55), (1, 35), (2, 15), (3, -5)):  # far outer wall behind k inner walls, dB over noise at 1 uW, fox_far_rows.py
    print(f"P1.7.1 behind {k} inner walls: {snr} dB, depth sigma {1000 * c / (4 * np.pi * .92e9 * np.sqrt(2 * 10 ** (snr / 10))):.2f} mm")
