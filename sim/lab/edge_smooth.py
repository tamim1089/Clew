"""Total field (direct or through the sheet + mirror + edge) round the rim of a half plane: does it pass smoothly through the shadow edge and the mirror edge? Jump = |field just after - just before| / free-space field there. Simulated.
Forms: 0 library with edge_fix, 1 metal textbook, 2 thin slab. V = field along the rim, H = across. Slanted = sender 3 m higher. Also the edge echo back at the sender's side (30 degrees off the sender) in dB against form 0."""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, sionna.rt as S, mitsuba as mi, edge_fix, s_fix, edge_mix
OUT = "/tmp/claude-1000/s/314614984985/scratchpad"; Q = np.array([0., .5, 0.])
open(f"{OUT}/pl8.ply", "w").write("ply\nformat ascii 1.0\nelement vertex 4\nproperty float x\nproperty float y\nproperty float z\nelement face 2\nproperty list uchar int vertex_indices\nend_header\n0 -30 -20\n0 .5 -20\n0 .5 20\n0 -30 20\n3 0 1 2\n3 0 2 3\n")
MAT = dict(metal=(1., 1e7, .1), block=(3.185, .117, .2), wood_door=(2., .012, .04), glass_plain=(6.3, .02, .006), nearly_empty=(1.0001, 0., .001))
def field(sc, T, R, pol, edge_only=False):
    for n in list(sc.transmitters) + list(sc.receivers): sc.remove(n)
    sc.add(S.Transmitter("t", mi.Point3f(*map(float, T))))
    for i, r in enumerate(R): sc.add(S.Receiver(f"r{i}", mi.Point3f(*map(float, r))))
    p = S.PathSolver()(sc, max_depth=1, samples_per_src=1000000, los=True, specular_reflection=True, refraction=True, diffuse_reflection=False, diffraction=True, edge_diffraction=True, diffraction_lit_region=True, synthetic_array=True, seed=1)
    n = len(R); a = np.asarray(p.cir(normalize_delays=False, out_type="numpy")[0]).reshape(n, -1); it = np.asarray(p.interactions.numpy()).reshape(1, n, -1)[0]; ok = np.asarray(p.valid.numpy()).reshape(n, -1).astype(bool); v = np.asarray(p.vertices.numpy()).reshape(n, -1, 3); keep = ok & ((it != 8) | (abs(v[..., 1] - .5) < 1e-3))
    return (a * keep).sum(1), (a * (keep & (it == 8))).sum(1), (a * (keep & (it != 0))).sum(1)
for name, (e, sg, d) in MAT.items():
    open(f"{OUT}/sm.xml", "w").write(f'<scene version="2.1.0">\n<bsdf type="radio-material" id="m"><float name="relative_permittivity" value="{e}"/><float name="conductivity" value="{sg}"/><float name="thickness" value="{d}"/></bsdf>\n<shape type="ply" id="pl"><string name="filename" value="{OUT}/pl8.ply"/><boolean name="face_normals" value="true"/><ref id="m"/></shape>\n</scene>')
    for zt in (0., 3.):
        T = Q + np.array([5., 2.2, zt]); tp = np.degrees(np.arctan2(5., -2.2)); at = lambda g, r=6.: Q + r * np.array([np.sin(np.radians(g)), -np.cos(np.radians(g)), 0.]); G = [180 + tp - .03, 180 + tp + .03, 180 - tp - .03, 180 - tp + .03, tp - 30]; R = [at(g) for g in G]
        for pol in "VH":
            o = []; back = {}
            for form in (0, 1, 2):
                edge_mix.switch(form); sc = S.load_scene(f"{OUT}/sm.xml", merge_shapes=False); sc.frequency = 3.2e9; sc.tx_array = sc.rx_array = S.PlanarArray(num_rows=1, num_cols=1, pattern="iso", polarization=pol); u, ed, nd = field(sc, T, R, pol); fr = np.array([299792458. / 3.2e9 / (4 * np.pi * np.linalg.norm(T - r)) for r in R]); ph = np.exp(1j * 2 * np.pi * 3.2e9 / 299792458. * np.array([np.linalg.norm(T - r) for r in R])); g = u / fr
                mir = T * np.array([-1, 1, 1]); p2 = np.exp(1j * 2 * np.pi * 3.2e9 / 299792458. * np.array([np.linalg.norm(mir - r) for r in R]))
                # mirror edge: without the direct wave, whose phase turns between the two points
                m2 = nd / fr * p2; o.append((abs((g * ph)[1] - (g * ph)[0]), abs(m2[3] - m2[2]))); back[form] = abs(ed[4])
            print(f"{name:12s} {'slanted ' if zt else 'straight'} {pol} | jump at shadow edge, forms 0 1 2: " + " ".join(f"{x[0]:.2f}" for x in o) + " | at mirror edge: " + " ".join(f"{x[1]:.2f}" for x in o) + f" | edge echo, form 0 {20 * np.log10(back[0] + 1e-30):.1f} dB, form 1 {20 * np.log10(back[1] / back[0]):+.1f}, form 2 {20 * np.log10(back[2] / back[0] + 1e-9):+.1f}", flush=True)
