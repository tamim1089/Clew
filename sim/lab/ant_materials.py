"""Plane-wave slab, straight on: one-way loss (dB) and echo (dB under a perfect mirror), mean of power over 1.6-2.4, 2.4-3.2, 3.2-4.0, 4.0-4.8 GHz. Calculated. Coefficients: ITU-R P.2040-3 (read on mathworks), tissue: Gabriel 4-Cole-Cole (read on webnir.eu)."""
import numpy as np
E0 = 8.854e-12; F = np.linspace(1.6, 4.8, 401)
def itu(a, b, c, d): return lambda f: a * f**b - 1j * c * f**d / (2*np.pi*f*1e9*E0)
def fixed(er, sig): return lambda f: er - 1j * sig / (2*np.pi*f*1e9*E0)
def cole(einf, si, D):
    def e(f):
        w = 2*np.pi*f*1e9; return einf + sum(d / (1 + (1j*w*t)**(1-al)) for d, t, al in D) + si / (1j*w*E0)
    return e
muscle = cole(4, .2, [(50, 7.234e-12, .1), (7000, 353.68e-9, .1), (1.2e6, 318.31e-6, .1), (2.5e7, 2.274e-3, 0)])
fat = cole(2.5, .01, [(3, 7.958e-12, .2), (15, 15.915e-9, .1), (3.3e4, 159.16e-6, .05), (1e7, 7.958e-3, .01)])
skin = cole(4, .0002, [(32, 7.234e-12, 0), (1100, 32.481e-9, .2)])
def stack(layers, f, back=1.0):                  # layers [(eps function or None for sheet, thickness or sheet ohm)]
    k0 = 2*np.pi*f*1e9/3e8; M = np.tile(np.eye(2, dtype=complex), (len(f), 1, 1))
    for kind, t in layers:
        if kind == "sheet": A = np.tile(np.array([[1, 0], [376.73/t, 1]], complex), (len(f), 1, 1))
        else:
            n = np.sqrt(kind(f)); d = k0*n*t; A = np.empty((len(f), 2, 2), complex); A[:, 0, 0] = A[:, 1, 1] = np.cos(d); A[:, 0, 1] = 1j*np.sin(d)/n; A[:, 1, 0] = 1j*n*np.sin(d)
        M = M @ A
    nb = np.sqrt(back(f)) if callable(back) else 1.0
    B = M[:, 0, 0] + M[:, 0, 1]*nb; C = M[:, 1, 0] + M[:, 1, 1]*nb
    return (B - C)/(B + C), 2/(B + C)
air = lambda f: 1 - 0j + 0*f
conc, brick, board, wood, glass, chip, ply, marble, metal = itu(5.24,0,.0462,.7822), itu(3.91,0,.0238,.16), itu(2.73,0,.0085,.9395), itu(1.99,0,.0047,1.0718), itu(6.31,0,.0036,1.3394), itu(2.58,0,.0217,.78), itu(2.71,0,.33,0), itu(7.074,0,.0055,.9262), itu(1,0,1e7,0)
M = [("solid concrete 200 mm", [(conc, .2)]), ("red brick 100 mm (solid)", [(brick, .1)]), ("gypsum board 12.5 mm", [(board, .0125)]), ("ceramic tile 10 mm (as brick)", [(brick, .01)]),
     ("marble 30 mm", [(marble, .03)]), ("single glass 6 mm", [(glass, .006)]), ("double glass 6-12-6", [(glass, .006), (air, .012), (glass, .006)]),
     ("coated double glass, 6 ohm/sq sheet", [(glass, .006), ("sheet", 6.0), (air, .012), (glass, .006)]), ("wood leaf 40 mm", [(wood, .04)]),
     ("steel sheet 1 mm", [(metal, .001)]), ("aluminium foil 0.02 mm", [(metal, 2e-5)]), ("metallised paint / film 10 ohm/sq", [("sheet", 10.0)]),
     ("sofa as simulated, 100 mm eps1.6", [(fixed(1.6, .005), .1)]), ("mattress as simulated, 200 mm lossy", [(fixed(2.5, .3), .2)]), ("plain foam 200 mm eps1.1", [(fixed(1.1, .0005), .2)])]
def band(x): return [10*np.log10(np.mean(np.abs(x[(F >= a) & (F <= a+.8)])**2) + 1e-30) for a in (1.6, 2.4, 3.2, 4.0)]
for name, L in M:
    r, t = stack(L, F); print(f"{name:40s} loss once " + " ".join(f"{-v:6.1f}" for v in band(t)) + " | echo " + " ".join(f"{v:6.1f}" for v in band(r)))
print("thick half spaces (echo only)")
for name, e in (("dry sand (very dry ground)", itu(3,0,.00015,2.52)), ("medium ground / paving", itu(15,-.1,.035,1.63)), ("wet ground", itu(30,-.4,.15,1.3)), ("muscle (Gabriel)", muscle), ("skin dry (Gabriel)", skin), ("fat (Gabriel)", fat), ("sim body eps50 1.5 S/m", fixed(50, 1.5))):
    n = np.sqrt(e(F)); print(f"{name:40s} echo " + " ".join(f"{v:6.1f}" for v in band((1-n)/(1+n))))
for f in (1.6, 3.2, 4.8):
    for n_, e in (("muscle", muscle), ("skin", skin), ("fat", fat)):
        v = e(np.array([f]))[0]; print(f"{n_} {f} GHz: eps {v.real:.1f}, sigma {-v.imag*2*np.pi*f*1e9*E0:.2f} S/m, field falls to 1/e in {100/(2*np.pi*f*1e9/3e8*-np.sqrt(v).imag):.1f} cm")
