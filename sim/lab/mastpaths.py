import sys; sys.path.insert(0, "/home/hex/Clew/sim"); import numpy as np, mitsuba as mi, walk as W
from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
xml, objs = W.build("A_bnd")
sc = load_scene(xml, merge_shapes=False); W.materials(sc, objs); sc.frequency = W.FC
names = {sc.get(n).object_id: n for n in objs}
sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V"); sc.rx_array = sc.tx_array
sc.add(Transmitter(name="t", position=mi.Point3f(5.5, -3, 4.6))); sc.add(Receiver(name="r", position=mi.Point3f(5.55, -3, 4.6)))
p = PathSolver()(sc, max_depth=8, samples_per_src=200000, los=False, refraction=True, specular_reflection=True)
inter = np.asarray(p.interactions.numpy()).reshape(8, -1); ob = np.asarray(p.objects.numpy()).reshape(8, -1); tau = np.asarray(p.tau.numpy()).ravel()
a, _ = p.cir(normalize_delays=False, out_type="numpy"); a = np.abs(np.asarray(a)).ravel()
rows = sorted((round(tau[k] * 3e8 / 2 - 3.0, 2), round(20 * np.log10(a[k] + 1e-30), 1),
               [names.get(int(ob[i, k]), "?").replace("wall_", "") + ("/T" if inter[i, k] == 4 else "/R") for i in range(8) if inter[i, k]])
              for k in range(len(tau)) if tau[k] > 0)
print("apparent y (one-way path - 3 m) | dB | interactions; strongest 40 shown in y order")
top = sorted(rows, key=lambda r: -r[1])[:40]
for r in sorted(top): print("  ", r)
