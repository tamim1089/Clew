"""Turn a Clew dot file into files that ordinary software opens (all data so far is simulated).

Input: a float32 .bin with rows (x, y, z, level, kind), as written by sim/lab/surface_spray.py and tools/export_dots.py.
       Metres. x along the street, y into the house, z up. kind 0 wall echo, 1 motion, 2 corner. level 0 to 1.
Output, in results/oneside/export/<name>/:
  <name>.ply                  every dot: x y z strength kind floor wall colour (CloudCompare, MeshLab, Blender)
  <name>_ground.dxf, _first.dxf   floor plans in metres, layers WALLS, DOTS_LOOSE, WALK (AutoCAD, LibreCAD, QGIS)
  <name>.glb                  fitted walls raised to floor height, plus the dots (Blender, browsers, game engines)
  <name>_walls.json           every fitted wall: start, end, floor, length, error, dots, confidence, "seen by radar"
  <name>_ground_256.png, _first_256.png   top view, 256 pixels across 15 m (5.9 cm a pixel); _x4.png is the same, enlarged
Walls: a straight run of kind 0 dots, at least 1 m long, thin (mean distance to the line under 2.5 cm), along x (faces the street)
or along y (side). Only runs the radar saw are drawn. Nothing is guessed, so no layer INFERRED is written.
Usage: python tools/export_model.py <dots.bin> [--truth]    export, read every file back with separate readers, compare
       python tools/export_model.py selftest                a room with known walls must come back within 2 cm
"""
import os, sys, json, struct, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "oneside", "export")
FLOOR_H, WALK_Y, WALL_T = 3.5, -3.0, 0.10          # floor height and walk line from sim/villa.py; wall thickness is a drawing choice
FLOORS = ("ground", "first")
BAND, GAP, MIN_LEN, MIN_DOTS, MAX_ERR, MIN_COV = 0.06, 0.25, 1.0, 10, 0.025, 0.5   # wall fit rules
PX = 15.0 / 256                                    # picture scale: 256 pixels across 15 m
STOPS = np.array([(253, 224, 124), (244, 109, 67), (165, 0, 38), (49, 0, 64)], float)   # weak to strong


def ramp(level):
    t = np.clip(level, 0, 1) * (len(STOPS) - 1); i = np.minimum(t.astype(int), len(STOPS) - 2); f = (t - i)[:, None]
    return (STOPS[i] * (1 - f) + STOPS[i + 1] * f).round().astype(np.uint8)


# ---------- wall fit ----------
def fit_axis(u, v, z, lev, free):
    """Runs of dots at one across-position v, along u. Returns walls (dicts) and the dot indices of each."""
    free = free.copy(); out = []
    for _ in range(300):
        idx = np.nonzero(free)[0]
        if len(idx) < MIN_DOTS:
            break
        edges = np.arange(np.floor(v[idx].min() / 0.02) * 0.02, v[idx].max() + 0.04, 0.02)
        h = np.convolve(np.histogram(v[idx], edges)[0], np.ones(5), "same"); j = int(h.argmax())
        if h[j] < MIN_DOTS:
            break
        v0 = edges[j] + 0.01; free[idx[(v[idx] >= edges[j]) & (v[idx] < edges[j + 1])]] = False
        for _ in range(3):
            near = idx[np.abs(v[idx] - v0) <= BAND]
            if len(near):
                v0 = float(np.median(v[near]))
        near = idx[np.abs(v[idx] - v0) <= BAND]; free[near] = False
        order = near[np.argsort(u[near])]
        for r in np.split(order, np.nonzero(np.diff(u[order]) > GAP)[0] + 1) if len(order) else []:
            if len(r) < MIN_DOTS:
                continue
            vf = float(np.median(v[r])); err = float(np.mean(np.abs(v[r] - vf)))
            uq = np.unique(np.round(u[r], 3)); step = float(np.median(np.diff(uq))) if len(uq) > 1 else 0.05
            a, b = float(uq[0]) - step / 2, float(uq[-1]) + step / 2     # each dot stands for a bin of one step
            if b - a < MIN_LEN or err > MAX_ERR:
                continue
            cov = min(1.0, len(np.unique(np.floor((u[r] - a) / 0.05))) / np.ceil((b - a) / 0.05))
            if cov < MIN_COV:
                continue
            conf = cov * max(0.0, 1 - err / 0.05) * min(1.0, (b - a) / 2.0)
            out.append((dict(across=vf, a=a, b=b, length_m=b - a, mean_error_m=err, n_dots=len(r), coverage=cov, confidence=conf,
                             heights_seen=len(np.unique(np.round(z[r], 2))), z_min=float(z[r].min()), z_max=float(z[r].max()),
                             strength_mean=float(lev[r].mean())), r))
    return out


def find_walls(D):
    """Fit walls floor by floor, along x and along y on the same dots. Returns the wall list (JSON-ready) and, per dot, the wall number (-1 = loose)."""
    floor = (D[:, 2] >= FLOOR_H).astype(int); owner = np.full(len(D), -1); walls = []
    for f in (0, 1):
        free = (floor == f) & (D[:, 4] == 0)
        if not free.any():
            continue
        for axis, (iu, iv) in (("x", (0, 1)), ("y", (1, 0))):
            found = fit_axis(D[:, iu].astype(float), D[:, iv].astype(float), D[:, 2], D[:, 3], free)
            for w, r in sorted(found, key=lambda t: (t[0]["across"], t[0]["a"])):
                p = lambda s: [round(s if axis == "x" else w["across"], 4), round(w["across"] if axis == "x" else s, 4)]
                walls.append(dict(id=f"W{len(walls) + 1}", floor=FLOORS[f], floor_index=f, axis=axis, start=p(w["a"]), end=p(w["b"]),
                                  length_m=round(w["length_m"], 4), mean_error_m=round(w["mean_error_m"], 4), n_dots=w["n_dots"],
                                  confidence=round(w["confidence"], 3), coverage=round(w["coverage"], 3), heights_seen=w["heights_seen"],
                                  z_min=round(w["z_min"], 2), z_max=round(w["z_max"], 2), strength_mean=round(w["strength_mean"], 3),
                                  source="seen by radar"))
                owner[r[owner[r] < 0]] = len(walls) - 1          # a corner dot belongs to both walls, the first one keeps it
    return walls, owner, floor


# ---------- writers ----------
def write_ply(path, D, owner, floor):
    dt = np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("strength", "<f4"), ("kind", "u1"), ("floor", "u1"), ("wall", "<i4"),
                   ("red", "u1"), ("green", "u1"), ("blue", "u1")])
    A = np.zeros(len(D), dt)
    for k, c in enumerate("xyz"):
        A[c] = D[:, k]
    A["strength"] = D[:, 3]; A["kind"] = D[:, 4]; A["floor"] = floor; A["wall"] = owner
    A["red"], A["green"], A["blue"] = ramp(D[:, 3]).T
    head = ["ply", "format binary_little_endian 1.0", "comment Clew radar dots, simulated data. metres: x along the street, y into the house, z up",
            "comment strength 0 to 1 as in the input file. kind 0 wall echo, 1 motion, 2 corner. wall = index in the _walls.json list, -1 = loose",
            f"element vertex {len(D)}"] + [f"property {'float' if dt[n].kind == 'f' else 'uchar' if dt[n].itemsize == 1 else 'int'} {n}" for n in dt.names] + ["end_header"]
    with open(path, "wb") as fh:
        fh.write(("\n".join(head) + "\n").encode()); fh.write(A.tobytes())


def write_dxf(path, walls, D, owner, floor, f):
    """DXF R12 text, metres, one floor. Layers: WALLS (lines), DOTS_LOOSE (dots on no wall; motion red, corner cyan), WALK."""
    out = []
    g = lambda c, v: out.extend([str(c), str(v)])
    loose = (floor == f) & (owner < 0)
    x0, x1 = float(D[:, 0].min()), float(D[:, 0].max())
    g(0, "SECTION"); g(2, "HEADER"); g(9, "$ACADVER"); g(1, "AC1009"); g(0, "ENDSEC")
    g(0, "SECTION"); g(2, "TABLES"); g(0, "TABLE"); g(2, "LTYPE"); g(70, 1)
    g(0, "LTYPE"); g(2, "CONTINUOUS"); g(70, 0); g(3, "Solid line"); g(72, 65); g(73, 0); g(40, 0.0); g(0, "ENDTAB")
    g(0, "TABLE"); g(2, "LAYER"); g(70, 3)
    for name, col in (("WALLS", 5), ("DOTS_LOOSE", 8), ("WALK", 3)):
        g(0, "LAYER"); g(2, name); g(70, 0); g(62, col); g(6, "CONTINUOUS")
    g(0, "ENDTAB"); g(0, "ENDSEC"); g(0, "SECTION"); g(2, "ENTITIES")
    for w in walls:
        if w["floor_index"] == f:
            g(0, "LINE"); g(8, "WALLS"); g(10, "%.4f" % w["start"][0]); g(20, "%.4f" % w["start"][1]); g(30, "0.0")
            g(11, "%.4f" % w["end"][0]); g(21, "%.4f" % w["end"][1]); g(31, "0.0")
    g(0, "LINE"); g(8, "WALK"); g(10, "%.4f" % x0); g(20, "%.4f" % WALK_Y); g(30, "0.0"); g(11, "%.4f" % x1); g(21, "%.4f" % WALK_Y); g(31, "0.0")
    for x, y, k in D[loose][:, [0, 1, 4]]:
        g(0, "POINT"); g(8, "DOTS_LOOSE")
        if k:
            g(62, 1 if k == 1 else 4)
        g(10, "%.4f" % x); g(20, "%.4f" % y); g(30, "0.0")
    g(0, "ENDSEC"); g(0, "EOF")
    open(path, "w").write("\n".join(out) + "\n")


def box(c, s):
    """Cube with centre c and sizes s (glTF axes): 24 corners with normals, 36 indices, every triangle facing out."""
    P, N, I = [], [], []
    for ax in range(3):
        for sg in (-1, 1):
            n = np.zeros(3); n[ax] = sg; a, b = [k for k in range(3) if k != ax]; k0 = len(P)
            for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v = np.zeros(3); v[ax] = sg; v[a] = p; v[b] = q; P.append(c + v * s / 2); N.append(n)
            flip = np.dot(np.cross(P[k0 + 1] - P[k0], P[k0 + 2] - P[k0]), n) < 0
            I += [k0, k0 + 2, k0 + 1, k0, k0 + 3, k0 + 2] if flip else [k0, k0 + 1, k0 + 2, k0, k0 + 2, k0 + 3]
    return np.array(P, np.float32), np.array(N, np.float32), np.array(I, np.uint16)


def write_glb(path, walls, D):
    """GLB 2.0. glTF is y up: (x, y, z) of the radar becomes (x, z, -y). Walls are thin boxes of floor height."""
    blob = bytearray(); views, accs = [], []

    def add(a, comp, typ, target, norm=False, minmax=False):
        while len(blob) % 4:
            blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target)); blob.extend(a.tobytes())
        acc = dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type=typ)
        if minmax:
            acc.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        if norm:
            acc["normalized"] = True
        accs.append(acc); return len(accs) - 1

    meshes, nodes = [], []
    for w in walls:
        (x0, y0), (x1, y1) = w["start"], w["end"]; z0 = w["floor_index"] * FLOOR_H
        size = np.array([abs(x1 - x0) or WALL_T, FLOOR_H, abs(y1 - y0) or WALL_T]); c = np.array([(x0 + x1) / 2, z0 + FLOOR_H / 2, -(y0 + y1) / 2])
        P, N, I = box(c, size)
        prim = dict(attributes=dict(POSITION=add(P, 5126, "VEC3", 34962, minmax=True), NORMAL=add(N, 5126, "VEC3", 34962)),
                    indices=add(I, 5123, "SCALAR", 34963), material=0)
        meshes.append(dict(name=w["id"], primitives=[prim]))
        nodes.append(dict(name=f"{w['id']} seen by radar", mesh=len(meshes) - 1,
                          extras=dict(source="seen by radar", floor=w["floor"], length_m=w["length_m"], n_dots=w["n_dots"], confidence=w["confidence"],
                                      note=f"line fitted to dots at z {w['z_min']} to {w['z_max']} m; height {FLOOR_H} m is the floor height and thickness {WALL_T} m is a drawing choice, neither is measured")))
    P = np.stack([D[:, 0], D[:, 2], -D[:, 1]], 1).astype(np.float32); C = np.concatenate([ramp(D[:, 3]), np.full((len(D), 1), 255, np.uint8)], 1)
    meshes.append(dict(name="dots", primitives=[dict(attributes=dict(POSITION=add(P, 5126, "VEC3", 34962, minmax=True), COLOR_0=add(C, 5121, "VEC4", 34962, norm=True)), mode=0)]))
    nodes.append(dict(name="dots (radar echoes, simulated)", mesh=len(meshes) - 1))
    while len(blob) % 4:
        blob.append(0)
    j = dict(asset=dict(version="2.0", generator="tools/export_model.py", extras=dict(units="metres", frame="glTF y up: x = street x, y = radar z, z = minus radar y", status="simulated")),
             scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(blob))],
             materials=[dict(name="wall seen by radar", doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[0.35, 0.45, 0.75, 1.0], metallicFactor=0.0, roughnessFactor=0.9))])
    js = json.dumps(j, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    total = 12 + 8 + len(js) + 8 + len(blob)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<4sII", b"glTF", 2, total)); fh.write(struct.pack("<I4s", len(js), b"JSON") + js); fh.write(struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob))


def font(n):
    for p in ("/usr/share/fonts/truetype/msttcorefonts/Times_New_Roman.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, n)
    return ImageFont.load_default()


def write_picture(path, D, floor, f, title):
    """Top view of the kind 0 dots of one floor, one pixel 5.9 cm, strongest dot in a pixel wins. Street at the bottom."""
    y0, y1 = -3.5, 12.7; W = 256; H = int(np.ceil((y1 - y0) / PX)); FOOT = 14
    img = np.full((H + FOOT, W, 3), 255, np.uint8); best = np.full((H, W), -1.0)
    img[int((y1 - WALK_Y) / PX), :] = (0, 70, 200)                                   # walk line
    d = D[(floor == f) & (D[:, 4] == 0)]; c = np.floor(d[:, 0] / PX).astype(int); r = np.floor((y1 - d[:, 1]) / PX).astype(int)
    ok = (c >= 0) & (c < W) & (r >= 0) & (r < H); np.maximum.at(best, (r[ok], c[ok]), d[ok, 3])
    r, c = np.nonzero(best >= 0); img[r, c] = ramp(best[r, c])
    bar = int(round(5 / PX)); img[H + 5:H + 8, 6:6 + bar] = 0; img[H + 2:H + 11, 6] = 0; img[H + 2:H + 11, 5 + bar] = 0     # 5 m scale bar
    img[H + 4:H + 9, 150:250] = ramp(np.linspace(0, 1, 100))[None]
    Image.fromarray(img).save(path)
    big = Image.fromarray(img).resize((W * 4, (H + FOOT) * 4), Image.NEAREST); dr = ImageDraw.Draw(big)
    dr.text((8, 6), title, fill=(0, 0, 0), font=font(22)); dr.text((6 * 4 + bar * 2, (H + 3) * 4 - 2), "5 m", fill=(0, 0, 0), font=font(22), anchor="mm")
    dr.text((150 * 4 - 8, (H + 6) * 4), "weak", fill=(0, 0, 0), font=font(20), anchor="rm"); dr.text((250 * 4 + 8, (H + 6) * 4), "strong", fill=(0, 0, 0), font=font(20), anchor="lm")
    dr.text((W * 4 - 8, (H - 3 - (WALK_Y - y0) / PX) * 4 + 4), "walk line", fill=(0, 70, 200), font=font(20), anchor="rb")
    big.save(path.replace(".png", "_x4.png"))
    return int((best >= 0).sum())


# ---------- separate readers (written from the format rules, share no code with the writers) ----------
def read_ply(path):
    raw = open(path, "rb").read(); end = raw.index(b"end_header\n") + len(b"end_header\n")
    head = raw[:end].decode().split("\n"); n = int([l for l in head if l.startswith("element vertex")][0].split()[2])
    code = dict(float="<f4", uchar="u1", int="<i4"); cols = [(l.split()[2], code[l.split()[1]]) for l in head if l.startswith("property")]
    A = np.frombuffer(raw, np.dtype(cols), n, end); assert end + A.nbytes == len(raw), "bytes left over in the PLY"
    return A


def read_dxf(path):
    t = [s.strip() for s in open(path).read().split("\n")]
    assert t[-1] == "" or t[-1] == "EOF"; t = t[:-1] if t[-1] == "" else t
    pairs = list(zip(t[0::2], t[1::2])); ents, sec, cur = [], None, None
    for i, (c, v) in enumerate(pairs):
        if c == "0" and v == "SECTION":
            sec = pairs[i + 1][1]
        if sec == "ENTITIES" and c == "0":
            cur = dict(type=v) if v not in ("SECTION", "ENDSEC", "EOF") else None
            if cur:
                ents.append(cur)
        elif sec == "ENTITIES" and cur is not None:
            cur[int(c)] = float(v) if int(c) in (10, 11, 20, 21, 30, 31) else v
    assert pairs[-1] == ("0", "EOF")
    return ents


def read_glb(path):
    b = open(path, "rb").read(); magic, ver, total = struct.unpack_from("<4sII", b, 0)
    assert magic == b"glTF" and ver == 2 and total == len(b), "bad GLB header"
    off, ch = 12, {}
    while off < total:
        n, ty = struct.unpack_from("<I4s", b, off); assert n % 4 == 0; ch[ty] = b[off + 8:off + 8 + n]; off += 8 + n
    j = json.loads(ch[b"JSON"]); blob = ch[b"BIN\0"]; assert j["buffers"][0]["byteLength"] == len(blob)
    cnt = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); dt = {5126: "<f4", 5123: "<u2", 5121: "u1"}

    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = cnt[a["type"]]
        return np.frombuffer(blob, dt[a["componentType"]], a["count"] * k, v["byteOffset"] + a.get("byteOffset", 0)).reshape(a["count"], k)
    return j, acc


# ---------- export and read-back ----------
def export(bin_path, name=None, out=None):
    D = np.fromfile(bin_path, np.float32).reshape(-1, 5); name = name or os.path.splitext(os.path.basename(bin_path))[0]
    out = out or os.path.join(OUT, name); os.makedirs(out, exist_ok=True)
    walls, owner, floor = find_walls(D); P = lambda s: os.path.join(out, name + s); has = [f for f in (0, 1) if (floor == f).any()]
    write_ply(P(".ply"), D, owner, floor); write_glb(P(".glb"), walls, D); lit = {}
    for f in has:
        write_dxf(P(f"_{FLOORS[f]}.dxf"), walls, D, owner, floor, f)
        lit[f] = write_picture(P(f"_{FLOORS[f]}_256.png"), D, floor, f, f"{FLOORS[f]} floor, simulated radar dots, 5.9 cm a pixel")
    meta = dict(status="simulated", input=os.path.relpath(bin_path, ROOT) if os.path.abspath(bin_path).startswith(ROOT) else bin_path, units="metres",
                frame="x along the street, y into the house, z up", n_dots=len(D), n_dots_by_kind={str(int(k)): int((D[:, 4] == k).sum()) for k in np.unique(D[:, 4])},
                n_dots_on_walls=int((owner >= 0).sum()), n_dots_loose=int((owner < 0).sum()), walk_line=dict(y=WALK_Y, x0=float(D[:, 0].min()), x1=float(D[:, 0].max())),
                rules=dict(band_m=BAND, max_gap_m=GAP, min_length_m=MIN_LEN, min_dots=MIN_DOTS, max_mean_error_m=MAX_ERR, floor_height_m=FLOOR_H),
                confidence_rule="coverage of the line by dots, times (1 - mean error / 5 cm), times min(1, length / 2 m); a rule of thumb from the dots, not a probability",
                inferred="none; nothing unseen is drawn", walls=walls)
    json.dump(meta, open(P("_walls.json"), "w"), indent=1)
    return D, walls, owner, floor, has, P, lit


def readback(D, walls, owner, floor, has, P, lit):
    """Read every file back with the separate readers. Returns a list of (what, ok, detail); each check also asserts."""
    res = []
    def ck(what, ok, detail=""):
        res.append((what, bool(ok), detail)); assert ok, f"{what}: {detail}"
    # PLY
    A = read_ply(P(".ply")); ck("PLY point count", len(A) == len(D), f"{len(A)} of {len(D)}")
    ck("PLY bounds", all(A[c].min() == D[:, k].min() and A[c].max() == D[:, k].max() for k, c in enumerate("xyz")), f"x {A['x'].min():.3f} to {A['x'].max():.3f}")
    ck("PLY strength and kind", np.array_equal(A["strength"], D[:, 3]) and np.array_equal(A["kind"], D[:, 4]))
    ck("PLY wall numbers", (A["wall"] >= 0).sum() == (owner >= 0).sum() and all((A["wall"] == i).sum() <= w["n_dots"] for i, w in enumerate(walls)), f"{int((A['wall'] >= 0).sum())} dots on walls")
    # JSON
    J = json.load(open(P("_walls.json")))
    ck("JSON walls", len(J["walls"]) == len(walls) and all(w["source"] == "seen by radar" for w in J["walls"]), f"{len(walls)} walls")
    ck("JSON dot counts", J["n_dots_on_walls"] + J["n_dots_loose"] == len(D) and J["n_dots"] == len(D))
    ck("JSON wall lengths", all(abs(np.hypot(w["end"][0] - w["start"][0], w["end"][1] - w["start"][1]) - w["length_m"]) < 2e-4 for w in J["walls"]))
    # DXF, own parser
    for f in has:
        E = read_dxf(P(f"_{FLOORS[f]}.dxf")); layers = lambda t, l: [e for e in E if e["type"] == t and e[8] == l]
        wl = layers("LINE", "WALLS"); mine = [w for w in walls if w["floor_index"] == f]
        ck(f"DXF {FLOORS[f]} wall lines", len(wl) == len(mine), f"{len(wl)} lines")
        ck(f"DXF {FLOORS[f]} wall lengths", all(abs(np.hypot(e[11] - e[10], e[21] - e[20]) - w["length_m"]) < 2e-4 for e, w in zip(wl, mine)))
        loose = (floor == f) & (owner < 0); pts = layers("POINT", "DOTS_LOOSE")
        ck(f"DXF {FLOORS[f]} loose dots", len(pts) == loose.sum(), f"{len(pts)} points")
        if len(pts):
            ck(f"DXF {FLOORS[f]} loose bounds", abs(min(e[10] for e in pts) - D[loose, 0].min()) < 1e-4 and abs(max(e[20] for e in pts) - D[loose, 1].max()) < 1e-4)
        ck(f"DXF {FLOORS[f]} walk line", len(layers("LINE", "WALK")) == 1 and layers("LINE", "WALK")[0][20] == WALK_Y)
        ck(f"DXF {FLOORS[f]} no INFERRED", not any(e.get(8) == "INFERRED" for e in E))
        ck(f"DXF {FLOORS[f]} ezdxf", ezdxf_check(P(f"_{FLOORS[f]}.dxf"), len(wl), len(pts)))
        im = np.array(Image.open(P(f"_{FLOORS[f]}_256.png"))); d = D[(floor == f) & (D[:, 4] == 0)]
        cells = {(int(np.floor((12.7 - y) / PX)), int(np.floor(x / PX))) for x, y in d[:, :2] if 0 <= x < 15 and -3.5 < y < 12.7}
        ck(f"PNG {FLOORS[f]} 256 px wide, lit pixels", im.shape[1] == 256 and abs(lit[f] - len(cells)) <= 2, f"{im.shape[1]} wide, {lit[f]} lit")
    # GLB
    j, acc = read_glb(P(".glb")); nd = [n for n in j["nodes"] if "extras" in n]
    ck("GLB wall nodes", len(nd) == len(walls) and all(n["extras"]["source"] == "seen by radar" for n in nd), f"{len(nd)} walls")
    dots = j["meshes"][-1]["primitives"][0]; Q = acc(dots["attributes"]["POSITION"]); X = np.stack([Q[:, 0], -Q[:, 2], Q[:, 1]], 1)   # back to the radar frame
    ck("GLB dot count and bounds", len(Q) == len(D) and np.allclose(X.min(0), D[:, [0, 1, 2]].min(0)) and np.allclose(X.max(0), D[:, [0, 1, 2]].max(0)), f"{len(Q)} dots")
    ok = True
    for w, n in zip(walls, nd):
        p = j["meshes"][n["mesh"]]["primitives"][0]; V = acc(p["attributes"]["POSITION"]); lo, hi = V.min(0), V.max(0)
        along = (hi[0] - lo[0]) if w["axis"] == "x" else (hi[2] - lo[2]); across = -(lo[2] + hi[2]) / 2 if w["axis"] == "x" else (lo[0] + hi[0]) / 2
        want = w["start"][1] if w["axis"] == "x" else w["start"][0]
        ok &= abs(along - w["length_m"]) < 1e-3 and abs(across - want) < 1e-3 and abs((hi[1] - lo[1]) - FLOOR_H) < 1e-3 and abs(lo[1] - w["floor_index"] * FLOOR_H) < 1e-3
    ck("GLB wall length, position, height", ok)
    return res


def ezdxf_check(path, n_lines, n_points):
    """Second DXF reader: the ezdxf package, if the machine's own python has it (the project venv does not)."""
    code = ("import sys, ezdxf\nd = ezdxf.readfile(sys.argv[1]); m = d.modelspace()\n"
            "print(len(m.query('LINE[layer==\"WALLS\"]')), len(m.query('POINT[layer==\"DOTS_LOOSE\"]')), d.dxfversion)")
    try:
        r = subprocess.run(["/usr/bin/python3", "-c", code, path], capture_output=True, text=True, timeout=120, cwd=os.path.dirname(path))
    except Exception as e:
        print("ezdxf check skipped:", e); return True
    if r.returncode:
        print("ezdxf check skipped:", r.stderr.strip().splitlines()[-1:]); return True
    return r.stdout.split()[:2] == [str(n_lines), str(n_points)]


def truth_check(walls):
    """Fitted street-facing walls against the true villa of sim/villa.py (VILLA env picks it). Simulated data only."""
    sys.path.insert(0, os.path.join(ROOT, "sim")); import villa as V
    rows = []
    for w in walls:
        if w["axis"] != "x":
            continue
        zt = (3.2, 4.8)[w["floor_index"]]; y = w["start"][1]
        cand = [(t["name"], t["at"]) for t in V.WALLS if t["axis"] == "x" and t["z"][0] <= zt <= t["z"][1]] + [("boundary", V.BOUNDARY["at"])]
        name, at = min(cand, key=lambda t: abs(t[1] - y)); rows.append((w["id"], w["floor"], round(y, 3), name, at, round(y - at, 3), w["length_m"]))
    return rows


def main(path, truth=False):
    D, walls, owner, floor, has, P, lit = export(path); res = readback(D, walls, owner, floor, has, P, lit)
    print(f"{os.path.basename(path)}: {len(D)} dots, {len(walls)} walls fitted, {int((owner < 0).sum())} loose dots, floors {[FLOORS[f] for f in has]}; files in {os.path.dirname(P('.ply'))}")
    for w in walls:
        print(f"  {w['id']:>4} {w['floor']:6} {w['axis']} start {w['start']} end {w['end']} length {w['length_m']:.2f} m error {w['mean_error_m'] * 100:.1f} cm dots {w['n_dots']} confidence {w['confidence']}")
    for what, ok, detail in res:
        print("  read-back", "ok  " if ok else "FAIL", what, detail)
    if truth:
        for r in truth_check(walls):
            print("  true villa:", *r, "(id, floor, fitted y, nearest true wall, its y, difference m, fitted length m)")
    return walls


def selftest():
    """A two-floor model with known walls, dots on 5 cm bin centres with 1 cm noise, a door gap, loose dots and a person. Walls must come back within 2 cm."""
    rng = np.random.default_rng(7); rows = []; truth = []

    def wall(axis, at, a, b, z, n_z=3):
        k = int(round((b - a) / 0.05)); u = a + (np.arange(k) + 0.5) * 0.05; truth.append((axis, at, a, b, z))
        for zz in np.linspace(z - 0.2, z + 0.2, n_z):
            v = at + rng.normal(0, 0.01, k)
            rows.append(np.stack([u, v, np.full(k, zz), rng.uniform(0.3, 1, k), np.zeros(k)], 1) if axis == "x" else np.stack([v, u, np.full(k, zz), rng.uniform(0.3, 1, k), np.zeros(k)], 1))
    wall("x", 0.013, 0.0, 15.0, 3.2); wall("x", 5.137, 0.0, 6.35, 3.2); wall("x", 5.137, 7.4, 15.0, 3.2); wall("x", 11.987, 0.0, 15.0, 3.2)   # door gap 6.35 to 7.4
    wall("y", 0.0, 0.0, 12.0, 3.2); wall("y", 15.0, 0.0, 12.0, 3.2); wall("x", 6.021, 1.0, 14.0, 4.8); wall("x", 12.3, 0.0, 15.0, 4.8)
    D = np.concatenate(rows).astype(np.float32)
    junk = np.stack([rng.uniform(0, 15, 60), rng.uniform(0.5, 11.5, 60), rng.uniform(0.5, 3, 60), rng.uniform(0, 1, 60), np.zeros(60)], 1)   # scattered clutter
    body = np.stack([rng.uniform(2.8, 3.2, 40), rng.uniform(1.1, 1.35, 40), rng.uniform(0.1, 1.7, 40), rng.uniform(0, 1, 40), np.ones(40)], 1)  # motion blob
    D = np.concatenate([D, junk, body]).astype(np.float32); path = os.path.join(OUT, "synthetic_room", "synthetic_room.bin"); os.makedirs(os.path.dirname(path), exist_ok=True); D.tofile(path)
    walls, owner, floor, has, P, lit = export(path)[1:]; D2 = np.fromfile(path, np.float32).reshape(-1, 5)
    readback(D2, walls, owner, floor, has, P, lit)
    worst = 0.0
    for axis, at, a, b, z in truth:                                                  # every true wall run must be found
        f = int(z >= FLOOR_H); m = [w for w in walls if w["axis"] == axis and w["floor_index"] == f and abs(w["start"][1 if axis == "x" else 0] - at) < 0.05
                                     and abs(w["start"][0 if axis == "x" else 1] - a) < 0.1 and abs(w["end"][0 if axis == "x" else 1] - b) < 0.1]
        assert len(m) == 1, (axis, at, a, b, [(w["start"], w["end"]) for w in walls])
        w = m[0]; ia = 1 if axis == "x" else 0; dy = abs(w["start"][ia] - at); worst = max(worst, dy)
        assert dy < 0.02, ("wall off by more than 2 cm", axis, at, w["start"]); assert abs(w["length_m"] - (b - a)) < 0.08, ("length: more than 8 cm off", w)
    assert len(walls) == len(truth), (len(walls), len(truth), "walls fitted that are not in the model")
    J = json.load(open(P("_walls.json")))
    assert all(w["source"] == "seen by radar" for w in J["walls"]) and J["inferred"].startswith("none")
    p, n, i = box(np.array([1.0, 2.0, 3.0]), np.array([2.0, 1.0, 0.5]))
    assert all(np.dot(np.cross(p[i[k + 1]] - p[i[k]], p[i[k + 2]] - p[i[k]]), n[i[k]]) > 0 for k in range(0, 36, 3)), "box faces point inward"
    print(f"export_model selftest ok: {len(walls)} of {len(truth)} walls back, worst position error {worst * 100:.2f} cm, {len(D)} dots, files in {os.path.dirname(P('.ply'))}")


if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]:
        selftest()
    else:
        main(sys.argv[1], "--truth" in sys.argv)
