"""Check of sim/seams.py on endless sheets (simulated, 3.2 GHz, V, sender and receiver 0.05 m apart, 3 m in front of the wall).
Two different sheets meet at x = 0. Answer by physical optics: echo of a flat sheet = sum over its surface of R cos(angle) exp(-2jkr) / r^1.5 (the height is summed by stationary phase), so the seam alone = (Rb - Ra) x (half wall - what a mirror gives).
Printed: strength of the seam part and of the whole echo, dB of an endless metal mirror, tracer without and with seams.py against physical optics."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import facet_edges as E, numpy as np, tempfile, edge_fix, seams
from e3_scene import write_ply
from sionna.rt import RadioMaterial
K = 2 * np.pi * E.FC / E.C0; D = 3.0; q = lambda a, b, c=-20., d=20.: [(a, 0., c), (b, 0., c), (b, 0., d), (a, 0., d)]
SH = dict(block=(2.9, .05, .2), concrete=(5.24, .12, .2), glass=(6.31, .02, .006), coated=(6.31, 300., .006), wood=(1.99, .016, .04))


def half(x):
    """Physical optics echo of the part x' < 0 of a wall with R = 1, seen from x, relative to the endless mirror's echo exp(-2jkD)/(2D)"""
    # way out into the complex plane beyond the edge, so that the integral ends
    s = np.linspace(0, 1.2, 40001); lim = -x; z = lim - s + 1j * s * .5 if lim < 0 else None      # u = x' - x, from lim to -inf
    f = lambda u: D / np.sqrt(D * D + u * u) * (D * D + u * u) ** -.75 * np.exp(-2j * K * np.sqrt(D * D + u * u)); n = np.sqrt(K / np.pi) * np.exp(.25j * np.pi) * D * np.exp(2j * K * D)
    if lim < 0: return np.trapezoid(f(z), s) * (1 - .5j) * n                                  # dark side: no mirror point inside
    s = np.linspace(0, 1.2, 40001); z = lim + s - 1j * s * .5; return 1 - np.trapezoid(f(z), s) * (1 - .5j) * n


def run(parts, x, on):
    d = tempfile.mkdtemp(); os.makedirs(d + "/meshes"); s = '<scene version="2.1.0"><bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>'
    for i, (qs, _) in enumerate(parts): write_ply(f"{d}/meshes/p{i}.ply", qs); s += f'<shape type="ply" id="p{i}"><string name="filename" value="{d}/meshes/p{i}.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>'
    open(f"{d}/s.xml", "w").write(s + "</scene>"); sc = E.load_scene(f"{d}/s.xml", merge_shapes=False); mm = {}
    for i, (_, m) in enumerate(parts): mm.setdefault(m, RadioMaterial(m, thickness=SH[m][2], relative_permittivity=SH[m][0], conductivity=SH[m][1])); sc.get(f"p{i}").radio_material = mm[m]
    sc.frequency = E.FC; sc.tx_array = sc.rx_array = E.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V"); sc.add(E.Transmitter("t", [x - .025, -D, 0.])); sc.add(E.Receiver("r", [x + .025, -D, 0.]))
    p = E.PathSolver()(sc, max_depth=1, samples_per_src=1000000, los=False, specular_reflection=True, refraction=True, diffuse_reflection=False, diffraction=True, edge_diffraction=True, synthetic_array=True, seed=1)
    a, tau = p.cir(normalize_delays=False, out_type="numpy"); n = np.asarray(tau).size; a = np.asarray(a).reshape(1, 1, 1, n).astype(np.complex64); it, ob = (np.asarray(v.numpy()).reshape(-1, 1, 1, n) for v in (p.interactions, p.objects)); v = np.asarray(p.vertices.numpy()).reshape(-1, 1, 1, n, 3); tau = np.asarray(tau).reshape(1, 1, n); ok = np.asarray(p.valid.numpy()).reshape(1, 1, n).astype(bool)
    k = (it[0, 0, 0] == 8) & (tau[0, 0] * E.C0 < 25) & ok[0, 0]; who = [parts[[int(sc.get(f"p{i}").object_id) for i in range(len(parts))].index(int(o))][1] for o in ob[0, 0, 0][k]]
    if on: a = seams.apply(a, it, v, ob, tau, ok, f"{d}/s.xml", sc, [f"p{i}" for i in range(len(parts))])
    b = a[0, 0, 0] / (E.C0 / E.FC / (4 * np.pi * 2 * D)) * np.exp(2j * K * D); m = (it[0, 0, 0] != 8) & ok[0, 0]; return b[k].sum(), b[m].sum(), who


if __name__ == "__main__":
    dB = lambda v: 20 * np.log10(abs(v) + 1e-6); R = {n: seams.reflection(*s, E.FC) for n, s in SH.items()}; print("R:", {n: complex(np.round(r, 2)) for n, r in R.items()}); print("half wall at x = 0 (should be 0.5):", np.round(half(-1e-9), 3))
    for a, b in (("block", "block"), ("block", "concrete"), ("block", "glass"), ("block", "coated"), ("block", "wood")):
        for x in [float(q) for q in os.environ.get("XS", "-3,-1,-.3,-.1,.1,.3,1,3").split(",")]:
            P = [([q(-20, 0)], a), ([q(0, 20)], b)]; e0, m0, who = run(P, x, False); e1, m1, _ = run(P, x, True); h = half(x); po = R[a] * h + R[b] * (1 - h); mir = R[a] if x < 0 else R[b]
            print(f"{a}|{b:8} x {x:+.1f}: seam part before {dB(e0):6.1f}, with seams.py {dB(e1):6.1f}, physical optics {dB(po - mir):6.1f} dB | whole before {dB(e0 + m0):6.1f}, with {dB(e1 + m1):6.1f}, optics {dB(po):6.1f} | path of {who}", flush=True)
