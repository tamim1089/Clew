"""Crow: does walls-from-loss survive a real wave? 2D full wave, field upright, 2.4 GHz, one unit each side of the house, 22 m out. Calculated.
Scattered-field FDTD (4th order in space, 1 cm cells): the line source's own wave is exact, only what the walls add is stepped; the field at the far
receivers is summed from the wall cells with the 2D Green function, so the 22 m of air is never gridded. Hollow blocks (shells, webs, cavities, plaster)
from sim/hollow.py. Not in it: floor, ceiling, height, garden wall (poles pass over it), damp.
  python sim/lab/crow_wave2d.py test                 slab and cylinder against exact answers, small, any machine
  python sim/lab/crow_wave2d.py scene out.npz        laptop: draws G503 (full, shell only, shell with cabinets)
  python sim/lab/crow_wave2d.py run scene.npz outdir  card: needs only numpy, scipy, torch; saves after each batch, restarts where it stopped
  python sim/lab/crow_wave2d.py raycheck             laptop: the frozen fit on straight rays with this line set
  python sim/lab/crow_wave2d.py score scene.npz outdir   laptop: frozen fit and score of crow_ct.py, then Rytov once"""
import sys, os, time, json, numpy as np
C0 = 299792458.0; E0 = 8.8541878128e-12; M0 = 4e-7 * np.pi; F = 2.4e9; W = 2 * np.pi * F; K = W / C0
H = float(os.environ.get("CELL", "0.01")); NPER = int(os.environ.get("NPER", "36")); DT = 1 / (F * NPER); S = C0 * DT / H     # a period is a whole number of steps
STEP = int(os.environ.get("STEP", "1")); PAIRS = os.environ.get("PAIRS", "fb,we").split(","); TRAVEL = float(os.environ.get("TRAVEL", "40"))     # the cut run: every STEP-th sender, these pairs
OFF = 22.0; SPONGE = 60; AMP = 4.0
try:
    import torch; DEV = "cuda" if torch.cuda.is_available() else "cpu"
except ImportError:
    torch = None; DEV = "numpy"
def arr(a):
    return torch.as_tensor(np.ascontiguousarray(a), device=DEV) if torch else np.ascontiguousarray(a)
def back(a):
    return a.cpu().numpy() if torch else a
def green(r):
    """-j/4 H0(2)(kr), large-argument form (kr > 100 here)"""
    x = K * r; return -0.25j * np.sqrt(2 / (np.pi * x)) * np.exp(-1j * (x - np.pi / 4)) * (1 + 0.125j / x)

# ---------------- solver ----------------
def speed_fix():
    """one frequency only, so the grid's own speed error can be taken out: stretch both curls until the grid wavelength is the true one (mean over directions)"""
    t = np.linspace(0, np.pi / 2, 91); kt = lambda k: 2 / H * (9 / 8 * np.sin(k * H / 2) - 1 / 24 * np.sin(3 * k * H / 2))
    return float(2 / (C0 * DT) * np.sin(W * DT / 2) / np.mean(np.hypot(kt(K * np.cos(t)), kt(K * np.sin(t)))))
def fields(epsc, X, Y, srcs, travel, periodic=False, inc=None, probe=None, say=False):
    """epsc [nx,ny] complex (imag <= 0). srcs [B,2] line source places (or inc(x, y) -> [B, n] phasor of the incoming wave).
    Returns cells (flat indices of material), total field there [B, n] and, if probe (flat indices) is given, the scattered field there."""
    nx, ny = epsc.shape; er = epsc.real.astype(np.float32); sig = (-epsc.imag * W * E0).astype(np.float32)
    d = np.zeros((nx, ny), np.float32); r = (np.arange(SPONGE, 0, -1) / SPONGE) ** 3 * AMP * E0 * C0 / (H * 12); r = r.astype(np.float32)
    q = np.zeros(ny, np.float32); q[:SPONGE] = r; q[-SPONGE:] = r[::-1]; d[:] = q[None]
    if not periodic: q = np.zeros(nx, np.float32); q[:SPONGE] = r; q[-SPONGE:] = r[::-1]; d = np.maximum(d, q[:, None])
    L = sig * DT / (2 * er * E0) + d * DT / (2 * E0); ca = arr(((1 - L) / (1 + L)).astype(np.float32)); cb = arr((speed_fix() * DT / (E0 * er * H) / (1 + L)).astype(np.float32))
    ml = d * DT / (2 * E0); da = arr(((1 - ml) / (1 + ml)).astype(np.float32)); db = arr((speed_fix() * DT / (M0 * H) / (1 + ml)).astype(np.float32))
    cells = np.flatnonzero(np.abs(epsc - 1).ravel() > 1e-6); ix, iy = np.unravel_index(cells, (nx, ny)); cx, cy = X[ix], Y[iy]
    if inc is None:
        Ei = np.stack([green(np.hypot(cx - sx, cy - sy)).astype(np.complex64) for sx, sy in srcs])
    else:
        Ei = inc(cx, cy).astype(np.complex64)
    B = len(Ei); ee, ss, LL = er.ravel()[cells], sig.ravel()[cells], L.ravel()[cells]
    z = np.exp(1j * W * DT); coef = (DT / (E0 * ee * (1 + LL)) * (E0 * (ee - 1) * (z - 1) / DT + ss * (1 + z) / 2)).astype(np.complex64)
    Sr, Si = arr((Ei * coef).real.astype(np.float32)), arr((Ei * coef).imag.astype(np.float32)); ci = arr(cells)
    zeros = (lambda *s: torch.zeros(s, device=DEV, dtype=torch.float32)) if torch else (lambda *s: np.zeros(s, np.float32))
    E = zeros(B, nx, ny); Hx = zeros(B, nx, ny); Hy = zeros(B, nx, ny)
    per = NPER; win = 10 * NPER; every = 4; a, b = 9 / 8, -1 / 24
    pr = arr(probe) if probe is not None else None
    Pr = zeros(B, len(cells)); Pi = zeros(B, len(cells)); Qr = zeros(B, len(probe)) if probe is not None else None; Qi = zeros(B, len(probe)) if probe is not None else None
    n_min = int(travel / C0 / DT); n_max = 4 * n_min; last = None; acc = 0; t0 = time.time(); ramp_n = 30 * per
    def roll(u, s, dim):
        return torch.roll(u, s, dim) if torch else np.roll(u, s, dim)
    for n in range(n_max):
        # H from E (forward differences), 4th order
        Hx[:, :, 1:-2] *= da[:, 1:-2]; Hx[:, :, 1:-2] -= db[:, 1:-2] * (a * (E[:, :, 2:-1] - E[:, :, 1:-2]) + b * (E[:, :, 3:] - E[:, :, :-3]))
        if periodic:
            Hy *= da; Hy += db * (a * (roll(E, -1, 1) - E) + b * (roll(E, -2, 1) - roll(E, 1, 1)))
        else:
            Hy[:, 1:-2] *= da[1:-2]; Hy[:, 1:-2] += db[1:-2] * (a * (E[:, 2:-1] - E[:, 1:-2]) + b * (E[:, 3:] - E[:, :-3]))
        # E from H (backward differences)
        dHx = a * (Hx[:, :, 2:-1] - Hx[:, :, 1:-2]) + b * (Hx[:, :, 3:] - Hx[:, :, :-3])
        E[:, :, 2:-1] *= ca[:, 2:-1]; E[:, :, 2:-1] -= cb[:, 2:-1] * dHx
        if periodic:
            E += cb * (a * (Hy - roll(Hy, 1, 1)) + b * (roll(Hy, -1, 1) - roll(Hy, 2, 1)))
        else:
            E[:, 2:-1] += cb[2:-1] * (a * (Hy[:, 2:-1] - Hy[:, 1:-2]) + b * (Hy[:, 3:] - Hy[:, :-3]))
        # the incoming wave drives the material cells
        g = min(1.0, n / ramp_n); g = g * g * (3 - 2 * g); c, s = np.cos(W * DT * n), np.sin(W * DT * n)
        flat = E.reshape(B, -1); flat[:, ci] -= float(g * c) * Sr - float(g * s) * Si
        if n >= n_min - win and n % every == 0:                  # E is now at step n+1
            c, s = float(np.cos(W * DT * (n + 1))), float(np.sin(W * DT * (n + 1))); v = flat[:, ci]; Pr += v * c; Pi -= v * s; acc += 1
            if pr is not None: v = flat[:, pr]; Qr += v * c; Qi -= v * s
            if acc * every >= win:
                cur = (back(Pr) + 1j * back(Pi)) * 2 / acc
                ch = None if last is None else np.linalg.norm(cur - last) / (np.linalg.norm(cur + Ei) + 1e-30)
                if say: print(f"    step {n} change {ch if ch is None else round(float(ch), 4)} {nx*ny*B*n/(time.time()-t0)/1e9:.2f} G cell-updates/s", flush=True)
                out = (cells, cur + Ei, None if pr is None else (back(Qr) + 1j * back(Qi)) * 2 / acc)
                if ch is not None and ch < 0.01: break
                last = cur; Pr *= 0; Pi *= 0; acc = 0
                if pr is not None: Qr *= 0; Qi *= 0
    return out

def far(cells, Et, epsc, X, Y, rx):
    """scattered field at far points rx [R,2] from the total field in the material: [B, R]"""
    ix, iy = np.unravel_index(cells, epsc.shape); cx, cy = X[ix], Y[iy]; J = (Et * (K * K * H * H * (epsc.ravel()[cells] - 1))).astype(np.complex64); out = np.zeros((len(Et), len(rx)), np.complex64)
    Jd = arr(J)
    for i in range(0, len(rx), 32):
        G = green(np.hypot(rx[i:i + 32, 0][:, None] - cx, rx[i:i + 32, 1][:, None] - cy)).astype(np.complex64)
        out[:, i:i + 32] = back(Jd @ arr(G.T))
    return out

# ---------------- tests with exact answers ----------------
def test():
    # 1: a 20 cm slab, plane wave straight on, sideways periodic
    for eps in (3.5 - 0.40j, 5.0 - 0.25j):
        nx, ny = 6, 900; X = np.arange(nx) * H; Y = (np.arange(ny) - 150) * H; e = np.ones((nx, ny), complex); fill = np.clip((np.minimum(Y + H / 2, 0.20) - np.maximum(Y - H / 2, 0.0)) / H, 0, 1); e[:, :] = 1 + (eps - 1) * fill[None]      # faces area-averaged, as the house is drawn
        probe = np.flatnonzero(np.isin(np.arange(nx * ny) % ny, [np.argmin(abs(Y - y)) for y in (1.0, 5.0)]) & (np.arange(nx * ny) // ny == 2))
        cells, Et, Es = fields(e, X, Y, None, travel=30, periodic=True, inc=lambda x, y: np.exp(-1j * K * y)[None], probe=probe)
        n = np.sqrt(eps); r = (1 - n) / (1 + n); q = np.exp(-1j * K * n * 0.20); T = (1 - r * r) * q / (1 - r * r * q * q) * np.exp(1j * K * 0.20)
        for y, v in zip((1.0, 5.0), Es[0]):
            yy = Y[np.argmin(abs(Y - y))]; tot = v * np.exp(1j * K * yy) + 1
            print(f"slab eps {eps}: {y:.0f} m behind, loss {-20*np.log10(abs(tot)):.2f} dB, formula {-20*np.log10(abs(T)):.2f} dB, phase off {np.degrees(np.angle(tot / T)):.0f} deg", flush=True)
    # 2: a round column, line source and receiver 22 m away, against the Bessel series (tests the far sum too)
    from scipy.special import jv, hankel2, jvp, h2vp
    a, eps = 0.3, 3.5 - 0.40j; n = 240; X = (np.arange(n) - n // 2) * H; Y = X.copy(); sub = (np.arange(6) + .5) / 6 - .5
    xx = X[:, None, None, None] + sub[None, None, :, None] * H; yy = Y[None, :, None, None] + sub[None, None, None, :] * H
    fill = ((xx ** 2 + yy ** 2) < a * a).mean((2, 3)); e = 1 + (eps - 1) * fill; src = np.array([[0.0, -OFF]])
    cells, Et, _ = fields(e, X, Y, src, travel=12)
    ang = np.radians([0, 20, 60, 120]); rx = np.c_[OFF * np.sin(ang), OFF * np.cos(ang)]; num = far(cells, Et, e, X, Y, rx)[0]
    k1 = K * np.sqrt(eps); m = np.arange(-60, 61); x0, x1 = K * a, k1 * a
    bn = -(np.sqrt(eps) * jvp(m, x1) * jv(m, x0) - jv(m, x1) * jvp(m, x0)) / (np.sqrt(eps) * jvp(m, x1) * hankel2(m, x0) - jv(m, x1) * h2vp(m, x0))
    ps = -np.pi / 2
    for t, v, p in zip(ang, num, rx):
        phi = np.arctan2(p[1], p[0]); ex = -0.25j * np.sum(bn * hankel2(m, K * OFF) * hankel2(m, K * np.hypot(*p)) * np.exp(1j * m * (phi - ps)))
        tot_e = green(np.hypot(*(p - src[0]))) + ex; tot_n = green(np.hypot(*(p - src[0]))) + v
        print(f"column, {np.degrees(t):3.0f} deg off the far side: total field off by {20*np.log10(abs(tot_n/tot_e)):+.2f} dB, {np.degrees(np.angle(tot_n/tot_e)):+.0f} deg (column takes {-20*np.log10(abs(tot_e/green(np.hypot(*(p-src[0]))))):.2f} dB there)", flush=True)

# ---------------- the house ----------------
def senders(D):
    """two pairs: units in front and behind, then west and east. Senders every 1 m, receivers every 0.1 m on the far side"""
    out = []
    for name, L, other in (("fb", 15.0, D), ("we", D, 15.0)):
        half = (other / 2 + OFF) * 1.0 + L / 2 + 2; s = np.arange(np.floor(L / 2 - half), L / 2 + half + .5, 1.0); r = np.arange(np.floor(L / 2 - half), L / 2 + half + .05, 0.1)
        sx = np.c_[s, np.full(len(s), -OFF)]; rx = np.c_[r, np.full(len(r), other + OFF)]
        if name == "we": sx, rx = sx[:, ::-1], rx[:, ::-1]
        if name in PAIRS: out.append((name, sx[::STEP], rx))
    return out
def scene(path, villa="G503"):
    sys.path[:0] = ["sim", "sim/lab"]
    os.environ.update(HARD="1", VILLA=villa, SIDE="west"); import villa as V, hollow as HB, block_shape as BS
    D = V.OUT["depth"]; X = np.arange(-1.6, 16.6, H); Y = np.arange(-1.6, D + 1.6, H)
    walls = [w for w in V.WALLS if w["z"][0] <= 1.3 <= w["z"][1]]; inner = [w for w in walls if w.get("grp") == "in"]
    rng = np.random.default_rng([7, int(villa[1:]), 0]); rw = [(float(rng.uniform(8, 14)), rng.random(6) < .5) for _ in inner]   # same shut and open doors as crow_ct.py
    wood = 1.99 - 1j * 0.0047 * 2.4 ** 1.0718 / (W * E0)
    glass = {k: complex(v[0], -min(v[1], 10.0) / (W * E0)) for k, v in V.CUSTOM.items()}   # coated glass capped at 10 S/m (about 30 dB for the drawn 12 mm); print("sheet materials", {k: V.CUSTOM[k][:2] for k in V.CUSTOM})
    layers = {k: HB.draw(k, villa, 0.0) for k in ("out", "in")}; sub = (np.arange(4) + .5) / 4 - .5
    def put(e, w, kind, shut):
        L, p = layers[kind]; tt = sum(t for t, _ in L); per = p["period"]; along = 1 if w["axis"] == "y" else 0   # axis y: wall at x = const, runs along y
        A, Bx = (X, Y) if w["axis"] == "y" else (Y, X)
        ia = np.flatnonzero(np.abs(A - w["at"]) <= tt / 2 + H); ib = np.flatnonzero((Bx >= w["a"] - H) & (Bx <= w["b"] + H))
        ac = (A[ia][:, None] + sub[None] * H - w["at"] + tt / 2); al = Bx[ib][:, None] + sub[None] * H
        val = np.zeros((len(ia), len(ib), 4, 4), complex); inwall = np.zeros_like(val, bool)
        acc = ac[:, None, :, None] * np.ones((1, len(ib), 1, 4)); als = al[None, :, None, :] * np.ones((len(ia), 1, 4, 1))
        inside = (acc >= 0) & (acc < tt) & (als >= w["a"]) & (als < w["b"]); t0 = 0.0
        for t, cells in L:
            m = inside & (acc >= t0) & (acc < t0 + t); ph = np.mod(als, per) / per; x0 = 0.0
            for wd, fn in cells:
                mm = m & (ph >= x0) & (ph < x0 + wd + 1e-9); val[mm] = np.conj(fn(F)); inwall |= mm; x0 += wd
            t0 += t
        openings = [(d0, d1, "door") for d0, d1 in w["doors"]] + [(q[0], q[1], q[4]) for q in w.get("windows", []) if q[2] <= 1.3 <= q[3]]
        for n, (d0, d1, what) in enumerate(openings):
            m = inside & (als >= d0) & (als < d1); val[m] = 1.0
            if what == "door":
                if shut[n % len(shut)]: val[m & (np.abs(acc - tt / 2) < 0.02)] = wood
            else:
                val[m & (np.abs(acc - tt / 2) < 0.006)] = glass.get(what, complex(6.3, -0.02))
        frac = inside.mean((2, 3)); add = np.where(inside, val - 1, 0).mean((2, 3))
        gi = np.ix_(ia, ib) if w["axis"] == "y" else np.ix_(ib, ia)
        add = add if w["axis"] == "y" else add.T; frac = frac if w["axis"] == "y" else frac.T
        cur = e[gi]; e[gi] = np.where(frac > 0, np.where(np.abs(add) > np.abs(cur - 1), 1 + add, cur), cur)        # at crossings keep the denser one
    shell = np.ones((len(X), len(Y)), complex)
    for w in walls:
        if w.get("grp") != "in": put(shell, w, "out", [True] * 6)
    full = shell.copy()
    for w, (_, sh) in zip(inner, rw): put(full, w, "in", sh)
    cab = shell.copy(); chip = 2.5 - 1j * 0.02 / (W * E0); r2 = np.random.default_rng([11, 503])
    for _ in range(10):
        x, y = r2.uniform(.5, 13), r2.uniform(.5, D - 2); bw, bh = (r2.uniform(.6, 2), r2.uniform(.4, .9)) if r2.random() < .5 else (r2.uniform(.4, .9), r2.uniform(.6, 2))
        bx = (X >= x) & (X < x + bw); by = (Y >= y) & (Y < y + bh); box = np.ix_(bx, by); rim = (X[bx][:, None] < x + .02) | (X[bx][:, None] >= x + bw - .02) | (Y[by][None] < y + .02) | (Y[by][None] >= y + bh - .02)
        cab[box] = np.where(rim, chip, cab[box])
    np.savez_compressed(path, full=full.astype(np.complex64), shell=shell.astype(np.complex64), cabinets=cab.astype(np.complex64), X=X, Y=Y, D=D,
                        walls=json.dumps([{k: w[k] for k in ("axis", "at", "a", "b", "doors")} for w in inner]))
    for k, e in (("full", full), ("shell", shell), ("cabinets", cab)): print(k, e.shape, "material cells", int((np.abs(e - 1) > 1e-6).sum()))
    print(path, os.path.getsize(path), "bytes")

def run(path, outdir, batch=24, scenes=("shell", "full", "cabinets"), limit=None):
    z = np.load(path); X, Y, D = z["X"], z["Y"], float(z["D"]); os.makedirs(outdir, exist_ok=True); print("device", DEV, flush=True)
    for name in scenes:
        e = z[name].astype(complex)
        for pair, sx, rx in senders(D):
            out = f"{outdir}/{name}_{pair}.npz"; have = list(np.load(out)["Es"]) if os.path.exists(out) else []
            while len(have) < len(sx):
                t = time.time(); part = sx[len(have):len(have) + batch]
                cells, Et, _ = fields(e, X, Y, part, travel=TRAVEL, say=len(have) == 0)
                have += list(far(cells, Et, e, X, Y, rx)); np.savez(out, Es=np.array(have, np.complex64), sx=sx, rx=rx)
                print(f"{name} {pair} {len(have)}/{len(sx)} senders, batch {time.time() - t:.0f} s", flush=True)
                if limit: return

# ---------------- score ----------------
def pick(D, pair, sx, rx, ang=np.arange(-45, 45.1, 0.5)):
    """sender and receiver numbers of the lines the frozen fit gets: the receiver nearest each half degree step"""
    i, j, P, Q = [], [], [], []; along = 0 if pair == "fb" else 1; L, other = (15.0, D) if pair == "fb" else (D, 15.0)
    for a, s in enumerate(sx):
        for th in np.radians(ang):
            r = s[along] + np.tan(th) * (other + 2 * OFF); b = int(np.argmin(np.abs(rx[:, along] - r))); mid = (s[along] + rx[b, along]) / 2
            if abs(rx[b, along] - r) < .06 and -2 <= mid <= L + 2: i.append(a); j.append(b); P.append(s); Q.append(rx[b])
    return np.array(i), np.array(j), np.array(P), np.array(Q)
def fit_and_score(label, D, P, Q, d):
    sys.path[:0] = ["sim", "sim/lab"]; import crow_ct as T
    Fz = json.load(open(T.OUTF)); _, walls = T.plan("G503", 0); A, shape = T.matrix(P, Q, D); keep = np.asarray(A.sum(1)).ravel() > 0
    d = d[keep] + 1.0 * np.random.default_rng(5).standard_normal(keep.sum()); lim = Fz["T"]["thin line, 1 dB"]
    m = T.solve(A.tocsr()[keep], shape, d, 1.0, Fz["l1"], Fz["l2"]); T.show(label, 0, lim, T.rate("G503", 0, D, walls, m, shape, lim))
def raycheck():
    sys.path[:0] = ["sim", "sim/lab"]; import crow_ct as T
    D, walls = T.plan("G503", 0); rng = np.random.default_rng([7, 503, 0]); rw = [(float(rng.uniform(8, 14)), rng.random(6) < .5) for _ in walls]
    PP, QQ = [], []
    for pair, sx, rx in senders(D): _, _, P, Q = pick(D, pair, sx, rx); PP.append(P); QQ.append(Q)
    P, Q = np.concatenate(PP), np.concatenate(QQ); print(len(P), "lines,", {p: len(s) for p, s, _ in senders(D)}, "senders")
    fit_and_score("G503 straight rays, this line set", D, P, Q, T.truth_loss(P, Q, walls, [], rw))
def rytov(data, D, walls_json, selfcheck=False):
    """first Rytov: log(total / shell) = sum over wall pieces of k^2 (eps-1) t G(piece-rx) G(tx-piece) / G(tx-rx) * share. Unknown share 0..1 per 0.1 x 0.25 m wall piece."""
    sys.path[:0] = ["sim", "sim/lab"]; import crow_ct as T
    contrast = (3.6 - 0.2j - 1) * 0.10                                    # a 10 cm inner block, air and concrete averaged, times its thickness
    pieces, shapes = [], []
    for i, across, along in ((0, 15.0, D), (1, D, 15.0)):
        nc, na = int(round(across / 0.1)), int(np.ceil(along / 0.25)); c = (np.arange(nc) + .5) * .1; a = (np.arange(na) + .5) * .25
        C, A = np.meshgrid(c, a, indexing="ij"); pieces.append(np.stack([C, A] if i == 0 else [A, C], -1).reshape(-1, 2)); shapes.append((nc, na))
        along_axis = 1 - i; pieces[-1] = (pieces[-1], along_axis)
    n = sum(len(p) for p, _ in pieces); data = [dict(P=d["P"][::2], Q=d["Q"][::2], psi=d["psi"][::2]) for d in data]     # every second line, to fit in memory
    M = np.concatenate([d["psi"] for d in data]); A = np.empty((len(M), n), np.complex64); row = 0; sub = (np.arange(5) + .5) / 5 * .25 - .125; cache = {}
    def to(pt):
        key = (round(float(pt[0]), 3), round(float(pt[1]), 3))
        if key not in cache:
            out = []
            for p, ax in pieces:
                q = np.repeat(p[None], len(sub), 0); q[:, :, ax] += sub[:, None]; out.append(green(np.hypot(q[:, :, 0] - pt[0], q[:, :, 1] - pt[1])).astype(np.complex64))
            cache[key] = np.concatenate(out, axis=1)
        return cache[key]
    for d in data:
        for s, r in zip(d["P"], d["Q"]):
            A[row] = K * K * contrast * (.25 / len(sub)) * (to(s) * to(r)).sum(0) / green(np.hypot(*(r - s))); row += 1
    cache.clear()
    if selfcheck:                                                          # code check only: data made by the fit's own model from the true walls
        _, wl = T.plan("G503", 0); truth = []
        for p_, ax in pieces:
            i = 1 - ax; hit = np.zeros(len(p_))
            for w in wl:
                if (0 if w["axis"] == "y" else 1) == i:
                    on = (np.abs(p_[:, i] - w["at"]) < .051) & (p_[:, ax] >= w["a"]) & (p_[:, ax] <= w["b"])
                    for d0, d1 in w["doors"]: on &= ~((p_[:, ax] >= d0) & (p_[:, ax] <= d1))
                    hit[on] = np.minimum(1, hit[on] + .5)
            truth.append(hit)
        M = A @ np.concatenate(truth).astype(np.complex64)
    R = np.vstack([A.real, A.imag]); del A; y = np.r_[M.real, M.imag].astype(np.float32)
    m = np.zeros(n, np.float32); z = m.copy(); t = 1.0; v = np.random.default_rng(0).random(n).astype(np.float32)
    for _ in range(12): v = R.T @ (R @ v); nv = np.linalg.norm(v); v /= nv
    lam = 0.01 * np.abs(R.T @ y).max()
    for _ in range(200):
        g = R.T @ (R @ z - y); new = np.clip(z - (g + lam) / nv, 0, 2); t2 = (1 + np.sqrt(1 + 4 * t * t)) / 2; z = new + (t - 1) / t2 * (new - m); m, t = new.astype(np.float32), t2; z = z.astype(np.float32)
    _, walls = T.plan("G503", 0)
    for lim in (0.2, 0.35, 0.5):                                          # three limits printed, none picked
        for axis, q in T.rate("G503", 0, D, walls, m.astype(float), shapes, lim).items():
            print(f"  G503 Rytov, share limit {lim}, {'front-back' if axis == 'y' else 'side-side'} walls: shown {q[0]:.2f} wrong {q[1]:.2f} ({q[2]:.0f} m drawn) moved {q[3]:.2f}/{q[4]:.2f} {'ALIVE' if T.alive(q) else 'dead'}", flush=True)
def score(path, outdir):
    z = np.load(path); D = float(z["D"])
    for scene_name in ("full", "cabinets"):
        if not any(os.path.exists(f"{outdir}/{scene_name}_{p}.npz") for p in ("fb", "we")): print(scene_name, "not there"); continue
        PP, QQ, dd, ry = [], [], [], []
        for pair in ("fb", "we"):
            if not os.path.exists(f"{outdir}/{scene_name}_{pair}.npz"): continue
            f, s = np.load(f"{outdir}/{scene_name}_{pair}.npz"), np.load(f"{outdir}/shell_{pair}.npz"); n = min(len(f["Es"]), len(s["Es"])); sx, rx = f["sx"][:n], f["rx"]; f, s = dict(Es=f["Es"][:n]), dict(Es=s["Es"][:n])
            inc = green(np.hypot(rx[None, :, 0] - sx[:, None, 0], rx[None, :, 1] - sx[:, None, 1])); ratio = (inc + f["Es"]) / (inc + s["Es"])
            psi = np.log(np.abs(ratio)) + 1j * np.unwrap(np.angle(ratio), axis=1)
            psi = psi - 2j * np.pi * np.round(psi.imag[:, :1] / (2 * np.pi))
            i, j, P, Q = pick(D, pair, sx, rx); PP.append(P); QQ.append(Q); dd.append(-20 * np.log10(np.abs(ratio[i, j]) + 1e-9))
            ry.append(dict(P=P, Q=Q, psi=psi[i, j]))
        d = np.concatenate(dd); print(f"{scene_name}: {len(d)} lines, loss over the shell dB 10/50/90 %: {np.percentile(d, [10, 50, 90]).round(1)}")
        fit_and_score(f"G503 wave, {scene_name}, frozen fit", D, np.concatenate(PP), np.concatenate(QQ), d)
        rytov(ry, D, z["walls"])

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "test": test()
    elif mode == "scene": scene(sys.argv[2])
    elif mode == "raycheck": raycheck()
    elif mode == "run": run(sys.argv[2], sys.argv[3], batch=int(os.environ.get("BATCH", "24")), scenes=tuple(os.environ.get("SCENES", "shell,full,cabinets").split(",")))
    elif mode == "bench": run(sys.argv[2], sys.argv[3], batch=int(os.environ.get("BATCH", "24")), scenes=("full",), limit=True)
    elif mode == "score": score(sys.argv[2], sys.argv[3])
