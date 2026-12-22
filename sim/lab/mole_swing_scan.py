"""Mole: the G502 east v1_base low-row scan with the leaf of inner door g_y_street0 SWUNG open by --deg toward the walk (hinge at y = 4.31 m).
neon_p5p6_lowrows.py is read, not edited.  Card: python mole_swing_scan.py G502 east v1_base 1 --deg=30
Laptop, no tracing: add --check=<folder>."""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
HX, HY, NAME = 13.371, 4.31, "furn_door_g_y_street0_0"


def swing(xml, deg):
    p = os.path.join(os.path.dirname(xml), "meshes", NAME + ".ply")
    b = bytearray(open(p, "rb").read()); i = b.index(b"end_header\n") + 11
    n = int(next(q.split()[2] for q in b[:i].decode().split("\n") if q.startswith("element vertex")))
    v = np.frombuffer(bytes(b[i:i + 12 * n]), "<f4").reshape(n, 3).copy()
    t = np.radians(deg); dx, dy = v[:, 0] - HX, v[:, 1] - HY
    v[:, 0] = HX + dx * np.cos(t) + dy * np.sin(t); v[:, 1] = HY - dx * np.sin(t) + dy * np.cos(t)
    b[i:i + 12 * n] = v.astype("<f4").tobytes(); open(p, "wb").write(b)
    return v


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    villa, side, var = a[:3]; onepass = len(a) > 3 and a[3] == "1"
    assert (villa, side, var) == ("G502", "east", "v1_base")
    deg = float(next(x.split("=")[1] for x in sys.argv if x.startswith("--deg=")))
    folder = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--check=")), None)
    path = os.path.join(HERE, "neon_p5p6_lowrows.py"); src = open(path).read()
    swaps = [('xml, objs = K.build("A_nob")', 'xml, objs = K.build("A_nob")\n    CHANGE(xml)'),
             ('f"{villa}_p5p6_{side}_{variant}"', f'f"{{villa}}_p5p6_{{side}}_{{variant}}_swing{deg:g}"'),
             ('_low_{variant}.npz"', f'_swing{deg:g}_{{variant}}.npz"')]
    if folder:
        swaps += [("import walk_hollow as K; importlib.reload(K)", "import walk_hollow as K; importlib.reload(K); K.DATA = FOLDER"),
                  ("    HH_list, T_list, R_list = [], [], []\n", "    return xml, objs, V, K\n")]
    for old, new in swaps:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    seen = {}
    g = dict(__name__="neon_patched", __file__=path, FOLDER=folder, CHANGE=lambda xml: seen.update(v=swing(xml, deg)))
    exec(compile(src, path, "exec"), g)
    if not folder and os.path.exists(f"/content/neon_out/p5p6/raw_hollow_G502_east_swing{deg:g}_v1_base.npz"):
        sys.exit(print("SKIP existing"))
    rows = ((0.5, 0.8), (1.2, 1.5))
    g["run_variant"](villa, side, var, rows_list=(rows[0] + rows[1],) if onepass else rows)
    if folder:
        v = seen["v"]
        print(f"leaf swung {deg:g} deg: x {v[:, 0].min():.2f} to {v[:, 0].max():.2f}, y {v[:, 1].min():.2f} to {v[:, 1].max():.2f}, z {v[:, 2].min():.2f} to {v[:, 2].max():.2f}; east wall at x = 15")
