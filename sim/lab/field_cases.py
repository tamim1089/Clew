"""Separate solver: a two-dimensional full field calculation (fdtd2.c, 3 mm cells) against our tracer with all repairs, both without their direct wave. Simulated.
Both are brought to the same form: field of a line source, 1/sqrt(path). Tracer: times 4 pi f / c (point source, 1 / path), then each arrival times the root of its path (right for reflections and for edges at a right angle to the third axis). Full field: divided by the source spectrum and by its own free field at 1 m.
Same material numbers (those of 3.2 GHz, constant conductivity), no loss slope of the block, sheets of the tracer at the front face of the real body.
LIMIT, written before the first run: in every 0.5 m of depth where the full field echo is above -30 dB under the plain 20 cm wall echo, the levels (mean over 9 receivers) agree within 3 dB. Plain wall: within 1 dB, as a check of the method.
field <case> | trace | table"""
import os, sys, json, time, ctypes, re; os.environ.update(VILLA="G501", HARD="1", HOLLOW="0", FAST="1", ELEMENT="iso"); sys.path[:0] = ["sim", "sim/lab"]; 
if os.environ.get("HR_FILE"): import importlib.util as _u; _q = _u.spec_from_file_location("hollow_rims", os.environ["HR_FILE"]); _m = _u.module_from_spec(_q); sys.modules["hollow_rims"] = _m; _q.loader.exec_module(_m)      # test of another version of hollow_rims.py
import numpy as np, walk_hollow as K, villa as V
if "1" in (os.environ.get("EDGE_TAB"), os.environ.get("DOOR_TAB")): import edge_tab
C = 299792458.; F = K.FREQS; S = os.environ["TMPDIR"]; e_b, s_b = V.HB_EPS * V.EPSF.get("out", 1.), V.HB_SIG["out"]; e_i, s_i = V.HB_EPS * V.EPSF.get("in", 1.), V.HB_SIG["in"]; e_d, s_d, t_d = V.CUSTOM["door_wood"]; e_g, s_g = 15., .035 * 3.2 ** 1.63
TAG = os.environ.get('TAG', ''); D = 1.8; RX = np.linspace(.1, .9, 9)      # antennas at depth -1.8 m, receivers beside the sender (above it in the corner case)
BL, IN, WD, GR = (e_b, s_b), (e_i, s_i), (e_d, s_d), (e_g, s_g); big = 9.
# bodies: (material, a0, a1, y0, y1), a along the wall (or up), y into the house. sheets: (material name, thickness, eps, group, axis, place, from, to)
bo = lambda x0, x1, y0, y1: [(WD, x0, x1, y0, y0 + t_d), (WD, x0, x1, y1 - t_d, y1), (WD, x0, x0 + t_d, y0, y1), (WD, x1 - t_d, x1, y0, y1)]
B, P = ("hollow_block", .2, e_b, "out"), ("hollow_block", .1, e_i, "in")
CASES = {"plain wall": (0, 0., [(BL, -big, big, 0, .2)], [(*B, "y", 0, -30, 30)]),
 "window opening 1.2 m, sender in front of it": (0, -.3, [(BL, -big, -.6, 0, .2), (BL, .6, big, 0, .2)], [(*B, "y", 0, -30, -.6), (*B, "y", 0, .6, 30)]),
 "window opening 1.2 m, sender beside it": (0, 1.2, [(BL, -big, -.6, 0, .2), (BL, .6, big, 0, .2)], [(*B, "y", 0, -30, -.6), (*B, "y", 0, .6, 30)]),
 "10 cm wall, end beside the sender": (0, .2, [(IN, -big, 0, 0, .1)], [(*P, "y", 0, -30, 0)]),
 "10 cm wall seen end on": (0, .3, [(IN, -.05, .05, 0, 1.5)], [(*P, "x", 0, 0, 1.5)]),
 "wooden box 0.6 m": (0, .5, bo(-.3, .3, 0, .6), [("door_wood", t_d, None, None, a, p, q, r) for a, p, q, r in (("y", 0, -.3, .3), ("y", .6, -.3, .3), ("x", -.3, 0, .6), ("x", .3, 0, .6))]),
 "20 cm wall, end 0.3 m beside the sender": (0, .3, [(BL, -big, 0, 0, .2)], [(*B, "y", 0, -30, 0)]),
 "wood 2 cm, end 0.2 m beside the sender": (0, .2, [(WD, -big, 0, 0, t_d)], [("door_wood", t_d, None, None, "y", 0, -30, 0)]),
 "two wood sheets, one corner": (0, .2, [(WD, -big, 0, 0, t_d), (WD, -t_d, 0, 0, big)], [("door_wood", t_d, None, None, "y", 0, -30, 0), ("door_wood", t_d, None, None, "x", 0, 0, 30)]),
 "plain wall, field across": (1, 2., [(BL, -big, big, 0, .2)], [(*B, "y", 0, -30, 30)]),
 "wall and ground corner": (1, 2., [(BL, 0, big, 0, .2), (GR, -big, 0, -big, big)], [(*B, "y", 0, 0, 30), ("itu_medium_dry_ground", 1., None, None, "x", 0, -30, 30)])}
ME = (1., 200.); w_ = lambda ax: ("door_wood", t_d, None, None, ax, 0, *((-30, 0) if ax == "y" else (0, 30))); m_ = lambda ax: ("itu_metal", .002, None, None, *w_(ax)[4:])
for t_, md, a_ in (("", 0, .2), (", field across", 1, .2), (", 1 m aside", 0, 1.), (", field across, 1 m aside", 1, 1.)):
    CASES["metal corner" + t_] = (md, a_, [(ME, -big, 0, 0, .012), (ME, -.012, 0, 0, big)], [m_("y"), m_("x")])
    if t_: CASES["two wood sheets, one corner" + t_] = (md, a_, [(WD, -big, 0, 0, t_d), (WD, -t_d, 0, 0, big)], [w_("y"), w_("x")]); CASES["wood 2 cm, end beside the sender" + t_] = (md, a_, [(WD, -big, 0, 0, t_d)], [w_("y")])
for a_ in (.6, 1.): CASES[f"20 cm wall, end {a_} m beside the sender"] = (0, a_, [(BL, -big, 0, 0, .2)], [(*B, "y", 0, -30, 0)])
for md, t_ in ((0, ""), (1, ", field across")):                      # cases the edge repair was not made on (2026-12-22 12:41)
    for a_ in (.5, 1.4): CASES[f"unseen wood 2 cm end, {a_} m{t_}"] = (md, a_, [(WD, -big, 0, 0, t_d)], [w_("y")])
    CASES[f"unseen wood 4 cm (small as wood 2 cm) end, 0.5 m{t_}"] = (md, .5, [(WD, -big, 0, 0, .04)], [("door_wood", .04, None, None, "y", 0, -30, 0)])
    CASES[f"unseen 10 cm wall end, 0.6 m{t_}"] = (md, .6, [(IN, -big, 0, 0, .1)], [(*P, "y", 0, -30, 0)])
    CASES[f"unseen wood, one corner, 0.5 m{t_}"] = (md, .5, [(WD, -big, 0, 0, t_d), (WD, -t_d, 0, 0, big)], [w_("y"), w_("x")])
    CASES[f"unseen metal corner, 0.5 m{t_}"] = (md, .5, [(ME, -big, 0, 0, .012), (ME, -.012, 0, 0, big)], [m_("y"), m_("x")])
for md, t_ in ((0, ""), (1, ", field across")):                      # a door leaf as villa_hard.py builds it: closed box, two 2 cm skins 4 cm apart; in the full field 4 cm of solid wood
    for a_ in (.5, 1.): CASES[f"door leaf (wood 2 cm skins) end, {a_} m{t_}"] = (md, a_, [(WD, -big, 0, 0, .04)], [w_("y"), ("door_wood", t_d, None, None, "y", .04, -30, 0), ("door_wood", t_d, None, None, "x", 0, 0, .04)])
# Doorway as villa_hard.py builds it: 10 cm wall, opening 0.94 m, leaf 0.90 m wide and 4 cm thick in the middle of the wall, 2 cm gap on each side. In the tracer the wall is one sheet and the leaf a closed box 2 cm to each side of it
WL = [(IN, -big, -.47, 0, .1), (IN, .47, big, 0, .1)]; LF = [(WD, -.45, .45, .03, .07)]; wl = [(*P, "y", 0, -30, -.47), (*P, "y", 0, .47, 30)]; dw = ("door_wood", t_d, None, None)
lf = [(*dw, "y", -.02, -.45, .45), (*dw, "y", .02, -.45, .45), (*dw, "x", -.45, -.02, .02), (*dw, "x", .45, -.02, .02)]
for md, t_ in ((0, ""), (1, ", field across")):
    for a_, u_ in ((0., "in front"), (1.47, "1 m beside")):
        CASES[f"doorway shut, {u_}{t_}"] = (md, a_, WL + LF, wl + lf); CASES[f"doorway open, {u_}{t_}"] = (md, a_, WL, wl)
        CASES[f"doorway with the leaf standing open, {u_}{t_}"] = (md, a_, WL + [(WD, -.47, -.43, .1, 1.)], wl + [(*dw, "x", -.47, .05, .95), (*dw, "x", -.43, .05, .95), (*dw, "y", .05, -.47, -.43), (*dw, "y", .95, -.47, -.43)])
    CASES[f"doorway none, plain 10 cm wall{t_}"] = (md, 1.47, [(IN, -big, big, 0, .1)], [(*P, "y", 0, -30, 30)])
for md, t_ in ((0, ""), (1, ", field across")):
    for a_ in (-1.2, .35, 2.2): CASES[f"door leaf (wood 2 cm skins) end, angle test {a_} m{t_}"] = (md, a_, [(WD, -big, 0, 0, .04)], [w_("y"), (*dw, "y", .04, -30, 0), (*dw, "x", 0, 0, .04)])
for md, t_ in ((0, ""), (1, ", field across")): CASES[f"door leaf (wood 2 cm skins) without end, sender -1.2 m{t_}"] = (md, -1.2, [(WD, -big, big, 0, .04)], [(*dw, "y", 0, -30, 30), (*dw, "y", .04, -30, 30)])
# Second test (cases and prediction in the log of 2026-12-22 before the first run): other widths, places and distances. (width of the opening, distance of the antennas, place of the sender)
SECOND = ((.74, 1.8, .10), (.74, 1.8, .97), (1.24, 2.6, 1.22), (1.24, 2.6, 2.42))
for md, t_ in ((0, ""), (1, ", field across")):
    for wd_, ds_, a_ in SECOND:
        h_ = wd_ / 2; W2 = [(IN, -big, -h_, 0, .1), (IN, h_, big, 0, .1)]; w2 = [(*P, "y", 0, -30, -h_), (*P, "y", 0, h_, 30)]; l_ = h_ - .02; lf2 = [(*dw, "y", -.02, -l_, l_), (*dw, "y", .02, -l_, l_), (*dw, "x", -l_, -.02, .02), (*dw, "x", l_, -.02, .02)]
        for k_, b_, q_ in (("shut", W2 + [(WD, -l_, l_, .03, .07)], w2 + lf2), ("open", W2, w2), ("none", [(IN, -big, big, 0, .1)], [(*P, "y", 0, -30, 30)])): CASES[f"second doorway {k_} {wd_} m, antennas at {ds_} m, sender {a_} m{t_}"] = (md, a_, b_, q_)
dist = lambda n: float(re.search(r"antennas at ([\d.]+) m", n).group(1)) if "antennas at" in n else D
def field(name):
    """The case and the empty domain; returns field per receiver and tone, direct wave taken out, in units of the free field at 1 m times 1/sqrt(path)"""
    mode, a0, bodies, _ = CASES[name]; h = float(os.environ.get('CELL', '.003')); dt = .95 * h / C / 2 ** .5; A0, A1 = (-.4, 3.8) if "ground" in name else (a0 - 2.4, a0 + 3.2); Y0, Y1 = -dist(name) - .4, 2.8; small = "one corner" in name or "metal" in name or "wood 2" in name; A0, A1, Y1 = (min(a0 - 1.6 - (a0 > .5) * .5, -.7), a0 + 1.6, 1.) if small else (A0, A1, Y1); A0, A1, Y1 = (min(a0, -.65) - 1.2, a0 + 1.9, 1.5) if 'doorway' in name else (A0, A1, Y1); np_ = 20; nx, ny = round((A1 - A0) / h), round((Y1 - Y0) / h); eps, sig = np.ones((nx, ny), np.float32), np.zeros((nx, ny), np.float32); T = 42e-9 if 'second' in name else 30e-9 if 'test 2.2' in name else 22e-9 if small else 34e-9 if "plain" not in name else 26e-9
    a, y = A0 + np.arange(nx) * h, Y0 + np.arange(ny) * h
    for (e, s), p, q, r, t in bodies: i, j = (a >= p - h / 2) & (a < q - h / 2), (y >= r - h / 2) & (y < t - h / 2); eps[np.ix_(i, j)] = e; sig[np.ix_(i, j)] = s
    L = ctypes.CDLL("sim/lab/fdtd2.so"); nt = int(T / dt); t = np.arange(nt) * dt; src = (np.exp(-((t - 1.2e-9) / .22e-9) ** 2) * np.cos(2 * np.pi * 3.2e9 * (t - 1.2e-9))).astype(np.float32); ix = lambda v, o: int(round((v - o) / h)); rx = np.array([ix(a0 + u, A0) for u in RX], np.int32); ry = np.full(len(RX), ix(-dist(name), Y0), np.int32); f = lambda q: q.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); g = lambda q: q.ctypes.data_as(ctypes.POINTER(ctypes.c_int)); got = []
    free = f"{S}/free_{mode}_{h}_{nt}.npy"                             # direct wave: the same line of antennas in an empty 2.2 m domain, once per kind of field; after 12 ns nothing is left of it
    def go(e, s_, i0, j0, irx, irz, n_): rec = np.zeros((len(RX), n_), np.float32); L.run(mode, *e.shape, n_, ctypes.c_double(h), ctypes.c_double(dt), f(e), f(s_), np_, i0, j0, f(src), len(RX), g(irx), g(irz), f(rec)); return rec
    if not os.path.exists(free): m_ = round(2.2 / h); one_ = np.ones((m_, m_), np.float32); n1 = min(nt, int(12e-9 / dt)); q = np.zeros((len(RX), nt), np.float32); q[:, :n1] = go(one_, 0 * one_, 200, m_ // 2, (rx - ix(a0, A0) + 200).astype(np.int32), np.full(len(RX), m_ // 2, np.int32), n1); np.save(free, q)
    t0 = time.time(); got = [go(eps, sig, ix(a0, A0), ix(-dist(name), Y0), rx, ry, nt), np.load(free)]
    late = np.abs(got[0] - got[1])[:, -200:].max() / np.abs(got[0] - got[1]).max(); W = np.exp(-2j * np.pi * np.outer(F, t)); X = (got[0] - got[1]) @ W.T; X0 = got[1] @ W.T; from scipy.special import hankel2
    k = 2 * np.pi * F / C; one = X0[4] / hankel2(0, k * RX[4]) * np.sqrt(2 / (np.pi * k)) * np.exp(1j * np.pi / 4)            # free field = one * exp(-jks) / sqrt(s)
    np.save(f"{S}/fld_{name.replace(' ', '_')}{os.environ.get('CTAG', '')}.npy", X / one); print(f"{name}: cells {nx * ny / 1e6:.1f} million, steps {nt}, left at the end {20 * np.log10(late):.0f} dB, {time.time() - t0:.0f} s", flush=True)
def trace():
    import seams; from e3_scene import write_ply; K.PANEL_W = 99; K.COUPLING_RESIDUAL_DB = -300; K.BLOCK_SLOPE = 0.; K.TX_PER_TRACE = 0; K.YAW_DEG = 0.; n = int(os.environ.get("RAYS", "1000000"))
    for c, (name, (mode, a0, _, sheets)) in enumerate(CASES.items()):
        if not any(q in name for q in os.environ.get("ONLY", "").split(",")): continue
        d = f"{S}/fc_{os.getpid()}_{c}"; os.makedirs(d + "/meshes"); objs = {}; quads = {}; G = 30.
        for i, (m, t, e, g, ax, at, p, q) in enumerate(sheets):              # plan view: a = x, third axis = z; corner: a = z, third axis = x
            if mode == 0: z = [(p, at, -G), (q, at, -G), (q, at, G), (p, at, G)] if ax == "y" else [(at, p, -G), (at, q, -G), (at, q, G), (at, p, G)]; n_ = "x" if ax == "y" else "y"
            else: z = [(-G, at, p), (G, at, p), (G, at, q), (-G, at, q)] if ax == "y" else [(-G, p, at), (G, p, at), (G, q, at), (-G, q, at)]; n_ = "x" if ax == "y" else "z"
            k = f"s{i}" if e else m + "_furn_door" if "door" in name else m; quads.setdefault(k, []).append([tuple(map(float, v)) for v in z]); write_ply(f"{d}/meshes/{k}.ply", quads[k]); objs[k] = dict(mat=m, t=t, eps=e, axis=n_ if e else None, grp=g)
        write_ply(f"{d}/meshes/dummy.ply", [[(300., 300., 0.), (300.1, 300., 0.), (300.1, 300., .1), (300., 300., .1)]]); objs["dummy"] = dict(mat="hollow_block", t=.1, eps=e_i, axis="x", grp="in")      # slab_delay wants one block wall; this one is 300 m away
        open(d + "/s.xml", "w").write('<scene version="2.1.0">\n<bsdf type="itu-radio-material" id="ph"><string name="type" value="wood"/><float name="thickness" value="0.03"/></bsdf>\n' + "".join(f'<shape type="ply" id="{k}"><string name="filename" value="meshes/{k}.ply"/><boolean name="face_normals" value="true"/><ref id="ph" name="bsdf"/></shape>\n' for k in objs) + "</scene>")
        q = lambda a: (a, -dist(name), 0., "p") if mode == 0 else (0., -dist(name), a, "p"); sb = K.up if hasattr(K, "up") else None
        H = np.array(K.run_split(d + "/s.xml", objs, [q(a0)], [q(a0 + u) for u in RX], 8, n)[0]).reshape(len(RX), len(F)); np.save(f"{S}/trc_{name.replace(" ", "_")}{TAG}.npy", H * 4 * np.pi * F / C); print(name, "traced, level", sys.modules['hollow_rims'].COUNT.get('both'), sys.modules['hollow_rims'].COUNT.get('wedge'), sys.modules['edge_tab'].COUNT if 'edge_tab' in sys.modules else '', round(float(20 * np.log10(np.abs(H).max() + 1e-15))), flush=True)
def table():
    w = np.hanning(len(F)); R = np.arange(.3, 5.2, .01); Z = np.exp(2j * np.pi * np.outer(R, F) * 2 / C) / w.sum(); d = R - D; res = {}
    for c, name in enumerate(CASES):
        try: f = (np.load(f"{S}/fld_{name.replace(' ', '_')}{os.environ.get('CTAG', '')}.npy") * w) @ Z.T; t = (np.load(f"{S}/trc_{name.replace(' ', '_')}{TAG}.npy") * w) @ Z.T * np.sqrt(2 * R)
        except FileNotFoundError: continue
        if name.startswith("plain"): ref = np.sqrt((np.abs(f[:, np.abs(d) < .3]).max(1) ** 2).mean()); m = np.abs(d) < .15; g = np.vdot(t[:, m], f[:, m]); g /= abs(g)
        l = lambda q, a, b: 20 * np.log10(np.sqrt((np.abs(q[:, (d >= a) & (d < b)]) ** 2).mean()) / ref + 1e-9); print(f"\n{name}\n   depth m      full field  tracer  rest (dB under the plain wall peak)")
        for a in np.arange(-1, 3, .5): L_ = [l(q, a, a + .5) for q in (f, t, f - g * t)]; bad = L_[0] > -30 and abs(L_[0] - L_[1]) > (1 if "plain" in name else 3); extra = L_[1] > -30 and L_[0] < L_[1] - 3; print(f"   {a:4.1f} to {a + .5:4.1f}   {L_[0]:6.1f}   {L_[1]:6.1f}   {L_[2]:6.1f}  {'FAIL' if bad or extra else 'pass' if max(L_[:2]) > -30 else '-'}"); res.setdefault(name, []).append([round(float(x), 1) for x in L_])
    json.dump(res, open(sys.argv[2], "w")) if len(sys.argv) > 2 else None
if sys.argv[1] == "field": [field(n) for i, n in enumerate(CASES) if len(sys.argv) < 3 or str(i) in sys.argv[2:]]
elif sys.argv[1] == "trace": trace()
elif sys.argv[1] == "table": table()
