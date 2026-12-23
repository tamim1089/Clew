"""A second answer from the same rays: H_hollow, the house with hollow blocks in place of even slabs. Simulated. Switched on with HOLLOW=1, needs FAST=1.
Each time a path meets a block wall (reflection, edge, passage), its strength is multiplied by table(tone, angle) / what the simulator used there. Four blocks per villa, drawn with a seed: outer walls, garden walls, inner walls, neighbours.
Table: sim/lab/block_shape.py, shells, webs, cavities and plaster solved in full, field along the webs, wave at an angle in the horizontal plane. Loss: the solver meets Stone's dry block (NISTIR 6055) within 1.5 dB with his geometry; the drawn blocks (60 to 65 % concrete) are 1.4 dB darker than his on average, 3.4 dB at 3.2 GHz (sim/lab/block_drawn.py); outside walls then get this villa's damp on top.
Left out: the beams a hollow block sends sideways (webs further apart than a wavelength), climbing waves (only the true angle to the wall counts), the change of the block pattern along the wall. An edge is treated as a reflection.
Every other sheet (doors, glass, wood, concrete, ceilings, slabs, furniture, bodies) gets its own reflection and passage at every tone from the slab formula, in place of the value at 3.2 GHz that the simulator uses, at the path's angle to the face it hit (field along the wall for upright faces, in the plane of incidence for level ones; straight on where no flat face is found). Materials of V.CUSTOM keep one conductivity over the band, ITU materials follow ITU-R P.2040. HOLLOW_OTHERS=0 leaves these sheets as in H.
HB_WAVES (default 6) sets how many Fourier waves each side of the straight one the block solver keeps; the loss draw of damp walls always uses 6, so the drawn blocks are the same. HOLLOW_TABLE=solid uses the simulator's own slab as the table (H_hollow must equal H); =slab solves an even slab with the full solver."""
import os, sys, numpy as np, villa as V
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import block_shape as B
C0 = 299792458.0; ANG = np.arange(0, 81, 2.); MODE = os.environ.get("HOLLOW_TABLE", "hollow"); CARD = os.environ.get("HOLLOW_CARD", "1") != "0"; OTHERS = os.environ.get("HOLLOW_OTHERS", "1") != "0"; _T = {}; COUNT = dict(seconds=0.0, paths=0); KINDS = ("out", "bnd", "in", "nb"); _S = {}; WAVES = int(os.environ.get("HB_WAVES", "6"))
RANGE = dict(share=(.60, .65), eps=(5.2, 6.5), loss=(.045, .07), plaster_eps=(3.5, 5.), plaster=(.010, .020), shell20=(.028, .042), period20=(.13, .20), shell10=(.020, .028), period10=(.13, .20))


def slab(eps, sig, d, f, fc, ang):
    """The simulator's slab: reflection and passage as at fc (Sionna), field along the wall. Shapes (tone, angle)"""
    e = eps - 1j * sig / (2 * np.pi * fc * 8.8541878128e-12); s = np.sin(np.radians(ang)); c = np.cos(np.radians(ang)); n = np.sqrt(e - s ** 2); r = (c - n) / (c + n); q = np.exp(-2j * np.pi * fc / C0 * d * n); R, T = r * (1 - q * q) / (1 - r * r * q * q), (1 - r * r) * q / (1 - r * r * q * q); return np.tile(R, (len(f), 1)), np.tile(T, (len(f), 1))


def draw(kind, villa, damp):
    """One block: list of layers and the period of the webs, with the numbers drawn"""
    r = np.random.default_rng([31, KINDS.index(kind), sum(ord(c) * 131 ** i for i, c in enumerate(villa))]); u = lambda k: float(r.uniform(*RANGE[k])); z = "10" if kind == "in" else "20"
    p = dict(kind=kind, t=.10 if kind == "in" else .20, eps=u("eps"), loss=u("loss"), plaster_eps=u("plaster_eps"), plaster=u("plaster"), shell=u("shell" + z), share=u("share"), period=u("period" + z), extra=0.)
    a = 2 * p["shell"] / p["t"]; p["web"] = (p["share"] - a) / (1 - a) * p["period"]      # webs as wide as the share of concrete asks for (a UAE maker lists 1,375 kg/m3 for a 20 cm hollow block)
    def L(x): return B.hollow(p["shell"], p["web"], p["period"], p["plaster"], B.eps(p["eps"], p["loss"] + x), B.eps(p["plaster_eps"], .03 + x), p["t"])
    lev = lambda x: np.mean([20 * np.log10(abs(B.layers([(t, [(w, e(f)) for w, e in c]) for t, c in L(x)], f, p["period"], N=6)[1])) for f in np.arange(1.6e9, 4.81e9, .1e9)])
    if damp and kind != "in":
        lo, hi, l0 = 0., .5, lev(0.)
        for _ in range(12): m = (lo + hi) / 2; lo, hi = (m, hi) if l0 - lev(m) < damp else (lo, m)
        p["extra"] = lo
    return L(p["extra"]), p


def layers_many(L, f, period, angles, N):
    """block_shape.layers for all tones f and angles (degrees) in one go: the same formulas on stacks of matrices. Returns r0, t0, each (tone, angle). Checked against it by sim/lab/test_hollow_many.py"""
    f = np.asarray(f, float); s = np.sin(np.radians(np.asarray(angles, float))); k0 = (2 * np.pi * f / C0)[:, None, None]; m = np.arange(-N, N + 1); M = len(m); I = np.eye(M)
    K = 2 * np.pi * m / period + k0 * s[None, :, None]; kz = np.sqrt(k0 ** 2 - K ** 2 + 0j); kz = np.where(kz.imag < 0, -kz, kz); shape = (len(f), len(s), M, M)
    dg = lambda v: v[..., None] * I; V0 = dg(kz / k0); Z = np.zeros(shape, complex); J = np.broadcast_to(I + 0j, shape); S = [Z, J, J, Z]; inv, solve = np.linalg.inv, np.linalg.solve
    def star(A, B): X = solve(I - A[3] @ B[0], np.concatenate([A[2], A[3] @ B[1]], -1)); Y = B[0] @ X[..., :M]; return [A[0] + A[1] @ Y, A[1] @ (B[1] + B[0] @ X[..., M:]), B[2] @ X[..., :M], B[3] + B[2] @ X[..., M:]]
    for t, cells in L:
        d = np.arange(-2 * N, 2 * N + 1); c = np.zeros((len(f), len(d)), complex); a = 0.
        for w, e in cells: c += np.broadcast_to(np.asarray(e(f)), f.shape)[:, None] * w * np.sinc(d * w) * np.exp(-2j * np.pi * d * (a + w / 2)); a += w
        E = c[:, (m[:, None] - m[None]) + 2 * N][:, None]; q2, W = np.linalg.eig(E - dg((K / k0) ** 2)); q = np.sqrt(q2 + 0j); q = np.where(q.imag < 0, -q, q); V = W * q[..., None, :]; X = dg(np.exp(1j * k0 * q * t))
        P, Q = inv(W), solve(V, V0); A = P + Q; B_ = P - Q; Ai = inv(A); G = X @ B_ @ Ai @ X; D = inv(A - G @ B_); r = D @ (G @ A - B_); tr = D @ X @ (A - B_ @ Ai @ B_); S = star(S, [r, tr, tr, r])
    return S[0][..., N, N], S[2][..., N, N]


def ratios(W):
    """kind -> (reflection, passage) ratio, each (tone, angle); W = the walk module"""
    villa = os.environ["VILLA"].split("_")[0]; key = (villa, MODE)
    if key in _T: return _T[key]
    f, fc = W.FREQS, W.FC; same = repr((RANGE, V.HB_SIG, V.EPSF, V.HARD_INFO.get('damp_db'), len(f), len(ANG), W.BLOCK_SLOPE)); import json, hashlib
    # one shared folder for all processes and changed houses, the name holds every number the table depends on, so two houses never read each other's table
    store = os.environ.get("TABLE_DIR") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "hollow_tables"); os.makedirs(store, exist_ok=True)
    num = repr((villa, MODE, same, float(f[0]), float(f[-1]), float(fc), ANG.tolist(), V.HB_EPS, [float(x) for x in W.PERT], float(V.hb_sigma(fc)), open(B.__file__).read()) + (() if WAVES == 6 else (("HB_WAVES", WAVES),))); file = os.path.join(store, f"hollow_{villa}_{MODE}_{hashlib.sha256(num.encode()).hexdigest()[:16]}.npz")
    import fcntl; lock = open(file[:-4] + ".lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)      # one process solves the table, the others wait here and then read it (five at once took 10 minutes on a small machine); let go when this function ends
    if os.path.exists(file):                                        # solved once per villa, about 30 s
        z = np.load(file)
        if str(z["same"]) == same: _T[key] = {k: tuple(z[f"{k}{i}"] for i in range(6)) for k in KINDS}; _T["info"] = json.loads(str(z["info"])); return _T[key]
    f2 = f[::2] if len(f) % 2 else f; out, info = {}, dict(range=RANGE, **({} if WAVES == 6 else dict(waves=WAVES)))      # the range goes into the scan file: scans without "range" have the older, lighter blocks
    for k in KINDS:
        g = "out" if k == "nb" else k; t = .10 if k == "in" else .20; es, sg = V.HB_EPS * V.EPSF.get(g, 1.) * W.PERT[2], V.HB_SIG.get(g, V.hb_sigma(fc)); R0, T0 = slab(es, sg, t, f, fc, ANG)
        c, s = np.cos(np.radians(ANG)), np.sin(np.radians(ANG)); x = t * (np.sqrt(np.maximum(es - s ** 2, 1e-6)) - c); T0 = T0 * np.exp(-2j * np.pi * (f - fc)[:, None] * (x / C0 - 1j * W.BLOCK_SLOPE / (2 * np.pi) * t))      # delay and loss as walk.py puts them on
        if MODE == "solid": R, T = slab(es, sg, t, f, fc, ANG)[0], T0
        else:
            if MODE == "slab": L, per, tt = [(t, [(1., lambda q: es + 1j * sg * (V.hb_sigma(q) / V.hb_sigma(fc)) / (2 * np.pi * q * B.E0))])], .2, t
            else: L, info[k] = draw(k, villa, V.HARD_INFO.get("damp_db", 0.)); per = info[k]["period"]; tt = t + 2 * info[k]["plaster"]
            v = np.concatenate([np.stack(layers_many(L, f2[i:i + 10], per, ANG, WAVES if MODE != "slab" else 1), -1) for i in range(0, len(f2), 10)]).conj(); v[..., 1] *= np.exp(2j * np.pi * (f2 - fc)[:, None] * tt * c / C0)      # the way through the air is in the path already
            v = np.stack([[np.interp(f, f2, v[:, a, q].real) + 1j * np.interp(f, f2, v[:, a, q].imag) for a in range(len(ANG))] for q in (0, 1)]); R, T = v[0].T, v[1].T
        out[k] = ((R / R0).astype(np.complex64), (T / T0).astype(np.complex64), R, T, R0, T0)
    tmp = f"{file}.{os.getpid()}.tmp.npz"; np.savez(tmp, same=same, info=json.dumps(info), **{f"{k}{i}": x for k, v in out.items() for i, x in enumerate(v)}); os.replace(tmp, file)
    _T[key] = out; _T["info"] = info; return out


def sheet(W, o, level):
    """Ratios of one ordinary sheet, (tone, angle): right at every tone / as the simulator has it"""
    from sionna.rt.radio_materials.itu import ITU_MATERIALS_PROPERTIES as I
    f, fc, m, t = W.FREQS, W.FC, o["mat"], o["t"]
    if m in V.CUSTOM: e, g = V.CUSTOM[m][0] + 0 * f, V.CUSTOM[m][1] + 0 * f; e0, g0 = V.CUSTOM[m][:2]
    else: a, b, c, d = next(v for (lo, hi), v in I[m.replace("itu_", "")].items() if lo <= 1.6 and hi >= 4.8 or m == "itu_metal"); q = lambda x: (a * x ** b, c * x ** d); e, g = q(f / 1e9); e0, g0 = q(fc / 1e9)
    s, c_ = np.sin(np.radians(ANG)), np.cos(np.radians(ANG))
    def RT(e, g, x):
        z = (e - 1j * g / (2 * np.pi * x * 8.8541878128e-12))[:, None]; n = np.sqrt(z - s ** 2); r = (z * c_ - n) / (z * c_ + n) if level else (c_ - n) / (c_ + n); q = np.exp(-2j * np.pi * x[:, None] / C0 * t * n); k = 1 - r * r * q * q; return r * (1 - q * q) / k, (1 - r * r) * q / k
    R, T = RT(e, g, f); R0, T0 = RT(np.array([e0]), np.array([g0]), np.array([fc])); k = 2j * np.pi * (f - fc)[:, None] / C0; T = T * np.exp(k * t * c_)
    if o["eps"] is not None and o["axis"] is not None: T0 = T0 * np.exp(-k * t * (np.sqrt(np.maximum(o["eps"] - s ** 2, 1e-6)) - c_))       # walk.slab_delay puts this one on
    lim = lambda v: v * np.minimum(1, 30 / np.maximum(abs(v), 1e-9)); ok = abs(T0) > 1e-6; return lim(R / R0).astype(np.complex64), lim(np.where(ok, T / np.where(ok, T0, 1), 1)).astype(np.complex64)


def card(a, tau, df, ev, i0, w1, TT, who, pairs, block=16384):
    """The loop of sums() on the graphics card (or on Dr.Jit's processor version), single precision, small blocks so that it needs under 1 GB"""
    import drjit as dr, mitsuba as mi
    F, U, I = mi.Float, mi.UInt32, mi.Int32; nf, na = len(df), len(ANG); tab = np.stack(TT).astype(np.complex64); tr, ti = F(tab.real.ravel().copy()), F(tab.imag.ravel().copy()); step = df[1] - df[0]; res = np.zeros((pairs, a.shape[1], nf), np.complex128)
    for b in range(0, len(tau), block):
        c = slice(b, b + block); m = len(tau[c]); w0 = who[c]; lo = int(w0[0]); np_ = int(w0[-1]) - lo + 1; k = dr.arange(U, m * nf); p = k // nf; f = k - p * nf
        turn = tau[c].real * step; turn = turn - np.round(turn); t0 = tau[c].real * df[0]; t0 = t0 - np.round(t0)                                    # whole turns taken out in double precision
        g = lambda v, T=F, d=np.float32: dr.gather(T, T(np.ascontiguousarray(v).astype(d)), p)
        x = dr.fma(g(turn), F(f), g(t0)); x = -2 * dr.pi * (x - dr.round(x)); s, co = dr.sincos(x); im = np.imag(tau[c]) if np.iscomplexobj(tau) else np.zeros(m); amp = dr.exp(dr.fma(g(2 * np.pi * im * step), F(f), g(2 * np.pi * im * df[0]))); re, im_ = co * amp, s * amp
        for d in range(ev.shape[0]):
            if not (ev[d, c] >= 0).any(): continue
            q = g(ev[d, c], I, np.int32); on = q >= 0; j = (U(dr.maximum(q, 0)) * na + g(i0[d, c], U, np.uint32)) * nf + f; y = g(w1[d, c]); r = dr.lerp(dr.gather(F, tr, j, on), dr.gather(F, tr, j + nf, on), y); z = dr.lerp(dr.gather(F, ti, j, on), dr.gather(F, ti, j + nf, on), y); re, im_ = dr.select(on, re * r - im_ * z, re), dr.select(on, re * z + im_ * r, im_)
        dr.eval(re, im_)
        for pol in range(a.shape[1]):
            ar, ai = g(a[c, pol].real), g(a[c, pol].imag); o1, o2 = dr.zeros(F, np_ * nf), dr.zeros(F, np_ * nf); at = g(w0 - lo, U, np.uint32) * nf + f
            dr.scatter_reduce(dr.ReduceOp.Add, o1, re * ar - im_ * ai, at); dr.scatter_reduce(dr.ReduceOp.Add, o2, re * ai + im_ * ar, at); dr.eval(o1, o2); res[lo:lo + np_, pol] += (o1.numpy() + 1j * o2.numpy()).reshape(np_, nf)
    return res


def others(W, sc, objs, xml, inter, objects, verts, start, ev, an, TT):
    """Add tables and angles for all sheets that are not block walls"""
    import seams
    names = {int(sc.get(k).object_id): k for k, o in objs.items() if o["mat"] != "hollow_block"}; prev = start.astype(float)
    if _S.get("xml") != xml: _S.clear(); _S["xml"] = xml
    for d in range(inter.shape[0]):
        on = inter[d] > 0; v = verts[d]; u = v - prev; u = np.abs(u) / (np.linalg.norm(u, axis=1, keepdims=True) + 1e-12)
        for i in np.unique(objects[d][on]):
            if int(i) not in names: continue
            k = names[int(i)]; o = objs[k]; m = np.flatnonzero(on & (objects[d] == i))
            if k not in _S: r = seams.rectangles(*seams.read_ply(os.path.join(os.path.dirname(xml), "meshes", k + ".ply"))); _S[k] = np.array(r, float).reshape(-1, 6)
            F = _S[k]; ax = np.full(len(m), -1); best = np.full(len(m), .01)
            for a_, at, u0, u1, v0, v1 in F:                         # nearest flat face that holds the point
                w = np.delete(v[m], int(a_), 1); far = np.maximum.reduce([abs(v[m, int(a_)] - at), u0 - w[:, 0], w[:, 0] - u1, v0 - w[:, 1], w[:, 1] - v1]); b = far < best; ax[b] = int(a_); best[b] = far[b]
            c = np.where(ax < 0, 1., u[m, np.maximum(ax, 0)])
            if o["mat"] in V.CUSTOM or o["mat"].startswith("itu_"):
                for level in (0, 1):
                    key = (o["mat"], o["t"], o["eps"] if o["axis"] else None, level); w = m[(ax == 2) == bool(level)]
                    if not len(w): continue
                    if key not in _S: _S[key] = [x.T for x in sheet(W, o, level)]
                    j = next((q for q in range(8, len(TT), 2) if TT[q] is _S[key][0]), None)
                    if j is None: j = len(TT); TT += _S[key]
                    ev[d, w] = j + (inter[d, w] == W.REFR)
            an[d, m] = np.degrees(np.arccos(np.clip(c, 0, 1)))
        prev = np.where(on[:, None], v, prev)


def sums(W, sc, objs, xml, n, a, tau, inter, objects, verts, start):
    """As fast_sum.tone_sums, with the ratios put on. inter, objects (depth, path), verts (depth, path, 3) in the house, start (path, 3): the sender"""
    import time; t0 = time.time(); Q = ratios(W); f = W.FREQS; D = V.OUT["depth"] if V.OUT else max(w["at"] for w in V.WALLS if w["name"] == "back"); w_ = {}
    for k, o in objs.items():
        if o["mat"] == "hollow_block": w_[int(sc.get(k).object_id)] = (o.get("grp") or "in", 0 if o["axis"] == "y" else 1)      # axis y = wall along y, so it faces x
    ids = np.array(sorted(w_)); gr = np.array([("out", "bnd", "in").index(w_[i][0]) for i in ids]); face = np.array([w_[i][1] for i in ids]); num = np.full(len(n), -1); prev = start.astype(float); ev = np.full((inter.shape[0], len(n)), -1, int); an = np.zeros((inter.shape[0], len(n)))
    for d in range(inter.shape[0]):
        on = inter[d] > 0; u = verts[d] - prev; j = np.clip(np.searchsorted(ids, objects[d].astype(np.int64)), 0, len(ids) - 1); hit = on & (ids[j] == objects[d]); v = verts[d]
        home = (v[:, 0] > -.05) & (v[:, 0] < 15.05) & (v[:, 1] > -.05) & (v[:, 1] < D + .05); g = np.where((gr[j] == 0) & ~home, 3, gr[j]); back = inter[d] != W.REFR; ev[d] = np.where(hit, 2 * g + ~back, -1)
        an[d] = np.degrees(np.arccos(np.clip(np.abs(u[np.arange(len(n)), face[j]]) / (np.linalg.norm(u, axis=1) + 1e-12), 0, 1))); prev = np.where(on[:, None], v, prev)
    TT = [Q[k][q].T for k in KINDS for q in (0, 1)]
    if OTHERS and MODE != "solid": others(W, sc, objs, xml, inter, objects, verts, start, ev, an, TT)
    u_, s = np.unique(n, return_index=True); e = np.r_[s[1:], len(n)]; out = np.zeros((len(u_), a.shape[1], len(f)), np.complex128); df = f - W.FC
    e_ = ev[ev >= 0]; k_ = COUNT.setdefault("events", {}); hit_ = int((inter > 0).sum()); k_["block walls"] = k_.get("block walls", 0) + int((e_ < 8).sum()); k_["other sheets"] = k_.get("other sheets", 0) + int((e_ >= 8).sum()); k_["left as in H"] = k_.get("left as in H", 0) + hit_ - len(e_)
    x = np.clip(an / (ANG[1] - ANG[0]), 0, len(ANG) - 1.001); i0 = x.astype(int); w1 = (x - i0).astype(np.float32); who = np.repeat(np.arange(len(u_)), e - s)
    if CARD: out = card(a, tau, df, ev, i0, w1, TT, who, len(u_)); COUNT["seconds"] += time.time() - t0; COUNT["paths"] += len(n); return u_, out
    for b in range(0, len(n), 2000):
        c = slice(b, b + 2000); P = np.exp(-2j * np.pi * tau[c][:, None] * df).astype(np.complex128)
        for d in range(inter.shape[0]):
            for q in np.unique(ev[d, c]):
                if q >= 0: m = np.flatnonzero(ev[d, c] == q); y = w1[d, c][m, None]; P[m] *= TT[q][i0[d, c][m]] * (1 - y) + TT[q][i0[d, c][m] + 1] * y
        w0 = who[c]; st = np.flatnonzero(np.r_[True, np.diff(w0) > 0])
        for pol in range(a.shape[1]): out[w0[st], pol] += np.add.reduceat(P * a[c, pol, None], st, axis=0)
    COUNT["seconds"] += time.time() - t0; COUNT["paths"] += len(n); return u_, out
