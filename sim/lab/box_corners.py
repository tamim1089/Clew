"""Closed box: corners shared by its faces (each edge one 90 degree wedge) against separate corners as walk.write_ply writes them (each edge two free rims). Simulated, 3.2 GHz and the band 1.6 to 4.8 GHz, V, sender and receiver 0.05 m apart, 3 m from the front face.
Answer: physical optics of the lit faces in full (sum over the faces, every 8 mm), dB of an endless metal mirror 3 m away."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import facet_edges as E, numpy as np, tempfile, edge_fix
from e3_scene import write_ply, box_quads
F, C0 = E.F, E.C0; D = 3.0


def shared(path, quads):
    v = np.round(np.concatenate([np.asarray(q, float) for q in quads]), 6); u, i = np.unique(v, axis=0, return_inverse=True); i = i.reshape(-1, 4); f = [t for a, b, c, d in i for t in ((a, b, c), (a, c, d))]
    open(path, "w").write(f"ply\nformat ascii 1.0\nelement vertex {len(u)}\nproperty float x\nproperty float y\nproperty float z\nelement face {len(f)}\nproperty list uchar int vertex_indices\nend_header\n" + "".join("%f %f %f\n" % tuple(a) for a in u) + "".join("3 %d %d %d\n" % tuple(t) for t in f))




def box(w, d, h, deg):
    """Box with its nearest point 3 m away, turned about its upright middle line"""
    q = np.array(box_quads(-w / 2, w / 2, -d / 2, d / 2, -h / 2, h / 2), float); c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); x, y = q[..., 0] * c - q[..., 1] * s, q[..., 0] * s + q[..., 1] * c; q[..., 0], q[..., 1] = x, y; q[..., 1] += D - y.min(); return q


def optics(Q, x):
    r0 = np.array([x, 0, 0.]); T = 0
    for q in Q:
        a, b = q[1] - q[0], q[3] - q[0]; n = np.cross(a, b); n /= np.linalg.norm(n); m = q.mean(0); mid = Q.reshape(-1, 3).mean(0); n = n if n @ (m - mid) > 0 else -n
        if n @ (r0 - m) <= 0: continue
        na, nb = (max(2, int(np.ceil(np.linalg.norm(t) / .008))) for t in (a, b)); u, v = (np.arange(na) + .5) / na, (np.arange(nb) + .5) / nb; p = q[0] + u[:, None, None] * a + v[None, :, None] * b; r = r0 - p; L = np.linalg.norm(r, axis=-1); co = (r @ n) / L; dA = np.linalg.norm(np.cross(a, b)) / na / nb
        T = T + np.array([(co / L ** 2 * np.exp(-2j * np.pi * f / C0 * 2 * L)).sum() * dA * f / C0 for f in F])
    return T * 2 * D          # endless mirror: 1/(2D); a flat face gives j/lambda * integral of cos exp(-2jkr)/r^2


def trace(Q, x, how):
    d = tempfile.mkdtemp(); (shared if how == "shared" else write_ply)(f"{d}/p.ply", list(Q)); open(f"{d}/s.xml", "w").write(f'<scene version="2.1.0"><bsdf type="itu-radio-material" id="mat"><string name="type" value="metal"/><float name="thickness" value="0.01"/></bsdf><shape type="ply" id="p"><string name="filename" value="{d}/p.ply"/><boolean name="face_normals" value="true"/><ref id="mat" name="bsdf"/></shape></scene>')
    sc = E.load_scene(f"{d}/s.xml", merge_shapes=False); sc.frequency = E.FC; sc.tx_array = sc.rx_array = E.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V"); sc.add(E.Transmitter("t", [x - .025, 0, 0.])); sc.add(E.Receiver("r", [x + .025, 0, 0.]))
    p = E.PathSolver()(sc, max_depth=1, samples_per_src=1000000, los=False, specular_reflection=True, refraction=True, diffuse_reflection=False, diffraction=True, edge_diffraction=True, synthetic_array=True, seed=1); a, tau = p.cir(normalize_delays=False, out_type="numpy"); a = np.asarray(a).reshape(-1); tau = np.asarray(tau).reshape(-1); k = abs(a) > 0
    H = (a[k, None] * np.exp(-2j * np.pi * (F - E.FC) * tau[k, None])).sum(0) if k.any() else np.zeros(len(F)); return H / (C0 / E.FC / (4 * np.pi * 2 * D)), int(k.sum())


if __name__ == "__main__":
    dB = lambda H: 10 * np.log10(np.mean(abs(H) ** 2) + 1e-9); S = []
    for w, d, h in ((.5, .5, 1.), (.2, .2, .2), (.45, .45, .45), (.6, .6, .85), (.04, .9, 2.0), (.5, .04, .5)):
        for deg in (0, 20, 45):
            Q = box(w, d, h, deg)
            for x in ((0.,) if deg else (0., .6)):
                s, n1 = trace(Q, x, "shared"); o, n2 = trace(Q, x, "separate"); po = optics(Q, x); S.append((dB(s) - dB(po), dB(o) - dB(po), deg, x)); print(f"box {w} x {d} x {h} m, turned {deg:2}, x {x}: shared {dB(s):6.1f} ({n1} paths), separate {dB(o):6.1f} ({n2}), physical optics {dB(po):6.1f} dB", flush=True)
    S = np.array(S)
    for n, k in (("face straight on", (S[:, 2] == 0) & (S[:, 3] == 0)), ("all others", (S[:, 2] > 0) | (S[:, 3] > 0))): print(f"{n}: distance to physical optics, middle and largest: shared {np.median(abs(S[k, 0])):.1f}, {abs(S[k, 0]).max():.1f}; separate {np.median(abs(S[k, 1])):.1f}, {abs(S[k, 1]).max():.1f} dB")
