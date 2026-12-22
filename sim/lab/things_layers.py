"""Beaver: how loud are other doors and walls than G502's block wall. CALCULATED, straight-on flat layers only, nothing measured.
Transfer-matrix reflection and transmission of a stack of flat layers in air, material numbers from Sionna's ITU-R P.2040 table
(sionna/rt/radio_materials/itu.py). Averaged in power over 1.6 to 4.8 GHz. Run: .venv/bin/python sim/lab/things_layers.py"""
import numpy as np

C0, E0 = 299792458.0, 8.8541878128e-12
F = np.linspace(1.6e9, 4.8e9, 401)
ITU = dict(plasterboard=(2.73, 0, .0085, .9395), glass=(6.31, 0, .0036, 1.3394), wood=(1.99, 0, .0047, 1.0718))


def eps(m, f=F):
    if m == "air":
        return np.ones_like(f, complex)
    a, b, c, d = ITU[m]; g = f / 1e9
    return a * g ** b - 1j * c * g ** d / (2 * np.pi * f * E0)


def stack(layers, f=F):
    """(R, T) of layers [(material, metres)] with air on both sides, normal incidence (characteristic matrix)."""
    M = np.zeros((len(f), 2, 2), complex); M[:] = np.eye(2)
    for m, t in layers:
        n = np.sqrt(eps(m, f)); k = 2 * np.pi * f / C0 * n
        c, s = np.cos(k * t), np.sin(k * t)
        L = np.array([[c, 1j * s / n], [1j * n * s, c]]).transpose(2, 0, 1)
        M = M @ L
    B = M[:, 0, 0] + M[:, 0, 1]; C = M[:, 1, 0] + M[:, 1, 1]
    return (B - C) / (B + C), 2 / (B + C)


if __name__ == "__main__":
    cases = {
        "gypsum wall (12.5 board, 75 air, 12.5 board)": [("plasterboard", .0125), ("air", .075), ("plasterboard", .0125)],
        "wood door, solid 40 mm": [("wood", .040)],
        "wood door, hollow (4 wood, 32 air, 4 wood)": [("wood", .004), ("air", .032), ("wood", .004)],
        "glass pane 6 mm": [("glass", .006)],
        "double glazing (4 glass, 12 air, 4 glass)": [("glass", .004), ("air", .012), ("glass", .004)],
    }
    print("mean over 1.6-4.8 GHz, straight on; 'back' = echo of one face; 'shadow' = loss of a wall behind, both ways")
    for name, layers in cases.items():
        R, T = stack(layers)
        print(f"{name:48s} back {10*np.log10(np.mean(np.abs(R)**2)):6.1f} dB   shadow {-10*np.log10(np.mean(np.abs(T)**4)):5.1f} dB")
    print("steel door (metal)                               back    0.0 dB   shadow: all (nothing passes)")
    print("for comparison, the G502 inner block wall: back -6.9 dB; shut wooden door leaf in the simulator: back -9.6 dB (things_physics.py)")
