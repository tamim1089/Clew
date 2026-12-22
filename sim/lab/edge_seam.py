"""Do seams between flat pieces of one wall echo? One endless sheet against the same sheet cut at x = 0: two pieces in one mesh, two meshes, and concrete beside block. Written with walk.write_ply, as our scenes are. Simulated, 3.2 GHz, V, radar 3 m in front, at distance x from the seam.
A cut in an unchanged wall must add nothing. Printed: strength of all edge paths together and of the strongest, dB of the wall's own mirror echo. Usage: EDGE_FIX=0|1|2 python edge_seam.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facet_edges as E, numpy as np, tempfile
if os.environ.get("EDGE_FIX") == "2": import edge_full
if os.environ.get("EDGE_FIX") == "3": import edge_flat
import walk as K
from sionna.rt import RadioMaterial
q = lambda a, b, c=-20., d=20.: [(a, 0., c), (b, 0., c), (b, 0., d), (a, 0., d)]; T = lambda a, b, y: [(a, y, -20.), (a, b, -20.), (a, b, 20.), (a, y, 20.)]; BL = (3.0, .02, .2); RC = (5.24, .12, .2)
def run(parts, x):
    d = tempfile.mkdtemp(); s = '<scene version="2.1.0"><bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>'
    for i, (qs, m) in enumerate(parts): K.write_ply(f"{d}/{i}.ply", qs); s += f'<shape type="ply" id="p{i}"><string name="filename" value="{d}/{i}.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>'
    open(f"{d}/s.xml", "w").write(s + "</scene>"); sc = E.load_scene(f"{d}/s.xml", merge_shapes=False); mm = {}
    for i, (_, m) in enumerate(parts): mm.setdefault(m, RadioMaterial(f"m{len(mm)}", thickness=m[2], relative_permittivity=m[0], conductivity=m[1])); sc.get(f"p{i}").radio_material = mm[m]
    sc.frequency = E.FC; sc.tx_array = sc.rx_array = E.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization="V"); sc.add(E.Transmitter("t", [x, -3., 0.])); sc.add(E.Receiver("r", [x + .05, -3., 0.]))
    p = E.PathSolver()(sc, max_depth=1, samples_per_src=1000000, los=False, specular_reflection=True, refraction=True, diffuse_reflection=False, diffraction=True, edge_diffraction=True, synthetic_array=True, seed=1)
    a, tau = p.cir(normalize_delays=False, out_type="numpy"); a = np.asarray(a).reshape(-1); it = np.asarray(p.interactions.numpy()).reshape(-1, len(a))[0]; tau = np.asarray(tau).reshape(-1); v = np.asarray(p.vertices.numpy()).reshape(-1, len(a), 3)[0]
    if os.environ.get('SEAM') == '1': import seams_first as seams; G = seams.quads2(parts); a = np.where((it == 8) & seams.flat(v.astype(float), G), 0, a)
    k = (abs(a) > 0) & (it == 8) & (tau * E.C0 < 15); m = abs(a[(it != 8)].sum()); dB = lambda v: 20 * np.log10(v / m + 1e-9); return int(k.sum()), dB(abs(a[k].sum())), dB(abs(a[k]).max() if k.any() else 0)
if __name__ == "__main__":
    print("edge formula", os.environ.get("EDGE_FIX", "0"))
    for n, P in (("one piece", [([q(-20, 20)], BL)]), ("two pieces, one mesh", [([q(-20, 0), q(0, 20)], BL)]), ("two meshes", [([q(-20, 0)], BL), ([q(0, 20)], BL)]), ("block beside concrete", [([q(-20, 0)], BL), ([q(0, 20)], RC)]), ("pieces that do not line up", [([q(-20, 0), q(0, 20, -20, -1), q(0, 20, -1, 1.5), q(0, 20, 1.5, 20)], BL)]), ("seam with a wall behind it", [([q(-20, 0), q(0, 20)], BL), ([T(0, 4, 0.)], BL)]), ("wall behind, no seam", [([q(-20, 20)], BL), ([T(0, 4, 0.)], BL)]), ("free edge", [([q(-20, 0)], BL)])):
        print(f"  {n:27}", "  ".join("x %.1f: %d paths, sum %.0f, largest %.0f dB" % (x, *run(P, x)) for x in (-.5, -2., -4.)), flush=True)
