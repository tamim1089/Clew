"""Smoothness through our own chain (walk.run_window: seam_rays, s_fix, edge_mix, seams, keep_first, fast_sum): a pane or shut door in a wall, old (seams.py factor) and new (joints.py). Jump of the total field at the shadow edge and at the mirror edge of the joint, share of the free field. Simulated, 3.2 GHz."""
import os, sys; os.environ.update(VILLA="G501", HARD="1", SIDE="back", ELEMENT="iso", SEAMS="1"); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk as K, villa as V
K.PANEL_W = 99; K.COUPLING_RESIDUAL_DB = -300; K.FREQS = K.FC + np.array([0., 1.]); K.NF = 2; K.HARD = False; OUT = "/tmp/claude-1000/s/314614984985/scratchpad/joint"; os.makedirs(OUT + "/meshes", exist_ok=True); lam = 299792458. / K.FC; k = 2 * np.pi / lam
from e3_scene import write_ply
q = lambda a, b: [(a, 0, -20), (b, 0, -20), (b, 0, 20), (a, 0, 20)]
def scene(wall, fill):
    o = {"fill": dict(mat=fill[0], t=fill[1], eps=1., axis="y", grp=None), "wall": dict(mat=wall[0], t=wall[1], eps=1., axis="y", grp=None)}; write_ply(f"{OUT}/meshes/fill.ply", [q(0, 1.2)]); write_ply(f"{OUT}/meshes/wall.ply", [q(-30, 0), q(1.2, 30)])
    open(f"{OUT}/s.xml", "w").write('<scene version="2.1.0">\n<bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>\n' + "".join(f'<shape type="ply" id="{n}"><string name="filename" value="meshes/{n}.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>\n' for n in o) + "</scene>"); return f"{OUT}/s.xml", o
import mitsuba as mi, sionna.rt, ray_share, seam_rays, s_fix, edge_fix, edge_mix; edge_mix.switch(2); import joints
for name, wall, fill in (("glass 6 mm in 20 cm block", ("hollow_block", .2), ("itu_glass", .006)), ("door wood 2 cm in 10 cm block", ("hollow_block", .1), ("door_wood", .02)), ("block cut in two", ("hollow_block", .2), ("hollow_block", .2))):
    xml, objs = scene(wall, fill)
    for zt in (0., 3.):
        T = np.array([2.2, -5., zt]); d = lambda x, y, z=0.: np.array([x, y, z]); far = lambda e: d(-2.2 * 1.2 + e, 6.); near = lambda e: d(-2.2 * 1.2 + e, -6.); e = .003; R = [far(-e), far(e), near(-e), near(e), d(2.225, -5., 0.)]; mir = T * [1, -1, 1]
        for pol in "VH":
            K.POL = pol; o = []; amp = []
            for on in (0, 1):
                joints.switch(on); H = K.run_window(xml, objs, [(*T, "p")], [(*r, "p") for r in R], 1, 1000000)[0][..., 0].reshape(5); g = [np.linalg.norm((T if i < 2 else mir) - r) for i, r in enumerate(R)]; u = [H[i] * np.exp(1j * k * g[i]) * 4 * np.pi * g[i] / lam for i in range(4)]; o += [abs(u[1] - u[0]), abs(u[3] - u[2])]; amp.append(20 * np.log10(abs(H[4]) + 1e-15))
            print(f"{name:30s} {'slanted ' if zt else 'straight'} {pol} | jump at shadow edge old {o[0]:.3f} new {o[2]:.3f} | at mirror edge old {o[1]:.3f} new {o[3]:.3f} | echo at the sender {amp[0]:.1f} -> {amp[1]:.1f} dB | joints {joints.COUNT}", flush=True)
