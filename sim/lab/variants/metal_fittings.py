# Ant: metal things the villas lack: 20 wall plates, 6 pipes (2 cm), cables beside inner doors (6 mm), 5 cm frames round facade windows, steel kitchen fronts. Fixed seed.
g = np.random.default_rng(712); inner = [w for w in V.WALLS if w.get("grp") == "in"]
def _box(name, w, s0, s1, p0, p1, z0, z1):
    s, p = (s0, s1), (w["at"] + p0, w["at"] + p1); b = (*(s + p if w["axis"] == "x" else p + s), z0, z1)
    V.FURNITURE.append(dict(name=name, box=tuple(float(q) for q in b), mat="itu_metal", cls="test"))
for f in V.FURNITURE:
    if f["cls"] == "kitchen": f["mat"] = "itu_metal"
for i in range(26):
    w = inner[int(g.integers(len(inner)))]; s = g.uniform(w["a"] + 0.2, w["b"] - 0.3); side = 1 if g.random() < 0.5 else -1; f = side * (w["t"] / 2 + 0.01); z = w["z"][0]
    if i < 20: _box(f"plate_{i}", w, s, s + 0.12, min(f, f + side * 0.02), max(f, f + side * 0.02), z + 1.2, z + 1.35)
    else: _box(f"pipe_{i}", w, s, s + 0.02, min(f, f + side * 0.02), max(f, f + side * 0.02), z + 0.3, z + 1.3)
for w in inner:
    for k, (a, b) in enumerate(w["doors"]):
        f = w["t"] / 2 + 0.005; _box(f"cable_{w['name']}_{k}", w, b + 0.05, b + 0.056, f, f + 0.006, w["z"][0] + 1.2, w["z"][0] + 2.2)
front = next(w for w in V.WALLS if w["name"] == "facade")
for k, (a, b, z0, z1, _) in enumerate(front["windows"]):
    for j, (s0, s1, c0, c1) in enumerate(((a, b, z0, z0 + .05), (a, b, z1 - .05, z1), (a, a + .05, z0 + .05, z1 - .05), (b - .05, b, z0 + .05, z1 - .05))): _box(f"frame_{k}_{j}", front, s0, s1, -0.02, 0.02, c0, c1)
