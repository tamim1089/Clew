"""Version 3 detector on the harder bodies of version 4, from any choice of the 32 places, either floor. Simulated.
Body: person = trunk (60 % of the echo, breathes), legs (30 %), head (10 %), each on the surface turned to the radar; the whole body sways in two directions, so a body no longer moves with one single pattern. A person in the way takes 10 dB from a path
(Januszkiewicz 2018). Strength of a person: -8 dBsm, spread 3 dB, between -14 and -3 (Schultz, Bernardi, Piuzzi in Cavagnaro 2015). Breathing 3 to 8 mm from top to bottom at the front, a fifth of that at the side and back; sway 0.3 to 3 mm rms (both my choice).
Cat: -15 dBsm, spread 2 dB, two points, breathing 1 to 3 mm at 0.15 to 0.6 Hz, same sway (my choice; no measured size found).
Usage: VILLA=G41 FLOOR=0 T=60 PLACES=10|16|24|32 DRAWS=20 NP=3 NC=1 LIMIT=10 OUT3=file.jsonl python people_v4_run.py"""
import people_v4 as Q
import numpy as np, torch, json, os, time, itertools, math
V3, PF, PA, F, C0, T, RATE, dev, c64, E_ = Q.V3, Q.PF, Q.PA, Q.F, Q.C0, Q.T, Q.RATE, Q.dev, Q.c64, Q.E_; F1 = 3.5
def choose(stops, n):
    """n places spread evenly: the same share of every side."""
    out = []; N = len(stops)
    for sd in Q.SIDES: k = [i for i, x in enumerate(stops) if x[0] == sd]; m = max(1, int(round(n * len(k) / N))); out += [k[j] for j in np.unique(np.round((np.arange(m) + .5) * len(k) / m - .5).astype(int))]
    return out


BODY = float(E_("BODY", -8))          # mean strength of a person, dBsm, spread 3, cut 6 below and 5 above; -11 = mean of the only measured standing person with values per tone (Piuzzi in Cavagnaro 2015: -10.9), one person only
JIT = float(E_("JIT", 0)); CLEAN = E_("CLEAN", "vote"); SHOE = -20.          # radar movement, mm rms on each axis (0 = perfectly still); how it is taken out: none, line, poly, vote


LOWCUT = float(E_("LOWCUT", 0))          # Hz: slower patterns are not used at all (a real radar drifts there); 0 = main version


class Off(list):
    """Records of all places kept in main memory; only the place asked for last is on the card."""
    def __init__(s, x=()): super().__init__(x); s.last = (None, None)
    def append(s, x): super().append(x.cpu())
    def __getitem__(s, i):
        if s.last[0] != i: s.last = (None, None); s.last = (i, super().__getitem__(i).to(dev))
        return s.last[1]
    def __setitem__(s, i, x): super().__setitem__(i, x.cpu()); s.last = (i, x)


V3.list = lambda x: Off(x) if isinstance(x, Off) else list(x)          # find() of version 3 copies its input with list(); this keeps the copy in main memory too


class Sim(Q.House4):
    def __init__(s, villa, floor, places):
        super().__init__(villa, floor); f = s.f; places = choose(f.stops, places); s.pl = places; V3.NS = len(places); s.P = f.P; n = int(T * RATE); s.K = int(np.ceil(2 * V3.WS.FMAX * T)); B = np.array([np.cos(np.pi * k * (np.arange(n) + .5) / n) for k in range(1, s.K + 1) if k / (2 * T) >= LOWCUT - 1e-9]); s.K = len(B); s.B = B / np.linalg.norm(B, axis=1)[:, None]
        rel = [f.ant[p] - np.array([0, 0, floor * F1]) for p in places]; zz = [np.c_[s.v, np.full(len(s.v), z)] for z in PA.ZP.values()]; s.path = lambda w, a: Q.House4.path(s, w, a, a); s.S = [(a, [s.path(w, a) for w in zz]) for a in rel]
        s.tab = [s.table(np.concatenate(x[1], 1)) for x in s.S]; s.V = len(s.v); s.nx = len(np.arange(0.2, 15, 0.15)); s.ny = s.V // s.nx; s.far = [torch.tensor(np.stack([q.mean(0) for q in x[1]]), device=dev) for x in s.S]; s.order = [q.argsort(1) for q in s.far]; h = (V3.POOL // 2 + .5) * .15
        s.near = torch.tensor((np.abs(s.v[:, None, 0] - s.v[None, :, 0]) < h) & (np.abs(s.v[:, None, 1] - s.v[None, :, 1]) < h), device=dev); s.mu = torch.stack([(s.image(s.noise(64), i).abs() ** 2).mean() for i in range(V3.NS)]); s.WB = V3.WS.weights(10, s.B); s.shares(); s.paths = None
        if JIT:
            z = np.load(f"/content/p4/still_{villa}.npz"); assert str(z["switches"]) == f.sw, "still house and body paths come from different simulator states"; s.paths = z["R"]

    def shake(s, i, rng):
        """The radar itself moves (one stiff mast, three axes). Returns the echo of the still house seen through that movement and the movement in mm [axis, time]. Exact phases, path by path, as people_v3.still."""
        R = s.paths[s.paths[:, 0] == s.pl[i]]; n = s.B.shape[1]; d = np.array([s.slow(rng) for _ in range(3)]) * JIT; tau = R[:, 4] + 1j * R[:, 5]; a = Q.ft(R[:, 2] + 1j * R[:, 3], torch.complex128)[:, None] * torch.exp(-2j * np.pi * Q.ft(tau, torch.complex128)[:, None] * (Q.fT - Q.FC)); g = Q.ft(R[:, 6:9] @ d * 1e-3 / C0, torch.float64); out = torch.zeros(s.K, 32, len(F), dtype=c64, device=dev); B = Q.ft(s.B, torch.complex128)
        for p in range(32):
            k = torch.tensor(np.flatnonzero(R[:, 1] == p), device=dev)
            for m in range(0, len(F), 40): out[:, p, m:m + 40] = (B @ torch.einsum("kf,ktf->tf", a[k, m:m + 40], torch.exp(2j * np.pi * g[k][:, :, None] * Q.fT[m:m + 40]))).to(c64)
        return out * (10 ** (-14 / 20) * 2 / np.sqrt(n)), d

    def steady4(s, y, i):
        """Read the movement of the radar from the first echoes (outer wall, ground and garden wall, path 0.6 m before to 0.5 m after the wall) and take it out of everything. The strongest three patterns stand for the three axes, whatever their directions;
        where that leaves something behind in the first echoes, their products (second, then third order) go too, because the phase of a path is not a straight line of the movement."""
        p = s.f.ant[s.pl[i]][:, :2].mean(0); A = 2 * float(max(-p[0], p[0] - 15., -p[1], p[1] - PA.D)); b0, b1 = int((A - .6) / s.dL), int((A + .5) / s.dL); lim = getattr(s, "wlim", None); flat = lambda w: torch.cat([w.real, w.imag], 2).permute(1, 2, 0).reshape(-1, s.K).T
        if lim is None: z = s.prof(s.noise(s.K)); lim = s.wlim = float(torch.linalg.svdvals(flat(z[:, :, b0:b1]))[0]) * 1.1; s.wsig = float((flat(z[:, :, b1:int(40 / s.dL)]) ** 2).mean())
        q = s.prof(y); w = flat(q[:, :, b0:b1]); U, S_, _ = torch.linalg.svd(w, full_matrices=False); r = min(int((S_ > lim).sum()), 3)
        if not r or CLEAN == "none": return y, 0
        out = lambda q, z: z - torch.tensordot(q.to(c64), torch.tensordot(q.to(c64).T, z, 1), 1); B = Q.ft(s.B); U = U[:, :r]
        def grow(U, deg):
            """The patterns U and all their products up to order deg, as one orthogonal set; the first columns span U."""
            X = torch.linalg.qr(U)[0]; t = B.T @ X; t = t / t.std(0)
            for g in range(2, deg + 1):
                M = torch.stack([torch.stack([t[:, c] for c in q]).prod(0) for q in itertools.combinations_with_replacement(range(U.shape[1]), g)], 1); N = B @ (M - M.mean(0)); N = N - X @ (X.T @ N); u, v, _ = torch.linalg.svd(N, full_matrices=False); X = torch.cat([X, u[:, v > 1e-3 * v[0]]], 1); X = torch.linalg.qr(X)[0]
            return X
        X = grow(U, 1); z = out(X, y)
        if CLEAN == "line" or float(torch.linalg.svdvals(flat(s.prof(z)[:, :, b0:b1]))[0]) < lim: return z, X.shape[1]          # small movement: three straight patterns are enough, and voting could take a strong person for the radar
        if CLEAN == "vote":          # every echo of the house gives one vote on how the radar moved; an echo that does not fit (a person) counts little
            m = torch.cat([w, flat(q[:, :, b1:int(26 / s.dL)])[:, ::3]], 1); e = (m ** 2).sum(0); m = m[:, e > 3 * s.K * s.wsig]; e = e[e > 3 * s.K * s.wsig]; r = 3
            for it in range(12):
                X = grow(U, 1 if it < 2 else 3 if it > 5 else 2); k = U.shape[1]; rest = ((m - X @ (X.T @ m)) ** 2).sum(0); g = 1 / (s.K * s.wsig + rest); m1 = m - X[:, k:] @ (X[:, k:].T @ m); u, v, _ = torch.linalg.svd(m1 * g.sqrt(), full_matrices=False); U = u[:, :r]
        for deg in (1, 2, 3):
            X = grow(U, deg); z = out(X, y)
            if float(torch.linalg.svdvals(flat(s.prof(z)[:, :, b0:b1]))[0]) < lim: break
        return z, X.shape[1]

    def slow(s, rng):
        n = s.B.shape[1]; q = np.fft.rfftfreq(n, 1 / RATE); x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * np.where(q > 0, 1 / np.maximum(q, 0.05), 0) * (q < 0.5), n); return x / x.std()

    def make(s, rng, cat):
        """What stays the same for one body over all places."""
        return dict(cat=cat, face=rng.uniform(0, 2 * np.pi), pp=rng.uniform(1, 3) if cat else rng.uniform(3, 8), hz=rng.uniform(.15, .6) if cat else rng.uniform(.2, .33), sway=np.exp(rng.uniform(np.log(.3), np.log(3.))), db=rng.normal(-15, 2) if cat else float(np.clip(rng.normal(BODY, 3), BODY - 6, BODY + 5)), lat=rng.uniform(-.05, .05, 3))

    def echo(s, i, b, spot, others, rng, d=None):
        """[pattern, pair, tone] of one body at place i, new movement each time a place is measured."""
        st = s.pl[i]; idx = spot + (s.f.np if b["cat"] else 0); c = s.f.ant[st][:, :2].mean(0) - s.P[spot]; c = c / np.linalg.norm(c); e = np.array([-c[1], c[0]]); n = s.B.shape[1]; t = np.arange(n) / RATE; k = 2 / np.sqrt(n) * 1e-3
        if b["cat"]: off = [(*(c * .05 + e * .1), 0), (*(c * .05 - e * .1), 0)]; w = [.5, .5]
        else: off = [(*(c * .13 + e * b["lat"][0]), 0), (*(c * .08 + e * b["lat"][1]), -.5), (*(c * .08 + e * b["lat"][2]), .4)]; w = [.6, .3, .1]
        g = s.f.g(st, idx, off, others, face=(np.cos(b["face"]), np.sin(b["face"]), 0)); br = np.sin(2 * np.pi * b["hz"] * t * (1 + .03 * rng.standard_normal()) + rng.uniform(0, 6.28)) * b["pp"] / 2; mv = [s.slow(rng) * b["sway"], s.slow(rng) * b["sway"], np.zeros(n)]; mv = mv if d is None else [m - q for m, q in zip(mv, d)]; am = s.amp0 * 10 ** (b["db"] / 20); y = torch.zeros(s.K, 32, len(F), dtype=c64, device=dev)
        for ax, m in ((1, mv[0]), (2, mv[1]), (3, mv[2]), (4, br)):
            if not m.any(): continue
            D = 0
            for j in range(len(off)):
                if ax == 4 and j and not b["cat"]: continue
                D = D + (g[ax, j][s.pi] * g[0, j][s.pj] + g[0, j][s.pi] * g[ax, j][s.pj]) * am * w[j] ** .5
            y += torch.tensor((s.B @ (m - m.mean()) * k).astype(np.float32), device=dev)[:, None, None] * D
        return y

    def draw4(s, k, np_, nc):
        rng = np.random.default_rng([78, int(PA.NAME[1:]), s.f.fl, k]); real = []
        for i in rng.permutation(len(s.P)):
            if len(real) < 5 and all(np.hypot(*(s.P[i] - s.P[j])) > 1.5 for j in real): real.append(int(i))
        bod = [(s.make(rng, False), p) for p in real[:np_]] + [(s.make(rng, True), p) for p in real[3:3 + nc]]; D, C, own = Off(), Off(), []; pick = lambda p: torch.tensor(np.hypot(*(s.v - s.P[p]).T) < .5, device=dev)
        s.bod = [b for b, _ in bod]
        for i in range(V3.NS):
            r = np.random.default_rng([79, int(PA.NAME[1:]), s.f.fl, k, s.pl[i]]); y = s.noise(s.K); o = []; d = None
            if JIT: h, d = s.shake(i, np.random.default_rng([80, int(PA.NAME[1:]), k, s.pl[i]])); y = y + h; y = y + s.echo(i, dict(cat=True, face=0, pp=0, hz=.3, sway=0, db=SHOE, lat=[0, 0, 0]), real[4], [], r, d)
            for b, p in bod:
                e = s.echo(i, b, p, [s.P[q] for c, q in bod if q != p and not c["cat"]], r, d); y = y + e; a = s.image(e, i)[:, int(b["cat"] or b.get("post") == "lying")][:, pick(p)]; o.append(round(float(((a.abs() ** 2).sum(0) / s.mu[i]).max()), 1))
            if JIT: y, rk = s.steady4(y, i); s.rank = getattr(s, "rank", []) + [rk]
            D.append(y); C.append(s.image(y, i)); own.append(o)
        return real, D, C, np.array(own).T.tolist()


MOVE = E_("MOVE", "old")          # old = sway 0.3 to 3 mm, breathing 3 to 8 mm, my choice; measured = numbers below, exact phases
# Standing: body centre rms in mm (front-back, sideways) of 48 people, eyes open, firm floor, 60 s, "as still as possible" (Santos and Duarte 2016, PeerJ 4:e2648, physionet.org/content/hbedb), pressure point turned into body centre with an upside-down pendulum.
SWAY = [(3.56, 1.45), (2.33, 0.74), (2.43, 0.74), (6.4, 2.55), (3.01, 5.25), (2.89, 1.64), (2.83, 1.54), (9.13, 3.22), (4.67, 2.82), (3.62, 0.88), (4.16, 3.07), (1.58, 2.07), (8.15, 1.87), (2.93, 3.19), (5.14, 4.63), (2.66, 1.63), (8.04, 5.22), (8.12, 1.69), (3.9, 2.86), (14.24, 6.75), (4.59, 1.12), (15.66, 3.97), (5.39, 3.53), (2.64, 1.39), (3.75, 1.88), (12.45, 6.41), (8.71, 2.31), (3.72, 4.05), (2.88, 4.4), (3.03, 1.82), (2.98, 1.65), (3.72, 2.37), (4.96, 2.68), (3.13, 2.36), (5.76, 4.13), (5.51, 2.44), (4.01, 1.91), (2.46, 0.84), (3.14, 3.01), (3.21, 0.87), (2.04, 2.2), (3.66, 1.56), (2.1, 1.1), (3.35, 2.38), (5.31, 4.99), (2.67, 1.43), (8.79, 5.66), (2.91, 1.75)]
POST = tuple(E_("POSTS", "standing,sitting,lying").split(",")); BOOST = float(E_("BOOST", 0));          # postures drawn; dB added to every person, only to see how much is missing
ORD = [(i, j, k) for i in range(5) for j in range(5 - i) for k in range(5 - i - j)]          # powers of (x, y, breathing) up to order 4


class SimM(Sim):
    """Bodies with measured movement. Standing: sway from SWAY, growing with height from the ankles (body centre at 0.95 m). Sitting: sway 0.7 and 0.6 mm rms (seat pressure point, 15 people, mean distance 0.61 and 0.52 mm: PMC4641430, times 1.2 = my step to rms). Chest 3.1 +- 1.1 mm,
    belly 9.0 +- 2.5 mm from breath out to breath in, 30 men lying on their back (Kaneko 2013, J Phys Ther Sci 25:427); the chest value is used for standing and sitting too (my step). Postures one third each, heights 0.8 m sitting and 0.55 m lying (my choice).
    The paths were traced to points at 1.2 and 0.2 m; other heights use the same paths with their phases moved, so new shadows at those heights are missing. Echo strength is the same for all postures (no measured value per posture)."""
    def make(s, rng, cat):
        b = super().make(rng, cat)
        if cat: return b
        r = np.random.default_rng(int(rng.integers(2 ** 31))); b["post"] = POST[int(r.integers(len(POST)))]; b["db"] += BOOST; b["chest"], b["belly"] = float(np.clip(r.normal(3.1, 1.1), .8, 6)), float(np.clip(r.normal(9., 2.5), 3, 15)); b["rms"] = SWAY[int(r.integers(len(SWAY)))] if b["post"] == "standing" else tuple(np.array([.7, .6]) * np.exp(.42 * r.standard_normal())) if b["post"] == "sitting" else (0., 0.); return b

    def field(s, st, b, off, others, face):
        """One-way field at one body part as a power series in its movement: [term, antenna, tone], for movement in metres along x, y and for breathing towards `face`."""
        f = s.f; sl = f.rows(st, b); k = f.I[sl][:, 1]; m = len(k); out = torch.zeros(len(ORD), 16, len(F), dtype=c64, device=dev)
        if not m: return out
        n = f.n[sl]; last = np.where((n > 0)[:, None], f.verts[sl][np.arange(m), np.maximum(n - 1, 0)], f.ant[st][k]); u = last - f.body[b]; u = u / np.linalg.norm(u, axis=1)[:, None]; a = f.a[sl] * (f.shade(st, b, sl, others) if len(others) else 1); jk = 2j * np.pi * Q.fT / C0
        W = Q.ft(a, torch.complex128)[:, None] * torch.exp(-2j * np.pi * Q.ft(f.tau[sl], torch.complex128)[:, None] * (Q.fT - Q.FC)) * Q.ft(f.fac[sl][:, f.f0] * (1 - f.fw) + f.fac[sl][:, f.f0 + 1] * f.fw, torch.complex128) * torch.exp(jk * Q.ft(u @ np.asarray(off, float), torch.float64)[:, None]); W = W.to(c64); br = .2 + .8 * np.maximum(u @ np.asarray(face, float), 0); ka = Q.ft(k, torch.int64)
        for c, (i, j, l) in enumerate(ORD): out[c].index_add_(0, ka, W * Q.ft(u[:, 0] ** i * u[:, 1] ** j * br ** l / (math.factorial(i) * math.factorial(j) * math.factorial(l)))[:, None])
        return out * torch.stack([(jk ** (i + j + l)).to(c64) for i, j, l in ORD])[:, None]

    def echo(s, i, b, spot, others, rng, d=None):
        if b["cat"]: return super().echo(i, b, spot, others, rng, d)
        assert d is None, "measured movement with a moving radar is not built yet"
        st = s.pl[i]; c = s.f.ant[st][:, :2].mean(0) - s.P[spot]; c = c / np.linalg.norm(c); e = np.array([-c[1], c[0]]); n = s.B.shape[1]; t = np.arange(n) / RATE; fc = np.array([np.cos(b["face"]), np.sin(b["face"])]); sd = np.array([-fc[1], fc[0]]); po = b["post"]
        base, z0, up = {"standing": (0, 1.2, (0, 0, 0)), "sitting": (0, 1.2, (-.4, -.75, 0)), "lying": (s.f.np, .2, (.35, .35, .35))}[po]; face = np.r_[fc, 0.] if po != "lying" else np.array([0, 0, 1.]); wave = np.sin(2 * np.pi * b["hz"] * t * (1 + .03 * rng.standard_normal()) + rng.uniform(0, 6.28)) / 2 * 1e-3; sw = (s.slow(rng)[:, None] * b["rms"][0] * fc + s.slow(rng)[:, None] * b["rms"][1] * sd) * 1e-3
        if po == "lying": parts = [(np.r_[fc * .15, up[0]], .3, 0., b["chest"]), (np.r_[-fc * .15, up[1]], .3, 0., b["belly"]), (np.r_[-fc * .6, up[2]], .3, 0., 0.), (np.r_[fc * .5, up[2]], .1, 0., 0.)]
        else: q = (1.2, .7, 1.6) if po == "standing" else (.95, .1, 1.3); zz = (0, -.5, .4) if po == "standing" else (-.4, -.75, 0); parts = [(np.r_[c * r + e * b["lat"][j], zz[j]], w, q[j] / .95, b["chest"] if j == 0 else 0.) for j, (r, w) in enumerate(((.13, .6), (.08, .3), (.08, .1)))]
        am = s.amp0 * 10 ** (b["db"] / 20); acc = []
        for off, w, gain, mm in parts:
            if not gain and not mm: continue
            x = sw * gain; q = wave * mm; M = Q.ft(np.stack([x[:, 0] ** i_ * x[:, 1] ** j_ * q ** l_ for i_, j_, l_ in ORD], 1), torch.float32).to(c64); acc.append((M, s.field(st, spot + base, off, others, face), w ** .5))
        out = []; Bt = Q.ft(s.B).to(c64)
        for f0 in range(0, len(F), 67):          # a block of tones at a time, to keep the card memory small
            y = 0
            for M, W, w in acc: G = torch.einsum("tc,caf->taf", M, W[:, :, f0:f0 + 67]); y = y + G[:, s.pi] * G[:, s.pj] * w
            out.append(torch.einsum("kt,tpf->kpf", Bt, y - y.mean(0)))
        return torch.cat(out, 2) * (am * 2 / np.sqrt(n))


def main():
    t0 = time.time(); n = int(E_("PLACES", 10)); fl = int(E_("FLOOR", 0)); H = Sim(PA.NAME, fl, n); lim = float(E_("LIMIT", 10)); np_, nc = int(E_("NP", 3)), int(E_("NC", 1)); torch.manual_seed(2); print(f"# {PA.NAME} floor {fl} places {n} ({H.pl}) T {T} K {H.K} spots {len(H.P)} set-up {time.time() - t0:.0f} s", flush=True)
    with open(E_("OUT3"), "w") as fh:
        for k in range(int(E_("DRAWS", 20))):
            real, D, C, own = H.draw4(k, np_, nc); found, info = H.find(D, C, lim, nmax=16)
            fh.write(json.dumps(dict(status="simulated", switches=H.f.sw, villa=PA.NAME, floor=fl, places=n, T=T, draw=k, people=H.P[real[:np_]].round(2).tolist(), cat=H.P[real[3]].round(2).tolist() if nc else [-9, -9], shoe=H.P[real[4]].round(2).tolist(), own=own, found=found, info=info)) + "\n"); fh.flush()
    print("# patterns taken out per place, median and most:", int(np.median(s_)) , max(s_)) if (s_ := getattr(H, "rank", None)) else None; print(f"# done {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__": main()
