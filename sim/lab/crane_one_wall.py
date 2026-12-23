"""The one bare wall with a doorway (sim/lab/variants/crane_one_wall.py): does the ray model show the hole? Simulated.
  python sim/lab/crane_one_wall.py build            dry build of the scene, no trace: what is in it
  python sim/lab/crane_one_wall.py <scan file>...   open and shut doorway against the plain wall between them, 0.45, 4 and 8 m of walk, per antenna height"""
import os, sys, tempfile
AT = 4.99; OPEN, SHUT, PLAIN = (4.15, 4.85), (8.15, 8.85), (5.6, 7.4)
if sys.argv[1] == "build":
    os.environ.update(VILLA="G503", HARD="1", SIDE="front", HOLLOW="1", SCENE_DIR=tempfile.mkdtemp()); sys.path[:0] = ["sim", "sim/lab"]
    import numpy as np, villa as V
    name = sys.argv[2] if len(sys.argv) > 2 else "crane_one_wall"; exec(open(f"sim/lab/variants/{name}.py").read(), dict(V=V, np=np, os=os))
    import walk_hollow as K
    xml, objs = K.build("A_bnd"); d = os.path.dirname(xml)
    for n, o in objs.items():
        L = open(f"{d}/meshes/{n}.ply", "rb").read().split(b"end_header")[0].decode()
        print(f"   {n:24s} {o['mat']:18s} {[x for x in L.split(chr(10)) if x.startswith('element face')][0]}")
    print("ground in the scene (ground reflection on):", "ground" in objs, "| block walls:", [n for n, o in objs.items() if o["mat"] == "hollow_block"]); sys.exit()
sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, crane_focus as F
for f in sys.argv[1:]:
    q = np.load(f); H = q["H_hollow"].astype(complex); fr = q["freqs"].astype(float); s = object.__new__(F.Scan)
    s.tx, s.rx = q["tx"].astype(float), q["rx"].astype(float); s.xm = (s.tx[:, 0] + s.rx[:, 0]) / 2; s.f0 = fr[0]; s.a = float(q["dist"]); s.eps, s.t = 1., 0.      # no house front: nothing to take out
    if "wall_front" in f:      # the front's own lateness is taken out as in rule C
        os.environ.update(VILLA="G503", HARD="1"); import villa as V; s.eps, s.t = V.HB_EPS * V.EPSF.get("out", 1.), V.EXT_T
    s.n = 1 << int(np.ceil(np.log2(len(fr) * 16))); win = np.blackman(len(fr)); s.P = np.fft.ifft(H * win / win.mean(), n=s.n, axis=1); s.dL = F.C / (s.n * (fr[1] - fr[0]))
    Ls = (.45, 4., 8.); depths = AT + np.arange(-.2, .36, .02); print(f"== {os.path.basename(f)}: wall {s.a + AT:.2f} m away")
    for z in sorted(set(np.round(s.tx[:, 2], 2).tolist())):
        lv = {n: np.array([s.level(z, x, depths, Ls) for x in np.arange(a, b + .01, .1)]) for n, (a, b) in (("open", OPEN), ("shut", SHUT), ("plain", PLAIN))}
        out = []
        for j, L in enumerate(Ls):
            k = int(np.median(lv["plain"][:, :, j], 0).argmax()); m = {n: np.median(x[:, k, j]) for n, x in lv.items()}
            out.append(f"{L:g} m walk: open {20 * np.log10(m['plain'] / m['open']):+5.1f}, shut {20 * np.log10(m['plain'] / m['shut']):+5.1f} dB under the plain wall")
        print(f"   antenna {z:.2f} m: " + " | ".join(out))
