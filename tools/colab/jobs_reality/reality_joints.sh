mkdir -p /content/rd; cd /content/rd; rm -f *.py
cat > s_fix.py <<'EOF_RD'
"""Repair for sionna.rt 2.2.1, FieldCalculator._diffraction_compute_s_s_prime. For a path with fewer touches than the largest depth the library
walks one step too far, to the first empty touch slot, where image_method.py has left the edge point: the distance becomes edge, last touch, back to the
edge, target. Edge echoes that touch something after the edge come out about 6 dB too weak. Here the walk stops at the last real touch. S_FIX=0 = the library's own way. Simulated scans before 2026-12-22 10:12 have edge echoes of wrong strength.
Test: sim/lab/s_check.py. Import after the mitsuba variant is set."""
import os
import drjit as dr, mitsuba as mi
from sionna.rt.constants import InteractionType
from sionna.rt.path_solvers.field_calculator import FieldCalculator as C

CHECK = []                                                     # S_CHECK=1: library's s and s', repaired s and s', touches, has an edge


@dr.syntax
def right(self, paths, src, tgt):
    n = paths.buffer_size; s = dr.zeros(mi.Float, n); sp = dr.zeros(mi.Float, n)
    active = dr.full(mi.Bool, True, n); after = dr.full(mi.Bool, False, n); prev = dr.copy(src); depth = dr.full(mi.UInt, 1, n); last = paths.max_depth
    while dr.hint(active, mode=self.loop_mode):
        kind = paths.get_interaction_type(depth, active)
        active &= kind != InteractionType.NONE                 # missing in the library: an empty slot is not a touch
        v = paths.get_vertex(depth, active); step = dr.norm(v - prev)
        s[after & active] += step
        sp[~after & active] += step
        after |= active & (kind == InteractionType.DIFFRACTION)
        prev = dr.select(active, v, prev)
        depth += 1
        active &= depth <= last
    end = dr.norm(tgt - prev)
    s[after] += end
    sp[~after] += end
    return s, sp


def pick(self, paths, src, tgt):
    if os.environ.get("S_CHECK") == "1":
        import numpy as np
        k = np.array(paths._interaction_types).reshape(paths.buffer_size, -1); CHECK.append([np.array(q) for q in (*C._s_library(self, paths, src, tgt), *right(self, paths, src, tgt))] + [(k != 0).sum(1), (k == 8).any(1)])
    return (right if os.environ.get("S_FIX", "1") == "1" else C._s_library)(self, paths, src, tgt)


if not hasattr(C, "_s_library"): C._s_library = C._diffraction_compute_s_s_prime; C._diffraction_compute_s_s_prime = pick
EOF_RD
cat > edge_mix.py <<'EOF_RD'
"""Sionna RT 2.2.1, edge echo of a free rim of a thin sheet: which edge term gets the sheet's reflection R and passage T.
The library multiplies d1 and d4 by R of the lit face and d2 and d3 by -1. Right at both light edges for an opaque sheet, wrong between them for the field along the rim, and the jump at the shadow edge is 1 instead of 1 - T.
EDGE_MIX=1: metal textbook, d1 + d2 + R (d3 + d4), opaque sheet. EDGE_MIX=2: thin slab, (1 - T)(d1 + d2) + R (d3 + d4), T and R from the library's own slab formula, both polarisations.
Only free rims (both faces belong to one flat sheet) change; box corners keep the formula of edge_fix.py. OFF by default. Found 2026-12-22 10:14 (sim/lab/edge_terms.py), checked with sim/lab/edge_smooth.py. Import after the mitsuba variant is set."""
import inspect, os, textwrap
import sionna.rt.radio_materials.radio_material as _m
import edge_fix                                                # first, so that form 0 is the library with the right mirror sign
SWAP = (("d14 = d1 - d4", "d14 = dr.select(rim, d4, d1 + d4); d12 = dr.select(rim, d1 + d2, mi.Complex2f(0.))"), ("d23 = d2 - d3", "d23 = dr.select(rim, d3, d2 + d3)"),
        ("wide_exterior = exterior_angle > dr.pi + phi_prime", "rim = dr.dot(n0_local, nn_local) < -0.999; wide_exterior = (exterior_angle > dr.pi + phi_prime) & ~rim\n    t_te_0, t_tm_0 = itu_coefficients_single_layer_slab(dr.abs(dr.dot(ki_local, n0_local)), eta, self._d, wavelength)[2:]\n    back_ = jones_matrix_rotator(ki_local, e_i_s_0_hat, phi_hat_prime); one_ = PASS\n    s_real = back_ @ mi.Matrix2f(1. - one_ * t_te_0.real, 0, 0, 1. - one_ * t_tm_0.real) @ w_0_in; s_imag = back_ @ mi.Matrix2f(-one_ * t_te_0.imag, 0, 0, -one_ * t_tm_0.imag) @ w_0_in"),
        ("real = r_0_real_d14 + r_n_real_d23", "real = r_0_real_d14 + r_n_real_d23 - (s_real * d12.real - s_imag * d12.imag)"), ("imag = r_0_imag_d14 + r_n_imag_d23", "imag = r_0_imag_d14 + r_n_imag_d23 - (s_imag * d12.real + s_real * d12.imag)"))


def switch(mode):
    C = _m.RadioMaterial; mode = int(mode)
    if not hasattr(C, "_mixed"):
        t = inspect.getsource(_m).split("\n"); a = next(i for i, l in enumerate(t) if l.startswith("    def _diffraction_matrix(")); b = next(i for i in range(a + 2, len(t)) if t[i].startswith(("    def ", "    @"))); s = textwrap.dedent("\n".join(t[a:b]))
        for q, r in SWAP: assert s.count(q) == 1, "Sionna's edge formula changed: run sim/lab/edge_terms.py again"; s = s.replace(q, r)
        C._mixed = {0: C._diffraction_matrix}
        for k in (1, 2): exec(compile(s.replace("PASS", f"{k - 1}."), "edge_mix", "exec"), _m.__dict__); C._mixed[k] = _m.__dict__.pop("_diffraction_matrix")
    C._diffraction_matrix = C._mixed[mode]


if os.environ.get("EDGE_MIX", "0") != "0": switch(os.environ["EDGE_MIX"])
EOF_RD
cat > joints.py <<'EOF_RD'
"""Where two different sheets meet in one plane (pane or shut door in a wall): one rim path with (T_b - T_a)(d1 + d2) + (R_a - R_b)(d3 + d4), inside the library's edge formula, at the true angle, both polarisations. Replaces the factor (R_a - R_b) / R_a of seams.py for these places; everything else in seams.py stays.
Adding both rims is wrong on the lit side (sim/lab/joint_check.py, 2D moment method). a is the stronger reflector; if the path came from the rim of b, the signs are turned so that the result is the same.
The neighbour is looked up per path (Planes of seams.py) and handed to the formula in si.dp_dv, which the library does not use: eps, sigma / (2 pi f eps0), thickness (minus = own sheet is the weaker one, 0 = air).
OFF by default: JOINTS=1 or switch(1). Needs EDGE_MIX=2. Import after edge_mix, s_fix, seam_rays."""
import inspect, os, textwrap, numpy as np
import drjit as dr, mitsuba as mi, edge_mix, seams
import sionna.rt.radio_materials.radio_material as _m, sionna.rt.path_solvers.field_calculator as _f, sionna.rt.path_solvers.path_solver as _p
ON = [False]; _S = {}; COUNT = dict(edge=0, joint=0, weak=0); C, FC = _m.RadioMaterial, _f.FieldCalculator


def table(sc):
    """Planes, sheet number per object id, material per sheet, R straight on: straight from the scene"""
    val = lambda v: round(float(np.asarray(v.numpy() if hasattr(v, "numpy") else v).ravel()[0]), 7); f = val(sc.frequency); P, sheets, own = [], {}, {}
    for o in sc.objects.values():
        m = o.radio_material; own[int(o.object_id)] = n = sheets.setdefault((val(m.relative_permittivity), val(m.conductivity), val(m.thickness)), len(sheets)); q = o.mi_mesh; v = np.array(q.vertex_positions_buffer()).reshape(-1, 3).astype(float); P += [(*r, n) for r in seams.rectangles(v, np.array(q.faces_buffer()).reshape(-1, 3))]
    return seams.Planes(P), own, np.array(list(sheets)), np.array([seams.reflection(*q, f) for q in sheets]), 2 * np.pi * f * 8.8541878128e-12


def neighbours(paths):
    G, own, mat, R, w = _S["table"]; n, D = paths.buffer_size, paths.depth_dim_size; kind = np.array(paths._interaction_types).reshape(n, D); i, d = np.nonzero(kind == 8); out = np.zeros((n, 3), np.float32)
    if len(i):
        p = np.stack([np.array(v).reshape(n, D)[i, d] for v in (paths.vertices_x, paths.vertices_y, paths.vertices_z)], 1).astype(float); ids = np.array(paths._shapes).reshape(n, D)[i, d]; u, back = np.unique(ids, return_inverse=True); s = np.array([own.get(int(x), -1) for x in u])[back]; q = G.around(p); j = np.flatnonzero((q[:, 0] >= 0) & (q == s[:, None]).any(1))
        if len(j):
            z = R[q[j]]; o = R[s[j]]; b = q[j][np.arange(len(j)), np.abs(z - o[:, None]).argmax(1)]; weak = np.abs(o) < np.abs(R[b]); out[i[j]] = np.stack([mat[b, 0], mat[b, 1] / w, mat[b, 2] * np.where(weak, -1, 1)], 1); COUNT["joint"] += len(j); COUNT["weak"] += int(weak.sum())
        COUNT["edge"] += len(i)
    return mi.Vector3f(out.T)


def install():
    if _S.get("done"): return
    _S["done"] = True; t = inspect.getsource(_m).split("\n"); a = next(i for i, l in enumerate(t) if l.startswith("    def _diffraction_matrix(")); b = next(i for i in range(a + 2, len(t)) if t[i].startswith(("    def ", "    @"))); s = textwrap.dedent("\n".join(t[a:b]))
    more = [(q, r.replace("PASS", "1.")) for q, r in edge_mix.SWAP] + [("r_tm_n *= reduction", """r_tm_n *= reduction
    free_ = dr.dot(n0_local, nn_local) < -0.999; nb = si.dp_dv; has_ = free_ & (nb.z != 0.); eta_b = mi.Complex2f(dr.select(has_, nb.x, 1.), dr.select(has_, -nb.y, 0.))
    rb_te, rb_tm, tb_te, tb_tm = itu_coefficients_single_layer_slab(dr.abs(dr.dot(ki_local, n0_local)), eta_b, dr.select(has_, dr.abs(nb.z), 0.), wavelength)
    rb_te = dr.select(has_, rb_te, mi.Complex2f(0.)); rb_tm = dr.select(has_, rb_tm, mi.Complex2f(0.)); tb_te = dr.select(has_, tb_te, mi.Complex2f(1.)); tb_tm = dr.select(has_, tb_tm, mi.Complex2f(1.))
    lit_ = dr.dot(ki_local, n0_local) * dr.dot(ko_local, n0_local) < 0.; sg_s = dr.select(has_ & (nb.z < 0.) & lit_, -1., 1.); sg_r = dr.select(has_ & (nb.z < 0.) & ~lit_, -1., 1.)
    r_te_0 = (r_te_0 - rb_te) * sg_r; r_tm_0 = (r_tm_0 - rb_tm) * sg_r; r_te_n = (r_te_n - rb_te) * sg_r; r_tm_n = (r_tm_n - rb_tm) * sg_r""")]
    for q, r in more: assert s.count(q) == 1, f"edge formula changed: {q}"; s = s.replace(q, r)
    for q, r in (("1. - one_ * t_te_0.real", "sg_s * (tb_te.real - t_te_0.real)"), ("1. - one_ * t_tm_0.real", "sg_s * (tb_tm.real - t_tm_0.real)"), ("-one_ * t_te_0.imag", "sg_s * (tb_te.imag - t_te_0.imag)"), ("-one_ * t_tm_0.imag", "sg_s * (tb_tm.imag - t_tm_0.imag)")): assert s.count(q) == 1, q; s = s.replace(q, r)
    exec(compile(s, "joints", "exec"), _m.__dict__); C._joined = _m.__dict__.pop("_diffraction_matrix"); C._mixed_before = C._diffraction_matrix
    src = textwrap.dedent(inspect.getsource(getattr(FC, _S["name"]))); q = "si.dn_dv = si.to_local(wedges.nn)"; assert src.count(q) == 1
    pad = " " * (len([l for l in src.split("\n") if q in l][0]) - len([l for l in src.split("\n") if q in l][0].lstrip())); exec(compile(src.replace(q, q + "\n" + pad + "si.dp_dv = JOINT_[0]"), "joints_f", "exec"), _f.__dict__); return


def _name():
    return next(n for n, f in vars(FC).items() if inspect.isfunction(f) and "si.dn_dv = si.to_local(wedges.nn)" in inspect.getsource(f))


def switch(on):
    on = bool(on)
    if on and not _S.get("done"):
        _S["name"] = _name(); _S["plain"] = getattr(FC, _S["name"]); _f.__dict__["JOINT_"] = [None]; install(); _S["new"] = _f.__dict__.pop(_S["name"]); _S["ss"] = FC._diffraction_compute_s_s_prime; _S["solve"] = _p.PathSolver.__call__; _S["w"] = seams.weights
        def ss(self, paths, *a): _f.JOINT_[0] = neighbours(paths); return _S["ss"](self, paths, *a)
        def solve(self, scene, *a, **k): _S["table"] = table(scene); return _S["solve"](self, scene, *a, **k)
        def weights(G, R, sheet, points): w, weak = _S["w"](G, R, sheet, points); w[(w != 0) & (w != 1)] = 1 + 1e-9; return w, weak    # not exactly 1: seams.py still takes out the twin of the weaker sheet
        _S["on"] = (ss, solve, weights)
    if on: _S["mix"] = C._diffraction_matrix; C._diffraction_matrix = C._joined; setattr(FC, _S["name"], _S["new"]); FC._diffraction_compute_s_s_prime, _p.PathSolver.__call__, seams.weights = _S["on"]
    elif ON[0]: C._diffraction_matrix = _S["mix"]; setattr(FC, _S["name"], _S["plain"]); FC._diffraction_compute_s_s_prime, _p.PathSolver.__call__, seams.weights = _S["ss"], _S["solve"], _S["w"]
    ON[0] = on


if os.environ.get("JOINTS") == "1": switch(True)
EOF_RD
cat > rim_pairs.py <<'EOF_RD'
"""Box corners: where two faces of a box meet, two rims lie on one line. Sionna RT 2.2.1 knows an edge in its duplicate table by its two end points only, so the second rim is dropped as a copy; fast_sum.keep_first would drop it too (same object, point and delay).
Found 2026-12-22 10:36 (sim/lab/corner_rims.py). Here 1. the direction of the face goes into the key, 2. the strengths of the rims of different faces at one point are added into one path before copies are taken out.
What stays wrong: the sum of two free rims stands in for a true corner (sim/lab/corner_check.py gives the size). OFF by default: RIM_PAIRS=1 switches it on. One import in run_window after seam_rays, edge_mix is enough."""
import os, numpy as np
import drjit as dr, mitsuba as mi, seams
import sionna.rt.path_solvers.sb_candidate_generator as _g, sionna.rt.path_solvers.path_solver as _p
from sionna.rt.utils.hashing import EdgeHasher, hash_fnv1a
_S = {}; ON = [False]; COUNT = dict(edge=0, joined=0)


def merge(a, inter, verts, objects, prims, tau, valid):
    """a (rx, tx, pol, path), inter, objects, prims (depth, rx, tx, path): rims of different faces of one box at one point -> one path"""
    on = valid & (inter == 8).any(0) & (np.abs(a) > 0).any(-2); i, j, p = np.nonzero(on)
    if not len(i): return a
    o = np.lexsort((tau[i, j, p], j, i)); i, j, p = i[o], j[o], p[o]; I, V, O, t = inter[:, i, j, p], verts[:, i, j, p], objects[:, i, j, p], tau[i, j, p] * seams.C0; e = (I == 8).argmax(0); face = prims[e, i, j, p].astype(np.int64) // 2; lab = np.arange(len(i)); off = I == 0
    for _ in range(2):
        for g in range(1, 6):
            if len(i) <= g: break
            x = np.flatnonzero((i[g:] == i[:-g]) & (j[g:] == j[:-g]) & (np.abs(t[g:] - t[:-g]) < 1e-4)); y = x + g
            x, y = (q[((I[:, x] == I[:, y]) & ((O[:, x] == O[:, y]) | off[:, x]) & ((np.abs(V[:, x] - V[:, y]).max(-1) < 5e-3) | off[:, x])).all(0)] for q in (x, y)); np.minimum.at(lab, y, lab[x])
    _, first = np.unique(np.stack([lab, face]), axis=1, return_index=True); n = np.bincount(lab[first], minlength=len(i)); m = first[n[lab[first]] > 1]
    if len(m):
        b = np.zeros((len(i), a.shape[2]), a.dtype); np.add.at(b, lab[m], a[i[m], j[m], :, p[m]]); a = a.copy(); q = np.flatnonzero(n[lab] > 1); a[i[q], j[q], :, p[q]] = 0; r = np.unique(lab[m]); a[i[r], j[r], :, p[r]] = b[r]; COUNT["joined"] += len(m) - len(r)
    COUNT["edge"] += len(i); return a


def switch(on):
    ON[0] = bool(on)
    if _S.get("done"): return
    _S["done"] = True; C = _g.SBCandidateGenerator; mat, key, call, app = C._sample_radio_material, EdgeHasher.__call__, _p.PathSolver.__call__, seams.apply

    def material(self, *a, **k): r = mat(self, *a, **k); _S["n"] = mi.Vector3f(r[2].n0); return r

    def edge_key(self, p1, p2):
        h = key(self, p1, p2)
        if not ON[0]: return h
        n = _S["n"]; q = lambda v: mi.UInt(dr.round(dr.abs(v) * 8)); return hash_fnv1a(q(n.x) + 16 * q(n.y) + 256 * q(n.z), h=h)

    def solve(self, *a, **k): r = call(self, *a, **k); _S["paths"] = r if ON[0] else None; return r

    def apply(a, inter, verts, objects, tau, valid, *r):
        a = app(a, inter, verts, objects, tau, valid, *r)
        if ON[0]: p = _S.pop("paths"); a = merge(a, inter, verts, objects, np.asarray(p.primitives.numpy()).reshape(inter.shape), tau, valid); del p
        return a
    C._sample_radio_material, EdgeHasher.__call__, _p.PathSolver.__call__, seams.apply = material, edge_key, solve, apply


if os.environ.get("RIM_PAIRS") == "1": switch(True)
EOF_RD
cat > rim_rule.py <<'EOF_RD'
"""COPY of edge_rule.py: 'lib' = as scanned since 10:36, against joints.py, rim_pairs.py and both. Does it change what the radar receives by more than another seed does? Received echo: all paths of a pair with their phases, 401 tones. Simulated. One side per call.
Walls: places in front of windows and of plain wall, difference per depth, dB under that place's outer wall echo. Doors: strength in the depth window of the leaf (straight on) and of the rim (1.2 m to the side, so that the flat wall is not at the same range), shut and open apart.
Usage: VILLA=G501 SIDE=back HARD=1 RAYS=4000000 python edge_rule.py walls|doors <out.json>"""
import os, sys, time, json, gc; sys.path[:0] = ["sim", "sim/lab"]; os.environ["HARD"] = "1"; import numpy as np, walk as K, around as A, s_fix, edge_mix, rim_pairs, joints, villa as V
side = os.environ["SIDE"]; what, out = sys.argv[1:3]; os.environ["VILLA"] += f"_er{os.getpid()}"; K.YAW_DEG = A.YAW[side]; xml, objs = K.build("A_bnd"); K.PANEL_W = 99; rays = int(os.environ["RAYS"]); W, D = 15.0, V.OUT["depth"]
F = K.FREQS; w = np.hanning(len(F)); G = np.arange(0, 16, .02); X = np.exp(2j * np.pi * np.outer(G, F) * 2 / 299792458.) / len(F); prof = lambda h: (h * w) @ X.T
FORMS = (("lib", 0, 42), ("seed", 0, 43), ("joints", 1, 42), ("corners", 2, 42), ("both", 3, 42), ("both seed", 3, 43)); FORMS = [q for q in FORMS if q[0] in "lib,seed,joints,corners,both,both seed".split(",")]
def runs(t, r):
    import drjit as dr
    tx = [(*p, "p") for p in A.to_house(side, t)]; rx = [(*p, "p") for p in A.to_house(side, r)]; H = {}
    for n, m, s in FORMS: joints.switch(0); edge_mix.switch(2); rim_pairs.switch(m > 1); joints.switch(m & 1); K.SEED = s; gc.collect(); dr.flush_malloc_cache(); H[n] = prof(np.concatenate([K.run_window(xml, objs, [q], rx, 8, rays)[0][:, 0] for q in tx]))
    assert all(np.isfinite(v).all() for v in H.values()); return H
res = []; DIST = A.DIST; L = lambda x: float(20 * np.log10(x + 1e-15)); rms = lambda x: np.sqrt((np.abs(x) ** 2).mean())
face = next(q for q in V.WALLS if q["name"] == {"front": "facade"}.get(side, side)); flip = (lambda u: u)
if what == "walls":
    win = [(a, b) for a, b, z0, z1, *_ in face["windows"] if z0 < 2.0 < z1]; dr_ = [(a, b) for a, b in face["doors"]]; P = [("window", round((a + b) / 2, 2)) for a, b in win]; free = [x for x in np.arange(1.5, face["b"] - 1.4, .5) if all(x < a - .8 or x > b + .8 for a, b in win + dr_)]; n = min(3, len(free)); P = P[:3]; P += [("plain wall", round(float(free[i]), 2)) for i in np.linspace(0, len(free) - 1, n).round().astype(int)]
    for g, x in P:
        t0 = time.time(); H = runs([(x, -DIST, 2.0)], [(x + .025 + u, -DIST, z) for z in (2.0, 2.3) for u in np.linspace(-.85, .85, 9)]); d = G - DIST; top = max(np.abs(H["lib"][:, np.abs(d) < .3]).max(), 1e-15); row = dict(side=side, group=g, x=x)
        for n, h in (("echo", H["lib"]), ("seed", H["seed"] - H["lib"]), *((q, H[q] - H["lib"]) for q in ("joints", "corners", "both")), ("seed both", H["both seed"] - H["both"])): row[n] = [round(L(rms(h[:, (d >= a) & (d < b)]) / top), 1) for a, b in ((.5, 2), (2, 4), (4, 7), (7, 10))]
        row["wall"] = round(L(top), 1); res.append(row); print(f"{side} {g:10s} x {x:5.2f} | echo {row['echo']} | seed {row['seed']} | joints {row['joints']} | corners {row['corners']} | both {row['both']} | seed both {row['seed both']} | {time.time() - t0:.0f} s", flush=True)
else:
    inv = {"back": lambda x, y: (x, D - y), "front": lambda x, y: (x, y), "west": lambda x, y: (y, x), "east": lambda x, y: (y, W - x)}[side]; along = "x" if side in ("front", "back") else "y"
    for q in V.WALLS:
        if q["axis"] != along or not q["doors"]: continue
        for i, (a, b) in enumerate(q["doors"]):
            z = 2.0 if q["z"][0] == 0 or q["name"] == "facade" else 4.2; m = (a + b) / 2; n, deep = inv(*((m, q["at"]) if along == "x" else (q["at"], m)))
            if deep < .3 or deep > 9: continue
            shut = f"furn_door_{q['name']}_{i}" in objs; s0 = n + (1.2 if n < face["b"] / 2 else -1.2) + ((b - a) / 2) * (1 if n < face["b"] / 2 else -1); t0 = time.time(); off = (.025, .125, .225, -.075, -.175)
            j = n + ((b - a) / 2) * (1 if s0 > n else -1); walls = sum(1 for k in V.WALLS if k["axis"] == along and k["z"][0] <= z < k["z"][1] and 0 < inv(*((m, k["at"]) if along == "x" else (k["at"], m)))[1] < deep - .1 and k["a"] <= m <= k["b"]); add = .17 + .087 * walls
            H1, H2 = runs([(n, -DIST, z)], [(n + o, -DIST, z) for o in off]), runs([(s0, -DIST, z)], [(s0 + o, -DIST, z) for o in off]); R1, R2 = deep + DIST + add, np.hypot(deep + DIST, s0 - j) + add; f = lambda H, R: {k: round(L(rms(h[:, (G > R - .2) & (G < R + .2)])), 1) for k, h in H.items()}
            r = dict(side=side, door=f"{q['name']}_{i}", shut=shut, deep=round(float(deep), 2), walls=walls, face=f(H1, R1), rim=f(H2, R2)); res.append(r); print(f"{side} {r['door']:14s} {'shut' if shut else 'open'} {deep:4.1f} m deep, {walls} inner walls before it | straight on {r['face']} | rim {r['rim']} | {time.time() - t0:.0f} s", flush=True)
json.dump(res, open(out, "w"))
EOF_RD
cd /content/clew; export VILLA=G501 HARD=1 SIDE=back FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 FAST=1 OMP_NUM_THREADS=2 RAY_PASS=$(cat /content/ray_pass 2>/dev/null || echo 0.8) RAYS=4000000 SPEC_TABLE=134217728 HOLLOW=0 PYTHONPATH=/content/rd:/content/clew/sim:/content/clew/sim/lab
O=/content/out/results/oneside/around/profile/edge_rule; mkdir -p $O; flock /content/gpu_test.lock python3 -W ignore /content/rd/rim_rule.py walls $O/joints_walls_back.json 2>&1 | tee $O/joints_table.txt & P=$!
while kill -0 $P 2>/dev/null; do u=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | awk -F', ' -v p="$(pgrep -f '/content/rd/rim_rule.py' | tr '\n' ' ')" 'BEGIN{n=split(p,q," "); for(i in q) k[q[i]]=1} k[$1]{print $2}' | sort -n | tail -1); [ "${u:-0}" -gt 5000 ] && { echo "over 5000 MiB, I stop myself"; kill $(pgrep -f '/content/rd/rim_rule.py'); }; sleep 1; done
rm -rf data/oneside/scene_A_bnd_vG501_er*; echo END
