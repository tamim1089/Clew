"""Beaver: the low-row batch (neon_p5p6_lowrows.py) again with the villa floor h metres above the yard. SIMULATION, for the card.

Why: every scan so far puts the indoor floor level with the yard (walk_hollow.py: one ground plane under the house), but UAE
ground floors are often raised. Here the house geometry stays exactly as it is (floor at 0, so every edge and joint correction
is unchanged); only the yard ground moves down to -h, a concrete floor slab covers the footprint at 0, a concrete plinth wall
closes it, outside objects move down with the yard, and the antennas are h lower, so they keep their height above the yard.

Run on the card:       python things_plinth.py G502 west v4_people 0.9
Check meshes (laptop): python things_plinth.py G502 west v4_people 0.9 --meshes-only <scratch dir>     (no ray tracing)
Writes raw_hollow_<villa>_<side>_plinthA_<variant>.npz (rows 0.5/0.8 m above the yard) and ..._plinthB_... (rows 1.2/1.5 m),
never the flat-floor files. Score with: things_score.py images G502 --tag plinthA  (then score, then plinthB)."""
import importlib, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
villa, side, variant, H = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
meshes_only = len(sys.argv) > 6 and sys.argv[5] == "--meshes-only"
assert 0.0 < H <= 1.5
import e3_scene
import neon_p5p6_lowrows as batch


def add_plinth(K, xml, objs):
    V, d = K.V, os.path.dirname(xml)
    mesh = lambda name: os.path.join(d, "meshes", name + ".ply")
    D = next(w["at"] for w in V.WALLS if w["name"] == "back"); W, g = 15.0, 25.0
    ring = [(-g, W + g, -g, 0), (-g, W + g, D, 12 + g), (-g, 0, 0, D), (W, W + g, 0, D)]
    e3_scene.write_ply(mesh("ground"), [[(a, c, -H), (b, c, -H), (b, e, -H), (a, e, -H)] for a, b, c, e in ring])
    e3_scene.write_ply(mesh("floor_slab"), [[(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)]])
    e3_scene.write_ply(mesh("plinth"), [[(*p, -H), (*q, -H), (*q, 0), (*p, 0)] for p, q in
                                        (((0, 0), (W, 0)), ((W, 0), (W, D)), ((W, D), (0, D)), ((0, D), (0, 0)))])
    for f in V.FURNITURE:                                      # things that stand in the yard go down with it
        x0, x1, y0, y1, z0, z1 = f["box"]
        if x1 <= 0 or x0 >= W or y1 <= 0 or y0 >= D:
            e3_scene.write_ply(mesh("furn_" + f["name"]), e3_scene.box_quads(x0, x1, y0, y1, z0 - H, z1 - H))
    # both 1 m thick so nothing passes into the hollow under the floor: a real raised floor sits on compacted fill
    objs["floor_slab"] = dict(mat=V.CONCRETE, t=1.0, eps=5.24, axis=None, grp=None)
    objs["plinth"] = dict(mat=V.CONCRETE, t=1.0, eps=5.24, axis=None, grp=None)
    s = open(xml).read()
    new = "".join(f'<shape type="ply" id="{n}"><string name="filename" value="meshes/{n}.ply"/>'
                  f'<boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>\n' for n in ("floor_slab", "plinth"))
    open(xml, "w").write(s.replace("</scene>", new + "</scene>"))


_reload = importlib.reload


def reload(m):
    m2 = _reload(m)
    if m2.__name__ == "walk_hollow":
        build0 = m2.build
        if meshes_only:
            m2.DATA = sys.argv[6]

        def build(case):
            xml, objs = build0(case)
            add_plinth(m2, xml, objs)
            if meshes_only:
                for n in sorted(objs):
                    raw = open(os.path.join(os.path.dirname(xml), "meshes", n + ".ply"), "rb").read()
                    head, body = raw.split(b"end_header\n", 1)
                    nv = int(next(l.split()[-1] for l in head.decode().split("\n") if l.startswith("element vertex")))
                    z = np.frombuffer(body[:12 * nv], "<f4")[2::3]
                    if n in ("ground", "floor_slab", "plinth", "slabs", "stairs") or n.startswith(("furn_bed", "furn_sofa", "live_", "wall_")):
                        print(f"  {n:28s} z {z.min():6.2f} to {z.max():6.2f}")
                print(f"MESHES OK {len(objs)} objects in {os.path.dirname(xml)}")
                sys.exit(0)
            return xml, objs

        m2.build = build
    return m2


importlib.reload = reload
save0 = np.savez_compressed


def save(path, **kw):
    z_yard = kw["tx"][:, 2] + H
    for tag, mask in (("plinthA", z_yard < 1.0), ("plinthB", z_yard >= 1.0)):
        part = {k: (v[mask] if k in ("H_hollow", "tx", "rx") else v) for k, v in kw.items()}
        out = path.replace("_low_", f"_{tag}_")
        assert out != path
        save0(out, floor_h=H, **part)
        print(f"saved {out}: {mask.sum()} pairs", flush=True)


np.savez_compressed = save
rows = ((0.5 - H, 0.8 - H), (1.2 - H, 1.5 - H))
batch.run_variant(villa, side, variant, rows_list=rows)
