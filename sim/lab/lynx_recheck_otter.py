"""Lynx's second look at two sums in otter_far_rows.py. Calculated.
1. Garden-wall copy: the garden wall is a mirror that stops at 1.96 m; antennas above it. Field of a truncated mirror = Fresnel integral over the part that exists.
2. Thing behind the radar: back lobe out + front in, and front out + back in, have the same length, so they add."""
import numpy as np
from scipy.special import fresnel
lam, W, R0, g = 299792458 / 3.2e9, 1.96, 22.08, 2.08
d = R0 + g                                   # antenna to the garden-wall reflection point, folded out: same both ways
for h in (2.3, 2.8):
    v = (h - W) * np.sqrt(2 * (2 * d) / (lam * d * d))
    S, C = fresnel(v); loss = -20 * np.log10(np.hypot(.5 - C, .5 - S) / np.sqrt(2))
    lev = -7.8 - 8.5 + 20 * np.log10(R0 / (R0 + g)) - loss
    print(f"row {h}: {h - W:.2f} m over the wall, v {v:.2f}, edge loss {loss:.1f} dB, copy {lev:.0f} dB (Otter: {'15, -32' if h == 2.3 else '22, -39'})")
print(f"two equal paths add by {20 * np.log10(2):.0f} dB (one antenna for send and listen)")

# own sums for the other rows
L = lambda x: 10 * np.log10(x); c = 299792458.0; T = 21.8; cyl = lambda a, r: L(a / (r + a)); hy = np.hypot
print("blur 27 m, walk 12/20/40 m, cm:", [round(100 * lam / (4 * np.sin(np.arctan(w / 54)))) for w in (12, 20, 40)], "| patch 22/33 m:", [round(float(np.sqrt(2 * lam * r)), 1) for r in (22, 33)])
print("ground extra path cm from 2.5/6 m:", [round(float(100 * (hy(27, h + 1) - hy(27, h - 1)))) for h in (2.5, 6)], "| lowest height over wall h 2.3/2.8/6:", [round(h - (h - W) * R0 / 20, 2) for h in (2.3, 2.8, 6)])
print("straight ray to a 1 m target at the garden wall (20 m out), from 2.3/2.8/6 m:", [round(float(h - (h - 1) * 20 / 27), 2) for h in (2.3, 2.8, 6)], "against wall", W)
print("flat wall 5 m in: against 1 m", round(20 * np.log10(27 / 6), 1), "| person", round(40 * np.log10(27 / 6), 1), "| inner against outer, spread", round(20 * np.log10(6) - 20 * np.log10(27.08 / R0), 1))
print("tone repeat 8/4 MHz m:", round(c / 16e6, 2), round(c / 8e6, 2), "| folds in house from", round(R0 - c / 16e6, 1), "to", round(R0 + 11.427 - c / 16e6, 1), "| car 12 m folds to", round(12 + c / 16e6 - R0, 1), "| mate 4 m", round(4 + c / 16e6 - R0, 2))
for n, b, sh, Ro, fb in (("block 3 m", 3, 0, -8.5, 20), ("post", 3, cyl(.04, 3), 0, 20), ("car 3 m", 3, 0, 0, 20), ("tank", 2, cyl(.6, 2), -2, 20), ("mate 4 m", 4, cyl(.15, 4), -2, 20), ("body .3", .3, cyl(.15, .3), -2, 20), ("house 15 m", 15, 0, -8.5, 20)):
    one = -fb + Ro + sh + 2 * L(R0 / (R0 + b)); print(f"  behind {n:10s}: one path {one:.0f}, both paths {one + 6:.0f} dB")
print("shadow copies open:", "1 m2", round(-7.8 + 20 * np.log10(1 / (lam * R0))), "metal", round(-7.8 + 20 * np.log10(.5 / (lam * R0))), "kitchen", round(-7.8 + 20 * np.log10(1.5 / (lam * R0))), "gas", round(-7.8 + cyl(.15, R0)), "porch", round(-16.3 + cyl(.15, R0)), "post", round(-7.8 + cyl(.04, R0)), "cat", round(-9.8 + cyl(.1, R0)), "pipe 3 cm direct", round(7.8 + cyl(.015, R0)), "hose direct", round(5.8 + cyl(.01, R0)), "bush", round(5.8 + cyl(.15, 21.08)), "cat direct", round(5.8 + cyl(.1, 20.58)))
print("reads from face, m: pipe foot", round(float(hy(R0, 2.5) - R0), 2), "balcony", round(float(hy(R0 - .5, 1) - R0), 2), "roof edge", round(float(hy(R0, 5.5) - R0), 2), round(float(np.degrees(np.arctan(5.5 / R0)))), "deg | spout", round(float(hy(R0 - .3, 3.5) - R0), 2), "| dish", round(float(hy(R0 - .3, 1.5) - R0), 2), "| roof tank", round(float(hy(R0 + 5, 4.5) - R0), 1))
print("second round spread 1 m / 20 m:", round(-20 * np.log10(9 / 5), 1), round(-20 * np.log10(30.08 / 26.08), 1), "| down angle 1 m target / ground from 2.5 m:", round(float(np.degrees(np.arctan(1.5 / R0))), 1), round(float(np.degrees(np.arctan(3.5 / R0))), 1), "| drone 6 m:", round(float(np.degrees(np.arctan(5 / 27)))))
