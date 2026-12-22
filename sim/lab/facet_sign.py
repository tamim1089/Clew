"""Is the edge diffraction joined to the mirror echo without a jump? A metal box 3 m wide and 3 m high, 3 m away; its lower edge moves past the point straight ahead (offset e: how far the face reaches below it).
True answer (Fresnel integral of a half plane): 0.5 at e = 0, rising smoothly to 1. Faces with outward and inward normals. Simulated, free space, one tone at 3.2 GHz and band mean."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facet_edges as E, numpy as np, tempfile
from scipy.special import fresnel
def box(x0, x1, y0, y1, z0, z1, flip, mat="metal"):
    m = tempfile.mkdtemp(); v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; c = np.mean(v, 0); V = np.array(v)
    f = []
    for q in [(0, 4, 5, 1), (2, 3, 7, 6), (0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3)]:
        n = np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]); out = n @ (V[list(q)].mean(0) - c) > 0; q = q if out != flip else q[::-1]; f += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    open(f"{m}/p.ply", "w").write("ply\nformat ascii 1.0\nelement vertex 8\nproperty float x\nproperty float y\nproperty float z\nelement face 12\nproperty list uchar int vertex_indices\nend_header\n" + "".join("%f %f %f\n" % a for a in v) + "".join("3 %d %d %d\n" % a for a in f))
    open(f"{m}/s.xml", "w").write(f'<scene version="2.1.0"><bsdf type="itu-radio-material" id="mat"><string name="type" value="{mat}"/><float name="thickness" value="0.01"/></bsdf><shape type="ply" id="p"><string name="filename" value="{m}/p.ply"/><boolean name="face_normals" value="true"/><ref id="mat"/></shape></scene>'); return f"{m}/s.xml"
def H(xml, d, diff, edge=None, pol="V", lit=True):
    sc = E.load_scene(xml, merge_shapes=False); sc.frequency = E.FC; sc.tx_array = sc.rx_array = E.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization=pol)
    sc.add(E.Transmitter("t", [-0.05, 0, 0.])); sc.add(E.Receiver("r", [0.05, 0, 0.]))
    p = E.PathSolver()(sc, max_depth=2, samples_per_src=400000, los=False, specular_reflection=True, refraction=True, diffuse_reflection=False, diffraction=diff, edge_diffraction=diff if edge is None else edge, diffraction_lit_region=lit, synthetic_array=True, seed=1)
    a, tau = p.cir(normalize_delays=False, out_type="numpy"); a = np.asarray(a).reshape(-1); tau = np.asarray(tau).reshape(-1); it = np.asarray(p.interactions.numpy()).reshape(-1, len(a)); k = np.abs(a) > 0; mir = E.C0 / E.FC / (8 * np.pi * d)
    return a[k] / mir * np.exp(2j * np.pi * E.FC * (2 * d / E.C0 - tau[k])) if False else a[k] / mir, tau[k], it[0, k]
if __name__ == "__main__":
    d = 3.0
    for pol in ("V", "H"):
        for flip in (False, True):
            print(f"polarisation {pol}, normals {'inward' if flip else 'outward'}:  e (m), true size, simulator size, mirror path, strongest edge path relative to the mirror")
            for e in (-0.2, -0.1, -0.03, -0.01, 0.01, 0.03, 0.1, 0.2, 0.5):
                a, t, i = H(box(-1.5, 1.5, d, d + .3, -e, 3.0, flip), d, True, pol=pol); ref, _, _ = H(box(-1.5, 1.5, d, d + .3, -1.5, 1.5, flip), d, False, pol=pol)
                u = e * np.sqrt(4 * E.FC / (E.C0 * d)); S, C = fresnel(u); true = abs(((C + .5) - 1j * (S + .5)) / (1 - 1j)); s = a[i != 8]; q = a[i == 8]; r = q[np.argmax(abs(q))] / ref[0] if len(q) else 0
                print(f"  {e:6.2f}  {true:.2f}  {abs(a.sum()):.2f}  {abs(s.sum()):.2f}  {r.real if len(q) else 0:+.2f}{r.imag if len(q) else 0:+.2f}j", flush=True)
