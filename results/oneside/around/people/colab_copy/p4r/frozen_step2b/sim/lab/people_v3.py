"""People detector, version 3, on the GPU (torch). Simulated. Data, motion model and rooms exactly as people_wsep.py; the noise is drawn on the GPU unless NPRNG=1.
New: (1) each stop gives a likelihood ratio, person there against noise only, averaged over how strong the body may be seen from that stop, "not seen at all" included, so a blocked stop adds little noise;
(2) a body moves with ONE real pattern, so real and imaginary part must move together; (3) the alarm level is measured on empty houses, not calculated.
Usage: VILLA=G41 T=60 python people_v3.py check|null|run     env: MODE=v3|lin, NP, NC, DRAWS, ALONE=1 (each spot once, one person), OUT3=<file>, DIAG=1"""
import os, sys, json, time
import numpy as np, torch, people_fuse as PF, people_wsep as WS
PA, O, F, C0 = PF.PA, PF.O, PF.F, PF.C0; E_ = os.environ.get; T = WS.T; RATE = WS.RATE; NP, NC = WS.NP, WS.NC; HS, TALL = PF.HS, PF.TALL; dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); torch.set_grad_enabled(False)
JIT = float(E_("JIT", -1)); SHOE = float(E_("SHOE", -20)); CLEAN = int(E_("CLEAN", 0)); MODE = E_("MODE", "v3"); EG = [float(x) for x in E_("EG", "4,10,25,63,160,1000").split(",")]; PI0 = float(E_("PI0", 0.6)); OWN = float(E_("OWN", 6)); NS = 10; POOL = int(E_("POOL", 3)); PEN = float(E_("PEN", 20)); EVMIN = float(E_("EVMIN", 1)); ER = float(E_("ER", 0.1)); EM = float(E_("EM", 0.6)); CAP = float(E_("CAP", 25)); FL = float(E_("FL", 0.15)); WIDE = float(E_("WIDE", 0.6)); FAR = float(E_("FAR", 0.5)); RHO = float(E_("RHO", 0.8)); REF = int(E_("REF", 1)); RATES = WS.RATES
c64 = torch.complex64; CATHZ = [float(x) for x in E_("CATHZ", "0.33,0.6").split(",")]
def motion(rng, cat):
    """WS.motion with the cat's breathing range free (CATHZ; measured cats: asleep about 0.15 to 0.47 Hz). Same draws in the same order."""
    if not cat: return WS.motion(rng, False)
    old = rng.uniform
    class R:
        uniform = staticmethod(lambda a, b: old(*CATHZ) if (a, b) == (0.33, 0.6) else old(a, b)); standard_normal = rng.standard_normal
    return WS.motion(R, True)
if dev.type == "cuda": torch.cuda.set_per_process_memory_fraction(0.18)      # shared card: 4 GB at most


class House:
    def __init__(s):
        PF.T = T; Z = np.load(PA.OUT); s.P, s.G = Z["P"], Z["G"]; s.v, s.pairs, s.path, s.S, s.sig = PF.setup(); s.h = len(s.pairs) // 2; n = int(T * RATE); s.K = int(np.ceil(2 * WS.FMAX * T))
        B = np.array([np.cos(np.pi * k * (np.arange(n) + .5) / n) for k in range(1, s.K + 1)]); s.B = B / np.linalg.norm(B, axis=1)[:, None]
        nf = len(F); s.nfft = 1 << int(np.ceil(np.log2(nf * O.OS))); s.dL = C0 / (s.nfft * (F[1] - F[0])); s.gate = int(O.GATE_M / s.dL); s.win = torch.tensor(np.hanning(nf), dtype=torch.float32, device=dev)
        s.tab = [s.table(np.concatenate(x[1], 1)) for x in s.S]; s.V = len(s.v); s.nx = len(np.arange(0.2, 15, 0.15)); s.ny = s.V // s.nx; s.pi = torch.tensor([p[0] for p in s.pairs], device=dev); s.pj = torch.tensor([p[1] for p in s.pairs], device=dev)
        s.far = [torch.tensor(np.stack([q.mean(0) for q in x[1]]), device=dev) for x in s.S]; s.order = [f.argsort(1) for f in s.far]; s.near = torch.tensor((np.abs(s.v[:, None, 0] - s.v[None, :, 0]) < (POOL // 2 + .5) * .15) & (np.abs(s.v[:, None, 1] - s.v[None, :, 1]) < (POOL // 2 + .5) * .15), device=dev)
        s.amp = {c: torch.tensor(10 ** (-14 / 20) * np.sqrt(4 * np.pi * 10 ** (PF.RCS[c] / 10)) * F / C0, dtype=torch.float32, device=dev) for c in PF.RCS}
        s.mu = torch.stack([(s.image(s.noise(64), i).abs() ** 2).mean() for i in range(NS)]); s.WB = WS.weights(10, s.B); s.shares(); s.paths = np.load(f"/content/p3/paths_{PA.NAME}.npz")["R"] if JIT >= 0 else None

    def table(s, L):
        x = L.astype(np.float32) / s.dL; i = np.clip(np.floor(x).astype(np.int64), 0, s.nfft - 2); ph = np.exp(2j * np.pi * F[0] * L.astype(np.float32) / C0) * (x < s.nfft - 1)
        return torch.tensor(i, device=dev), torch.tensor((x - i).astype(np.float32), device=dev), torch.tensor(ph.astype(np.complex64), device=dev)

    def prof(s, y): p = torch.fft.ifft(y * s.win, n=s.nfft, dim=-1); p[..., :s.gate] = 0; p[..., -s.gate:] = 0; return p

    def samp(s, p, t):
        """p [..., pairs, nfft] at table t -> [..., pairs, k]"""
        i, w, ph = t; q = p.reshape(-1, *p.shape[-2:]); out = []
        for y in q: a = torch.gather(y, 1, i); b = torch.gather(y, 1, i + 1); out.append(((1 - w) * a + w * b) * ph)
        return torch.stack(out).reshape(*p.shape[:-1], i.shape[1])

    def image(s, y, i): q = s.prof(y); return torch.stack([s.samp(x, s.tab[i]).sum(0) for x in q]).reshape(len(y), 2, -1)      # [n, height, spot]

    def still(s, i, rng, rms):
        """Echo of everything that stands still, seen while the radar sways rms metres on each axis (same sway spectrum as a body, one rigid mast): [pattern, pair, tone], the mean over time gone."""
        R = s.paths[s.paths[:, 0] == i]; n = s.B.shape[1]; q = np.fft.rfftfreq(n, 1 / RATE); d = np.array([np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * np.where(q > 0, 1 / np.maximum(q, 0.05), 0) * (q < 0.5), n) for _ in range(3)]); d *= rms / d.std(1)[:, None]
        ft = lambda x, w=torch.complex128: torch.tensor(x, dtype=w, device=dev); f = ft(np.asarray(F)); fc = 3.2e9; tau = R[:, 4] + 1j * R[:, 5]; a = ft(R[:, 2] + 1j * R[:, 3])[:, None] * torch.exp(-2j * np.pi * ft(tau)[:, None] * (f - fc)); g = ft(R[:, 6:9] @ d / C0); out = torch.zeros(s.K, len(s.pairs), len(F), dtype=c64, device=dev)
        B = ft(s.B); step = 40
        for p in range(len(s.pairs)):
            k = torch.tensor(np.flatnonzero(R[:, 1] == p), device=dev)
            if not len(k): continue
            for m in range(0, len(F), step): H = torch.einsum("kf,ktf->tf", a[k, m:m + step], torch.exp(2j * np.pi * g[k][:, :, None] * f[m:m + step])); out[:, p, m:m + step] = (B @ H).to(c64)
        return out * (10 ** (-14 / 20) * 2 / np.sqrt(n)), torch.tensor((s.B @ d[1] / PA.DSW * 2 / np.sqrt(n)).astype(np.float32), device=dev)          # scale: a body swaying 2.5 mm rms gives its traced 5 mm difference

    def steady(s, y, i):
        """The outer wall stands still and is the first echo, so what moves there is the radar itself: read those patterns from the wall's echo (path 3.0 to 4.1 m) and take them out everywhere."""
        q = s.prof(y)[:, :, int(3.0 / s.dL):int(4.1 / s.dL)].reshape(s.K, -1); M = torch.cat([q.real, q.imag], 1); z = s.prof(s.noise(s.K))[:, :, int(3.0 / s.dL):int(4.1 / s.dL)].reshape(s.K, -1); lim = torch.linalg.svdvals(torch.cat([z.real, z.imag], 1))[0]
        U, S_, _ = torch.linalg.svd(M, full_matrices=False); r = min(int((S_ > 1.1 * lim).sum()), CLEAN); s.removed = r; U = U[:, :r].to(c64); return y - torch.tensordot(U, torch.tensordot(U.conj().T, y, 1), 1)

    def noise(s, n): return torch.randn(n, len(s.pairs), len(F), dtype=c64, device=dev) * (s.sig * np.sqrt(2))

    def body(s, i, c, cl, p): g = torch.tensor(s.G[i, c, :, p], device=dev); return s.amp[cl] * (g[1][s.pi] * g[1][s.pj] - g[0][s.pi] * g[0][s.pj])

    def shares(s, n=400):
        """Expected share of a person's movement in each slow pattern, one row per breathing rate."""
        m = s.B.shape[1]; t = np.arange(m) / RATE; q = np.fft.rfftfreq(m, 1 / RATE); R = []
        for f in RATES:
            rng = np.random.default_rng(3); p = np.zeros(s.K)
            for _ in range(n):
                a = np.sin(2 * np.pi * f * t * (1 + 0.03 * rng.standard_normal()) + rng.uniform(0, 6.28)); b = np.fft.irfft(np.fft.rfft(rng.standard_normal(m)) * np.where(q > 0, 1 / np.maximum(q, 0.05), 0) * (q < 0.5), m)
                for x in (a - a.mean(), b - b.mean()): p += 0.5 * (s.B @ (x / np.linalg.norm(x))) ** 2 / n
            R.append(p)
        s.p = np.array(R); s.pt = torch.tensor(s.p, dtype=torch.float32, device=dev); W = np.array([[2 * e * p / (1 + 2 * e * p) for e in EG] for p in s.p]); s.W3 = torch.tensor(W, dtype=torch.float32, device=dev); s.cst = torch.tensor(-0.5 * np.log(1 + 2 * np.array(EG)[None, :, None] * s.p[:, None]).sum(-1), dtype=torch.float32, device=dev)
        s.WL = torch.tensor(s.WB, dtype=torch.float32, device=dev); s.TB = torch.tensor([WS.limit(w, NS, 1e-3 / (2 * len(s.v) * len(s.WB))) for w in s.WB], dtype=torch.float32, device=dev)

    def one(s, c, i):
        """One stop's evidence [rate, height, spot]; c [pattern, height, spot]."""
        A = (c.abs() ** 2 / s.mu[i]).reshape(s.K, -1)
        if MODE == "lin": return (s.WL @ A).reshape(len(RATES), 2, -1)
        q = (c * c / s.mu[i]).reshape(s.K, -1); nf, ne = s.W3.shape[:2]; w = s.W3.reshape(nf * ne, -1); x = 0.5 * (w.to(c64) @ q).abs(); l = 0.5 * (w @ A) + x + torch.log(torch.special.i0e(x)) + s.cst.reshape(-1, 1)
        l = torch.logsumexp(l.reshape(nf, ne, -1), 1) + np.log((1 - PI0) / ne); return torch.logaddexp(l, torch.full_like(l, np.log(PI0))).reshape(nf, 2, -1)

    def total(s, ev): J = sum(s.pool(e) if MODE == "lin" else s.soft(e) for e in ev); return 10 * torch.log10(J / s.TB[:, None, None]) if MODE == "lin" else J - np.log(len(RATES)) + torch.logsumexp(J, 0, keepdim=True) - J.amax(0, keepdim=True)

    def pool(s, x, k=None):
        """Largest value within a few cells (used to place a mark)."""
        k = POOL if k is None else k; return x if k < 3 else torch.nn.functional.max_pool2d(x.reshape(-1, 1, s.ny, s.nx), k, 1, k // 2).reshape(x.shape)

    def soft(s, x):
        """Average likelihood over a few cells: each stop may place one body a little apart, since walls inside delay the echo by an unknown amount."""
        if POOL < 3: return x
        h = POOL // 2; y = torch.nn.functional.pad(x.reshape(-1, 1, s.ny, s.nx), (h, h, h, h), value=float(np.log(PI0)))[:, 0]; return torch.logsumexp(torch.stack([y[:, a:a + s.ny, b:b + s.nx] for a in range(POOL) for b in range(POOL)]), 0).reshape(x.shape) - 2 * np.log(POOL)

    def null(s, n):
        out = []
        for _ in range(n): out.append(float(s.total([s.one(s.image(s.noise(s.K), i), i) for i in range(NS)]).max()))
        return np.array(out)

    def draw(s, k, np_, nc, npr=False, alone=False):
        rng = np.random.default_rng([77, int(PA.NAME[1:]), k]); real = [k] if alone else []; P = s.P
        for i in rng.permutation(len(P)):
            if len(real) < 5 and all(np.hypot(*(P[i] - P[j])) > 1.5 for j in real): real.append(int(i))
        ids = [(0, "person", p) for p in real[:np_]] + [(1, "cat", p) for p in (real[:1] if alone and nc else real[3:3 + nc])]; D, C, own = [], [], []
        for i in range(NS):
            if npr: y = torch.tensor(((rng.standard_normal((s.K, len(s.pairs), len(F))) + 1j * rng.standard_normal((s.K, len(s.pairs), len(F)))).astype(np.complex64) * s.sig).astype(np.complex64), device=dev)
            else: y = s.noise(s.K)
            st = []
            for c, cl, p in ids: b = s.body(i, c, cl, p); y = y + torch.tensor((s.B @ motion(rng, c == 1)).astype(np.float32), device=dev)[:, None, None] * b; st.append(b)
            if npr: z = rng.standard_normal((len(s.pairs), len(F))) + 1j * rng.standard_normal((len(s.pairs), len(F))); s.mu[i] = (s.image(torch.tensor((z * s.sig).astype(np.complex64), device=dev)[None], i).abs() ** 2).mean()
            if JIT >= 0:                                          # the shoe: a still echo of SHOE dBsm at 0.2 m; the radar moving 5 mm changes it as the traced 5 mm step of a body does
                w, dy = s.still(i, np.random.default_rng([99, int(PA.NAME[1:]), k, i]), JIT * 1e-3); y = y + w + dy[:, None, None] * s.body(i, 1, "cat", real[4]) * 10 ** ((SHOE - PF.RCS["cat"]) / 20)
                if CLEAN: y = s.steady(y, i)
            D.append(y); C.append(s.image(y, i)); own.append((s.image(torch.stack(st), i).abs() ** 2 / s.mu[i]) if E_("DIAG") and st else None)
        return real, ids, D, C, own

    def height(s, i, m, y):
        """Echo power against height for the part y [pairs, tone] that moves with the body, near spot m: three readings."""
        d = np.arange(-.4, .41, .1); X, Y, Q = np.meshgrid(d, d, HS, indexing="ij"); w = np.c_[X.ravel() + s.v[m, 0], Y.ravel() + s.v[m, 1], Q.ravel()]; q = s.samp(s.prof(y[None]), s.table(s.path(w, s.S[i][0])))[0]
        a, b = q[:s.h].sum(0), q[s.h:].sum(0); return (torch.minimum(a.abs(), b.abs()) ** 2 / s.mu[i]).reshape(X.shape).cpu().numpy(), ((a + b).abs() ** 2 / s.mu[i]).reshape(X.shape).cpu().numpy()

    def lead(s, i, m, y):
        """Power against distance for each antenna row by itself (2 cm steps, 0.9 m either side of the spot, best of five directions): row 2.0 m, row 0.6 m."""
        c = s.S[i][0][:8].mean(0)[:2]; g = s.v[m] - c; R = np.hypot(*g); u = g / R; n = np.array([-u[1], u[0]]); rr = R + np.arange(-0.9, 0.91, 0.02); pr = s.prof(y[None]); out = []
        for r in (0, 1):
            w = np.concatenate([np.c_[c + (u + n * q / R)[None] * rr[:, None], np.full(len(rr), PA.ZA[r])] for q in (-.4, -.2, 0, .2, .4)]); x = s.samp(pr, s.table(s.path(w, s.S[i][0])))[0][r * s.h:(r + 1) * s.h].sum(0); out.append(((x.abs() ** 2) / s.mu[i] * 2).reshape(5, -1).amax(0).cpu().numpy().round(1).tolist())
        return [round(float(R), 2)] + out

    def local(s, e, m):
        """Best spot of one stop next to spot m."""
        return int(torch.where(s.near[m], e, torch.full_like(e, -1e9)).argmax())

    def pattern(s, c, W): return torch.linalg.svd(torch.stack([c.real, c.imag]) * W, full_matrices=False)[2][0]

    def refine(s, i, C, e, f, S=None):
        """Read the movement again from every spot of the house that moves with it (body and bounces), each pattern weighted by what the strength allows."""
        q0 = S
        for _ in range(4):
            a = torch.tensordot(e.to(c64), C, 1).abs() ** 2 / s.mu[i]; tot = 0.5 * ((C.abs() ** 2).sum(0) + (C ** 2).sum(0).abs()) / s.mu[i] - 0.55 * s.K; S0 = q0 if q0 is not None else float(a.max()); q0 = float(a.max()); ok = (a > 16) & (a > max(0.45, RHO * S0 / (S0 + 25)) * tot)
            if not bool(ok.any()): return e
            X = C[:, ok]; b = torch.tensordot(e.to(c64), X, 1); g = (b.conj() * X).real.sum(1); w = 2 * a.max() * s.pt[f]; g = g * w / (1 + w); e = g / g.norm()
        return e

    def early(s, i, C, e, z):
        """True where an echo with the same movement e reaches stop i clearly before this spot would: then this spot can only be a bounce."""
        a = torch.tensordot(e.to(c64), C[:, z], 1).abs() ** 2 / s.mu[i]; tot = 0.5 * ((C[:, z].abs() ** 2).sum(0) + (C[:, z] ** 2).sum(0).abs()) / s.mu[i] - 0.55 * s.K; a = torch.where((a > 16) & (a > 0.6 * tot), a, torch.zeros_like(a))
        o = s.order[i][z]; f = s.far[i][z][o].contiguous(); cm = torch.cummax(a[o], 0)[0]; k = torch.searchsorted(f, f - EM) - 1; first = torch.where(k >= 0, cm[k.clamp(min=0)], torch.zeros_like(cm)); out = torch.zeros(s.V, dtype=torch.bool, device=dev)      # EM metres of path there and back
        out[o] = first > torch.clamp(ER * a.max(), min=16); return out

    def find(s, D, C, thr, nmax=14):
        D, C = list(D), list(C); ev = [s.one(C[i], i) for i in range(NS)]; found = []; info = []
        for _ in range(nmax):
            J = s.total(ev); top = float(J.max())
            if top <= thr: break
            J2 = J + 0.05 * sum(ev) if MODE != "lin" else J; f, z, m = np.unravel_index(int(J2.argmax()), J.shape); W = s.WL[f]; E = {}; m0, z0 = m, z
            for i in range(NS):
                q = s.local(ev[i][f, z], m)
                if float(ev[i][f, z, q]) > EVMIN: E[i] = s.pattern(C[i][:, z, q], W)
            if not E: break
            if REF: E = {i: s.refine(i, C[i], e, f, float((e.to(c64) @ C[i][:, z, s.local(ev[i][f, z], m)]).abs() ** 2 / s.mu[i])) for i, e in E.items()}
            if PEN:                                              # one strong bounce must not beat a body that several stops see: cap each stop, and the body is the first echo of its movement
                st = max(E, key=lambda i: float(ev[i][f, z, s.local(ev[i][f, z], m)])); q = s.local(ev[st][f, z], m); K_ = torch.full((2, s.V), -1e9, device=dev)
                pen = [PEN * s.early(st, C[st], E[st], h).float() for h in (0, 1)]; pe = [s.soft(x[f]) for x in ev]; score = sum(torch.where(x > CAP, CAP + 15 * torch.log(torch.clamp(x, min=CAP) / CAP), x) for x in pe) + 0.05 * sum(x[f] for x in ev)
                for h in (0, 1):
                    a = torch.tensordot(E[st].to(c64), C[st][:, h], 1).abs() ** 2 / s.mu[st]; tot = 0.5 * ((C[st][:, h].abs() ** 2).sum(0) + (C[st][:, h] ** 2).sum(0).abs()) / s.mu[st] - 0.55 * s.K; can = (a > max(8, FL * float(a.max()))) & (a > 0.6 * tot) & (s.far[st][h] < s.far[st][z, q] + FAR)
                    can = s.pool(can.float()[None, None])[0, 0] > 0; can[m] |= bool(h == z); K_[h] = torch.where(can, score[h] - pen[h], K_[h])
                z, m = np.unravel_index(int(K_.argmax()), K_.shape)
                for i in range(NS):
                    q = s.local(ev[i][f, z], m)
                    if float(ev[i][f, z, q]) > EVMIN and (i not in E or (i != st and m != m0)): E[i] = s.pattern(C[i][:, z, q], W); E[i] = s.refine(i, C[i], E[i], f) if REF else E[i]
            if WIDE:                                             # a stop may place the body up to WIDE m off; if it clearly hears something moving there, that is the same body
                nr = torch.tensor(np.hypot(*(s.v - s.v[m]).T) < WIDE, device=dev)
                for i in range(NS):
                    if i in E: continue
                    x = torch.where(nr, ev[i][f], torch.full_like(ev[i][f], -1e9)); h, q = np.unravel_index(int(x.argmax()), x.shape)
                    if float(x[h, q]) > 6: E[i] = s.pattern(C[i][:, h, q], W); E[i] = s.refine(i, C[i], E[i], f) if REF else E[i]
            ES = [round(float(e[f, z, s.local(e[f, z], m)]), 1) for e in ev]; best = np.zeros(NS); r = np.zeros(len(HS)); ha, hb, ld = {}, {}, {}
            for i, e in E.items():
                q = s.local(ev[i][f, z], m); best[i] = float((e.to(c64) @ C[i][:, z, q]).abs() ** 2 / s.mu[i]); y = torch.tensordot(e.to(c64), D[i], 1)
                if best[i] > 6: a, b = s.height(i, q, y); r += a.max((0, 1)); ha[i], hb[i] = np.round(a.max((0, 1)), 1).tolist(), np.round(b.max((0, 1)), 1).tolist(); ld[i] = s.lead(i, q, y) if best[i] > 12 else None
                C[i] = C[i] - e[:, None, None] * torch.tensordot(e.to(c64), C[i], 1)[None]; D[i] = D[i] - e[:, None, None] * y[None]; ev[i] = s.one(C[i], i)
            db = lambda q: round(float(10 * np.log10(max(q[HS > TALL].max(), 1e-30) / max(q[HS < TALL].max(), 1e-30))), 1); hs = lambda h: db(sum(np.array(x) for x in h.values())) if h else 0.0
            if all(np.hypot(*(s.v[m] - s.v[g["m"]])) > 0.8 for g in info):
                found.append([round(float(s.v[m, 0]), 2), round(float(s.v[m, 1]), 2), round(top - thr, 2), round(float(np.sort(best)[-2]), 1), db(r)])
                info.append(dict(m=int(m), z=int(z), moved=bool(m != m0), jz=[round(float(J[f, h, m]), 1) for h in (0, 1)], rate=round(float(RATES[f]), 3), ev=ES, own=best.round(1).tolist(), h_coh=hs(hb), h_sum=hs(ha), ha=ha, hb=hb, lead=ld))
        return found, info


def main():
    t0 = time.time(); H = House(); cmd = sys.argv[1]; print(f"# {PA.NAME} T={T} mode={MODE} spots={len(H.P)} grid={H.V} K={H.K} set-up {time.time() - t0:.0f} s", flush=True)
    if cmd == "check":
        torch.manual_seed(1)
        for k in range(2):
            real, ids, D, C, own = H.draw(k, NP, NC, npr=True); f, info = H.find(D, C, 0.0); print(json.dumps(dict(draw=k, people=H.P[real[:NP]].round(2).tolist(), found=f)), f"{time.time() - t0:.0f} s", flush=True)
    if cmd == "run" and E_("LIMIT"): thr = {float(E_("PFA", 1e-3)): float(E_("LIMIT"))}
    elif cmd in ("null", "run"):
        cf = E_("NULLF", f"/content/p3/null_{PA.NAME}_{T:.0f}_{MODE}_{E_('TAG', '')}.npy"); torch.manual_seed(1); n = int(E_("NULLS", 200)); x = np.load(cf) if os.path.exists(cf) else H.null(n); np.save(cf, x); q0 = np.quantile(x, 0.8); s0 = (x[x > q0] - q0).mean(); g = lambda q: float(q0 + s0 * np.log(0.2 / q)); thr = {q: g(q) for q in (1e-1, 1e-2, 1e-3)}      # exponential tail over the highest fifth
        print("# empty houses", len(x), "highest", x.max().round(2), "slope", s0.round(2), "levels", {q: round(t, 2) for q, t in thr.items()}, f"{time.time() - t0:.0f} s", flush=True)
    if cmd == "run":
        lim = thr[float(E_("PFA", 1e-3))]; alone = bool(E_("ALONE")); N = len(H.P) if alone else int(E_("DRAWS", 24)); np_, nc = ((0, 1) if E_("ALONE") == "cat" else (1, 0)) if alone else (NP, NC); torch.manual_seed(2)
        with open(E_("OUT3"), "w") as fh:
            for k in range(N):
                real, ids, D, C, own = H.draw(k, np_, nc, alone=alone); J = H.total([H.one(C[i], i) for i in range(NS)]).amax((0, 1)).cpu().numpy(); P = H.P
                lev = [round(float(J[np.hypot(*(H.v - P[r]).T) < 0.5].max()) - lim, 2) for r in real[:np_]]; found, info = H.find(D, C, lim)
                rec = dict(status="simulated", mode=MODE, villa=PA.NAME, T=T, draw=k, level=lev, people=P[real[:np_]].round(2).tolist(), cat=P[real[0 if alone else 3]].round(2).tolist() if nc else [-9, -9], shoe=P[real[4]].round(2).tolist(), found=found, info=info)
                if own[0] is not None:
                    for g in info: g["from"] = [[round(float(o[b, g["z"], g["m"]]), 1) for o in own] for b in range(len(ids))]          # signal of each body at this spot, per stop
                    rec["own"] = [[round(float(o[b][:, np.hypot(*(H.v - P[p]).T) < 0.5].max()), 1) for o in own] for b, (_, _, p) in enumerate(ids)]
                fh.write(json.dumps(rec) + "\n"); fh.flush()
        print(f"# done {N} houses {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__": main()
