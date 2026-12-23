# Fox: the wall g_x_cross2 becomes 20 cm solid concrete (boxes, because HARD=1 makes every V.WALLS entry hollow block); doorways and leaves stay
w = next(w for w in V.WALLS if w["name"] == "g_x_cross2"); V.WALLS.remove(w)
like = next(f for f in V.FURNITURE if f["mat"] == "itu_metal" and f["cls"] == "metal")
def box(name, s0, s1, z0, z1): V.FURNITURE.append(dict(like, name=name, cls="test", mat="itu_concrete", box=(float(s0), float(s1), float(w["at"] - 0.1), float(w["at"] + 0.1), z0, z1)))
cuts = [w["a"]] + [q for d in sorted(w["doors"]) for q in d] + [w["b"]]
for i, (s0, s1) in enumerate(zip(cuts[::2], cuts[1::2])):
    if s1 - s0 > 0.02: box(f"conc_{i}", s0, s1, 0.01, 3.4)
for i, (s0, s1) in enumerate(w["doors"]): box(f"conc_top{i}", s0, s1, 2.1, 3.4)
