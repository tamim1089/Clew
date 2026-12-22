"""Which mix of the four textbook edge terms (d1, d2: shadow side; d3, d4: mirror side) does the simulator use? Fit over 14 receiver directions, metal plate and a sheet with loss, both polarisations. Textbook: d1 + d2 + R (d3 + d4), R = -1 along the rim and +1 across it for metal."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, sionna.rt as S, mitsuba as mi, edge_fix, s_fix, edge_mix
from scipy.special import fresnel
OUT = "/tmp/claude-1000/s/314614984985/scratchpad"; lam = 299792458. / 3.2e9; k = 2 * np.pi / lam; Q = np.array([0., .5, 0.]); T = np.array([5., 1.6, 0.])
def F(x): s, c = fresnel(np.sqrt(2 * x / np.pi)); return 2j * np.sqrt(x) * np.exp(1j * x) * np.sqrt(np.pi / 2) * ((.5 - c) - 1j * (.5 - s))
def hand(R, sg_):
    s, sp = np.linalg.norm(R - Q), np.linalg.norm(T - Q); f, fp = (np.arctan2(p[0], -(p[1] - Q[1])) % (2 * np.pi) for p in (R, T)); L = s * sp / (s + sp); n = 2.
    def term(b, sg): N = np.round((b + sg * np.pi) / (2 * np.pi * n)); a = 2 * np.cos((2 * n * np.pi * N - b) / 2) ** 2; return F(k * L * a) / np.tan((np.pi + sg * b) / (2 * n))
    D = -np.exp(-1j * np.pi / 4) / (2 * n * np.sqrt(2 * np.pi * k)) * (term(f - fp, 1) + term(f - fp, -1) + sg_ * (term(f + fp, 1) + term(f + fp, -1))); return D / np.sqrt(s * sp * (s + sp)) * np.exp(-1j * k * (s + sp)) * lam / (4 * np.pi)
db = lambda x: round(float(20 * np.log10(abs(x) + 1e-30)), 2)
open(f"{OUT}/half0.xml", "w").write(f'<scene version="2.1.0">\n<bsdf type="itu-radio-material" id="m"><string name="type" value="metal"/><float name="thickness" value="0.1"/></bsdf>\n<shape type="ply" id="pl"><string name="filename" value="{OUT}/pl.ply"/><boolean name="face_normals" value="true"/><ref id="m"/></shape>\n</scene>')

def terms(R):
    s, sp = np.linalg.norm(R - Q), np.linalg.norm(T - Q); f, fp = (np.arctan2(p[0], -(p[1] - Q[1])) % (2 * np.pi) for p in (R, T)); L = s * sp / (s + sp); n = 2.
    def term(b, sg): N = np.round((b + sg * np.pi) / (2 * np.pi * n)); a = 2 * np.cos((2 * n * np.pi * N - b) / 2) ** 2; return F(k * L * a) / np.tan((np.pi + sg * b) / (2 * n))
    c = -np.exp(-1j * np.pi / 4) / (2 * n * np.sqrt(2 * np.pi * k)) / np.sqrt(s * sp * (s + sp)) * np.exp(-1j * k * (s + sp)) * lam / (4 * np.pi); return c * np.array([term(f - fp, 1), term(f - fp, -1), term(f + fp, 1), term(f + fp, -1)])
A = [r * np.array([np.cos(q), np.sin(q), 0]) + Q for r, q in zip(np.linspace(4, 6, 14), np.radians([-80, -62, -45, -30, -20, 5, 22, 40, 55, 70, 85, 100, 130, 160]))]
for mat in ('<string name="type" value="metal"/>',):
    for pol in "VH":
        M, y = [], []
        for R in A:
            sc = S.load_scene(f"{OUT}/half0.xml", merge_shapes=False); sc.frequency = 3.2e9; sc.tx_array = sc.rx_array = S.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization=pol); sc.add(S.Transmitter("t", mi.Point3f(*map(float, T)))); sc.add(S.Receiver("r", mi.Point3f(*map(float, R))))
            p = S.PathSolver()(sc, max_depth=1, samples_per_src=300000, los=False, specular_reflection=False, refraction=False, diffuse_reflection=False, diffraction=True, edge_diffraction=True, diffraction_lit_region=True, synthetic_array=True, seed=1); a = np.asarray(p.cir(normalize_delays=False, out_type="numpy")[0]).reshape(-1); v = np.asarray(p.vertices.numpy()).reshape(-1, 3); ok = np.asarray(p.valid.numpy()).reshape(-1).astype(bool); j = [q for q in np.flatnonzero(ok) if abs(v[q, 1] - .5) < 1e-3 and abs(a[q]) > 0]
            if len(j) == 1: M.append(terms(R)); y.append(a[j[0]])
        M, y = np.array(M), np.array(y); g = 1 / np.abs(y); c = np.linalg.lstsq(M * g[:, None], y * g, rcond=None)[0]; print(f"EDGE_FIX={os.environ.get("EDGE_FIX", "1")} EDGE_MIX={os.environ.get("EDGE_MIX", "0")} {pol}: {len(y)} directions, factors of d1, d2, d3, d4:", np.round(c, 3), "left over", f"{np.abs((M @ c - y) * g).max():.1e}", flush=True)
