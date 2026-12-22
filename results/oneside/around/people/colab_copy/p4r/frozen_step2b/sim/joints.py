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
    kept = _S.setdefault("rect", {})                          # flat faces per shape, kept by the shape's own points: a moved or new body is worked out again
    for o in sc.objects.values():
        m = o.radio_material; own[int(o.object_id)] = n = sheets.setdefault((val(m.relative_permittivity), val(m.conductivity), val(m.thickness)), len(sheets)); q = o.mi_mesh; v = np.array(q.vertex_positions_buffer()).reshape(-1, 3).astype(float); k = v.tobytes(); kept[k] = kept.get(k) or seams.rectangles(v, np.array(q.faces_buffer()).reshape(-1, 3)); P += [(*r, n) for r in kept[k]]
    t = CardPlanes(seams.Planes(P), own, np.array(list(sheets)), np.array([seams.reflection(*q, f) for q in sheets]), 2 * np.pi * f * 8.8541878128e-12)
    return t


class CardPlanes:
    """Planes.around of seams.py on the card, in double precision, so that the answers are the same number for number"""
    def __init__(s, G, own, mat, R, w):
        I, D = mi.Int32, dr.float64_array_t(mi.Float); s.D = D; s.ax = []
        for ax, (at, T) in G.ax.items():
            x = [t[0] for t in T]; y = [t[1] for t in T]; m = [t[2] for t in T]; cut = lambda L: np.r_[0, np.cumsum([v.size for v in L])[:-1]].astype(np.int32); num = lambda L: np.array([len(v) for v in L], np.int32)
            s.ax.append((ax, D(at), len(at), D(np.concatenate(x)), I(cut(x)), I(num(x)), D(np.concatenate(y)), I(cut(y)), I(num(y)), I(np.concatenate([v.ravel() for v in m]).astype(np.int32)), I(cut(m)), max(num(x).max(), num(y).max(), len(at))))
        ids = np.array(sorted(own)); s.ids = I(ids.astype(np.int32)); s.nid = len(ids); s.of = I(np.array([own[i] for i in ids], np.int32)); R = np.asarray(R); s.Rr, s.Ri = D(R.real.copy()), D(R.imag.copy()); s.mat = [mi.Float(v.astype(np.float32)) for v in (mat[:, 0], mat[:, 1] / w, mat[:, 2])]

    @staticmethod
    def find(v, off, n, p, most, right):
        """np.searchsorted inside the piece [off, off + n) of v, per point"""
        lo, hi = mi.Int32(0) + dr.zeros(mi.Int32, dr.width(p)), mi.Int32(n) + dr.zeros(mi.Int32, dr.width(p))
        for _ in range(int(np.ceil(np.log2(most + 1))) + 1):
            on = lo < hi; mid = (lo + hi) // 2; q = dr.gather(type(v), v, off + mid, on); up = on & ((q <= p) if right else (q < p)); lo = dr.select(up, mid + 1, lo); hi = dr.select(on & ~up, mid, hi)
        return lo

    def around(s, p):
        r = [dr.full(mi.Int32, -1, dr.width(p[0])) for _ in range(4)]
        for ax, at, na, x, ox, nx, y, oy, ny, m, om, most in s.ax:
            q = p[ax]; u, v = [p[k] for k in range(3) if k != ax]; i = dr.zeros(mi.Int32, dr.width(q))
            if na > 1: i = dr.clip(s.find(at, 0, na, q, most, False), 1, na - 1); i -= dr.select(q - dr.gather(s.D, at, i - 1) < dr.gather(s.D, at, i) - q, 1, 0)
            ok = dr.abs(q - dr.gather(s.D, at, i)) < seams.TOL; o1, n1, o2, n2, o3 = (dr.gather(mi.Int32, k, i) for k in (ox, nx, oy, ny, om)); X = [s.find(x, o1, n1, u + e, most, True) for e in (-seams.E, seams.E)]; Y = [s.find(y, o2, n2, v + e, most, True) for e in (-seams.E, seams.E)]
            g = [dr.gather(mi.Int32, m, o3 + a * (n2 + 1) + b, ok) for a in X for b in Y]; full = ok & (g[0] >= 0) & (g[1] >= 0) & (g[2] >= 0) & (g[3] >= 0)
            r = [dr.select(full, a, b) for a, b in zip(g, r)]
        return r


def neighbours(paths):
    P = _S["table"]; n, D = paths.buffer_size, paths.depth_dim_size; at = dr.compress(paths._interaction_types.array == 8); out = [dr.zeros(mi.Float, n) for _ in range(3)]
    if dr.width(at):
        p = [P.D(dr.gather(mi.Float, v.array, at)) for v in (paths.vertices_x, paths.vertices_y, paths.vertices_z)]; ids = mi.Int32(dr.gather(mi.UInt, paths._shapes.array, at)); k = P.find(P.ids, 0, P.nid, ids, P.nid, False); k = dr.minimum(k, P.nid - 1); s = dr.select(dr.gather(mi.Int32, P.ids, k) == ids, dr.gather(mi.Int32, P.of, k), -1)
        q = P.around(p); hit = (q[0] >= 0) & ((q[0] == s) | (q[1] == s) | (q[2] == s) | (q[3] == s)); R = lambda j: (dr.gather(P.D, P.Rr, j, hit), dr.gather(P.D, P.Ri, j, hit)); o = R(s); b = q[0]; far = dr.full(P.D, -1., dr.width(at))
        for c in q: z = R(c); d = dr.hypot(z[0] - o[0], z[1] - o[1]); more = hit & (d > far); far = dr.select(more, d, far); b = dr.select(more, c, b)
        z = R(b); weak = dr.hypot(*o) < dr.hypot(*z); i = mi.UInt(at) // D
        for c, (v, sign) in enumerate(zip(P.mat, (1, 1, -1))): w = dr.gather(mi.Float, v, b, hit); dr.scatter(out[c], dr.select(weak, sign * w, w), i, hit)
        COUNT["edge"] += dr.width(at)
        if COUNT.get("tell", 0): COUNT["joint"] += int(dr.count(hit)[0]); COUNT["weak"] += int(dr.count(hit & weak)[0])
    r = mi.Vector3f(*out); dr.eval(r); return r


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
        def ss(self, paths, *a):                                 # called at every touch of the field loop with the same paths: look the neighbours up once per solve
            if _S.get("nb") is None or _S["nb_n"] != paths.buffer_size: _S["nb"], _S["nb_n"] = neighbours(paths), paths.buffer_size; COUNT["looked"] = COUNT.get("looked", 0) + 1
            COUNT["asked"] = COUNT.get("asked", 0) + 1; _f.JOINT_[0] = _S["nb"]; return _S["ss"](self, paths, *a)
        def solve(self, scene, *a, **k):
            _S["table"] = table(scene); _S["nb"] = None; r = _S["solve"](self, scene, *a, **k); _S["nb"] = None; _f.JOINT_[0] = None; return r
        def weights(G, R, sheet, points): w, weak = _S["w"](G, R, sheet, points); w[(w != 0) & (w != 1)] = 1 + 1e-9; return w, weak    # not exactly 1: seams.py still takes out the twin of the weaker sheet
        _S["on"] = (ss, solve, weights)
    if on: _S["mix"] = C._diffraction_matrix; C._diffraction_matrix = C._joined; setattr(FC, _S["name"], _S["new"]); FC._diffraction_compute_s_s_prime, _p.PathSolver.__call__, seams.weights = _S["on"]
    elif ON[0]: C._diffraction_matrix = _S["mix"]; setattr(FC, _S["name"], _S["plain"]); FC._diffraction_compute_s_s_prime, _p.PathSolver.__call__, seams.weights = _S["ss"], _S["solve"], _S["w"]
    ON[0] = on


if os.environ.get("JOINTS") == "1": switch(True)
