"""One complete smoothness test of all edges, through walk_hollow.run_window with every repair on, H and H_hollow together. Run it again after every change of the simulator.
For each kind of edge that occurs in the villas: jump of the total field at the shadow edge and at the mirror edge, share of the free field, 5 tones 1.6 to 4.8 GHz, V and H, straight on and slanted, plain and damp blocks. A row passes at 0.05 or less at every tone. Simulated.
Usage: python edge_all.py list | python edge_all.py run <part> <parts> <plain|damp> <out.json> | python edge_all.py table <json ...>.  EDGE_TONES=0 leaves H as walk.py has it."""
import os, sys, json; os.environ.update(VILLA="G501", HARD="1", SIDE="back", ELEMENT="iso", HOLLOW="1", FAST="1"); sys.path[:0] = ["sim", "sim/lab"]; import numpy as np
KINDS_FILE = "results/oneside/around/profile/edge_kinds.json"
if sys.argv[1] == "table":
    R = {}
    for f in sys.argv[2:]:
        for r in json.load(open(f)):
            for w in ("H", "hollow"):
                for e in ("shadow", "mirror"):
                    if r[w][e]: R.setdefault((r["name"], e, w), []).append(r[w][e])
    names = list(dict.fromkeys(k[0] for k in R)); bad = 0; print(f"{'edge':58s} {'at':7s} |  H middle largest | hollow middle largest |")
    for n in names:
        for e in ("shadow", "mirror"):
            v = [np.array(R.get((n, e, w), [[np.nan]])).ravel() for w in ("H", "hollow")]
            if np.isnan(v[0]).all(): continue
            ok = all(np.nanmax(x) <= .05 for x in v); bad += not ok; print(f"{n:58s} {e:7s} | {np.median(v[0]):8.3f} {v[0].max():7.3f} | {np.median(v[1]):12.3f} {v[1].max():7.3f} | {'pass' if ok else 'FAILS'}")
    print(f"{bad} rows fail of {sum(1 for k in R if k[2] == 'H')}"); sys.exit()
import walk_hollow as K, villa as V, seams
if sys.argv[1] == "list":                                        # which sheets and which neighbours in one plane occur
    xml, objs = K.build("A_bnd"); sig = {}; P = []; free = set(); pair = set()
    for n, o in objs.items(): k = (o["mat"], o["t"], o["eps"] is not None and o["axis"] is not None, o.get("grp") if o["mat"] == "hollow_block" else None, o["eps"]); i = sig.setdefault(k, len(sig)); P += [(*r, i) for r in seams.rectangles(*seams.read_ply(os.path.dirname(xml) + f"/meshes/{n}.ply"))]
    L = list(sig); G = seams.Planes(P)
    for ax, (at, T) in G.ax.items():
        for x, y, m in T:
            for A, B, d in ((m[:-1], m[1:], 0), (m[:, :-1], m[:, 1:], 1)):
                level = ax != 2 and d == 1
                for a, b in set(zip(A.ravel().tolist(), B.ravel().tolist())):
                    if a != b: (free.add((max(a, b), level, ax == 2)) if min(a, b) < 0 else pair.add((min(a, b), max(a, b), level, ax == 2)))
    json.dump(dict(sheets=L, free=sorted(free), pair=sorted(pair)), open(KINDS_FILE, "w")); print(len(L), "sheets,", len(free), "free rims,", len(pair), "pairs"); [print(" ", q) for q in L]; print("pairs:", *(f"{L[a][0]} {L[a][1]} {L[a][3] or ''} + {L[b][0]} {L[b][1]} {L[b][3] or ''}{' level' if l else ''}{' flat' if f else ''};" for a, b, l, f in sorted(pair))); sys.exit()
part, parts, wet, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
if os.environ.get("HR_FILE"): import importlib.util as _u; _q = _u.spec_from_file_location("hollow_rims", os.environ["HR_FILE"]); _m = _u.module_from_spec(_q); sys.modules["hollow_rims"] = _m; _q.loader.exec_module(_m)      # test of another version of hollow_rims.py
import hollow as Q, hollow_rims as X; from e3_scene import write_ply, box_quads
os.environ["VILLA"] = "EDGE" + wet
if wet == "plain": V.HARD_INFO["damp_db"] = 0.; V.HB_SIG.update({g: V.hb_sigma(K.FC) for g in V.HB_SIG})
X.CORNERS[0] = os.environ.get("RIM_CORNERS", "1") == "1"; X.switch(K, True); X.switch_H(K, os.environ.get("EDGE_TONES", "1") == "1"); K.PANEL_W = 99; K.COUPLING_RESIDUAL_DB = -300; OUT = f"{os.environ.get('TMPDIR', '/tmp')}/edge_all_{os.getpid()}"; os.makedirs(OUT + "/meshes"); lam = Q.C0 / K.FC; tones = [0, 100, 200, 300, 400]; kf = 2 * np.pi * K.FREQS[tones] / Q.C0
J = json.load(open(KINDS_FILE)); L = J["sheets"]; nm = lambda q: f"{q[0].replace('itu_', '')} {q[1] * 100:g} cm" + (f" {q[3]}" if q[3] else ""); C = np.array([7.5, 0, 0.])
def rect(ax, u, v, at=0.): o = [i for i in range(3) if i != ax]; r = []; [r.append(tuple(float(x) for x in np.eye(3)[ax] * at + np.eye(3)[o[0]] * a + np.eye(3)[o[1]] * b)) for a, b in ((u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1]))]; return r
def ob(q, axis): return dict(mat=q[0], t=q[1], eps=q[4] if q[2] else None, axis=axis if q[2] else None, grp=q[3])
cases = []; far = 7.
def add(name, objs, T, edge, rim, src=("shadow", "mirror"), depth=1, normal=None): cases.append(dict(name=name, objs=objs, T=np.array(T, float), edge=np.array(edge, float), rim=np.array(rim, float), src=src, depth=depth, normal=normal))
def two(a, b, level, flat):
    """Own sheet a on one side of the edge, b or nothing on the other. Plane y = 0 at x 7.5 m; flat = plane z = 0 (slabs, table tops)"""
    kind = " level edge" if level else " flat sheet" if flat else ""; name = nm(L[a]) + (f" beside {nm(L[b])}" if b is not None else ", free rim") + kind; w = 1.2 if b is not None and not (L[b][0] == L[a][0]) else far
    for s in (0., 3.):
        if flat: q = [(rect(2, (7.5, 7.5 + far), (0, 12)), a)] + ([(rect(2, (.5, 7.5), (0, 12)), b)] if b is not None else []); T = (9.7, 6 - s, -5.); e, r, n = (7.5, 6, 0), (0, 1, 0), 2
        elif level: q = [(rect(1, (.5, 14.5), (0, far)), a)] + ([(rect(1, (.5, 14.5), (-far, 0)), b)] if b is not None else []); T = (7.5 + s, -5., 2.2); e, r, n = (7.5, 0, 0), (1, 0, 0), 1
        else: q = [(rect(1, (7.5, 7.5 + far), (-20, 20)), a)] + ([(rect(1, (.5, 7.5), (-20, 20)), b)] if b is not None else []); T = (9.7, -5., s); e, r, n = (7.5, 0, 0), (0, 0, 1), 1
        add(name + ("|slanted" if s else ""), [(f"s{i}", [z], ob(L[k], "z" if flat else "x")) for i, (z, k) in enumerate(q)], T, e, r, normal=n)
seen = set()
for a, l, f in J["free"]:
    k = (tuple(L[a][:2]), L[a][3], l, f)
    if k not in seen: seen.add(k); two(a, None, l, f)
for a, b, l, f in J["pair"]:
    k = (tuple(L[a][:2]), L[a][3], tuple(L[b][:2]), L[b][3], l, f)
    if k not in seen: seen.add(k); two(a, b, l, f)
board = next((q for q in L if q[0] == "door_wood"), ["door_wood", .02, False, None, None]); metal = ["itu_metal", .002, False, None, None]; out_, in_ = (next(q for q in L if q[3] == g) for g in ("out", "in"))
for s in (0., 3.):
    t = "|slanted" if s else ""
    for q in (board, metal):
        o = [("box", box_quads(6.9, 7.5, 0, .6, -20, 20), ob(q, None))]; add(f"box corner {nm(q)}, corner in front" + t, o, (9.7, -5, s), (7.5, 0, 0), (0, 0, 1), ("mirror",), 3, 1); add(f"box corner {nm(q)}, corner at the side" + t, o, (9.7, -5, s), (6.9, 0, 0), (0, 0, 1), ("shadow",), 3, 1)
    add("inner wall ends on outer wall (T)" + t, [("o", [rect(1, (.5, 14.5), (-20, 20))], ob(out_, "x")), ("i", [rect(0, (0, 7), (-20, 20), 7.5)], ob(in_, "y"))], (9.7, -5, s), (7.5, 0, 0), (0, 0, 1), ("shadow",), 3, 1)
    add("corner of two outer walls (L), from outside" + t, [("o", [rect(1, (.5, 7.5), (-20, 20))], ob(out_, "x")), ("i", [rect(0, (0, 7), (-20, 20), 7.5)], ob(out_, "y"))], (9.7, -5, s), (7.5, 0, 0), (0, 0, 1), ("mirror",), 3, 1)
    add("corner of two outer walls (L), corner at the side" + t, [("o", [rect(1, (6.5, 14.5), (-20, 20))], ob(out_, "x")), ("i", [rect(0, (0, 7), (-20, 20), 6.5)], ob(out_, "y"))], (9.7, -5, s), (6.5, 0, 0), (0, 0, 1), ("shadow",), 3, 1)
for s in (0., 3.): add("shut door as built (box 4 cm, 2 cm gap) in 10 cm wall" + ("|slanted" if s else ""), [("w", [rect(1, (.5, 6.3), (-20, 20)), rect(1, (7.5, 14.5), (-20, 20))], ob(in_, "x")), ("d", box_quads(6.32, 7.48, -.02, .02, -20, 20), ob(board, None))], (9.7, -5, s), (7.5, 0, 0), (0, 0, 1), ("shadow", "mirror"), 3, 1)
def sees(a, b, quads):
    for q in quads:
        q = np.array(q); n = int(np.ptp(q, 0).argmin()); da, db = a[n] - q[0, n], b[n] - q[0, n]
        if da * db < 0: p = a + (b - a) * da / (da - db); lo, hi = q.min(0) - 1e-9, q.max(0) + 1e-9; o = [i for i in range(3) if i != n]; hit = (p[o] >= lo[o]).all() and (p[o] <= hi[o]).all()
        else: hit = False
        if hit: return False
    return True
res = []; e = .003
for i, c in enumerate(cases):
    if i % parts != part or not any(q in c["name"] for q in os.environ.get("ONLY", "").split(",")): continue
    c["objs"] = c["objs"] + [("dummy", [rect(1, (.5, .6), (0, .1), 300.)], ob(in_, "x"))]      # hollow.py wants at least one block wall in the scene; this one is 300 m away
    objs = {n: o for n, q, o in c["objs"]}; [write_ply(f"{OUT}/meshes/{n}.ply", q) for n, q, o in c["objs"]]
    open(f"{OUT}/s{i}.xml", "w").write('<scene version="2.1.0">\n<bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>\n' + "".join(f'<shape type="ply" id="{n}"><string name="filename" value="meshes/{n}.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>\n' for n in objs) + "</scene>"); seams._scene.clear(); Q._S.clear()
    T, E, r = c["T"], c["edge"], c["rim"]; mir = T.copy(); mir[c["normal"]] = 2 * E[c["normal"]] - T[c["normal"]]; R, S = [], []
    for k in c["src"]: s = T if k == "shadow" else mir; along = (T - E) @ r; Q0 = E + r * along * 6 / (6 + 5); u = (Q0 - s) / np.linalg.norm(Q0 - s); side = np.cross(u, r); side /= np.linalg.norm(side); far_ = Q0 + u * 6; R += [far_ - e * side, far_ + e * side]; S += [s, s]
    quads = [q for _, z, _ in c["objs"] for q in z]
    for pol in "VH":
        K.POL = pol; H, _ = K.run_window(f"{OUT}/s{i}.xml", objs, [(*T, "p")], [(*x, "p") for x in R], c["depth"], 1000000); o = dict(name=c["name"].split("|")[0], slanted="|" in c["name"], pol=pol, wet=wet)
        for w, h in (("H", H), ("hollow", K.H_HOLLOW)):
            h = np.array(h).reshape(len(R), -1)[:, tones].astype(complex); d = np.array([np.linalg.norm(s - x) for s, x in zip(S, R)]); u = h * np.exp(1j * kf[None] * d[:, None]) * 4 * np.pi * d[:, None] / lam; o[w] = dict(shadow=None, mirror=None)
            for j, k in enumerate(c["src"]):
                if k == "shadow":
                    for z in (2 * j, 2 * j + 1): u[z] += (1 if pol == "V" else -1) * sees(T, R[z], quads)
                o[w][k] = [round(float(x), 4) for x in abs(u[2 * j + 1] - u[2 * j])]
        res.append(o)
    print(i, c["name"], *(f"{w} {k} {max(res[-1][w][k]):.3f}" for w in ("H", "hollow") for k in c["src"]), flush=True); json.dump(res, open(out, "w"))
