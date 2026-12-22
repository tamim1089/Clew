"""Mole: two extra low-row scans, built on neon_p5p6_lowrows.py WITHOUT editing it (its source is read, a few lines are swapped in memory).
  raised09   G502 with everything of the house 0.9 m up on a solid plinth, yard at 0, rows 0.5 0.8 1.4 1.7 m above the yard
  v6_no_stairs (with --no-stairs)  the level house with the stair taken out, rows as tonight, so v1_base minus this is the stair alone
Trace (card):   python mole_raised_scan.py G502 east v1_base          -> raw_hollow_G502_east_raised09_v1_base.npz
                python mole_raised_scan.py G502 front v1_base --no-stairs -> raw_hollow_G502_front_low_v6_no_stairs.npz
Check (laptop, no tracing): add --check=<folder for the meshes>"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
L = 0.9


def swap(src, old, new, times=1):
    assert src.count(old) == times, (old, src.count(old))
    return src.replace(old, new)


def load(no_stairs, check, folder):
    path = os.path.join(HERE, "neon_p5p6_lowrows.py")
    src = open(path).read()
    src = swap(src, 'xml, objs = K.build("A_nob")', 'xml, objs = K.build("A_nob")\n    CHANGE(xml, objs, V, K)')
    src = swap(src, 'f"{villa}_p5p6_{side}_{variant}"', 'f"{villa}_p5p6_{side}_{variant}_" + TAG')
    if no_stairs:
        src = swap(src, '_low_{variant}.npz"', '_low_v6_no_stairs.npz"')
    else:
        src = swap(src, '_low_{variant}.npz"', '_raised09_{variant}.npz"')
    if check:
        src = swap(src, "import walk_hollow as K; importlib.reload(K)", "import walk_hollow as K; importlib.reload(K); K.DATA = FOLDER")
        src = swap(src, "    HH_list, T_list, R_list = [], [], []\n", "    return xml, objs, V, K\n")
    g = dict(__name__="neon_patched", __file__=path, CHANGE=(no_stairs_change if no_stairs else raise_house), TAG="nostairs" if no_stairs else "raised09", FOLDER=folder)
    exec(compile(src, path, "exec"), g)
    return g


def move(xml, name, dz):
    """lift the corner points of one mesh in place, faces untouched"""
    p = os.path.join(os.path.dirname(xml), "meshes", name + ".ply")
    b = bytearray(open(p, "rb").read()); i = b.index(b"end_header\n") + 11
    n = int(next(q.split()[2] for q in b[:i].decode().split("\n") if q.startswith("element vertex")))
    v = np.frombuffer(bytes(b[i:i + 12 * n]), "<f4").reshape(n, 3).copy()
    v[:, 2] += dz
    b[i:i + 12 * n] = v.tobytes(); open(p, "wb").write(b)


def verts(xml, name):
    import seams
    return seams.read_ply(os.path.join(os.path.dirname(xml), "meshes", name + ".ply"))[0]


def no_stairs_change(xml, objs, V, K):
    objs.pop("stairs")
    x = open(xml).read().split("\n")
    assert sum('id="stairs"' in q for q in x) == 1
    open(xml, "w").write("\n".join(q for q in x if 'id="stairs"' not in q))


def raise_house(xml, objs, V, K):
    D = float(next(w["at"] for w in V.WALLS if w["name"] == "back")); W = 15.0
    kept = []
    for name in list(objs):
        v = verts(xml, name)
        outside = v[:, 0].max() < 0 or v[:, 0].min() > W or v[:, 1].max() < 0 or v[:, 1].min() > D
        if name == "ground" or (outside and v[:, 2].min() < 0.5):      # yard and things standing in the yard stay
            kept.append(name)
        else:
            move(xml, name, dz=L)
    d = os.path.dirname(xml)
    faces = [[(0, 0, 0), (W, 0, 0), (W, 0, L), (0, 0, L)], [(0, D, 0), (W, D, 0), (W, D, L), (0, D, L)],
             [(0, 0, 0), (0, D, 0), (0, D, L), (0, 0, L)], [(W, 0, 0), (W, D, 0), (W, D, L), (W, 0, L)]]
    K.write_ply(os.path.join(d, "meshes", "plinth.ply"), faces)
    K.write_ply(os.path.join(d, "meshes", "floor_raised.ply"), [[(0, 0, L), (W, 0, L), (W, D, L), (0, D, L)]])
    objs["plinth"] = dict(mat="itu_concrete", t=1.0, eps=5.24, axis=None, grp=None)          # 1 m thick = nothing gets through (earth fill)
    objs["floor_raised"] = dict(mat="itu_medium_dry_ground", t=1.0, eps=None, axis=None, grp=None)   # same floor material as the level house
    x = open(xml).read()
    for n in ("plinth", "floor_raised"):
        x = x.replace("</scene>", f'<shape type="ply" id="{n}"><string name="filename" value="meshes/{n}.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>\n</scene>')
    open(xml, "w").write(x)
    print("raised", L, "m; left on the yard:", kept, flush=True)


def report(xml, objs, V, K):
    Z = {n: verts(xml, n) for n in objs}
    zr = lambda n: (round(float(Z[n][:, 2].min()), 2), round(float(Z[n][:, 2].max()), 2))
    for n in sorted(objs):
        if n.startswith(("wall_", "win_", "furn_door")) or n in ("ground", "plinth", "floor_raised", "stairs", "columns", "slabs"):
            print(f"  {n:28s} z {zr(n)}   x {Z[n][:, 0].min():6.2f} to {Z[n][:, 0].max():6.2f}")
    print("  furniture lowest point", min(zr(n)[0] for n in objs if n.startswith("furn_")))
    print("  door heads (DOOR_TOP above floor):", V.DOOR_TOP)
    if "plinth" in objs:
        joint(xml, objs, Z)


def joint(xml, objs, Z):
    """the four outer faces at the plinth top: covered just below and just above, nothing overlapping the plinth, and a seam (not a free edge) for seams.py"""
    import seams
    R = [(n, r) for n in objs for r in seams.rectangles(*seams.read_ply(os.path.join(os.path.dirname(xml), "meshes", n + ".ply")))]
    G = seams.Planes([(*r, i) for i, (n, r) in enumerate(R)])
    D = float(Z["plinth"][:, 1].max())
    for face, ax, at, run in (("front", 1, 0.0, 15.0), ("back", 1, D, 15.0), ("west", 0, 0.0, D), ("east", 0, 15.0, D)):
        P = [(n, r) for n, r in R if r[0] == ax and abs(r[1] - at) < 2e-3]
        cover = lambda u, z: any(r[2] - 1e-4 <= u <= r[3] + 1e-4 and r[4] - 1e-4 <= z <= r[5] + 1e-4 for n, r in P)
        us = np.arange(0.005, run, 0.01)
        below = 100 * np.mean([cover(u, L - 0.005) for u in us]); above = 100 * np.mean([cover(u, L + 0.02) for u in us])
        over = sum(max(0, min(r[3], q[3]) - max(r[2], q[2])) * max(0, min(r[5], q[5]) - max(r[4], q[4])) for n, r in P if n == "plinth" for m, q in P if m != "plinth")
        pts = np.array([[u, at, L] if ax == 1 else [at, u, L] for u in us])
        seam = 100 * np.mean((G.around(pts) >= 0).all(1))
        print(f"  {face:5s} face: covered at 0.895 m {below:5.1f} %, at 0.92 m {above:5.1f} %, overlap with plinth {over:.4f} m2, joint seen as seam on {seam:5.1f} % of the run")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    villa, side, var = a[:3]; onepass = len(a) > 3 and a[3] == "1"      # 4th word as in neon_p5p6_lowrows.py
    folder = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--check=")), None)
    no_stairs, check = "--no-stairs" in sys.argv, folder is not None
    out = f"/content/neon_out/p5p6/raw_hollow_{villa}_{side}_{'low_v6_no_stairs' if no_stairs else 'raised09_' + var}.npz"
    if not check and os.path.exists(out):
        sys.exit(print("SKIP existing", out))
    g = load(no_stairs, check, folder)
    rows = ((0.5, 0.8), (1.2, 1.5)) if no_stairs else ((0.5, 0.8), (1.4, 1.7))
    if onepass:
        rows = (rows[0] + rows[1],)
    r = g["run_variant"](villa, side, var, rows_list=rows)
    if check:
        xml, objs, V, K = r
        report(xml, objs, V, K)
        print("  rows", rows, "xml", xml)
        if no_stairs:
            print("  stair in scene:", "stairs" in objs or 'id="stairs"' in open(xml).read())
