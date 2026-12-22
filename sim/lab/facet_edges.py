"""Does Sionna RT give a small flat face the echo of an endless mirror when edge diffraction is on, as in our scans? Free space, simulated.
A thin metal box of height h and width w stands straight in front of one sender and one receiver 0.1 m apart (vertical dipole pattern off: isotropic). Echo over the band 1.6 to 4.8 GHz,
mean power relative to an endless mirror at the same place, with diffraction off and on, next to the Fresnel integral of the rectangle (physical optics).
Usage: python sim/lab/facet_edges.py <out.json>"""
import sys, os, json, tempfile, time
import numpy as np, mitsuba as mi
try: mi.set_variant("cuda_ad_mono_polarized"); import drjit as dr; dr.eval(mi.Float(1) + 1)
except Exception: mi.set_variant("llvm_ad_mono_polarized"); import drjit as dr
from sionna.rt import load_scene, PlanarArray, Transmitter, Receiver, PathSolver
from scipy.special import fresnel
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if os.environ.get("EDGE_FIX", "0") == "1": import edge_fix
C0 = 299792458.0; F = np.linspace(1.6e9, 4.8e9, 41); FC = 3.2e9
def scene(w, h, d, t):
    m = tempfile.mkdtemp(); x0, x1, y0, y1, z0, z1 = -w / 2, w / 2, d, d + t, -h / 2, h / 2
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; q = [(0, 4, 5, 1), (2, 3, 7, 6), (0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3)]
    f = [t3 for a, b, c, e in q for t3 in ((a, b, c), (a, c, e))]
    open(f"{m}/p.ply", "w").write(f"ply\nformat ascii 1.0\nelement vertex 8\nproperty float x\nproperty float y\nproperty float z\nelement face 12\nproperty list uchar int vertex_indices\nend_header\n" + "".join("%f %f %f\n" % a for a in v) + "".join("3 %d %d %d\n" % a for a in f))
    open(f"{m}/s.xml", "w").write(f'<scene version="2.1.0"><bsdf type="itu-radio-material" id="mat"><string name="type" value="metal"/><float name="thickness" value="0.01"/></bsdf><shape type="ply" id="p"><string name="filename" value="{m}/p.ply"/><boolean name="face_normals" value="true"/><ref id="mat"/></shape></scene>')
    return f"{m}/s.xml"
def echo(w, h, d, diff, t=0.3):
    sc = load_scene(scene(w, h, d, t), merge_shapes=False); sc.frequency = FC; sc.tx_array = sc.rx_array = PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V")
    sc.add(Transmitter("t", [-0.05, 0, 0.0])); sc.add(Receiver("r", [0.05, 0, 0.0]))
    p = PathSolver()(sc, max_depth=2, samples_per_src=400000, los=False, specular_reflection=True, refraction=True, diffuse_reflection=False, diffraction=diff, edge_diffraction=diff, synthetic_array=True, seed=1)
    a, tau = p.cir(normalize_delays=False, out_type="numpy"); a = np.asarray(a).reshape(-1); tau = np.asarray(tau).reshape(-1); k = np.abs(a) > 0
    H = (a[k, None] * np.exp(-2j * np.pi * (F - FC) * tau[k, None])).sum(0) if k.any() else np.zeros(len(F)); mirror = C0 / FC / (4 * np.pi * 2 * d)
    return float(10 * np.log10(np.mean(np.abs(H) ** 2) / mirror ** 2 + 1e-12)), int(k.sum())
def po(w, h, d):
    def g(s):
        u = s / 2 * np.sqrt(4 * F / (C0 * d)); S, C = fresnel(u); return 2 * (C - 1j * S) / (1 - 1j)
    return float(10 * np.log10(np.mean(np.abs(g(w) * g(h)) ** 2)))
if __name__ == "__main__":
    rows = []
    for name, w, h in (("board 1.6 x 0.045", 1.6, 0.045), ("square 0.05", .05, .05), ("square 0.1", .1, .1), ("square 0.2", .2, .2), ("chair back 0.45 x 0.45", .45, .45), ("washer 0.6 x 0.85", .6, .85), ("door edge 0.04 x 2.0", .04, 2.0), ("wall 6 x 3", 6., 3.)):
        for d in (3.0, 6.0):
            t0 = time.time(); (o, no), (e, ne) = echo(w, h, d, False), echo(w, h, d, True); r = dict(face=name, d_m=d, off_dB=round(o, 1), on_dB=round(e, 1), po_dB=round(po(w, h, d), 1), paths=[no, ne]); rows.append(r); print(r, f"{time.time() - t0:.1f} s", flush=True)
    if len(sys.argv) > 1: json.dump(dict(status="simulated, free space, relative to an endless metal mirror", rows=rows), open(sys.argv[1], "w"), indent=1)
