"""Free end of a sheet: echo strength from the full field solver (sim/lab/edge_table.py) in place of the tracer's edge formula, which is 0.5 to 11 dB too strong for sheets that let waves through. Simulated.
Free ends only: no joints, no box corners. Only where the wave comes and goes on the same side of the sheet, nearly the same way: full weight up to 15 degrees between the two, none from 45 degrees on, straight line between. Sheets without a table keep the old formula.
How: factor of hollow_rims.py plus (table - formula) / formula. The two table places of the neighbour sheet are free at a free end and carry it, one for the field along the edge, one across. Table = difference to the formula at 1.5 m, so the change with distance near the mirror direction stays that of the formula.
Second switch DOOR (DOOR_TAB=1 or DOOR[0] = True), for door leaves only. A leaf is a closed box of two 2 cm skins, so the tracer adds box corners where the end of 4 cm of solid wood is. Here the corner on the side of the sender gets the strength of the 4 cm sheet from the table, the corner behind it nothing. Up to 30 degrees between the way in and the way out, else as before. R in the formula: r_te along, r_tm across, as in hollow_rims.py. Other boxes stay as they are.
OFF by default: EDGE_TAB=1 or ON[0] = True after install(). Table file: data of edge_table.py packed by edge_table_check.py pack."""
import inspect, os, numpy as np, hollow_rims as X
ON = [False]; DOOR = [False]; LOW2 = os.environ.get('DOOR_LOW', 'both'); COUNT = dict(free=0, used=0, weight=0., door=0, door_front=0, door_behind=0); _S = {}; FILE = os.environ.get("EDGE_TAB_FILE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "edge_tab.npz"))


def load():
    if "t" not in _S: q = np.load(FILE); _S["t"] = {k: q[k] for k in q.files}
    return _S["t"]


def sheet_of(o):
    """which table: by thickness and by material, block walls by thickness alone (their eps changes a little from villa to villa)"""
    n = {("hollow_block", 100): "in10", ("hollow_block", 200): "out20", ("door_wood", 20): "wood2", ("door_wood", 40): "wood4", ("itu_wood", 30): "wood3"}.get((o["mat"], round(o["t"] * 1000))); return n if n and f"{n}_0" in load() and f"{n}_1" in load() else None


def tabs(TT, n, m, side, whole=False):
    """place in TT of the correction of one sheet: angle grid of hollow.py, all tones, already divided by the common factor of the formula"""
    k = ("edge_tab", n, m, side, whole)
    if k not in _S or _S[k][0] is not TT or _S[k][1] >= len(TT):
        q = load(); a, d = q.get(f"{n}_angles", q["angles"]), q[f"{n}_{m}" + ("_plus" if whole else "")]; x = side * np.minimum(X.Q.ANG, 88.); TT.append(np.array([np.interp(x, a, d[:, i].real) + 1j * np.interp(x, a, d[:, i].imag) for i in range(d.shape[1])]).T.astype(np.complex64)); _S[k] = (TT, len(TT) - 1)
    return _S[k][1]


def boxes(names):
    """bounds of every door leaf, from the scene's own rectangles"""
    P = dict(X.seams._scene["P"]); o = {}
    for i, k in names.items():
        if "door" in k and k in P:
            q = np.array(P[k], float).reshape(-1, 6); lo, hi = np.full(3, 1e9), np.full(3, -1e9)
            for ax, at, u0, u1, z0, z1 in q: a = int(ax); u, z = [x for x in range(3) if x != a]; lo[[a, u, z]] = np.minimum(lo[[a, u, z]], [at, u0, z0]); hi[[a, u, z]] = np.maximum(hi[[a, u, z]], [at, u1, z1])
            o[int(i)] = lo, hi
    return o


def door(G, q, got, objs, TT):
    p, d, T, (an, a2, a3), C = got; ids, names = G[5], G[11]; B = boxes({i: k for i, k in names.items() if objs[k]["mat"] == "door_wood" and round(objs[k]["t"] * 1000) == 20}); T, C, a3 = T.copy(), C.copy(), np.array(a3, float)
    for i, (lo, hi) in B.items():
        b = int((hi - lo).argmin())
        if not .03 < (hi - lo)[b] < .05: continue
        h = np.flatnonzero((ids == i) & q["tie"] & (abs(q["E"][:, b]) < .5)); COUNT["door"] += len(h)
        if not len(h): continue
        c = 3 - b - np.abs(q["E"][h]).argmax(1); v, si, so = q["v"][h], -q["ki"][h], q["ko"][h]; e = np.arange(len(h)); mid = (lo + hi) / 2; out = np.sign(v[e, c] - mid[c]); al, be = (np.degrees(np.arctan2(s[e, c] * out, abs(s[:, b]))) for s in (si, so)); ok = (si[:, b] * so[:, b] > 0) & (abs(al - be) <= 30); front = (v[:, b] - mid[b]) * si[:, b] > 0
        far = h[ok & ~front]; C[:, far] = 0; COUNT["door_behind"] += len(far); m = ok & front; f = h[m]; ai = al; al = ((al + be) / 2)[m]; COUNT["door_front"] += len(f)
        if not len(f): continue
        low = q["low"][f]
        if LOW2 == "both":                                         # what the tracer has at this point: the rims of both faces, also when only one is lit from outside
            one = ~q["both"][f]; g = f[one]; low = low.copy(); n2 = -q["N2"][g] * np.sign((q["ki"][g] * q["N2"][g]).sum(1) + 1e-12)[:, None]; dot = lambda x, y: (x * y).sum(1); f1 = np.arctan2(-dot(q["ki"][g], n2), -dot(q["ki"][g], q["I2"][g])) % (2 * np.pi); f2 = np.arctan2(dot(q["ko"][g], n2), dot(q["ko"][g], q["I2"][g])) % (2 * np.pi); S2, M2 = X.SM(f2, f1, q["kL"][g]); x = np.cross(q["ki"][g], n2); z = np.linalg.norm(x, axis=1, keepdims=True); w = np.where(z > 1e-4, dot(q["el"][g], x / (z + 1e-12))[:, None] ** 2, 1.)[:, 0]; m_ = q["mat"][g]; r = X.slab(m_[:, 0], m_[:, 1] / q["w0"], m_[:, 2], np.abs(dot(q["ki"][g], n2)), q["k0"]); low[one] += (1 - w * r[2] - (1 - w) * r[3]) * S2 + q["sh"][g] * (w * -r[0] + (1 - w) * r[1]) * M2
        s = q["soft"][f]; m_ = q["mat"][f]; r = X.slab(m_[:, 0], m_[:, 1] / q["w0"], .04, np.cos(np.radians(al)), q["k0"]); M = X.SM(np.radians(be[m]) + np.pi / 2, np.radians(ai[m]) + np.pi / 2, q["kL"][f])[1]      # mirror part of the 4 cm sheet for this very path, the rest from the table
        C[:, f] = 0; C[0, f] = (s * r[0] + (1 - s) * r[1]) * M / low; C[3, f] = s / low; C[4, f] = (1 - s) / low; a3[f] = abs(al)
        for side in (1, -1):
            w = f[(al >= 0) == (side > 0)]
            for z, mode in ((2, 0), (3, 1)): T[z, w] = tabs(TT, "wood4", mode, side, True)
    return p, d, T, (an, a2, a3), C


def install():
    if "old" in _S: return
    s = inspect.getsource(X.geometry); a = '_S["last"] = dict(p=p,'; assert s.count(a) == 1; g = dict(vars(X)); exec(compile(s.replace(a, '_S["free"] = dict(tie=tie, phi=phi, phip=phip, low=low, both=both, N2=N2, I2=I2, ki=ki, ko=ko, el=el, soft=soft, E=E, v=v, kL=k0 * s1 * s2 / (s1 + s2) * sb2, mat=mat[sheet_of], w0=w0, k0=k0, sh=sh); ' + a), "edge_tab", "exec"), g); X.geometry = g["geometry"]; _S["old"] = X.factors
    def factors(W, sc, objs, xml, n, a, inter, objects, verts, start, TT):
        got = _S["old"](W, sc, objs, xml, n, a, inter, objects, verts, start, TT)
        if got and DOOR[0]: got = door(X._S['geo'], X._S['free'], got, objs, TT)
        if not got or not ON[0]: return got
        p, d, T, (an, a2, a3), C = got; G = X._S["geo"]; ids, tab, names = G[5], G[6][0], G[11]; q, L = X._S["free"], X._S["last"]; free = (tab < 0) & ~q["tie"]; al = np.degrees((q["phi"] + q["phip"]) / 2) - 90; dif = np.degrees(abs(q["phi"] - q["phip"])); w = np.clip((45 - dif) / 30, 0, 1) * free * (q["phi"] < np.pi) * (q["phip"] < np.pi); COUNT["free"] += int(free.sum()); h = np.flatnonzero(w > 0)
        if not len(h): return got
        u, inv = np.unique(ids[h], return_inverse=True); use = np.zeros(len(h), bool); T, C, a3 = T.copy(), C.copy(), np.array(a3, float)
        for i, k in enumerate(u):
            s = sheet_of(objs[names[int(k)]])
            if not s: continue
            for side in (1, -1):
                m = (inv == i) & ((al[h] >= 0) == (side > 0)); use |= m
                for z, mode in ((2, 0), (3, 1)): T[z, h[m]] = tabs(TT, s, mode, side)
        h, w = h[use], w[h[use]]; a3[h] = abs(al[h]); C[3, h] = w * L["soft"][h] / L["low"][h]; C[4, h] = w * (1 - L["soft"][h]) / L["low"][h]; COUNT["used"] += len(h); COUNT["weight"] += float(w.sum()); return p, d, T, (an, a2, a3), C
    X.factors = factors


if os.environ.get("EDGE_TAB") == "1": install(); ON[0] = True
if os.environ.get("DOOR_TAB") == "1": install(); DOOR[0] = True
