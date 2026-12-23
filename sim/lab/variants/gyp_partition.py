# Ant: ground floor inner walls become gypsum stud partitions (two 12.5 mm boards, 10 cm apart, empty), steel studs in g_x_cross1 every 0.5 m.
# With HARD=1 walk.py builds every wall of V.WALLS as hollow block and ignores w["mat"], so the partitions go in as thin-skinned boxes instead.
V.CUSTOM["gyp"] = (2.73, 0.025, 0.0125)          # plasterboard, ITU-R P.2040 at about 3 GHz
gone = [w for w in V.WALLS if w["name"].startswith("g_")]; V.WALLS[:] = [w for w in V.WALLS if w not in gone]
like = next(f for f in V.FURNITURE if f["mat"] == "itu_metal" and f["cls"] == "metal")
def _box(name, w, s0, s1, z0, z1, half=0.05, mat="gyp"):
    p, s = (w["at"] - half, w["at"] + half), (s0, s1); b = (*(s + p if w["axis"] == "x" else p + s), z0, z1)
    V.FURNITURE.append(dict(like, name=name, box=tuple(float(q) for q in b), mat=mat, cls="test"))
for w in gone:
    cuts = [w["a"]] + [q for d in sorted(w["doors"]) for q in d] + [w["b"]]
    for i, (s0, s1) in enumerate(zip(cuts[::2], cuts[1::2])):
        if s1 - s0 > 0.02: _box(f"gyp_{w['name']}_{i}", w, s0, s1, 0.01, 3.4)
    for i, (s0, s1) in enumerate(w["doors"]): _box(f"gyp_{w['name']}_top{i}", w, s0, s1, 2.1, 3.4)
c = next(w for w in gone if w["name"] == "g_x_cross1")
for i, u in enumerate(np.arange(c["a"] + 0.25, c["b"], 0.5)): _box(f"stud_{i}", c, u - 0.025, u + 0.025, 0.02, 3.39, half=0.035, mat="itu_metal")
