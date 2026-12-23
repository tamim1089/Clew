"""Bat: things that move but are not people, and people in other poses, heard by the frozen people rule. Simulated (tests 1 and 7 of docs/debate/agents/bee/ten_tests.md).
Modes:  tiny            laptop, numpy only: one body and one fan with a straight free-space path, checked against the radar equation
        trace           card: one-way paths from the 32 places (1.0 m from the wall, radio numbers of claude_people_near.sh) to the points of this file -> $MOVERS/paths_<villa>_0.npz
        run             card: every thing alone in the sum, frozen people rule (LOW 6, people_v3_decide), Crow's two-side rules -> $OUT/marks.jsonl, table.md, slow.npz
The echo of anything is: one-way field to a point, with the path phases moved by the thing's motion, sender field times receiver field, as people_v4.Field.g but with exact phases over motion "states" in place of a series.
Units, as people_v4: amp = 10^(-14/20) sqrt(4 pi sigma) / wavelength on two one-way paths; y = slow cosine patterns x 2/sqrt(n). The -14 dB is the frozen code's own factor, kept."""
import sys, os, json, time, numpy as np
C0, FC, RATE, FMAX = 299792458.0, 3.2e9, 4.0, 0.4; T = float(os.environ.get("T", 120)); n = int(T * RATE); t = np.arange(n) / RATE; os.environ.setdefault("T", "120"); VILLA = os.environ.get("VILLA", "G502")
OUT, MOVERS = os.environ.get("OUT", "/content/bat_movers/out"), os.environ.get("MOVERS", "/content/bat_movers/paths")
# ---------------------------------------------------------------- the echo
def one_way(xp, F, a, tau, fac, u, off, q, br):
    """Field [tone, state] at a point for the paths of one antenna. a, tau (path), fac [path, tone], u [path, 3] towards where the path arrives from, off [state, 3] m, q [state] m of breathing, br [path]."""
    c = xp.complex128 if xp is np else xp.complex64
    W = a[:, None] * xp.exp(-2j * np.pi * tau[:, None] * (F - FC)) * fac
    d = u @ off.T + br[:, None] * q[None, :]                           # [path, state], metres of one-way shortening
    E = xp.exp(2j * np.pi / C0 * F[:, None, None] * d[None])           # [tone, path, state]
    return xp.einsum("pf,fps->fs", W.to(c) if xp is not np else W, E.to(c) if xp is not np else E)
def time_weights(S, idx=None):
    """[n, S]: which state each look is in. idx given: that state; None: S states spread evenly over the record, straight lines between."""
    M = np.zeros((n, S))
    if idx is not None: M[np.arange(n), idx] = 1; return M
    x = t / t[-1] * (S - 1); i = np.minimum(x.astype(int), S - 2); w = x - i; M[np.arange(n), i] = 1 - w; M[np.arange(n), i + 1] += w; return M
def slow_noise(r, lo, hi, rms):
    f = np.fft.rfftfreq(n, 1 / RATE); X = (r.standard_normal(len(f)) + 1j * r.standard_normal(len(f))) * ((f >= lo) & (f <= hi)); x = np.fft.irfft(X, n); return x * rms / x.std()
def breathing(r, pp, hz, cv=.208):
    """Chest movement in m, peak to peak pp, breath times that wander (Tobin 1988: 20.8 % between breaths)."""
    e = [-r.uniform(0, 4)]
    while e[-1] < T: e.append(e[-1] + max(.4, 1 + cv * r.standard_normal()) / hz)
    e = np.array(e); i = np.searchsorted(e, t, "right") - 1; return -np.cos(2 * np.pi * (t - e[i]) / (e[i + 1] - e[i])) * pp / 2
# ---------------------------------------------------------------- the things. A part: points (names), per state: which point, offset m, breathing m, dBsm; and the look -> state matrix
def part(point, off, db, M, q=None, face=(0, 0, 0)):
    S = M.shape[1]; return dict(point=point if isinstance(point, (list, np.ndarray)) else [point] * S, off=np.broadcast_to(off, (S, 3)).astype(float), q=np.zeros(S) if q is None else q, db=np.broadcast_to(db, (S,)).astype(float), M=M, face=np.asarray(face, float))
def vec(x=0, y=0, z=0): x, y, z = np.broadcast_arrays(x, y, z); return np.stack([x, y, z], -1).astype(float)
def walker(r, pts, name, speed, db, pause=False, dz=0.):
    """Something that goes to and fro along the traced points `name0..`: at every look the nearest point, phase moved by the rest of the way (16 steps per point)."""
    xs = pts[name]; lo, hi = xs[:, 0].min(), xs[:, 0].max(); go = np.cumsum(np.full(n, speed / RATE) * (slow_noise(r, .02, .15, 1) > 0 if pause else 1)) + r.uniform(0, 2 * (hi - lo)); x = lo + np.abs((go % (2 * (hi - lo))) - (hi - lo))
    k = np.argmin(np.abs(x[:, None] - xs[None, :, 0]), 1); d = x - xs[k, 0]; h = max((hi - lo) / max(len(xs) - 1, 1) / 2, .05); b = np.clip(((d / h + 1) / 2 * 16).astype(int), 0, 15); state = k * 16 + b
    off = vec((np.tile(np.arange(16), len(xs)) + .5) / 16 * 2 * h - h, 0, dz); return part([f"{name}{i // 16}" for i in range(16 * len(xs))], off, db, time_weights(16 * len(xs), state))
def mover(kind, r, pts):
    """Sizes and motions are GUESSES unless a source is named. Sigma in dBsm."""
    if kind == "empty": return []
    if kind == "ceiling_fan":
        rpm = r.uniform(40, 350); turn = np.cumsum(rpm / 60 / RATE * (1 + .01 * r.standard_normal(n))) % 1; st = (turn * 48).astype(int); out = []
        for b in range(3): a = 2 * np.pi * ((np.arange(48) + .5) / 48 + b / 3); out.append(part("ceil", vec(.4 * np.cos(a), .4 * np.sin(a), 0), -12, time_weights(48, st)))
        return out
    if kind == "swing_fan":
        P = r.uniform(8, 14); st = ((t / P + r.uniform()) % 1 * 64).astype(int); th = np.radians(r.uniform(30, 60)) * np.sin(2 * np.pi * (np.arange(64) + .5) / 64)
        return [part("stand", vec(.07 * np.cos(th), .07 * np.sin(th), 0), -12 + 6 * np.cos(th), time_weights(64, st))]
    if kind == "curtain":
        d = slow_noise(r, .05, .4, .02); g = np.linspace(d.min(), d.max(), 64); st = np.clip(((d - d.min()) / np.ptp(d) * 63.999).astype(int), 0, 63)
        return [part("curt", vec(0, g, z), -16, time_weights(64, st)) for z in (-.5, 0, .5)]
    if kind == "plant":
        out = []
        for _ in range(5):
            d = slow_noise(r, .05, 1.5, .005); g = np.linspace(d.min(), d.max(), 24); st = np.clip(((d - d.min()) / np.ptp(d) * 23.999).astype(int), 0, 23); out.append(part("plant", r.uniform(-.2, .2, 3) + vec(0, g, 0), -22, time_weights(24, st)))
        return out
    if kind in ("cat_asleep", "dog_asleep"):          # cat rate guessed; the abstract of PMC11383104 has a median near 21 a minute for 59 healthy cats asleep; dog rate, depths and sizes guessed
        hz, pp, db, nm = (r.uniform(.15, .6), .002, -15, "cat") if kind[0] == "c" else (r.uniform(.2, .45), .008, -11, "dog"); S = 240; q = np.interp(np.linspace(0, t[-1], S), t, breathing(r, pp, hz)); return [part(nm, vec(), db, time_weights(S), q, (0, -1, 0))]
    if kind == "cat_walk": return [walker(r, pts, "catw", r.uniform(.2, .6), -15, pause=True)]
    if kind == "dog_walk": return [walker(r, pts, "dogw", r.uniform(.3, 1.), -11, pause=True)]
    if kind == "walker_street": return [walker(r, pts, "street", r.uniform(.8, 1.5), -11)]
    if kind == "officer_behind": return [walker(r, pts, "garden", r.uniform(.3, 1.2), -11, pause=True)]
    if kind == "car":
        v = r.uniform(3, 10); xs = pts["car"]; span = xs[:, 0].max() - xs[:, 0].min(); t0 = r.uniform(5, T - 5 - span / v); x = xs[:, 0].min() + v * (t - t0); here = (x >= xs[:, 0].min()) & (x <= xs[:, 0].max()); k = np.argmin(np.abs(np.clip(x, -99, 99)[:, None] - xs[None, :, 0]), 1); h = span / (len(xs) - 1) / 2
        b = np.clip((((x - xs[k, 0]) / h + 1) / 2 * 16).astype(int), 0, 15); M = time_weights(16 * len(xs), k * 16 + b) * here[:, None]
        return [part([f"car{i // 16}" for i in range(16 * len(xs))], vec((np.tile(np.arange(16), len(xs)) + .5) / 16 * 2 * h - h, 0, 0), 10, M)]
    if kind == "washer":          # drum at 10 to 20 turns a second, cabinet moves 0.5 mm
        st = ((t * r.uniform(10, 20)) % 1 * 24).astype(int); d = .0005 * np.sin(2 * np.pi * np.arange(24) / 24); return [part("wash", vec(0, d, 0), -2, time_weights(24, st))]
    raise ValueError(kind)
MOVERKINDS = ("empty", "ceiling_fan", "swing_fan", "curtain", "plant", "cat_asleep", "cat_walk", "dog_asleep", "dog_walk", "car", "walker_street", "officer_behind", "washer", "antenna_shake")
# pose: (chest height m, dB against an adult -11 dBsm, breathing peak to peak mm, lying, spot group). Chest 3.1 mm: Kaneko 2013 (as people_v4_run); sway: Santos and Duarte 2016 (SWAY there). Heights and dB guessed; child -5 dB: weight rule of 1958 as row P6.3.3.
POSES = dict(standing=(1.2, 0, 3.1, 0, "s"), sitting=(.9, 0, 3.1, 0, "s"), kneeling=(.9, -1, 3.1, 0, "s"), curled=(.3, -3, 3.1, 1, "s"), face_down=(.15, 0, 4.5, 1, "s"), on_side=(.6, -2, 3.1, 1, "s"), on_bed=(.6, 0, 3.1, 1, "s"), stairs=(1.9, 0, 3.1, 0, "s"),
             corner=(1.2, 0, 3.1, 0, "corner"), at_wall=(1.2, 0, 3.1, 0, "wall"), under_table=(.3, -1, 3.1, 1, "s"), child=(.6, -5, 2.0, 0, "s"), arm_moving=(.9, 0, 3.1, 0, "s"))
def person(kind, r, pts, k, sway_table):
    """As people_v4_run.SimM.echo: trunk 0.6 (breathes), legs 0.3, head 0.1, on the side turned to the radar; here the side is set per place (`towards`)."""
    z, ddb, mm, lying, grp = POSES[kind]; where = f"{grp}{k % 4 if grp == 's' else 0}"; name = f"{where}_{int(round(z * 100))}"; db = float(np.clip(r.normal(-11, 3), -17, -6)) + ddb; face = r.uniform(0, 6.28); fc = np.array([np.cos(face), np.sin(face), 0]); sd = np.array([-fc[1], fc[0], 0])
    S = 240; ts = np.linspace(0, t[-1], S); q = np.interp(ts, t, breathing(r, mm * 1e-3, r.uniform(.2, .33))); rms = (0, 0) if lying else (sway_table[r.integers(len(sway_table))] if kind == "standing" else (.7, .6))
    sw = np.outer(np.interp(ts, t, slow_noise(r, .008, .5, 1)), fc) * rms[0] * 1e-3 + np.outer(np.interp(ts, t, slow_noise(r, .008, .5, 1)), sd) * rms[1] * 1e-3; M = time_weights(S); br_face = (0, 0, 1) if lying else tuple(fc)
    tg = (1.2, .7, 1.6) if kind == "standing" else (.95, .1, 1.3)
    if lying: parts = [dict(part(name, sw, db + 10 * np.log10(w), M, q * m, br_face), towards=0, shift=s * fc) for w, s, m in ((.3, .15, 1), (.3, -.15, 1), (.3, -.6, 0), (.1, .5, 0))]
    else: parts = [dict(part(name, sw * g, db + 10 * np.log10(w), M, q if j == 0 else None, br_face), towards=rad, shift=np.array([0, 0, dz])) for j, (rad, w, g, dz) in enumerate(((.13, .6, tg[0] / .95, 0), (.08, .3, tg[1] / .95, -.4), (.08, .1, tg[2] / .95, .35)))]
    if kind == "arm_moving":          # one forearm, -20 dBsm, 10 cm, about every 20 s (guess)
        a = .05 * np.tanh(4 * np.sin(2 * np.pi * np.interp(ts, t, slow_noise(r, .02, .08, 1)))); parts.append(dict(part(name, np.outer(a, fc), -20, M), towards=.25, shift=np.zeros(3)))
    return parts, pts[name][0]
def echo(xp, F, parts, links, B, place_xy, pairs, pt_xy):
    """[pattern, pair, tone] of one thing at one place. links(name, antenna) -> (a, tau, fac, u) of the paths from that antenna to the point, or None."""
    out = 0; to = (lambda x, w=None: x) if xp is np else (lambda x, w=None: xp.tensor(np.asarray(x), dtype=w or xp.float64, device="cuda" if xp.cuda.is_available() else "cpu"))
    pi, pj = [p[0] for p in pairs], [p[1] for p in pairs]
    for p in parts:
        S = len(p["q"]); Y = None; names = np.array(p["point"])
        for name in dict.fromkeys(p["point"]):
            sel = np.flatnonzero(names == name); off = p["off"][sel].copy()
            if "towards" in p: c = place_xy - pt_xy[name]; c = c / np.linalg.norm(c); off += p["shift"] + np.r_[c * p["towards"], 0]
            amp = to(10 ** (p["db"][sel] / 20))
            for chunk in range(0, len(sel), 48):
                s_ = slice(chunk, chunk + 48); G = []
                for j in range(16):
                    L = links(name, j)
                    if L is None: G.append(to(np.zeros((len(F), len(sel[s_])), complex), None if xp is np else xp.complex64)); continue
                    a, tau, fac, u = L; br = np.maximum(u @ p["face"], 0) * .8 + .2
                    G.append(one_way(xp, to(F), to(a, None if xp is np else xp.complex128), to(tau, None if xp is np else xp.complex128), to(fac, None if xp is np else xp.complex128), to(u), to(off[s_]), to(p["q"][sel[s_]]), to(br)))
                G = xp.stack(G)                                              # [antenna, tone, state]
                y = G[pi] * G[pj] * amp[s_][None, None]                      # [pair, tone, state]
                Msel = p["M"][:, sel[s_]]; y = xp.einsum("ks,pfs->kpf", to(B @ Msel, None if xp is np else y.dtype), y)          # B's rows have no constant part, so what stands still drops out
                Y = y if Y is None else Y + y
        out = out + Y
    am = 10 ** (-14 / 20) * np.sqrt(4 * np.pi) * F / C0
    return out * to(am * 2 / np.sqrt(n), None if xp is np else out.dtype)
def patterns():
    K = int(np.ceil(2 * FMAX * T)); B = np.array([np.cos(np.pi * k * (np.arange(n) + .5) / n) for k in range(1, K + 1)]); return B / np.linalg.norm(B, axis=1)[:, None]
# ---------------------------------------------------------------- laptop check
def tiny():
    F = np.linspace(1.6e9, 4.8e9, 401); B = patterns(); ant = np.array([[x, -1.0, 2.0] for x in np.linspace(-.7, .7, 8)] + [[x, -1.0, .6] for x in np.linspace(-.7, .7, 8)])
    pts = dict(stand=np.array([[0., 2.0, 1.2]]), s0_90=np.array([[0., 2.0, .9]]))
    def links(name, j):
        d = ant[j] - pts[name][0]; R = np.linalg.norm(d); tau = R / C0; return np.array([C0 / FC / (4 * np.pi * R) * np.exp(-2j * np.pi * FC * tau)]), np.array([tau + 0j]), np.ones((1, len(F)), complex), (d / R)[None]
    pairs = [(3, 4), (11, 12)]; mid = int(np.argmin(abs(F - FC))); lam = C0 / F[mid]; ok = True
    for name, parts, sig_db, swing in (("body: one point, 6 mm breathing", [dict(point=["s0_90"] * 240, off=np.zeros((240, 3)), q=.003 * np.sin(2 * np.pi * .25 * np.linspace(0, t[-1], 240)), db=np.full(240, -11.), M=time_weights(240), face=np.array([0, -1., 0]))], -11, None),
                                       ("swinging fan", mover("swing_fan", np.random.default_rng(1), pts), None, True)):
        y = echo(np, F, parts, links, B, np.array([0., -1.0]), pairs, {k: v[0, :2] for k, v in pts.items()}); got = np.sum(np.abs(y[:, 0, mid]) ** 2)
        i, j = pairs[0]; pt = pts["s0_90" if swing is None else "stand"][0]; Ri, Rj = np.linalg.norm(ant[i] - pt), np.linalg.norm(ant[j] - pt)
        h = 10 ** (-14 / 20) * np.sqrt(4 * np.pi) / lam * (C0 / FC / (4 * np.pi)) ** 2 / Ri / Rj          # radar equation, without the thing's size
        if swing is None:          # hand: the moving part of a small swing is h*sqrt(sigma) * (phase swing) ; phase = k (path i + path j shortening); y energy = 4 * mean square
            u_i = (ant[i] - pt) / Ri; u_j = (ant[j] - pt) / Rj; br = lambda u: .2 + .8 * max(u @ np.array([0, -1., 0]), 0); ph = 2 * np.pi / lam * .003 * (br(u_i) + br(u_j)); hand = 4 * (h * 10 ** (sig_db / 20)) ** 2 * ph ** 2 / 2
        else:          # hand: by brute force in time, no states: the same sum written out for every look
            p = parts[0]; st = p["M"].argmax(1); off = p["off"][st]; db = p["db"][st]; u_i = (ant[i] - pt) / Ri; u_j = (ant[j] - pt) / Rj
            x = h * 10 ** (db / 20) * np.exp(2j * np.pi / lam * (off @ (u_i + u_j))); hand = 4 / n * np.sum(np.abs(B @ x) ** 2)
        diff = 10 * np.log10(got / hand); ok &= abs(diff) < 3; print(f"{name:34s} code {10 * np.log10(got):7.1f} dB, hand {10 * np.log10(hand):7.1f} dB, difference {diff:+.2f} dB")
    names = [f"s{i}_{z}" for i in range(4) for z in (15, 30, 60, 90, 120, 190)] + ["wall0_120", "corner0_120", "ceil", "stand", "curt", "plant", "cat", "dog", "wash"]; many = dict(catw=3, dogw=3, street=9, garden=5, car=8)
    fake = {k: np.array([[0., 2., 1.]]) for k in names}; fake.update({k: np.array([[x, 2., 1.] for x in np.linspace(-2, 2, m)]) for k, m in many.items()}); xy = {k: v[0, :2] for k, v in fake.items()}; xy.update({f"{k}{i}": fake[k][i, :2] for k, m in many.items() for i in range(m)})
    small = F[::40]; dist = lambda name, j: (np.array([1e-3 + 0j]), np.array([1e-8 + 0j]), np.ones((1, len(small)), complex), np.array([[0., -1., 0.]])); sway = [(3.5, 1.5)]
    things = [(k, mover(k, np.random.default_rng(2), fake)) for k in MOVERKINDS if k != "antenna_shake"] + [(k, person(k, np.random.default_rng(3), fake, 1, sway)[0]) for k in POSES]
    for k, parts in things:
        y = echo(np, small, parts, dist, B, np.array([0., -1.]), pairs, xy); assert np.isfinite(y).all() and (k == "empty" or np.abs(y).max() > 0), k
    print(len(things), "things run through the echo code with a stand-in path")
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "people_v4_paths.py")).read()
    for old in ('P = few(spots(FL)); os.environ["VILLA"]', 'B = [(x, y, z + FL * F1, "p") for z in (1.2, 0.2) for x, y in P]'): assert src.count(old) == 1, old
    fill = [l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "people_v4.py")).read().split("\n") if "body = np.r_[np.c_[s.P" in l and "p, p2 = " in l]; assert len(fill) == 1 and fill[0].count("; body = ") == 1
    print("trace hook lines present once in people_v4_paths.py;", "PASS" if ok else "FAIL")
# ---------------------------------------------------------------- card: trace
def points(PP):
    """Named points (house coordinates, m) from the eight body spots of the frozen trace."""
    V = PP.V; D = PP.D; spots = PP.few(PP.spots(0)); four = spots[[0, 2, 4, 6]]; gap = DIST0["front"] + .25; pts = {}
    for i, (x, y) in enumerate(four):
        for z in sorted({v[0] for v in POSES.values() if v[4] == "s"}): pts[f"s{i}_{int(round(z * 100))}"] = [(x, y, z)]
    xw = [w for w in V.WALLS if w["axis"] == "x" and w["z"][0] < 1 and 1 < w["at"] < D - 1][0]
    pts["wall0_120"] = [((xw["a"] + xw["b"]) / 2, xw["at"] - .22, 1.2)]; pts["corner0_120"] = [(.35, .35, 1.2)]
    a, b = spots[1], spots[3]
    for nm, p, z in (("ceil", a, 2.7), ("stand", a, 1.2), ("curt", (four[0][0], .25), 1.3), ("plant", b, .8), ("cat", b, .2), ("dog", a, .35), ("wash", b, .5)): pts[nm] = [(p[0], p[1], z)]
    for nm, p, z in (("catw", a, .25), ("dogw", b, .4)):
        for i, x in enumerate(np.linspace(max(p[0] - 1, .3), min(p[0] + 1, 14.7), 3)): pts.setdefault(nm, []).append((x, p[1], z))
    pts["street"] = [(x, -(gap + .8), 1.1) for x in np.linspace(0, 15, 9)]; pts["garden"] = [(x, -min(1.7, gap - .3), 1.1) for x in np.linspace(3, 12, 5)]; pts["car"] = [(x, -(gap + 3.5), .9) for x in np.linspace(-3, 18, 8)]
    flat = {}
    for k, v in pts.items():
        if k in ("catw", "dogw", "street", "garden", "car"):
            for i, p in enumerate(v): flat[f"{k}{i}"] = p
        else: flat[k] = v[0]
    return flat
DIST0 = {}
def card_import():
    import people_v4_paths as PP
    DIST0.update(PP.V.DISTS); PP.V.DISTS = {s: 1.0 for s in DIST0}; return PP
def trace():
    import inspect
    PP = card_import(); flat = points(PP); names = list(flat); MY = np.array([flat[k] for k in names]); print(len(names), "points", flush=True)
    src = inspect.getsource(PP.main)
    for old, new in (('P = few(spots(FL)); os.environ["VILLA"]', 'P = MY[:, :2]; os.environ["VILLA"]'), ('B = [(x, y, z + FL * F1, "p") for z in (1.2, 0.2) for x, y in P]', 'B = [(x, y, z, "p") for x, y, z in MY]')): assert src.count(old) == 1; src = src.replace(old, new)
    PP.MY = MY; PP.OUTDIR = MOVERS; exec(compile(src, "trace_movers", "exec"), PP.__dict__); PP.main(); np.savez(f"{MOVERS}/points.npz", names=names, xyz=MY)
# ---------------------------------------------------------------- card: run
def crow(f, i, stops, DE):
    """(two sides agree within 0.29 m, two OPPOSITE sides agree within 0.29 m), as sim/lab/crow_two_sides.py."""
    grid = np.arange(-.9, .91, .02); own = np.array(i["own"], float); off = {}
    for k, v in (i.get("lead") or {}).items():
        if v: off.setdefault(stops[int(k)][0], []).append((float(grid[int(np.argmax(np.maximum(v[1], v[2])))]), min(own[int(k)], 100.)))
    mid = {}
    for s, q in off.items():
        q = np.array(sorted(q)); c = np.cumsum(q[:, 1]); mid[s] = abs(float(q[np.searchsorted(c, c[-1] / 2), 0])) <= .29
    return bool(sum(mid.values()) >= 2), bool((mid.get("front") and mid.get("back")) or (mid.get("west") and mid.get("east")))
def run():
    for k, v in dict(MOVE="measured", PANEL="one", CAP="9e9", BODY="-11", PLACES="32").items(): os.environ[k] = v          # the frozen rule as claude_people_near.sh runs it
    import inspect, textwrap, torch, people_v4_run as R4, people_v3_decide as DE
    Q, V3 = R4.Q, R4.V3; F = np.asarray(R4.F, float); os.makedirs(OUT, exist_ok=True); t0 = time.time()
    if torch.cuda.is_available(): torch.cuda.set_per_process_memory_fraction(min(1., float(os.environ.get("MEM", 3.5e9)) / torch.cuda.get_device_properties(0).total_memory))
    H = R4.SimM(VILLA, 0, 32); z = np.load(f"{MOVERS}/points.npz"); names = [str(x) for x in z["names"]]; xyz = z["xyz"]; assert H.B.shape == patterns().shape
    # Field.fill copies paths to the untraced antennas and takes the point of a straight path to be at 1.2 or 0.2 m: give it the true points of this file
    src = textwrap.dedent(inspect.getsource(Q.Field.fill)); old = [l for l in src.split("\n") if "body = np.r_[" in l]; assert len(old) == 1 and old[0].count("; body = ") == 1; src = src.replace(old[0], old[0].split("; body = ")[0] + "; body = PTS")
    ns = dict(Q.__dict__, PTS=xyz); exec(src, ns); Movers = type("Movers", (Q.Field,), dict(fill=ns["fill"])); Mf = Movers(VILLA, 0, root=MOVERS); Mf.body = xyz; index = {k: i for i, k in enumerate(names)}
    pts = {}
    for k in names:
        base = k.rstrip("0123456789") if k.rstrip("0123456789") in ("catw", "dogw", "street", "garden", "car") else None; pts.setdefault(base or k, []).append(xyz[index[k]])
    pts = {k: np.array(v) for k, v in pts.items()}; pt_xy = {k: xyz[index[k], :2] for k in names}; assert Mf.stops == H.f.stops, "the two traces have different places"
    cache = {}
    def links_at(st):
        def links(name, j):
            key = (st, name, j)
            if key not in cache:
                sl = Mf.rows(st, index[name]); m = Mf.I[sl][:, 1] == j
                if not m.any(): cache[key] = None
                else:
                    a, tau, verts, nn = Mf.a[sl][m], Mf.tau[sl][m], Mf.verts[sl][m], Mf.n[sl][m]; fac = Mf.fac[sl][m][:, Mf.f0] * (1 - Mf.fw) + Mf.fac[sl][m][:, Mf.f0 + 1] * Mf.fw
                    last = np.where((nn > 0)[:, None], verts[np.arange(len(a)), np.maximum(nn - 1, 0)], Mf.ant[st][j]); u = last - xyz[index[name]]; cache[key] = (a.astype(complex), tau.astype(complex), fac.astype(complex), u / np.linalg.norm(u, axis=1)[:, None])
            return cache[key]
        return links
    def shake(r, st):          # crude: the outer wall 1 m away (reflects 0.4, guess) and the ground echo again, both moved by the antenna shaking 1 mm rms (formula, not traced)
        d = slow_noise(r, .05, 1.5, .001); A = np.asarray(Mf.ant[st]); y = np.zeros((H.K, len(H.pairs), len(F)), complex)
        for p, (i, j) in enumerate(H.pairs):
            for R0, g, k_ in ((np.hypot(2.0, np.linalg.norm(A[i] - A[j])), .4, 2.), (np.hypot(np.linalg.norm(A[i, :2] - A[j, :2]), A[i, 2] + A[j, 2]), .3, .2)):
                x = np.exp(2j * np.pi * np.outer(d * k_, F) / C0); y[:, p] += (H.B @ x) * (g * C0 / F / (4 * np.pi * R0) * np.exp(-2j * np.pi * F * R0 / C0))
        return torch.tensor(y * 10 ** (-14 / 20) * 2 / np.sqrt(n), dtype=R4.c64, device=R4.dev)
    out = f"{OUT}/marks.jsonl"; done = {(q["thing"], q["draw"]) for q in map(json.loads, open(out))} if os.path.exists(out) else set(); slow = dict(np.load(f"{OUT}/slow.npz")) if os.path.exists(f"{OUT}/slow.npz") else {}
    things = [("mover", k) for k in MOVERKINDS] + [("pose", k) for k in POSES]; limit = float(os.environ.get("LIMIT_MIN", 90)) * 60; keep = list(range(0, len(H.pl), 4))
    for draw in range(int(os.environ.get("DRAWS", 8))):          # all things once before any thing twice, so a cut run still has a full table
        for group, kind in things:
            if (kind, draw) in done or time.time() - t0 > limit: continue
            code = [k for _, k in things].index(kind); seed = 7000 + code * 101 + draw; torch.manual_seed(seed); r = np.random.default_rng(seed); truth = None; parts = None
            if group == "pose": parts, truth = person(kind, r, pts, draw, R4.SWAY)
            elif kind != "antenna_shake": parts = mover(kind, r, pts)
            D, C, cells = R4.Off(), R4.Off(), []
            for i in range(V3.NS):
                st = H.pl[i]; y = H.noise(H.K); e = None
                if kind == "antenna_shake": e = shake(np.random.default_rng([seed, st]), st)
                elif parts: e = echo(torch, F, parts, links_at(st), np.asarray(H.B), np.asarray(Mf.ant[st])[:, :2].mean(0), H.pairs, pt_xy)
                if e is not None: e = e.to(R4.c64); y = y + e
                if draw == 0 and i in keep: cells.append(np.zeros((H.K, 2, 200), np.complex64) if e is None else np.fft.ifft(e[:, [0, 16]].cpu().numpy() * np.hanning(len(F)), axis=2)[:, :, :200].astype(np.complex64))
                D.append(y); C.append(H.image(y, i))
            found, info = H.find(D, C, 6.0, nmax=16); kinds = DE.decide(dict(found=found, info=info, villa=VILLA))["kind"] if found else []
            marks = [dict(x=f[0], y=f[1], over=f[2], kind=k, crow=crow(f, g, [H.f.stops[p] for p in H.pl], DE)) for f, g, k in zip(found, info, kinds)]
            per = [m for m in marks if m["kind"] == "person"]; hit = None if truth is None else [m for m in per if np.hypot(m["x"] - truth[0], m["y"] - truth[1]) <= 1]
            row = dict(status="simulated", thing=kind, group=group, draw=draw, villa=VILLA, T=T, truth=None if truth is None else np.round(truth, 2).tolist(), marks=marks, found=None if truth is None else bool(hit), false=len(per) - (0 if truth is None else min(1, len(hit))), false_two=sum(m["crow"][0] for m in per) - (0 if truth is None else int(any(m["crow"][0] for m in hit))), false_opp=sum(m["crow"][1] for m in per) - (0 if truth is None else int(any(m["crow"][1] for m in hit))),
                       found_two=None if truth is None else any(m["crow"][0] for m in hit), found_opp=None if truth is None else any(m["crow"][1] for m in hit))
            open(out, "a").write(json.dumps(row) + "\n")
            if cells: c = np.stack(cells); s = max(float(np.abs(c).max()), 1e-30) / 32000; slow[kind] = np.stack([c.real / s, c.imag / s], -1).astype(np.int16); slow[kind + "_scale"] = np.float32(s); np.savez_compressed(f"{OUT}/slow.npz", **slow)
            print(f"{kind:15s} draw {draw}: marks {len(marks)}, person {len(per)}, found {row['found']}, {time.time() - t0:.0f} s", flush=True)
    np.savez_compressed(f"{OUT}/slow.npz", **dict(slow, B=np.asarray(H.B, np.float32), places=np.array([H.pl[i] for i in keep]), cell_path_m=C0 / (len(F) * (F[1] - F[0])), note="[place, pattern, pair 0 and 16, range cell, re/im] x scale; time series = B.T @ pattern axis; echo of the thing alone, no noise"))
    table(out); print(f"slow.npz {os.path.getsize(f'{OUT}/slow.npz') / 1e6:.1f} MB | done in {time.time() - t0:.0f} s | card most {torch.cuda.max_memory_reserved() / 2 ** 20 if torch.cuda.is_available() else 0:.0f} MiB", flush=True)
def table(out):
    R = [json.loads(l) for l in open(out)]; L = ["Simulated, frozen people rule (LOW 6, person/low rule), G502 ground floor, 32 places x 120 s, 1.0 m. Kill: over 0.39 false people per run.", "", "| thing | runs | false person marks per run | two sides 0.29 m | opposite sides | found | found, two | found, opposite |", "|---|---|---|---|---|---|---|---|"]
    for k in [*MOVERKINDS, *POSES]:
        q = [x for x in R if x["thing"] == k]
        if not q: continue
        m = lambda key: np.mean([x[key] for x in q]); pose = q[0]["group"] == "pose"; f = lambda key: f"{m(key):.2f}" if pose else "-"
        L.append(f"| {k} | {len(q)} | {m('false'):.2f}{' KILL' if m('false') > .39 else ''} | {m('false_two'):.2f} | {m('false_opp'):.2f} | {f('found')} | {f('found_two')} | {f('found_opp')} |")
    open(os.path.join(OUT, "table.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
if __name__ == "__main__": dict(tiny=tiny, trace=trace, run=run)[sys.argv[1]]()
