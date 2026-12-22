# Quick size check: how much do edge diffraction + diffuse scattering change the echoes, on 2 transmitters.
import sys, time, numpy as np; sys.path.insert(0, "sim")
import e3_scene as E
xml = E.build(); z = 1.5
tx, txs, rx, rxs = E.truck_rows(z)
pick = [int(np.where(txs == 0)[0][len(np.where(txs == 0)[0]) // 2]), int(np.where(txs == 1)[0][len(np.where(txs == 1)[0]) // 2])]
kw = dict(batch=1, depth=5, rays=2 * 10**4, deterministic=True, people_shift=0.0)
t0 = time.time(); Hd, _ = E.sim_batched(xml, z, tx[pick], rx, diffraction=True, **kw); t1 = time.time()
print("specular+wedge", f"{t1 - t0:.1f} s", flush=True)
He, _ = E.sim_batched(xml, z, tx[pick], rx, diffraction=True, edge_diffraction=True, **kw); t2 = time.time()
print("plus edge diffraction", f"{t2 - t1:.1f} s", "rel diff", float(np.linalg.norm(He - Hd) / np.linalg.norm(Hd)), flush=True)
Hs, _ = E.sim_batched(xml, z, tx[pick], rx, diffraction=True, edge_diffraction=True, scattering=0.3, **kw); t3 = time.time()
print("plus scattering 0.3", f"{t3 - t2:.1f} s", "rel diff", float(np.linalg.norm(Hs - Hd) / np.linalg.norm(Hd)), flush=True)
np.savez("e3/dfquick.npz", Hd=Hd, He=He, Hs=Hs, pick=pick)
