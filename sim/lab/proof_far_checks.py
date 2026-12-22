"""Checks on the 20 m sums (sim/lab/claude_far_sums.py). Calculated, physical optics along a flat wall, radar broadside.
1.0 = an endless mirror. Also: the height of the mirror point on a standing wall, and rays per square metre of house face.
  python sim/lab/proof_far_checks.py"""
import numpy as np
lam = .094


def echo(x0, R, spans):
    s = 0
    for a, b in spans:
        x = np.arange(a, b, .002); s += np.exp(2j * np.pi * (x - x0) ** 2 / (lam * R)).sum() * .002
    return abs(s) / np.sqrt(lam * R)


db = lambda a: 20 * np.log10(a + 1e-9)
for R, name in ((6, "from 1 m (6 m to the wall)"), (27, "from 20 m (27 m)")):
    wall = [(-30, -.45), (.45, 30)]; e = db(echo(0, R, wall))
    print(f"{name}: first Fresnel zone {np.sqrt(2 * lam * R):.2f} m across | 0.9 m doorway dips {db(1) - e:.1f} dB | wall piece 0.5 m {db(echo(0, R, [(-.25, .25)])):.1f} dB, 1 m {db(echo(0, R, [(-.5, .5)])):.1f} dB, 2 m {db(echo(0, R, [(-1, 1)])):.1f} dB")
for h in (2.3, 2.8, 4.5, 6.0):
    print(f"antenna {h} m: mirror point on a standing wall at {h} m, on the ground floor (0 to 3.5 m): {'yes' if h < 3.5 else 'no'}")
print(f"rays per m2 on the face: 1 m standoff with 2e6 rays {2e6 / (4 * np.pi):.0f}, 22 m with 8e6 rays {8e6 / (4 * np.pi * 22 ** 2):.0f}")

# A breathing person 5 m inside against a still wall in the same range cell, both behind one block wall (25 dB two ways),
# radar 22 m from the face. Person 0.3 m2, breathing -5 dB, wall reflection -9 dB.
Ro, Rp, sig, G2 = 22., 27., .3, .125
person = 10 * np.log10(sig * (2 * Ro) ** 2 / (4 * np.pi * Rp ** 4 * G2)) - 25 - 5
wall = 20 * np.log10(Ro / Rp) - 25
print(f"against the outer wall's echo: person {person:.1f} dB, still inner wall {wall:.1f} dB, difference {person - wall:.1f} dB")
for margin in (0, 10):
    d = 10 ** ((person - wall - margin) / 20) / (4 * np.pi / lam)
    print(f"  radar motion must be repaired to {1000 * d:.2f} mm for the person to stand {margin} dB over what is left of that wall")
