"""One rim of a metal plate against the textbook half-plane formula (Kouyoumjian and Pathak 1974, wedge n = 2, field along the edge), behind 0, 1 or 2 empty sheets (permittivity 1.0001) that must not change the echo.
Simulated against calculated. 'hand, detour' = the same formula with the distance edge -> last touch -> edge -> receiver. Edge sign as sim/edge_fix.py."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]; os.environ["S_FIX"] = "0"; import numpy as np, sionna.rt as S, mitsuba as mi, edge_fix, s_fix
from scipy.special import fresnel
OUT = "/tmp/claude-1000/s/314614984985/scratchpad"; T, R, Q = np.array([5., 1.6, 0.]), np.array([6., .9, 0.]), np.array([0., .5, 0.]); lam = 299792458. / 3.2e9; k = 2 * np.pi / lam
def quad(f, p): open(f, "w").write("ply\nformat ascii 1.0\nelement vertex 4\nproperty float x\nproperty float y\nproperty float z\nelement face 2\nproperty list uchar int vertex_indices\nend_header\n" + "\n".join(" ".join(map(str, q)) for q in p) + "\n3 0 1 2\n3 0 2 3\n")
def F(x): s, c = fresnel(np.sqrt(2 * x / np.pi)); return 2j * np.sqrt(x) * np.exp(1j * x) * np.sqrt(np.pi / 2) * ((.5 - c) - 1j * (.5 - s))
def hand(s, sp):
    f, fp = (np.arctan2(p[0], -(p[1] - Q[1])) for p in (R, T)); L = s * sp / (s + sp); n = 2.
    def term(b, sg): N = np.round((b + sg * np.pi) / (2 * np.pi * n)); a = 2 * np.cos((2 * n * np.pi * N - b) / 2) ** 2; return F(k * L * a) / np.tan((np.pi + sg * b) / (2 * n))
    D = -np.exp(-1j * np.pi / 4) / (2 * n * np.sqrt(2 * np.pi * k)) * (term(f - fp, 1) + term(f - fp, -1) - term(f + fp, 1) - term(f + fp, -1)); return 20 * np.log10(abs(D) / np.sqrt(s * sp * (s + sp)) * lam / (4 * np.pi))
s, sp = np.linalg.norm(R - Q), np.linalg.norm(T - Q); print(f"hand: {hand(s, sp):.2f} dB (s {s:.2f} m, s' {sp:.2f} m)")
quad(f"{OUT}/pl.ply", [(0, -3, -2), (0, .5, -2), (0, .5, 2), (0, -3, 2)])
for n in (0, 1, 2):
    x = '<scene version="2.1.0">\n<bsdf type="itu-radio-material" id="m"><string name="type" value="metal"/><float name="thickness" value="0.1"/></bsdf>\n<bsdf type="radio-material" id="e"><float name="relative_permittivity" value="1.0001"/><float name="conductivity" value="0"/><float name="thickness" value="0.001"/></bsdf>\n'
    for i in range(n): X = 1.5 + i; quad(f"{OUT}/sh{i}.ply", [(X, -9, -9), (X, 9, -9), (X, 9, 9), (X, -9, 9)])
    for q, b in [("pl", "m")] + [(f"sh{i}", "e") for i in range(n)]: x += f'<shape type="ply" id="{q}"><string name="filename" value="{OUT}/{q}.ply"/><boolean name="face_normals" value="true"/><ref id="{b}"/></shape>\n'
    open(f"{OUT}/half.xml", "w").write(x + "</scene>"); sc = S.load_scene(f"{OUT}/half.xml", merge_shapes=False); sc.frequency = 3.2e9; sc.tx_array = sc.rx_array = S.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V"); sc.add(S.Transmitter("t", mi.Point3f(*map(float, T)))); sc.add(S.Receiver("r", mi.Point3f(*map(float, R)))); need = 2 * n + 1
    last = Q + (R - Q) * (1.5 / R[0]) * 1. if n else Q; last = Q + (R - Q) * ((.5 + n) / R[0]) if n else Q; w = 2 * np.linalg.norm(last - Q) + s; print(f"{n} sheets: hand, detour {hand(w, sp):.2f} dB")
    for on in "01":
        for D in (need, need + 1, need + 3):
            os.environ["S_FIX"] = on; p = S.PathSolver()(sc, max_depth=D, samples_per_src=1000000, los=False, specular_reflection=True, refraction=True, diffuse_reflection=False, diffraction=True, edge_diffraction=True, synthetic_array=True, seed=1)
            a = np.abs(np.asarray(p.cir(normalize_delays=False, out_type="numpy")[0])).reshape(-1); it = np.asarray(p.interactions.numpy()).reshape(D, -1); v = np.asarray(p.vertices.numpy()).reshape(D, -1, 3); ok = np.asarray(p.valid.numpy()).reshape(-1).astype(bool)
            r = [round(float(20 * np.log10(a[j])), 2) for j in np.flatnonzero(ok) if (it[:, j] != 0).sum() == need and (it[:, j] == 8).sum() == 1 and (it[:, j] == 4).sum() == 2 * n and abs(v[it[:, j] == 8][:, :][0, j, 1] - .5 if False else v[np.flatnonzero(it[:, j] == 8)[0], j, 1] - .5) < 1e-3]
            print(f"   repair {on}, largest depth {D}, path has {need}: {r} dB", flush=True)
