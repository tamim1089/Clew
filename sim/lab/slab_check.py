"""Check of walk_slab.slab_factor against the ray tracer itself: one spot traced at 2.0, 3.2 and 4.4 GHz; for paths with one reflection and no wall crossed, amplitude ratio times frequency ratio must equal R(f)/R(3.2 GHz)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
os.environ["VILLA"] = os.environ.get("VILLA", "G42")
import numpy as np, walk_slab as K, mitsuba as mi
os.environ["VILLA"] += "_slabcheck"; xml, objs = K.build("A_bnd")
from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
sc = load_scene(xml, merge_shapes=False); K.materials(sc, objs); pat = K.element(); sc.tx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization="V"); sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern=pat, polarization="V")
o = mi.Point3f(float(np.pi / 2), 0., 0.); T, R = np.array([5.0, -1.8, 2.0]), np.array([5.4, -1.8, 2.0]); sc.add(Transmitter(name="t", position=mi.Point3f(*T.tolist()), orientation=o)); sc.add(Receiver(name="r", position=mi.Point3f(*R.tolist()), orientation=o)); got = {}
for f in (3.2e9, 2.0e9, 4.4e9):
    sc.frequency = f; p = PathSolver()(sc, max_depth=3, samples_per_src=20000, los=False, specular_reflection=True, refraction=True, diffuse_reflection=False, synthetic_array=True, seed=1); a, tau = p.cir(normalize_delays=False, out_type="numpy"); a, tau = np.asarray(a).ravel(), np.asarray(tau).ravel()
    n = len(tau); I = np.asarray(p.interactions.numpy()).reshape(-1, n); O = np.asarray(p.objects.numpy()).reshape(-1, n); X = np.asarray(p.vertices.numpy()).reshape(-1, n, 3); got[f] = {(tuple(I[:, k]), tuple(O[:, k]), round(float(tau[k]) * 1e12)): (a[k], I[:, k:k + 1], O[:, k:k + 1], X[:, k:k + 1]) for k in range(n) if abs(a[k]) > 0}
sc.frequency = 3.2e9; tab, idx = K.slab_table(sc); names = {q.object_id: n for n, q in sc.objects.items()}; err = []
for key, (a0, I, O, X) in got[3.2e9].items():
    if (I == 1).sum() != 1 or (I > 0).sum() != 1: continue
    F = K.slab_factor(tab, idx, I, O, X, T, R)[0]; line = []
    for f in (2.0e9, 4.4e9):
        if key in got[f]: m = got[f][key][0] / a0 * f / 3.2e9 * np.exp(2j * np.pi * (f - 3.2e9) * key[2] * 1e-12); q = F[np.argmin(abs(K.FREQS - f))]; line.append(f"{f / 1e9:.1f} GHz tracer {abs(m):.3f} formula {abs(q):.3f} phase off {np.degrees(np.angle(m / q)):+.0f} deg"); err.append(abs(m - q) / abs(m))
    print(names[int(O[I[:, 0] == 1][0, 0])], f"{key[2] * 1e-12 * 3e8 / 2:.2f} m |", " ; ".join(line))
print(f"{len(err)} comparisons, largest error {max(err):.3f}, median {np.median(err):.4f}")
