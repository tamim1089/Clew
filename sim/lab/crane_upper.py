"""Upper floor sums (P4.7). Calculated, no scan. Concrete and plasterboard from ITU-R P.2040 table (er, c, d), one-way slab loss by the slab formula."""
import numpy as np
F = np.linspace(1.6, 4.8, 65); c = 299792458.
def slab_T(er, cc, dd, t, f, th):           # |transmission| of one slab, field across the plane of incidence
    eta = er - 1j * 17.98 * cc * f**dd / f; k = 2*np.pi*f*1e9/c; kz = k*np.sqrt(eta - np.sin(th)**2); k0 = k*np.cos(th); R = (k0-kz)/(k0+kz); P = np.exp(-1j*kz*t); return np.abs((1-R**2)*P/(1-R**2*P**2))
for t in (.15, .2, .25):
    for ang in (0, 30, 45, 60):
        L = -20*np.log10(slab_T(5.24, .0462, .7822, t, F, np.radians(ang))); print(f"concrete slab {t*100:.0f} cm, {ang:2d} deg from straight up: one way {np.median(L):.0f} dB (band {L.min():.0f} to {L.max():.0f}), there and back {2*np.median(L):.0f} dB")
print("antenna height that faces an upper wall square on: 3.5 to 7.0 m (floor to ceiling of floor 1)")
for h in (2.0, 3.2, 4.0, 5.9):
    for d in (1.0, 1.57):
        for y in (1.0, 3.0, 6.0):                # wall y metres inside the outer face; does the ray to it cross the slab level at 3.5 m?
            z_at_wall_face = h; print(f"radar {h} m, {d} m out: square-on echo from a wall {y} m inside returns at height {h} m, {'upper floor' if h>3.5 else 'ground floor only'}") if y == 3.0 and d == 1.0 else None
print("corner of upper floor and inner wall from 2.0 m: under it lies the slab, so the ray must cross the slab")
for D in (1.0, 3.0, 6.0):
    for a in (1.0, 3.0, 6.0):
        ang = np.degrees(np.arctan2(D + a, 3.7 - 2.0)); L = -20*np.log10(slab_T(5.24,.0462,.7822,.2,F,np.radians(min(ang,89)))) if ang < 89 else None
        if D in (1.0, 6.0) and a in (1.0, 6.0): print(f"  radar {a} m out, corner {D} m in: ray meets the slab {ang:.0f} deg from upright, one way {np.median(L):.0f} dB")
for h in (4.15, 5.8, 6.3):
    for a in (1.0, 1.57):
        print(f"radar {h} m high, {a} m out: elevation to a wall at 1 m high of floor 0: {np.degrees(np.arctan2(h-1.0, a+2)):.0f} deg; ground echo from straight below lands at depth {h-a:.2f} m")
for d in (3, 7.5, 11.4):
    print(f"spreading there and back, wall {d} m in against {1} m in (antenna 1 m out): {20*np.log10((1+d)/2):.0f} dB (flat wall)")
for t, er in ((0.01, 6.0), (0.03, 4.0)): print(f"tile layer {t*100:.0f} cm, er {er}: adds {t*er**.5*100:.1f} cm of echo depth, depth cell {c/(2*3.2e9)*100:.1f} cm before the window widens it")
