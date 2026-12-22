"""1 wooden and metal box corner through our own chain, smoothness, old and new. 2 three pieces in one plane (pane, concrete strip above, block round it). 3 real scene: edge paths at one point with one length that are both kept. 4 T of glass and door over the band. Simulated / calculated."""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]; sys.argv = ["x"]; src = open("sim/lab/joint_smooth.py").read().split("for name, wall, fill")[0]; exec(src); import rim_pairs, seams; from e3_scene import box_quads; edge_mix.switch(2); OLD_APPLY = seams.apply; GOT = {}
def put(o, quads):
    for n in o: write_ply(f"{OUT}/meshes/{n}.ply", quads[n])
    open(f"{OUT}/s.xml", "w").write('<scene version="2.1.0">\n<bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>\n' + "".join(f'<shape type="ply" id="{n}"><string name="filename" value="meshes/{n}.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>\n' for n in o) + "</scene>"); return f"{OUT}/s.xml"
ob = lambda m, t: dict(mat=m, t=t, eps=1., axis="y", grp=None)
def jumps(xml, o, T, pairs, depth, free=0):   # free = 1: the first receiver sees the sender past the box; run_window leaves the direct wave out
    R = [p for q in pairs for p in q[:2]]; H = K.run_window(xml, o, [(*T, "p")], [(*r, "p") for r in R], depth, 1000000)[0][..., 0].reshape(-1); H[0] += (1 if K.POL == "V" else -1) * free * lam / (4 * np.pi * np.linalg.norm(T - R[0])) * np.exp(-1j * k * np.linalg.norm(T - R[0])); out = []
    for i, (a, b, src) in enumerate(pairs): g = [np.linalg.norm(src - r) for r in (a, b)]; u = [H[2 * i + j] * np.exp(1j * k * g[j]) * 4 * np.pi * g[j] / lam for j in (0, 1)]; out.append(abs(u[1] - u[0]))
    return out
e = .003; d = lambda x, y, z=0.: np.array([x, y, z])
for m, t in (("door_wood", .02), ("itu_metal", .002)):
    o = {"box": ob(m, t)}; xml = put(o, {"box": box_quads(-.6, 0, 0, .6, -20, 20)})
    for zt in (0., 3.):
        T = np.array([2.2, -5., zt]); mir = T * [1, -1, 1]; P = [(d(-3.96 - e, 6), d(-3.96 + e, 6), T), (d(-2.64 - e, -6), d(-2.64 + e, -6), mir)]
        for pol in "VH":
            K.POL = pol; r = []
            for on in (0, 1): joints.switch(0); rim_pairs.switch(on); joints.switch(on); r.append(jumps(xml, o, T, P, 3, 1))
            print(f"box corner {m:9s} {'slanted ' if zt else 'straight'} {pol} | shadow edge old {r[0][0]:.3f} new {r[1][0]:.3f} | mirror edge old {r[0][1]:.3f} new {r[1][1]:.3f}", flush=True)
q2 = lambda a, b, z0, z1: [(a, 0, z0), (b, 0, z0), (b, 0, z1), (a, 0, z1)]; K.POL = "V"
o = {"fill": ob("itu_glass", .006), "beam": ob("itu_concrete", .2), "wall": ob("hollow_block", .2)}; xml = put(o, {"fill": [q2(0, 1.2, -1, 1)], "beam": [q2(0, 1.2, 1, 1.3)], "wall": [q2(-30, 0, -20, 1), q2(-30, 0, 1, 20), q2(1.2, 30, -20, 1), q2(1.2, 30, 1, 20), q2(0, 1.2, -20, -1), q2(0, 1.2, 1.3, 20)]})
def spy(*a, **k_): r = seams._real(*a, **k_); GOT.update(a=r, inter=a[1], verts=a[2], tau=a[4], valid=a[5]); return r
def twins():
    on = GOT["valid"] & (GOT["inter"] == 8).any(0) & (np.abs(GOT["a"]) > 0).any(-2); i, j, p = np.nonzero(on); I, Vv, t = GOT["inter"][:, i, j, p], GOT["verts"][:, i, j, p], GOT["tau"][i, j, p] * 299792458.; s = np.lexsort((t, j, i)); x, y = s[:-1], s[1:]; tw = (i[x] == i[y]) & (j[x] == j[y]) & (abs(t[x] - t[y]) < 1e-4) & (I[:, x] == I[:, y]).all(0) & ((np.abs(Vv[:, x] - Vv[:, y]).max(-1) < 5e-3) | (I[:, x] == 0)).all(0); return len(i), int(tw.sum())
for zr in (0., .9, 1.03, 1.15, 1.33, 2.):
    T = d(2.2, -5, zr); r = []
    for on in (0, 1):
        joints.switch(0); rim_pairs.switch(on); joints.switch(on); seams._real = seams.apply; seams.apply = spy; r.append(jumps(xml, o, T, [(d(-2.64 - e, 6, zr), d(-2.64 + e, 6, zr), T), (d(-2.64 - e, -6, zr), d(-2.64 + e, -6, zr), T * [1, -1, 1])], 1)); seams.apply = seams._real
    print(f"three pieces, height {zr:4.2f} m (pane to 1.00, concrete to 1.30): shadow edge old {r[0][0]:.3f} new {r[1][0]:.3f} | mirror edge old {r[0][1]:.3f} new {r[1][1]:.3f} | edge paths kept {twins()[0]}, pairs at one point {twins()[1]}", flush=True)
for f in (1.6e9, 3.2e9, 4.8e9):
    def T_(eps, sig, t): E = eps - 1j * sig / (2 * np.pi * f * 8.854e-12); n = np.sqrt(E); r = (1 - n) / (1 + n); q = np.exp(-2j * np.pi * f / 299792458. * t * n); return (1 - r * r) * q / (1 - r * r * q * q) * np.exp(2j * np.pi * f / 299792458. * t * 0), r * (1 - q * q) / (1 - r * r * q * q)
    print(f"{f / 1e9} GHz " + " | ".join(f"{n}: |T| {abs(T_(*p)[0]):.3f} phase {np.degrees(np.angle(T_(*p)[0])):.0f} deg, |R| {abs(T_(*p)[1]):.3f}" for n, p in (("glass 6 mm", (6.31, .0036 * (f / 1e9) ** 1.3394, .006)), ("door wood 2 cm", (*V.CUSTOM["door_wood"][:2], .02)), ("block 20 cm", (V.HB_EPS, V.HB_SIG.get(None, V.hb_sigma(K.FC)), .2)))))
os.environ.update(ELEMENT="tr38901"); import around as A; xml, o = K.build("A_bnd"); joints.switch(0); rim_pairs.switch(1); joints.switch(1); seams._real = seams.apply; seams.apply = spy
for x in (6.0, 9.02): K.run_window(xml, o, [(*A.to_house("back", [(x, -A.DIST, 2.)])[0], "p")], [(*A.to_house("back", [(x + .1, -A.DIST, 2.)])[0], "p")], 4, 1000000); print(f"G501 back x {x}: edge paths kept {twins()[0]}, pairs at one point still both there {twins()[1]}", flush=True)
