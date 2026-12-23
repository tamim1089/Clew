"""Fox: floor corners seen from 8 and 10 m, 22.1 m from the house. CALCULATED, nothing simulated.
A floor and an upright face make a corner: cross-section 4 pi (width x 2 x strip)^2 / lambda^2, strip = min(face height x cos, free floor x sin) of the look-down angle,
times the two Fresnel reflections (floor once, face once). Width capped at sqrt(lambda R / 2). 3.2 GHz, 8 dB antenna held level (65 deg element),
1 microwatt, noise -134 dBm a tone in 1 kHz, 401 tones and 400 places add 52 dB. Outer block 27 dB two ways, a second inner wall 20 dB more,
garden wall 12 dB when the floor leg of the corner passes under its top (one leg of the two)."""
import numpy as np
L = lambda x: 10 * np.log10(x); lam = .094
def fres(eps, graze, pol):                    # |r|^2 of a flat half space, graze = angle between ray and surface
    s, c = np.sin(graze), np.cos(graze); q = np.sqrt(eps - c * c)
    r = (s - q) / (s + q) if pol == "H" else (eps * s - q) / (eps * s + q)
    return r * r + 1e-6
def echo(h, x, w, face_h, free, face_eps, floor_eps, pol, walls):
    R = np.hypot(x, h); th = np.arctan(h / x); w = min(w, np.sqrt(lam * R / 2))
    strip = min(face_h * np.cos(th), free * np.sin(th)); sig = 4 * np.pi * (w * 2 * strip) ** 2 / lam ** 2
    face = 1.0 if face_eps is None else fres(face_eps, np.pi / 2 - th, pol)
    P = -30 + 8 + 2 * L(lam) - 3 * L(4 * np.pi) - 4 * L(R) + L(sig) + L(face) + L(fres(floor_eps, th, pol)) - 2 * 12 * (np.degrees(th) / 65) ** 2
    zmax = strip / np.cos(th)
    hidden = h - (h + 0.5 * zmax) * 20.0 / x < 2.0      # floor leg at the garden wall, aimed at the image of the face's middle
    return P - walls - (12 if hidden else 0), L(sig), hidden
noise = -134 - L(401) - L(400); q25 = L(25e-3 / 1e-6)
items = [("fridge, metal front", 27.1, .9, 1.8, 1.0, None, 27), ("washer, metal", 27.1, .6, .85, 1.0, None, 27), ("wardrobe, chipboard", 27.1, 1.6, 2.2, 1.0, 2.6, 27),
         ("bed or sofa front, soft", 27.1, 1.6, .5, 1.0, 1.4, 27), ("inner wall, block, 3 m of floor", 27.1, 3.0, 3.0, 3.0, 5.2, 27),
         ("2nd inner wall", 30.1, 3.0, 3.0, 3.0, 5.2, 47), ("facade with garden floor", 22.1, 11.0, 3.0, 2.1, 5.2, 0)]
print(f"noise after adding up: {noise:.0f} dBm at 1 microwatt; 25 mW is {q25:.0f} dB better; level outer wall echo of the old table -103 dBm")
for h in (8.0, 10.0):
    fac = {(fl, p): echo(h, 22.1, 11.0, 3.0, 2.1, 5.2, 5.5, p, 0)[0] for fl in ("tile", "carpet") for p in "VH"}  # the facade stands on the outside ground (tile value) whatever the floor inside is
    print(f"\nantenna {h:.0f} m, look down {np.degrees(np.arctan(h / 27.1)):.0f} deg | floor | pol | echo dBm | over noise 1 uW / 25 mW | against facade corner | dBsm | garden wall")
    for n, x, w, fh, free, eps, walls in items:
        for fl, fe in (("tile", 5.5), ("carpet", 1.8)):
            for p in "VH":
                if n.startswith("facade") and fl == "carpet": continue
                P, s, hid = echo(h, x, w, fh, free, eps, fe, p, walls)
                print(f"{n:32s} {fl:6s} {p} {P:6.0f} {P - noise:5.0f} {P - noise + q25:5.0f} {P - fac[(fl, p)]:5.0f} {s:5.0f} {'in the way' if hid else 'clear'}")
