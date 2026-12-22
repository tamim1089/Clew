"""Beaver: calculations for Mole's door rows P5.3.9, P5.2.14, P5.2.2. CALCULATED, straight on, flat layers and strips,
401 tones 1.6-4.8 GHz, Hann window. Uses Fox's plate() (fox_echoes.py) and slab() (fox_materials.py), neither edited."""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
exec(open(os.path.join(here, "fox_materials.py")).read().split("def mesh")[0])          # eps() and slab()
from fox_echoes import plate
F = np.linspace(1.6e9, 4.8e9, 401); C = 299792458.0; w = np.hanning(401)
BLOCK = -6.9                                                                              # inner block wall, things_physics.py
WOOD = eps("wood", F)

print("P5.3.9  open leaf edge-on: 4 cm x 2.04 m end of a thick wood slab, against a whole block wall at the same range")
face = 20 * np.log10(np.mean(np.abs((1 - np.sqrt(WOOD)) / (1 + np.sqrt(WOOD)))))
for R in (2.0, 3.0, 4.0, 6.0):
    print(f"  range {R:.0f} m: {plate(.04, 2.04, R) + face - BLOCK:6.1f} dB")


def echo(layers):
    R = slab(layers, f=F)[0]
    r = np.arange(-0.3, 1.0, 0.002)
    p = np.abs(np.exp(2j * np.pi * np.outer(r, F) * 2 / C) @ (R * w) / w.sum())
    return 20 * np.log10(np.sqrt(np.mean(np.abs(R) ** 2))), r, 20 * np.log10(p + 1e-12)


def peaks(r, p, floor=-12):
    top = p.max()
    return [(round(float(r[i]) * 100), round(float(p[i] - top), 1)) for i in range(1, len(p) - 1) if p[i] > p[i - 1] and p[i] >= p[i + 1] and p[i] > top + floor]


air = np.ones_like(F, complex)
leaf = [(WOOD, .04)]
metal = (None, 1e-3)
mattress = (np.full(len(F), 1.4 - 0.02j), .20)                                      # foam; a spring mattress holds steel and is not this
print("\nP5.2.14  behind a shut 4 cm wood door: echo of the whole stack (dB against a metal plate), and its peaks (cm, dB)")
base = echo(leaf)[0]
for name, layers in (("door alone", leaf), ("metal cabinet touching", leaf + [metal]), ("metal cabinet 5 cm back", leaf + [(air, .05), metal]),
                     ("metal cabinet 20 cm back", leaf + [(air, .20), metal]), ("mattress touching", leaf + [mattress])):
    lev, r, p = echo(layers)
    print(f"  {name:26s} {lev:6.1f} dB ({lev - base:+5.1f} against door alone)  peaks {peaks(r, p)}")

wall = [(eps("concrete", F), .10)]                                               # ITU concrete, with its loss
print("\nP5.2.2  leaf flat against a 10 cm concrete wall, seen from the leaf side")
lw, r, pw = echo(wall); ll, _, pl = echo(leaf + wall)
print(f"  wall alone {lw:6.1f} dB, strongest at {r[pw.argmax()] * 100:5.1f} cm; leaf and wall {ll:6.1f} dB, strongest at {r[pl.argmax()] * 100:5.1f} cm from the leaf face "
      f"(4 cm nearer the antenna than the wall face); peaks {peaks(r, pl)}")
