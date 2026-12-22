"""Edge diffraction at single sheets, as our walls are built: does the total stay continuous when the mirror point (or the straight line) moves past the edge? Simulated, free space, 3.2 GHz, upright edge.
mirror: (edge part in the dark - edge part in the light) / mirror path should be +1.   through: (edge part on the open side - edge part behind the sheet) / free path should be T - 1, T = what the sheet lets through."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facet_edges as E, numpy as np, tempfile
def sheet(x0, x1, y, z0, z1, mat, th, twist=False):
    m = tempfile.mkdtemp(); v = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]; v = v[::-1] if twist else v
    open(f"{m}/p.ply", "w").write("ply\nformat ascii 1.0\nelement vertex 4\nproperty float x\nproperty float y\nproperty float z\nelement face 2\nproperty list uchar int vertex_indices\nend_header\n" + "".join("%f %f %f\n" % a for a in v) + "3 0 1 2\n3 0 2 3\n")
    open(f"{m}/s.xml", "w").write(f'<scene version="2.1.0"><bsdf type="itu-radio-material" id="mat"><string name="type" value="{mat}"/><float name="thickness" value="{th}"/></bsdf><shape type="ply" id="p"><string name="filename" value="{m}/p.ply"/><boolean name="face_normals" value="true"/><ref id="mat"/></shape></scene>'); return f"{m}/s.xml"
def paths(xml, tx, rx, pol, los):
    sc = E.load_scene(xml, merge_shapes=False); sc.frequency = E.FC; sc.tx_array = sc.rx_array = E.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization=pol); sc.add(E.Transmitter("t", tx)); sc.add(E.Receiver("r", rx))
    p = E.PathSolver()(sc, max_depth=1, samples_per_src=400000, los=los, specular_reflection=True, refraction=True, diffuse_reflection=False, diffraction=True, edge_diffraction=True, synthetic_array=True, seed=1)
    a, _ = p.cir(normalize_delays=False, out_type="numpy"); a = np.asarray(a).reshape(-1)
    if not len(a): return 0j, 0j
    it = np.asarray(p.interactions.numpy()).reshape(-1, len(a)); k = abs(a) > 0; q = a[k & (it[0] == 8)]; return (q[np.argmax(abs(q))] if len(q) else 0j), a[k & (it[0] != 8)].sum()
if __name__ == "__main__":
    e = 0.005; c = lambda z: f"{z.real:+.2f}{z.imag:+.2f}j"
    for mat, th in (("metal", .01), ("concrete", .2), ("wood", .04), ("plasterboard", .0125)):
        for pol in "VH":
            for tw in (False, True):
                r = []
                for x in (0.05, 2.5):
                    t, q = [-x, 0, 0.], [x, 0, 0.]; el, m = paths(sheet(-e, 9, 3, -6, 6, mat, th, tw), t, q, pol, False); ed, _ = paths(sheet(e, 9, 3, -6, 6, mat, th, tw), t, q, pol, False); r.append("mirror " + (c((ed - el) / m) if m else "none"))
                t, q = [0, 0, 0.], [0, 6, 0.]; free = E.C0 / E.FC / (4 * np.pi * 6); eo, o = paths(sheet(e, 9, 3, -6, 6, mat, th, tw), t, q, pol, True); eb, b = paths(sheet(-e, 9, 3, -6, 6, mat, th, tw), t, q, pol, True)
                r.append(f"through {c((eo - eb) / free)} should be {c((b - o) / free)}"); print(f"{mat:12} {pol} {'back ' if tw else 'front'}", " | ".join(r), flush=True)
