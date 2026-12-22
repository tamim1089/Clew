"""Does H_hollow pass smoothly the shadow edge and the mirror edge of an opening (free rim), a pane and a shut door in a hollow wall? Before (edge = reflection, hollow.py) and after (hollow_rims.py), H beside it. Largest jump of 5 tones over 1.6 to 4.8 GHz and the middle one, share of the free field at 3.2 GHz. Simulated."""
import os, sys; os.environ.update(VILLA="G501", HARD="1", SIDE="back", ELEMENT="iso", HOLLOW="1", FAST="1"); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk_hollow as K, hollow as Q, villa as V, hollow_rims as X; from e3_scene import write_ply
K.PANEL_W = 99; K.COUPLING_RESIDUAL_DB = -300; OUT = "/tmp/claude-1000/s/314614984985/scratchpad/hrims"; os.makedirs(OUT + "/meshes", exist_ok=True); lam = Q.C0 / K.FC; q = lambda a, b: [(a, 0, -20), (b, 0, -20), (b, 0, 20), (a, 0, 20)]; tones = [0, 100, 200, 300, 400]; kf = 2 * np.pi * K.FREQS[tones] / Q.C0
def scene(g, t, fill):
    o = {"wall": dict(mat="hollow_block", t=t, eps=V.HB_EPS * V.EPSF.get(g, 1.), axis="x", grp=g)}; write_ply(f"{OUT}/meshes/wall.ply", [q(0, 6), q(7.2, 15)])
    if fill: o["fill"] = dict(mat=fill[0], t=fill[1], eps=None, axis=None, grp=None); write_ply(f"{OUT}/meshes/fill.ply", [q(6, 7.2)])
    open(f"{OUT}/s.xml", "w").write('<scene version="2.1.0">\n<bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>\n' + "".join(f'<shape type="ply" id="{n}"><string name="filename" value="meshes/{n}.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>\n' for n in o) + "</scene>"); return f"{OUT}/s.xml", o
for wn, g, t in (("20 cm", "out", .2), ("10 cm", "in", .1)):
    for fn, fill in (("free rim", None), ("glass 6 mm", ("itu_glass", .006)), ("wood door 2 cm", ("door_wood", .02))):
        xml, objs = scene(g, t, fill)
        for zt in (0., 3.):
            T = np.array([8.2, -5., zt]); e = .003; x = 6 - 2.2 * 1.2; R = np.array([(x - e, 6, 0), (x + e, 6, 0), (x - e, -6, 0), (x + e, -6, 0)]); mir = T * [1, -1, 1]
            for pol in "VH":
                K.POL = pol; o = {}
                for on in (False, True):
                    X.switch(K, on); H, _ = K.run_window(xml, objs, [(*T, "p")], [(*r, "p") for r in R], 1, 1000000)
                    for n, h in (("H", H), ("before" if not on else "after", K.H_HOLLOW)):
                        h = np.array(h).reshape(4, -1)[:, tones].astype(complex); d = np.array([np.linalg.norm(T - r) for r in R[:2]] + [np.linalg.norm(mir - r) for r in R[2:]])
                        u = h * np.exp(1j * kf[None] * d[:, None]) * 4 * np.pi * d[:, None] / lam
                        if not fill: u[1] += 1 if pol == "V" else -1                         # the opening lets the direct wave by, run_window leaves it out
                        o[n] = (abs(u[1] - u[0]), abs(u[3] - u[2]))
                s = lambda n, w: f"{np.median(o[n][w]):.3f} ({o[n][w].max():.3f})"
                print(f"{wn} {fn:14s} {'slanted ' if zt else 'straight'} {pol} | shadow: H {s('H', 0)}, before {s('before', 0)}, after {s('after', 0)} | mirror: H {s('H', 1)}, before {s('before', 1)}, after {s('after', 1)}", flush=True)
