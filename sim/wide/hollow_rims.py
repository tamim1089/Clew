# COPY for houses of any width, written by sim/wide/build.py from sim/hollow_rims.py, md5 9284f07673be00b72aeddf186124998f. Do not edit here.
import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import use
"""H_hollow at edges. hollow.py treats an edge as a reflection (strength times R hollow / R solid). An edge needs (Tb - Ta) S + (Ra - Rb) M with the values of its own sheet a and of the neighbour b in the same plane (air at a free rim), S = d1 + d2, M = d3 + d4 (half plane). Simulated.
Here every edge touch is multiplied by [(Tb' - Ta') S + (Ra' - Rb') M] / [(Tb - Ta) S + (Ra - Rb) M]: below as Sionna used it at 3.2 GHz (joints.py), above with the tables of hollow.py at every tone. S and M come from the path's points and stay at 3.2 GHz, as in H.
Written out per path the factor is c0 + c1 rTa(f) + c2 rRa(f) + c3 rTb(f) + c4 rRb(f), so the card only looks up tables. Near a zero of the lower part the factor is capped (CAP), counted in COUNT.
Approximate: a box corner is taken as one rim of the face found first; field upright or level as sent (POL), without the turns on the way; tables of block walls hold for the field along the wall, as in hollow.py.
CORNERS[0] = True: past the far corner of a box or of two walls the wave crosses two sheets, so Ta becomes Ta Tc there. This one also changes H at 3.2 GHz.
OFF by default: HOLLOW_RIMS=1 or switch(W, True), W = the walk module. Needs JOINTS=1, HOLLOW=1, card loop. With HOLLOW_TABLE=solid all ratios are 1 and the factor is 1."""
import inspect, os, textwrap, numpy as np
from scipy.special import fresnel
import hollow as Q, seams, villa as V                          # joints is imported later: walk.py must load its repairs in its own order
C0 = Q.C0; CAP = 30.; _H = {}; COUNT = dict(edges=0, joint=0, capped=0, no_face=0, small=0, corners=0, both=0, seconds=0.); CORNERS = [False]; ON = [False]; _S = {}; DELAY = [False]      # DELAY: solid table, but T of the own slab with walk.py's delay and loss slope at every tone (repair of H itself)


def F(x):
    s, c = fresnel(np.sqrt(2 * x / np.pi)); return 2j * np.sqrt(x) * np.exp(1j * x) * np.sqrt(np.pi / 2) * ((.5 - c) - 1j * (.5 - s))


def SM(phi, phip, kL):
    """d1 + d2 and d3 + d4 of a half plane (n = 2) without the common factor"""
    def two(b):
        o = 0
        for g in (1, -1): N = np.round((b + g * np.pi) / (4 * np.pi)); psi = (np.pi + g * b) / 4; psi = np.where(abs(np.sin(psi)) < 1e-6, psi + 1e-6, psi); o = o + F(kL * 2 * np.cos(2 * np.pi * N - b / 2) ** 2) / np.tan(psi)
        return o
    return two(phi - phip), two(phi + phip)


def slab(eps, sig_w, t, c, k):
    """Sionna's slab at one tone: r_te, r_tm, t_te, t_tm. c = cosine to the normal, sig_w = sigma / (w eps0)"""
    e = eps - 1j * sig_w; n = np.sqrt(e - 1 + c * c); q = np.exp(-1j * k * t * n); o = []
    for r in ((c - n) / (c + n), (e * c - n) / (e * c + n)): d = 1 - r * r * q * q; o.append((r * (1 - q * q) / d, (1 - r * r) * q / d))
    return o[0][0], o[1][0], o[0][1], o[1][1]


def tables(W, o, block, TT, solid, flat=0):
    """Places in TT of (ratio T, ratio R) for one sheet; the ratio of T is against the value at 3.2 GHz alone, because walk.py puts no slab delay on an edge"""
    f = W.FREQS; df = f - W.FC; key = ("rim", block, o["mat"], o["t"], o["eps"] if o["axis"] else None, solid, DELAY[0], None if solid else id(Q.ratios(W)), W.HARD, flat)
    if key not in _S:
        s = np.sin(np.radians(Q.ANG)); c = np.cos(np.radians(Q.ANG)); one = np.ones((len(Q.ANG), len(f)), np.complex64)
        if solid and DELAY[0]: _S[key] = (passage(W, o["t"], o["eps"], o["axis"], block).T.astype(np.complex64), one.copy())
        elif solid: _S[key] = (one, one)
        elif block: r = Q.ratios(W)[block]; i = np.argmin(abs(df)); R0, T0 = r[4], r[5]; _S[key] = ((r[3] / T0[i][None]).T.astype(np.complex64), r[0].T)
        elif not Q.OTHERS or not (o["mat"] in V.CUSTOM or o["mat"].startswith("itu_")): _S[key] = (one, one)
        else:
            r, t = Q.sheet(W, o, flat)
            if o["eps"] is not None and o["axis"] is not None: t = t * passage(W, o["t"], o["eps"], o["axis"], False)
            _S[key] = (t.T.astype(np.complex64), r.T)
    out = []
    for x in _S[key]:
        j = next((q for q in range(len(TT)) if TT[q] is x), None)
        if j is None: j = len(TT); TT.append(x)
        out.append(j)
    return out


def geometry(W, sc, objs, xml, n, a, inter, objects, verts, start):
    """All that does not depend on the tables: faces, angles, S, M, neighbours and the coefficients. Worked out once per window, used for H and H_hollow"""
    import joints; assert joints.ON[0], "hollow_rims needs JOINTS=1"
    kind = inter == 8; p = np.flatnonzero(kind.any(0)); d = kind[:, p].argmax(0)
    if not len(p): return None
    last = inter.shape[0]; e = np.arange(len(p)); on_ = inter[:, p] > 0; Y = verts[:, p].astype(float); v = Y[d, e]; before = np.where((d > 0)[:, None], Y[d - 1, e], start[p]); rx = _S["rx"][n[p]]; m = d + 1 < last; m[m] = on_[d[m] + 1, e[m]]; nxt = np.where(m[:, None], Y[np.minimum(d + 1, last - 1), e], rx)
    s1 = np.zeros(len(p)); s2 = np.zeros(len(p)); prev = start[p].astype(float)
    for q in range(last):
        on = on_[q]; w = Y[q]
        if not on.any(): break                                     # touches fill the slots from the front
        g = np.sqrt(((w - prev) ** 2).sum(1)); s1 += np.where(on & (q <= d), g, 0); s2 += np.where(on & (q > d), g, 0); prev = np.where(on[:, None], w, prev)
    s2 += np.linalg.norm(rx - prev, axis=1); ki = v - before; ko = nxt - v; ki /= np.linalg.norm(ki, axis=1, keepdims=True); ko /= np.linalg.norm(ko, axis=1, keepdims=True)
    names = {int(sc.get(k).object_id): k for k in objs}; G, Rn, own = seams.scene_planes(xml, sc, list(objs)); P = dict(seams._scene["P"]); w0 = 2 * np.pi * float(np.asarray(sc.frequency).ravel()[0]) * 8.8541878128e-12; mat = np.zeros((len(Rn), 3)); val = lambda x: float(np.asarray(x.numpy() if hasattr(x, "numpy") else x).ravel()[0])
    for k in {own[k]: k for k in objs}.values(): m = sc.get(k).radio_material; mat[own[k]] = val(m.relative_permittivity), val(m.conductivity), val(m.thickness)
    ids = objects[d, p].astype(np.int64); N, E, I = np.zeros((3, len(p), 3)); ok = np.zeros(len(p), bool); best = np.full(len(p), .006); N2, I2 = np.zeros((2, len(p), 3)); tie = np.zeros(len(p), bool)
    order = np.argsort(ids, kind="stable"); uid, first = np.unique(ids[order], return_index=True)
    for i, j in zip(uid, np.split(order, first[1:])):               # rim of the own sheet nearest to the edge point: outward side, direction of the edge, normal
        r = np.array(P[names[int(i)]], float).reshape(-1, 6)
        for ax in np.unique(r[:, 0]).astype(int):
            q = r[r[:, 0] == ax][:, 1:, None]; o = [x for x in range(3) if x != ax]; y = v[j]; off = abs(y[None, :, ax] - q[:, 0]); u, z = y[None, :, o[0]], y[None, :, o[1]]; inn = (off < .004) & (u > q[:, 1] - .004) & (u < q[:, 2] + .004) & (z > q[:, 3] - .004) & (z < q[:, 4] + .004)
            f_, k = np.nonzero(inn); u, z = y[k, o[0]], y[k, o[1]]; q = q[f_, :, 0]; far = np.stack([abs(u - q[:, 1]), abs(u - q[:, 2]), abs(z - q[:, 3]), abs(z - q[:, 4])]); g = far.argmin(0); far = far.min(0) + off[f_, k]      # only the few faces that hold the point
            w = np.lexsort((f_, far, k)); w = w[np.r_[True, np.diff(k[w]) > 0]] if len(w) else w; near = np.full(len(j), 9.); e = np.zeros(len(j), int); near[k[w]] = far[w]; e[k[w]] = g[w]; b = near < best[j] - 1e-4; t_ = ~b & ok[j] & (near < best[j] + 1e-3)
            for g in range(4): h = j[t_ & (e == g)]; N2[h] = I2[h] = 0; N2[h, ax] = 1; I2[h, o[g // 2]] = 1 - 2 * (g % 2); tie[h] = True          # the other face of a box on the same line
            for g in range(4): h = j[b & (e == g)]; N[h] = E[h] = I[h] = 0; N[h, ax] = 1; I[h, o[g // 2]] = 1 - 2 * (g % 2); E[h, o[1 - g // 2]] = 1; ok[h] = True
            best[j[b]] = near[b]
    COUNT["no_face"] += int((~ok).sum()); k_ = np.flatnonzero(ok); p, d, v, ki, ko, s1, s2, ids, N, E, I, N2, I2, tie = (x[k_] for x in (p, d, v, ki, ko, s1, s2, ids, N, E, I, N2, I2, tie))
    if not len(p): return None
    dot = lambda x, y: (x * y).sum(1); lit1, lit2 = dot(ki, I2) > 0, dot(ki, I) > 0; w = (tie & ~lit1 & lit2)[:, None]; N, N2, I, I2 = np.where(w, N2, N), np.where(w, N, N2), np.where(w, I2, I), np.where(w, I, I2); both = tie & lit1 & lit2      # a face is lit when the wave goes into the side where the other face is
    N *= -np.sign((ki * N).sum(1) + 1e-12)[:, None]; phip = np.arctan2(-dot(ki, N), -dot(ki, I)) % (2 * np.pi); phi = np.arctan2(dot(ko, N), dot(ko, I)) % (2 * np.pi); sb2 = np.maximum(1 - dot(ki, E) ** 2, 1e-6); k0 = 2 * np.pi * W.FC / C0; S, M = SM(phi, phip, k0 * s1 * s2 / (s1 + s2) * sb2)
    z = np.array([0, 0, 1.]); el = np.cross(ki, z); el /= np.linalg.norm(el, axis=1, keepdims=True) + 1e-9; el = np.cross(el, ki) if W.POL[0] == "V" else el
    te = np.cross(ki, N); q = np.linalg.norm(te, axis=1, keepdims=True); te = np.where(q > 1e-4, dot(el, te / (q + 1e-12))[:, None] ** 2, 1.)[:, 0]; soft = np.clip(dot(el, E) ** 2 / sb2, 0, 1); c = np.abs(dot(ki, N)); sh = 1 - 2 * soft
    sheet_of = np.zeros(len(ids), int); uid, w = np.unique(ids, return_inverse=True); sheet_of[:] = np.array([own[int(i)] for i in uid])[w]; q = G.around(v); jt = (q[:, 0] >= 0) & (q == sheet_of[:, None]).any(1); b_ = np.where(jt, q[np.arange(len(q)), np.abs(Rn[q] - Rn[sheet_of][:, None]).argmax(1)], -1); jt &= b_ != sheet_of; b_[~jt] = -1
    def RT(sh_): m_ = mat[sh_]; r = slab(m_[:, 0], m_[:, 1] / w0, m_[:, 2], c, k0); return te * r[2] + (1 - te) * r[3], sh * (te * -r[0] + (1 - te) * r[1])
    Ta, Ra = RT(sheet_of); Tb, Rb = RT(np.maximum(b_, 0)); Tb = np.where(jt, Tb, 1.); Rb = np.where(jt, Rb, 0.); weak = jt & (np.abs(Rn[sheet_of]) < np.abs(Rn[np.maximum(b_, 0)])); lit = dot(ko, N) > 0; S = np.where(weak & lit, -S, S); M = np.where(weak & ~lit, -M, M)
    low = (Tb - Ta) * S + (Ra - Rb) * M; size = (abs(Tb - Ta) * abs(S) + abs(Ra - Rb) * abs(M)); COUNT["small"] += int((abs(low) < .05 * size).sum()); A = np.stack([np.where(jt, 0, S), -Ta * S, Ra * M, np.where(jt, Tb * S, 0), -Rb * M]); tab = np.where(jt, b_, -1)
    if both.any():                                                 # both faces lit: rim_pairs.py has added the two rims, so the factor is for their sum; places 3 and 4 hold the second face
        h = np.flatnonzero(both); n2 = -N2[h] * np.sign(dot(ki[h], N2[h]) + 1e-12)[:, None]; f1 = np.arctan2(-dot(ki[h], n2), -dot(ki[h], I2[h])) % (2 * np.pi); f2 = np.arctan2(dot(ko[h], n2), dot(ko[h], I2[h])) % (2 * np.pi); S2, M2 = SM(f2, f1, (k0 * s1 * s2 / (s1 + s2) * sb2)[h]); x = np.cross(ki[h], n2); q = np.linalg.norm(x, axis=1, keepdims=True); w = np.where(q > 1e-4, dot(el[h], x / (q + 1e-12))[:, None] ** 2, 1.)[:, 0]
        m_ = mat[sheet_of[h]]; r = slab(m_[:, 0], m_[:, 1] / w0, m_[:, 2], np.abs(dot(ki[h], n2)), k0); T2 = w * r[2] + (1 - w) * r[3]; R2 = sh[h] * (w * -r[0] + (1 - w) * r[1]); A[0, h] += S2; A[3, h] = -T2 * S2; A[4, h] = R2 * M2; low[h] += (1 - T2) * S2 + R2 * M2; tab[h] = sheet_of[h]; COUNT["both"] += len(h)
    low = np.where(abs(low) < 1e-6 * size + 1e-12, 1e-6 * size + 1e-12, low); C = A / low
    # second face of a box or of a wall corner behind the own sheet: past the corner the wave crosses both (CORNERS)
    tc = np.full(len(p), -1); cc = np.abs(dot(ki, I))
    if CORNERS[0]:
        tc = np.where(~jt & (dot(ki, I) < -1e-3), cover(G, v - .01 * N, np.abs(I).argmax(1)), -1); m = tc >= 0
        if m.any():
            m_ = mat[tc[m]]; r = slab(m_[:, 0], m_[:, 1] / w0, m_[:, 2], cc[m], k0); x = np.cross(ki[m], I[m]); q = np.linalg.norm(x, axis=1, keepdims=True); w = np.where(q > 1e-4, dot(el[m], x / (q + 1e-12))[:, None] ** 2, 1.)[:, 0]; Tc = np.zeros(len(p), complex); Tc[m] = w * r[2] + (1 - w) * r[3]; C = np.concatenate([C, (np.where(m, C[1] * Tc, 0))[None]]); C[1] = np.where(m, 0, C[1]); COUNT["corners"] += int(m.sum())
    if len(C) == 5: C = np.concatenate([C, np.zeros((1, len(p)), complex)])
    COUNT["edges"] += len(p); COUNT["joint"] += int(jt.sum()); _S["last"] = dict(p=p, d=d, S=S, M=M, low=low, s1=s1, s2=s2, sb=np.sqrt(sb2), jt=jt, C=C, soft=soft)
    return p, d, v, N, I, ids, (tab, both), tc, c, cc, C, names, own


def cover(G, p, axis):
    """Sheet number of the plane of this axis that holds the point, -1 where there is none"""
    r = np.full(len(p), -1)
    for ax, (at, T) in G.ax.items():
        j = np.flatnonzero(axis == ax)
        if not len(j): continue
        x = p[j, ax]; i = np.abs(x[:, None] - at[None]).argmin(1); ok = np.abs(x - at[i]) < seams.TOL; u = np.delete(p[j], ax, 1)
        for k in np.unique(i[ok]): g = ok & (i == k); a, b, m = T[k]; r[j[g]] = m[np.searchsorted(a, u[g, 0], "right"), np.searchsorted(b, u[g, 1], "right")]
    return r


def factors(W, sc, objs, xml, n, a, inter, objects, verts, start, TT):
    """depth of the edge, path numbers, table places (5, edge), angles to the own and to the second face, coefficients (6, edge)"""
    key = (len(n), inter.shape, int(n[0]) if len(n) else 0, int(n[-1]) if len(n) else 0, W.POL, CORNERS[0])
    if _S.get("geo_key") != key: _S["geo"] = geometry(W, sc, objs, xml, n, a, inter, objects, verts, start); _S["geo_key"] = key      # emptied when a new window starts
    if _S["geo"] is None: return None
    p, d, v, N, I, ids, (b_, both), tc, c, cc, C, names, own = _S["geo"]
    # tables: own sheet by object, neighbour by one object of that sheet; block walls by group and place, as in hollow.py
    solid = Q.MODE == "solid"; D = V.OUT["depth"] if V.OUT else max(w["at"] for w in V.WALLS if w["name"] == "back"); home = (v[:, 0] > -.05) & (v[:, 0] < (V.OUT["width"] if V.OUT else 15.0) + .05) & (v[:, 1] > -.05) & (v[:, 1] < D + .05); T = np.zeros((5, len(p)), int); rep = {}; level = (np.abs(N[:, 2]) > .5).astype(int); lev2 = (np.abs(I[:, 2]) > .5).astype(int)
    for i, k in names.items(): rep.setdefault(own[i], k)
    for z_, who, lv in ((0, ids, level), (2, b_, np.where(both, lev2, level)), (4, tc, lev2)):      # one look-up per sheet, place and position, not per path
        g = np.flatnonzero(who >= 0)
        if not len(g): continue
        u, w = np.unique(who[g] * 4 + 2 * home[g] + lv[g], return_inverse=True); q = []
        for x in u: k = names[int(x // 4)] if z_ == 0 else rep[int(x // 4)]; o = objs[k]; t = o.get("grp") or "in"; q.append(tables(W, o, (("nb" if t == "out" and not (x & 2) else t) if o["mat"] == "hollow_block" else None), TT, solid, int(x & 1)))
        T[z_:min(z_ + 2, 5), g] = np.array(q).T[:5 - z_, w]
    ang = lambda x: np.degrees(np.arccos(np.clip(x, 0, 1))); return p, d, T, (ang(c), ang(cc), ang(np.where(both, cc, c))), C


def rim(got, N, TT):
    """What the card loop needs per path: edge or not, angle place and weight, tables, coefficients, second angle"""
    R = [np.full(N, -1), np.zeros(N, int), np.zeros(N, np.float32), np.zeros((5, N), int), np.zeros((6, N), complex), None]
    if got:
        p, d, T, (an, a2, a3), C = got; put = lambda x: np.clip(x / (Q.ANG[1] - Q.ANG[0]), 0, len(Q.ANG) - 1.001); x = put(an); R[0][p] = d; R[1][p] = x.astype(int); R[2][p] = x - x.astype(int); R[3][:, p] = T; R[4][:, p] = C; y3 = put(a3); mid = sum(C[h + 1] * TT_at(TT, T[h], x if h < 2 else y3) for h in range(4)) + C[0]; R.append((np.zeros(N, int), np.zeros(N, np.float32))); R[6][0][p] = y3.astype(int); R[6][1][p] = y3 - y3.astype(int)
        if np.abs(C[5]).any(): y = put(a2); i2, w2 = np.zeros(N, int), np.zeros(N, np.float32); i2[p] = y.astype(int); w2[p] = y - y.astype(int); R[5] = (i2, w2); mid = mid + C[5] * TT_at(TT, T[0], x) * TT_at(TT, T[4], y)
        COUNT["capped"] += int((abs(mid) > CAP).sum())
    return R


def hook(W):
    """One wrapper round run_window, put in once and never taken out: keeps the places of senders and receivers per pair and empties the kept geometry. So switch and switch_H work in any order"""
    if getattr(W.run_window, "_rims", False): return
    old = W.run_window
    def window(xml, objs, txw, rxw, *k, **o):
        t, r = (np.array([q[:3] for q in x], float) for x in (txw, rxw)); same = np.array([q[3] for q in rxw])[:, None] == np.array([q[3] for q in txw])[None]; i, j = np.nonzero((abs(r[:, None, 0] - t[None, :, 0]) <= W.PANEL_W) & same); _S["rx"] = r[i]; _S["geo_key"] = _S["sc"] = None; _H.update(tx=t[j], xml=xml); return old(xml, objs, txw, rxw, *k, **o)
    window._rims = True; W.run_window = window; seams.scene_planes = kept_planes


def switch(W, on=True):
    if on and "card" not in _S:
        s = inspect.getsource(Q.card); q = "        dr.eval(re, im_)\n"; assert s.count(q) == 1
        s = s.replace(q, """        if (RIM[0][c] >= 0).any():                                      # edges: c0 + sum of c * table
            on = g(RIM[0][c], I, np.int32) >= 0; y = g(RIM[2][c]); i_ = g(RIM[1][c], U, np.uint32); r = g(RIM[4][0, c].real); z = g(RIM[4][0, c].imag)
            i3 = g(RIM[6][0][c], U, np.uint32); y3 = g(RIM[6][1][c])
            for h in range(4):
                w_ = y if h < 2 else y3; j = (g(RIM[3][h, c], U, np.uint32) * na + (i_ if h < 2 else i3)) * nf + f; x1 = dr.lerp(dr.gather(F, tr, j, on), dr.gather(F, tr, j + nf, on), w_); x2 = dr.lerp(dr.gather(F, ti, j, on), dr.gather(F, ti, j + nf, on), w_); c1, c2 = g(RIM[4][h + 1, c].real), g(RIM[4][h + 1, c].imag); r += c1 * x1 - c2 * x2; z += c1 * x2 + c2 * x1
            if RIM[5] is not None:
                y2 = g(RIM[5][1][c]); i2 = g(RIM[5][0][c], U, np.uint32); look = lambda t, i, w: [dr.lerp(dr.gather(F, q_, (g(t, U, np.uint32) * na + i) * nf + f, on), dr.gather(F, q_, (g(t, U, np.uint32) * na + i) * nf + f + nf, on), w) for q_ in (tr, ti)]
                a1, a2 = look(RIM[3][0, c], i_, y); b1, b2 = look(RIM[3][4, c], i2, y2); x1, x2 = a1 * b1 - a2 * b2, a1 * b2 + a2 * b1; c1, c2 = g(RIM[4][5, c].real), g(RIM[4][5, c].imag); r += c1 * x1 - c2 * x2; z += c1 * x2 + c2 * x1
            big = dr.sqrt(r * r + z * z); cut = dr.minimum(1., CAP_ / dr.maximum(big, 1e-9)); r *= cut; z *= cut; re, im_ = dr.select(on, re * r - im_ * z, re), dr.select(on, re * z + im_ * r, im_)
""" + q); g = dict(vars(Q)); g.update(CAP_=CAP); exec(compile(s, "hollow_rims", "exec"), g); _S.update(card=g["card"], g=g, plain=Q.card, sums=Q.sums)
        def sums(*k): _S["args"] = k; return _S["sums"](*k)
        def card(a, tau, df, ev, i0, w1, TT, who, pairs, **o):
            import time; t0 = time.time(); W_, sc, objs, xml, n, _, _, inter, objects, verts, start = _S["args"]; N = len(tau); got = factors(W_, sc, objs, xml, n, a, inter, objects, verts, start, TT)
            RIM = rim(got, N, TT)
            if got: ev = ev.copy(); ev[got[1], got[0]] = -1
            _S["g"]["RIM"] = RIM; COUNT["seconds"] += time.time() - t0; return _S["card"](a, tau, df, ev, i0, w1, TT, who, pairs, **o)
        _S["new"] = (card, sums)
    if "card" in _S: Q.card, Q.sums = _S["new"] if on else (_S["plain"], _S["sums"]); hook(W)
    ON[0] = bool(on)


def kept_planes(xml, sc, names, _f=seams.scene_planes):
    """seams.scene_planes reads every material from the card; once per scene is enough, seams.py and this file ask for the same"""
    if _S.get("sc") is not sc or _S.get("sc_key") != (xml, len(names)): _S["planes"] = _f(xml, sc, names); _S["sc"], _S["sc_key"] = sc, (xml, len(names))
    return _S["planes"]


def TT_at(TT, t, x):
    """Table value at the middle tone and the nearest angle, for counting only"""
    o = np.zeros(len(t), complex)
    for q in np.unique(t): m = t == q; o[m] = TT[q][np.round(x[m]).astype(int), TT[q].shape[1] // 2]
    return o


def passage(W, t, eps, axis, block):
    """What walk.py itself puts on a wave through this sheet at every tone, against 3.2 GHz: (tone, angle). Asks walk.slab_delay and reads BLOCK_SLOPE, so both stay defined there only"""
    f = W.FREQS; df = (f - W.FC)[:, None]; x = np.zeros(len(Q.ANG))
    if eps is not None and axis is not None:
        a = np.radians(Q.ANG); v = np.zeros((1, 1, 1, len(a), 3), np.float32); v[..., 0] = np.cos(a); v[..., 1] = np.sin(a); one = np.ones((1, 1, 1, len(a)), int); x = np.asarray(W.slab_delay(one, one * W.REFR, v, np.zeros((1, 3), np.float32), {1: (t, eps, 0)})).ravel()
    return np.exp(-2j * np.pi * df * x / C0) * (np.exp(-W.BLOCK_SLOPE * df * t) if block and W.HARD else 1.)


def edge_tones(a, tau, FREQS, FC, n, tone_sums):
    """fast_sum.tone_sums with the right passage term at every edge: H itself. At FC nothing changes"""
    import time; t0 = time.time(); W, sc, objs, xml = (_H[k] for k in ("W", "sc", "objs", "xml")); inter, objects, verts, start = _H["paths"]; TT = []; mode = (Q.MODE, DELAY[0]); Q.MODE, DELAY[0] = "solid", True
    assert len(W.POL) == 1, "edge_tones: one polarisation at a time"
    try: got = factors(W, sc, objs, xml, n, a, inter, objects, verts, start, TT)
    finally: Q.MODE, DELAY[0] = mode
    if not got: return tone_sums(n, a, tau, FREQS, FC)
    p = got[0]; b = a.copy(); b[p] = 0; u, h = tone_sums(n, b, tau, FREQS, FC); o = np.argsort(p, kind="stable"); p = p[o]; who, back = np.unique(n[p], return_inverse=True); g = (np.arange(len(p)), got[1][o], got[2][:, o], tuple(x[o] for x in got[3]), got[4][:, o])
    _S["g"]["RIM"] = rim(g, len(p), TT); e = _S["card"](a[p], tau[p], FREQS - FC, np.full((1, len(p)), -1), np.zeros((1, len(p)), int), np.zeros((1, len(p)), np.float32), TT, back, len(who)); h = np.array(h); h[np.searchsorted(u, who)] += e; COUNT["seconds"] += time.time() - t0; return u, h


def switch_H(W, on=True):
    """Hooks into walk.run_window without a change of its text: EDGE_TONES. W = the walk module"""
    import fast_sum
    if on and "new" not in _H:
        if "card" not in _S: switch(W, True); switch(W, False)
        _H.update(W=W, keep=fast_sum.keep_first, sums=fast_sum.tone_sums, mat=W.materials)
        def mat(sc, objs): _H.update(sc=sc, objs=objs); return _H["mat"](sc, objs)
        def keep(n, tau, inter, objects, verts, *k): q = _H["keep"](n, tau, inter, objects, verts, *k); _H["paths"] = inter[:, q], objects[:, q], verts[:, q], _H["tx"][n[q]]; return q
        def sums(n, a, tau, f, fc, *k): return edge_tones(a, tau, f, fc, n, _H["sums"])
        _H["new"] = keep, sums, mat
    if "new" in _H:
        fast_sum.keep_first, fast_sum.tone_sums, W.materials = _H["new"] if on else (_H["keep"], _H["sums"], _H["mat"])
        hook(W)
    H_ON[0] = bool(on)


H_ON = [False]
