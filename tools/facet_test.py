# Does Sionna's specular return from a flat plate depend on the plate's size? (GO predicts no; PO predicts sigma = 4 pi A^2 / lambda^2)
import sys, os, numpy as np
sys.path[:0] = ["/home/hex/Clew/sim"]
from e3_scene import write_ply
import mitsuba as mi
mi.set_variant("llvm_ad_mono_polarized")
from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver, ITURadioMaterial
D = os.path.join(os.environ.get("TMPDIR", "/tmp"), "facet_test"); os.makedirs(D + "/meshes", exist_ok=True)
lam = 3e8 / 3.2e9
for d in (3.0, 6.0):
    for s in (0.1, 0.3, 1.0):
        h = s / 2
        write_ply(f"{D}/meshes/p.ply", [[(-h, d, 1.5 - h), (h, d, 1.5 - h), (h, d, 1.5 + h), (-h, d, 1.5 + h)]])
        open(f"{D}/s.xml", "w").write('<scene version="2.1.0"><bsdf type="itu-radio-material" id="m"><string name="type" value="metal"/><float name="thickness" value="0.01"/></bsdf>'
                                      '<shape type="ply" id="p"><string name="filename" value="meshes/p.ply"/><boolean name="face_normals" value="true"/><ref id="m" name="bsdf"/></shape></scene>')
        sc = load_scene(f"{D}/s.xml", merge_shapes=False); sc.frequency = 3.2e9
        sc.tx_array = sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
        sc.add(Transmitter(name="t", position=mi.Point3f(-0.05, 0, 1.5))); sc.add(Receiver(name="r", position=mi.Point3f(0.05, 0, 1.5)))
        p = PathSolver()(sc, max_depth=1, samples_per_src=200000, los=False, specular_reflection=True, refraction=False, diffuse_reflection=False, synthetic_array=True)
        a, tau = p.cir(normalize_delays=False, out_type="numpy"); P = float((np.abs(np.asarray(a)) ** 2).sum())
        # radar equation for isotropic antennas: P = sigma lam^2 / ((4 pi)^3 d^4)  ->  sigma = P (4 pi)^3 d^4 / lam^2
        sig = P * (4 * np.pi) ** 3 * d ** 4 / lam ** 2
        po = 4 * np.pi * (s * s) ** 2 / lam ** 2
        print(f"d {d} m, plate {s} m: Sionna sigma {10*np.log10(sig+1e-30):6.1f} dBsm | PO {10*np.log10(po):6.1f} dBsm | pi d^2 {10*np.log10(np.pi*d*d):5.1f} dBsm")
