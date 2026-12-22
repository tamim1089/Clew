"""Corners of a metal box as our scenes write them (every face its own four points) and with shared points, against the textbook wedge (Kouyoumjian and Pathak 1974, n = 1.5). Edge echo alone, field along (V) and across (H) the corner; 'slanted': strength of the whole 2 x 2 matrix. Also free rim, slanted, metal. Simulated against calculated."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, sionna.rt as S, mitsuba as mi, edge_fix, s_fix, edge_mix, rim_pairs
from scipy.special import fresnel
edge_mix.switch(2); OUT = "/tmp/claude-1000/s/314614984985/scratchpad"; lam = 299792458. / 3.2e9; k = 2 * np.pi / lam; Q = np.array([0., 0., 0.])
def F(x): s, c = fresnel(np.sqrt(2 * x / np.pi)); return 2j * np.sqrt(x) * np.exp(1j * x) * np.sqrt(np.pi / 2) * ((.5 - c) - 1j * (.5 - s))
def hand(T, R, n):
    """soft and hard echo of the edge along z through (0,0); 0-face = plane x = 0, y < 0, seen from x > 0; body x < 0, y < 0"""
    t = np.linalg.norm(T[:2]) / (np.linalg.norm(T[:2]) + np.linalg.norm(R[:2])); e = np.array([0, 0, T[2] + t * (R[2] - T[2])]); s, sp = np.linalg.norm(R - e), np.linalg.norm(T - e); sb = np.linalg.norm(T[:2]) / sp; f, fp = (np.arctan2(p[0], -p[1]) % (2 * np.pi) for p in (R, T)); L = s * sp / (s + sp) * sb ** 2
    def term(b, sg): N = np.round((b + sg * np.pi) / (2 * np.pi * n)); a = 2 * np.cos((2 * n * np.pi * N - b) / 2) ** 2; return F(k * L * a) / np.tan((np.pi + sg * b) / (2 * n))
    c = abs(lam / (4 * np.pi) / (2 * n * np.sqrt(2 * np.pi * k) * sb) / np.sqrt(s * sp * (s + sp))); i = term(f - fp, 1) + term(f - fp, -1); r = term(f + fp, 1) + term(f + fp, -1); return c * abs(i - r), c * abs(i + r)
def ply(name, V, Fc): open(f"{OUT}/{name}.ply", "w").write(f"ply\nformat ascii 1.0\nelement vertex {len(V)}\nproperty float x\nproperty float y\nproperty float z\nelement face {len(Fc)}\nproperty list uchar int vertex_indices\nend_header\n" + "\n".join(" ".join(map(str, q)) for q in V) + "\n" + "\n".join("3 " + " ".join(map(str, q)) for q in Fc) + "\n")
A = [(0, -3, -9), (0, 0, -9), (0, 0, 9), (0, -3, 9)]; B = [(0, 0, -9), (-3, 0, -9), (-3, 0, 9), (0, 0, 9)]
ply("own", A + B, [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7)]); ply("shared", A + [(-3, 0, -9), (-3, 0, 9)], [(0, 1, 2), (0, 2, 3), (1, 4, 5), (1, 5, 2)]); ply("rim", A, [(0, 1, 2), (0, 2, 3)])
def sim(name, T, R):
    rim_pairs.switch(name.endswith("+")); name = name.rstrip("+")
    open(f"{OUT}/co.xml", "w").write(f'<scene version="2.1.0">\n<bsdf type="radio-material" id="m"><float name="relative_permittivity" value="1"/><float name="conductivity" value="1e7"/><float name="thickness" value="0.1"/></bsdf>\n<shape type="ply" id="pl"><string name="filename" value="{OUT}/{name}.ply"/><boolean name="face_normals" value="true"/><ref id="m"/></shape>\n</scene>'); sc = S.load_scene(f"{OUT}/co.xml", merge_shapes=False); sc.frequency = 3.2e9; sc.tx_array = sc.rx_array = S.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="VH"); sc.add(S.Transmitter("t", mi.Point3f(*map(float, T)))); sc.add(S.Receiver("r", mi.Point3f(*map(float, R))))
    p = S.PathSolver()(sc, max_depth=1, samples_per_src=1000000, los=False, specular_reflection=False, refraction=False, diffuse_reflection=False, diffraction=True, edge_diffraction=True, diffraction_lit_region=True, synthetic_array=True, seed=1); a = np.asarray(p.cir(normalize_delays=False, out_type="numpy")[0]).reshape(2, 2, -1); v = np.asarray(p.vertices.numpy()).reshape(-1, 3); ok = np.asarray(p.valid.numpy()).reshape(-1).astype(bool); j = [q for q in np.flatnonzero(ok) if abs(v[q, 0]) < 1e-3 and abs(v[q, 1]) < 1e-3]; return a[:, :, j].sum(2), len(j)
db = lambda x: 20 * np.log10(abs(x) + 1e-15)
for z in (0., 4.):
    T = np.array([5., 1.8, z])
    for g in (20, 40, 60, 95, 110, 125, 150, 175, 200, 240):
        R = 6 * np.array([np.sin(np.radians(g)), -np.cos(np.radians(g)), 0]); o = f"{'slanted ' if z else 'straight'} receiver at {g:3d} deg |"
        for name, n in (("rim", 2.), ("own", 1.5), ("own+", 1.5)):
            m, c = sim(name, T, R); so, ha = hand(T, R, n)
            o += f" {name}: {c} paths, " + (f"V {db(m[0, 0]) - db(so):+.1f} H {db(m[1, 1]) - db(ha):+.1f} dB |" if not z else f"whole matrix {db(np.sqrt((abs(m) ** 2).sum())) - db(np.hypot(so, ha)):+.1f} dB, product {(db(np.linalg.det(m)) - db(so * ha)) / 2:+.1f} |")
        print(o, flush=True)
