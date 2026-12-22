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
