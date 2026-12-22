import os, sys; sys.path.insert(0, "/home/hex/Clew/sim"); import numpy as np, mitsuba as mi, walk as W
from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
xml, objs = W.build("A_nob")
sc = load_scene(xml, merge_shapes=False); W.materials(sc, objs); sc.frequency = W.FC
names = {sc.get(n).object_id: n for n in objs}
sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern="tr38901", polarization="VH"); sc.rx_array = sc.tx_array
rows = []
for xw in (1.0, 2.0, 14.0):
    for n in list(sc.transmitters): sc.remove(n)
    for n in list(sc.receivers): sc.remove(n)
    sc.add(Transmitter(name="t", position=mi.Point3f(xw, -3, 1.3), orientation=mi.Point3f(float(np.pi / 2), 0.0, 0.0))); sc.add(Receiver(name="r", position=mi.Point3f(xw + 0.05, -3, 1.3), orientation=mi.Point3f(float(np.pi / 2), 0.0, 0.0)))
    p = PathSolver()(sc, max_depth=4, samples_per_src=300000, los=False, refraction=True, specular_reflection=True, synthetic_array=True)
    a, tau = p.cir(normalize_delays=False, out_type="numpy"); a = np.asarray(a)
    if xw == 1.0: print("cir shape", a.shape)
    a = a.reshape(a.shape[1], a.shape[3], -1)          # [rx pol, tx pol, path]
    inter = np.asarray(p.interactions.numpy()).reshape(4, -1); ob = np.asarray(p.objects.numpy()).reshape(4, -1)
    tau = np.asarray(tau).ravel()
    for k in range(len(tau)):
        if tau[k] <= 0 or abs(a[0, 0, k]) == 0: continue
        seq = [names.get(int(ob[i, k]), "?").replace("wall_", "") + ("/T" if inter[i, k] == 4 else "/R") for i in range(4) if inter[i, k]]
        refl = [s for s in seq if s.endswith("/R")]
        kind = None
        if len(refl) == 1 and refl[0].startswith(("x_", "bnd")): kind = "1 bounce, facing wall"
        if len(refl) == 2 and {refl[0][0], refl[1][0]} == {"x", "y"} and all(r[1] == "_" for r in refl): kind = "2 bounces, corner"
        if kind:
            vv, hh = a[0, 0, k], a[1, 1, k]
            rows.append((xw, kind, round(float(tau[k] * 3e8 / 2 - 3), 2), round(float(20 * np.log10(abs(vv))), 1),
                         round(float(np.degrees(np.angle(hh / vv))), 0), " ".join(seq)))
for r in sorted(rows, key=lambda r: (r[1], r[0], r[2]))[:40]: print(r)
