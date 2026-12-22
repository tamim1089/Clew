mkdir -p /content/rd; cd /content/rd; rm -f *.py
cat > hollow_rims.py <<'EOF_RD'
"""H_hollow at edges. hollow.py treats an edge as a reflection (strength times R hollow / R solid). An edge needs (Tb - Ta) S + (Ra - Rb) M with the values of its own sheet a and of the neighbour b in the same plane (air at a free rim), S = d1 + d2, M = d3 + d4 (half plane). Simulated.
Here every edge touch is multiplied by [(Tb' - Ta') S + (Ra' - Rb') M] / [(Tb - Ta) S + (Ra - Rb) M]: below as Sionna used it at 3.2 GHz (joints.py), above with the tables of hollow.py at every tone. S and M come from the path's points and stay at 3.2 GHz, as in H.
Written out per path the factor is c0 + c1 rTa(f) + c2 rRa(f) + c3 rTb(f) + c4 rRb(f), so the card only looks up tables. Near a zero of the lower part the factor is capped (CAP), counted in COUNT.
Approximate: a box corner is taken as one rim of the face found first; field upright or level as sent (POL), without the turns on the way; tables of block walls hold for the field along the wall, as in hollow.py.
OFF by default: HOLLOW_RIMS=1 or switch(W, True), W = the walk module. Needs JOINTS=1, HOLLOW=1, card loop. With HOLLOW_TABLE=solid all ratios are 1 and the factor is 1."""
import inspect, os, textwrap, numpy as np
from scipy.special import fresnel
import hollow as Q, seams, villa as V                          # joints is imported later: walk.py must load its repairs in its own order
C0 = Q.C0; CAP = 10.; COUNT = dict(edges=0, joint=0, capped=0, no_face=0, small=0, seconds=0.); ON = [False]; _S = {}; DELAY = [False]      # DELAY: solid table, but T of the own slab with walk.py's delay and loss slope at every tone (repair of H itself)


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


def tables(W, o, block, TT, solid):
    """Places in TT of (ratio T, ratio R) for one sheet; the ratio of T is against the value at 3.2 GHz alone, because walk.py puts no slab delay on an edge"""
    f = W.FREQS; df = f - W.FC; key = ("rim", block or (o["mat"], o["t"], o["eps"] if o["axis"] else None), solid, DELAY[0], id(Q.ratios(W)))
    if key not in _S:
        s = np.sin(np.radians(Q.ANG)); c = np.cos(np.radians(Q.ANG)); one = np.ones((len(Q.ANG), len(f)), np.complex64)
        if solid and DELAY[0] and block: r = Q.ratios(W)[block]; _S[key] = ((r[5] / r[5][np.argmin(abs(df))][None]).T.astype(np.complex64), one.copy())
        elif solid and DELAY[0] and o['eps'] is not None and o['axis'] is not None: _S[key] = (np.exp(-2j * np.pi * df[:, None] / C0 * o['t'] * (np.sqrt(np.maximum(o['eps'] - s ** 2, 1e-6)) - c)).T.astype(np.complex64), one.copy())
        elif solid: _S[key] = (one, one)
        elif block: r = Q.ratios(W)[block]; i = np.argmin(abs(df)); R0, T0 = r[4], r[5]; _S[key] = ((r[3] / T0[i][None]).T.astype(np.complex64), r[0].T)
        elif not Q.OTHERS or not (o["mat"] in V.CUSTOM or o["mat"].startswith("itu_")): _S[key] = (one, one)
        else:
            r, t = Q.sheet(W, o, 0)
            if o["eps"] is not None and o["axis"] is not None: t = t * np.exp(-2j * np.pi * df[:, None] / C0 * o["t"] * (np.sqrt(np.maximum(o["eps"] - s ** 2, 1e-6)) - c))
            _S[key] = (t.T.astype(np.complex64), r.T)
    out = []
    for x in _S[key]:
        j = next((q for q in range(len(TT)) if TT[q] is x), None)
        if j is None: j = len(TT); TT.append(x)
        out.append(j)
    return out


def factors(W, sc, objs, xml, n, a, inter, objects, verts, start, TT):
    """depth of the edge (-1 none), path numbers, table places (4, edge), angle, coefficients (5, edge)"""
    import joints; assert joints.ON[0], "hollow_rims needs JOINTS=1"
    kind = inter == 8; p = np.flatnonzero(kind.any(0)); d = kind[:, p].argmax(0)
    if not len(p): return None
    v = verts[d, p].astype(float); X = np.concatenate([start[None].astype(float), verts.astype(float)]); before = X[d, p]; last = inter.shape[0]; rx = _S["rx"][n[p]]; nxt = rx.copy(); m = d + 1 < last; m[m] = inter[d[m] + 1, p[m]] > 0; nxt[m] = verts[d[m] + 1, p[m]]
    s1 = np.zeros(len(p)); s2 = np.zeros(len(p)); prev = start[p].astype(float)
    for q in range(last): on = inter[q, p] > 0; w = verts[q, p].astype(float); g = np.linalg.norm(w - prev, axis=1); s1 += np.where(on & (q <= d), g, 0); s2 += np.where(on & (q > d), g, 0); prev = np.where(on[:, None], w, prev)
    s2 += np.linalg.norm(rx - prev, axis=1); ki = v - before; ko = nxt - v; ki /= np.linalg.norm(ki, axis=1, keepdims=True); ko /= np.linalg.norm(ko, axis=1, keepdims=True)
    names = {int(sc.get(k).object_id): k for k in objs}; P = dict(seams._scene["P"]); G, own, mat, Rn, w0 = joints._S["table"]; ids = objects[d, p].astype(np.int64); N, E, I = np.zeros((3, len(p), 3)); ok = np.zeros(len(p), bool)
    for i in np.unique(ids):
        r = np.array(P[names[int(i)]], float).reshape(-1, 6); j = np.flatnonzero(ids == i); best = np.full(len(j), .006)
        for ax, at, u0, u1, v0, v1 in r:
            ax = int(ax); o = [x for x in range(3) if x != ax]; y = v[j]; off = abs(y[:, ax] - at); u, z = y[:, o[0]], y[:, o[1]]; inn = (off < .004) & (u > u0 - .004) & (u < u1 + .004) & (z > v0 - .004) & (z < v1 + .004); far = np.stack([abs(u - u0), abs(u - u1), abs(z - v0), abs(z - v1)]); e = far.argmin(0); b = inn & (far.min(0) + off < best - 1e-4)
            for q in range(4):
                h = j[b & (e == q)]; N[h] = E[h] = I[h] = 0; N[h, ax] = 1; I[h, o[q // 2]] = 1 - 2 * (q % 2); E[h, o[1 - q // 2]] = 1; ok[h] = True
            best = np.where(b, far.min(0) + off, best)
    COUNT["no_face"] += int((~ok).sum()); k_ = np.flatnonzero(ok); p, d, v, ki, ko, s1, s2, ids, N, E, I = (x[k_] for x in (p, d, v, ki, ko, s1, s2, ids, N, E, I))
    if not len(p): return None
    N *= -np.sign((ki * N).sum(1) + 1e-12)[:, None]; dot = lambda x, y: (x * y).sum(1); phip = np.arctan2(-dot(ki, N), -dot(ki, I)) % (2 * np.pi); phi = np.arctan2(dot(ko, N), dot(ko, I)) % (2 * np.pi); sb2 = np.maximum(1 - dot(ki, E) ** 2, 1e-6); k0 = 2 * np.pi * W.FC / C0; S, M = SM(phi, phip, k0 * s1 * s2 / (s1 + s2) * sb2)
    z = np.array([0, 0, 1.]); el = np.cross(ki, z); el /= np.linalg.norm(el, axis=1, keepdims=True) + 1e-9; el = np.cross(el, ki) if W.POL[0] == "V" else el
    te = np.cross(ki, N); q = np.linalg.norm(te, axis=1, keepdims=True); te = np.where(q > 1e-4, dot(el, te / (q + 1e-12))[:, None] ** 2, 1.)[:, 0]; soft = np.clip(dot(el, E) ** 2 / sb2, 0, 1); c = np.abs(dot(ki, N)); sh = 1 - 2 * soft
    sheet_of = np.array([own[int(i)] for i in ids]); q = G.around(v); jt = (q[:, 0] >= 0) & (q == sheet_of[:, None]).any(1); b_ = np.where(jt, q[np.arange(len(q)), np.abs(Rn[q] - Rn[sheet_of][:, None]).argmax(1)], -1); jt &= b_ != sheet_of; b_[~jt] = -1
    def RT(sh_): m_ = mat[sh_]; r = slab(m_[:, 0], m_[:, 1] / w0, m_[:, 2], c, k0); return te * r[2] + (1 - te) * r[3], sh * (te * -r[0] + (1 - te) * r[1])
    Ta, Ra = RT(sheet_of); Tb, Rb = RT(np.maximum(b_, 0)); Tb = np.where(jt, Tb, 1.); Rb = np.where(jt, Rb, 0.); weak = jt & (np.abs(Rn[sheet_of]) < np.abs(Rn[np.maximum(b_, 0)])); lit = dot(ko, N) > 0; S = np.where(weak & lit, -S, S); M = np.where(weak & ~lit, -M, M)
    low = (Tb - Ta) * S + (Ra - Rb) * M; size = (abs(Tb - Ta) * abs(S) + abs(Ra - Rb) * abs(M)); COUNT["small"] += int((abs(low) < .05 * size).sum()); low = np.where(abs(low) < 1e-6 * size + 1e-12, 1e-6 * size + 1e-12, low); C = np.stack([np.where(jt, 0, S), -Ta * S, Ra * M, np.where(jt, Tb * S, 0), -Rb * M]) / low
    # tables: own sheet by object, neighbour by one object of that sheet; block walls by group and place, as in hollow.py
    solid = Q.MODE == "solid"; D = V.OUT["depth"] if V.OUT else max(w["at"] for w in V.WALLS if w["name"] == "back"); home = (v[:, 0] > -.05) & (v[:, 0] < 15.05) & (v[:, 1] > -.05) & (v[:, 1] < D + .05); T = np.zeros((4, len(p)), int); rep = {}
    for i, k in names.items(): rep.setdefault(own[i], k)
    for z_, who in ((0, [names[int(i)] for i in ids]), (2, [rep.get(int(x), "") for x in b_])):
        who = np.array(who)
        for k in np.unique(who):
            if not k: T[z_:z_ + 2, who == k] = 0; continue
            for h in (True, False):
                m = (who == k) & (home == h)
                if m.any(): o = objs[k]; g = o.get("grp") or "in"; T[z_:z_ + 2, m] = np.array(tables(W, o, (("nb" if g == "out" and not h else g) if o["mat"] == "hollow_block" else None), TT, solid))[:, None]
    COUNT["edges"] += len(p); COUNT["joint"] += int(jt.sum()); _S["last"] = dict(p=p, d=d, S=S, M=M, low=low, s1=s1, s2=s2, sb=np.sqrt(sb2), jt=jt, C=C, soft=soft); return p, d, T, np.degrees(np.arccos(np.clip(c, 0, 1))), C


def switch(W, on=True):
    if on and "card" not in _S:
        s = inspect.getsource(Q.card); q = "        dr.eval(re, im_)\n"; assert s.count(q) == 1
        s = s.replace(q, """        if (RIM[0][c] >= 0).any():                                      # edges: c0 + sum of c * table
            on = g(RIM[0][c], I, np.int32) >= 0; y = g(RIM[2][c]); i_ = g(RIM[1][c], U, np.uint32); r = g(RIM[4][0, c].real); z = g(RIM[4][0, c].imag)
            for h in range(4):
                j = (g(RIM[3][h, c], U, np.uint32) * na + i_) * nf + f; x1 = dr.lerp(dr.gather(F, tr, j, on), dr.gather(F, tr, j + nf, on), y); x2 = dr.lerp(dr.gather(F, ti, j, on), dr.gather(F, ti, j + nf, on), y); c1, c2 = g(RIM[4][h + 1, c].real), g(RIM[4][h + 1, c].imag); r += c1 * x1 - c2 * x2; z += c1 * x2 + c2 * x1
            big = dr.sqrt(r * r + z * z); cut = dr.minimum(1., CAP_ / dr.maximum(big, 1e-9)); r *= cut; z *= cut; re, im_ = dr.select(on, re * r - im_ * z, re), dr.select(on, re * z + im_ * r, im_)
""" + q); g = dict(vars(Q)); g.update(CAP_=CAP); exec(compile(s, "hollow_rims", "exec"), g); _S.update(card=g["card"], g=g, plain=Q.card, sums=Q.sums, window=W.run_window)
        def window(xml, objs, txw, rxw, *k, **o):
            t, r = (np.array([q[:3] for q in x], float) for x in (txw, rxw)); same = np.array([q[3] for q in rxw])[:, None] == np.array([q[3] for q in txw])[None]; i, j = np.nonzero((abs(r[:, None, 0] - t[None, :, 0]) <= W.PANEL_W) & same); _S["rx"] = r[i]; return _S["window"](xml, objs, txw, rxw, *k, **o)
        def sums(*k): _S["args"] = k; return _S["sums"](*k)
        def card(a, tau, df, ev, i0, w1, TT, who, pairs, **o):
            import time; t0 = time.time(); W_, sc, objs, xml, n, _, _, inter, objects, verts, start = _S["args"]; N = len(tau); got = factors(W_, sc, objs, xml, n, a, inter, objects, verts, start, TT)
            RIM = [np.full(N, -1), np.zeros(N, int), np.zeros(N, np.float32), np.zeros((4, N), int), np.zeros((5, N), complex)]
            if got: p, d, T, an, C = got; ev = ev.copy(); ev[d, p] = -1; x = np.clip(an / (Q.ANG[1] - Q.ANG[0]), 0, len(Q.ANG) - 1.001); RIM[0][p] = d; RIM[1][p] = x.astype(int); RIM[2][p] = x - x.astype(int); RIM[3][:, p] = T; RIM[4][:, p] = C; COUNT["capped"] += int((abs(sum(C[h + 1] * TT_at(TT, T[h], x) for h in range(4)) + C[0]) > CAP).sum())
            _S["g"]["RIM"] = RIM; COUNT["seconds"] += time.time() - t0; return _S["card"](a, tau, df, ev, i0, w1, TT, who, pairs, **o)
        _S["new"] = (card, sums, window)
    if "card" in _S: Q.card, Q.sums, W.run_window = _S["new"] if on else (_S["plain"], _S["sums"], _S["window"])
    ON[0] = bool(on)


def TT_at(TT, t, x):
    """Table value at the middle tone and the nearest angle, for counting only"""
    o = np.zeros(len(t), complex)
    for q in np.unique(t): m = t == q; o[m] = TT[q][np.round(x[m]).astype(int), TT[q].shape[1] // 2]
    return o
EOF_RD
cat > hollow_rims_size.py <<'EOF_RD'
"""Size of two repairs in a real window: H_hollow at rims (hollow_rims.py) and H at rims with the slab delay per tone (hollow_rims.py, DELAY). dB under the outer wall echo, beside a second seed. Simulated. Usage: python hollow_rims_size.py <out.json>"""
import os, sys, time, json, gc; os.environ["HOLLOW"] = "1"; os.environ["HARD"] = "1"; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np, walk_hollow as K, around as A, villa as V, hollow as Q, hollow_rims as X, drjit as dr
Q.ratios(K); os.environ["VILLA"] += f"_er{os.getpid()}"; K.YAW_DEG = A.YAW["back"]; xml, objs = K.build("A_bnd"); K.PANEL_W = 99; rays = int(os.environ["RAYS"]); F = K.FREQS; w = np.hanning(len(F)); G = np.arange(0, 16, .02); Z = np.exp(2j * np.pi * np.outer(G, F) * 2 / Q.C0) / len(F); prof = lambda h: (np.array(h).reshape(-1, len(F)) * w) @ Z.T; L = lambda x: float(20 * np.log10(x + 1e-15)); rms = lambda x: np.sqrt((np.abs(x) ** 2).mean()); res = []
for g, x in (("window", 10.56), ("window", 9.02), ("window", .98), ("plain wall", 2.5), ("plain wall", 6.), ("plain wall", 13.5)):
    tx = [(*p, "p") for p in A.to_house("back", [(x, -A.DIST, 2.)])]; rx = [(*p, "p") for p in A.to_house("back", [(x + .025 + u, -A.DIST, z) for z in (2., 2.3) for u in np.linspace(-.85, .85, 9)])]; H, B, sec = {}, {}, {}
    for n, seed, rims, delay in (("warm", 42, 0, 0), ("old", 42, 0, 0), ("old 43", 43, 0, 0), ("new", 42, 1, 0), ("new 43", 43, 1, 0), ("delay", 42, 1, 1), ("delay 43", 43, 1, 1)):
        if n == "warm" and res: continue
        K.SEED = seed; Q.MODE = "solid" if delay else "hollow"; Q.OTHERS = not delay; X.DELAY[0] = bool(delay); X.switch(K, bool(rims)); gc.collect(); dr.flush_malloc_cache(); t = time.time(); h, _ = K.run_window(xml, objs, tx, rx, 8, rays); sec[n] = round(time.time() - t, 1); H[n], B[n] = prof(h), prof(K.H_HOLLOW)
    d = G - A.DIST; cut = lambda h, top: [round(L(rms(h[:, (d >= a) & (d < b)]) / top)) for a, b in ((.5, 2), (2, 4), (4, 7), (7, 10))]; at = np.abs(d) < .3; t1, t2 = np.abs(H["old"][:, at]).max(), np.abs(B["old"][:, at]).max()
    r = dict(group=g, x=x, H=cut(H["old"], t1), H_seed=cut(H["old 43"] - H["old"], t1), H_delay=cut(B["delay"] - H["delay"], t1), H_delay_seed=cut(B["delay 43"] - B["delay"], t1), hollow=cut(B["old"], t2), hollow_seed=cut(B["old 43"] - B["old"], t2), hollow_rims=cut(B["new"] - B["old"], t2), hollow_rims_seed=cut(B["new 43"] - B["new"], t2), seconds=sec); res.append(r); print(r, flush=True)
print("counts", X.COUNT); json.dump(res, open(sys.argv[1], "w"))
EOF_RD
cd /content/clew; md5sum sim/walk_hollow.py sim/hollow.py sim/joints.py sim/rim_pairs.py; export VILLA=G501 HARD=1 SIDE=back FB_DB=20 ELEMENT=tr38901 DIFFRACTION=1 FAST=1 OMP_NUM_THREADS=2 RAY_PASS=$(cat /content/ray_pass 2>/dev/null || echo 0.8) RAYS=4000000 SPEC_TABLE=134217728 PYTHONPATH=/content/rd:/content/clew/sim:/content/clew/sim/lab
O=/content/out/results/oneside/around/profile/edge_rule; mkdir -p $O; flock /content/gpu_test.lock python3 -W ignore /content/rd/hollow_rims_size.py $O/hollow_rims_size.json 2>&1 | tee $O/hollow_rims_size.txt & P=$!
while kill -0 $P 2>/dev/null; do u=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | awk -F', ' -v p="$(pgrep -f '/content/rd/hollow_rims_size.py' | tr '\n' ' ')" 'BEGIN{n=split(p,q," "); for(i in q) k[q[i]]=1} k[$1]{print $2}' | sort -n | tail -1); [ "${u:-0}" -gt "${top:-0}" ] && top=$u; [ "${u:-0}" -gt 5000 ] && { echo "over 5000 MiB, I stop myself"; kill $(pgrep -f '/content/rd/hollow_rims_size.py'); }; sleep 1; done; echo "most card memory $top MiB"
rm -rf data/oneside/scene_A_bnd_vG501_er*; echo END
