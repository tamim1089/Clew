"""People detector, version 3, on the GPU (torch). Simulated. Data, motion model and rooms exactly as people_wsep.py; the noise is drawn on the GPU unless NPRNG=1.
New: (1) each stop gives a likelihood ratio, person there against noise only, averaged over how strong the body may be seen from that stop, "not seen at all" included, so a blocked stop adds little noise;
(2) a body moves with ONE real pattern, so real and imaginary part must move together; (3) the alarm level is measured on empty houses, not calculated.
Usage: VILLA=G41 T=60 python people_v3.py check|null|run     env: MODE=v3|lin, NP, NC, DRAWS, ALONE=1 (each spot once, one person), OUT3=<file>, DIAG=1"""
import os, sys, json, time
import numpy as np, torch, people_fuse as PF, people_wsep as WS
PA, O, F, C0 = PF.PA, PF.O, PF.F, PF.C0; E_ = os.environ.get; T = WS.T; RATE = WS.RATE; NP, NC = WS.NP, WS.NC; HS, TALL = PF.HS, PF.TALL; dev = torch.device("cuda" if torch.cuda.is_available() else "cpu"); torch.set_grad_enabled(False)
MODE = E_("MODE", "v3"); EG = [float(x) for x in E_("EG", "4,10,25,63,160").split(",")]; PI0 = float(E_("PI0", 0.3)); OWN = float(E_("OWN", 6)); NS = 10; OFF = float(E_("OFF", 0)); RATES = WS.RATES
c64 = torch.complex64


class House:
    def __init__(s):
        PF.T = T; Z = np.load(PA.OUT); s.P, s.G = Z["P"], Z["G"]; s.v, s.pairs, s.path, s.S, s.sig = PF.setup(); s.h = len(s.pairs) // 2; n = int(T * RATE); s.K = int(np.ceil(2 * WS.FMAX * T))
        B = np.array([np.cos(np.pi * k * (np.arange(n) + .5) / n) for k in range(1, s.K + 1)]); s.B = B / np.linalg.norm(B, axis=1)[:, None]
        nf = len(F); s.nfft = 1 << int(np.ceil(np.log2(nf * O.OS))); s.dL = C0 / (s.nfft * (F[1] - F[0])); s.gate = int(O.GATE_M / s.dL); s.win = torch.tensor(np.hanning(nf), dtype=torch.float32, device=dev)
        s.tab = [s.table(np.concatenate(x[1], 1)) for x in s.S]; s.V = len(s.v); s.pi = torch.tensor([p[0] for p in s.pairs], device=dev); s.pj = torch.tensor([p[1] for p in s.pairs], device=dev)
        s.amp = {c: torch.tensor(10 ** (-14 / 20) * np.sqrt(4 * np.pi * 10 ** (PF.RCS[c] / 10)) * F / C0, dtype=torch.float32, device=dev) for c in PF.RCS}
        s.mu = torch.stack([(s.image(s.noise(64), i).abs() ** 2).mean() for i in range(NS)]); s.WB = WS.weights(10, s.B); s.shares()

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
        s.p = np.array(R); W = np.array([[2 * e * p / (1 + 2 * e * p) for e in EG] for p in s.p]); s.W3 = torch.tensor(W, dtype=torch.float32, device=dev); s.cst = torch.tensor(-0.5 * np.log(1 + 2 * np.array(EG)[None, :, None] * s.p[:, None]).sum(-1), dtype=torch.float32, device=dev)
        s.WL = torch.tensor(s.WB, dtype=torch.float32, device=dev); s.TB = torch.tensor([WS.limit(w, NS, 1e-3 / (2 * len(s.v) * len(s.WB))) for w in s.WB], dtype=torch.float32, device=dev)

    def one(s, c, i):
        """One stop's evidence [rate, height, spot]; c [pattern, height, spot]."""
        A = (c.abs() ** 2 / s.mu[i]).reshape(s.K, -1)
        if MODE == "lin": return (s.WL @ A).reshape(len(RATES), 2, -1)
        q = (c * c / s.mu[i]).reshape(s.K, -1); nf, ne = s.W3.shape[:2]; w = s.W3.reshape(nf * ne, -1); x = 0.5 * (w.to(c64) @ q).abs(); l = 0.5 * (w @ A) + x + torch.log(torch.special.i0e(x)) + s.cst.reshape(-1, 1)
        l = torch.logsumexp(l.reshape(nf, ne, -1), 1) + np.log((1 - PI0) / ne); return torch.logaddexp(l, torch.full_like(l, np.log(PI0))).reshape(nf, 2, -1)

    def total(s, ev): J = sum(ev); return 10 * torch.log10(J / s.TB[:, None, None]) if MODE == "lin" else J

    def null(s, n):
        out = []
        for _ in range(n): out.append(float(s.total([s.one(s.image(s.noise(s.K), i), i) for i in range(NS)]).max()))
        return np.array(out)

    def draw(s, k, np_, nc, npr=False, alone=False):
        rng = np.random.default_rng([77, int(PA.NAME[1:]), k]); real = [k] if alone else []; P = s.P
        for i in rng.permutation(len(P)):
            if len(real) < 5 and all(np.hypot(*(P[i] - P[j])) > 1.5 for j in real): real.append(int(i))
        ids = [(0, "person", p) for p in real[:np_]] + [(1, "cat", p) for p in real[3:3 + nc]]; D, C, own = [], [], []
        for i in range(NS):
            if npr: y = torch.tensor(((rng.standard_normal((s.K, len(s.pairs), len(F))) + 1j * rng.standard_normal((s.K, len(s.pairs), len(F)))).astype(np.complex64) * s.sig).astype(np.complex64), device=dev)
            else: y = s.noise(s.K)
            st = []
            for c, cl, p in ids: b = s.body(i, c, cl, p); y = y + torch.tensor((s.B @ WS.motion(rng, c == 1)).astype(np.float32), device=dev)[:, None, None] * b; st.append(b)
            if npr: z = rng.standard_normal((len(s.pairs), len(F))) + 1j * rng.standard_normal((len(s.pairs), len(F))); s.mu[i] = (s.image(torch.tensor((z * s.sig).astype(np.complex64), device=dev)[None], i).abs() ** 2).mean()
            D.append(y); C.append(s.image(y, i)); own.append((s.image(torch.stack(st), i).abs() ** 2 / s.mu[i]) if E_("DIAG") and st else None)
        return real, ids, D, C, own

    def height(s, i, m, y):
        """Echo power against height for the part y [pairs, tone] that moves with the body, near spot m: three readings."""
        d = np.arange(-.4, .41, .1); X, Y, Q = np.meshgrid(d, d, HS, indexing="ij"); w = np.c_[X.ravel() + s.v[m, 0], Y.ravel() + s.v[m, 1], Q.ravel()]; q = s.samp(s.prof(y[None]), s.table(s.path(w, s.S[i][0])))[0]
        a, b = q[:s.h].sum(0), q[s.h:].sum(0); return (torch.minimum(a.abs(), b.abs()) ** 2 / s.mu[i]).reshape(X.shape).cpu().numpy(), ((a + b).abs() ** 2 / s.mu[i]).reshape(X.shape).cpu().numpy()

    def find(s, D, C, thr, nmax=14):
        D, C = list(D), list(C); ev = [s.one(C[i], i) for i in range(NS)]; found = []; info = []
        for _ in range(nmax):
            J = s.total(ev); top = float(J.max())
            if top <= thr: break
            f, z, m = np.unravel_index(int(J.argmax()), J.shape); W = s.WL[f]; best = []; ES = [round(float(e[f, z, m]), 1) for e in ev]; r = np.zeros(len(HS)); rs = np.zeros((9, 9, len(HS))); cs = rs.copy()
            for i in range(NS):
                c = C[i][:, z, m]; M = torch.stack([c.real, c.imag]) * W; e = torch.linalg.svd(M, full_matrices=False)[2][0]; own = float((e.to(c64) @ c).abs() ** 2 / s.mu[i]); best.append(own)
                if own < OWN: continue
                y = torch.tensordot(e.to(c64), D[i], 1); a, b = s.height(i, m, y); r += a.max((0, 1)); rs += a; cs += b
                C[i] = C[i] - e[:, None, None] * torch.tensordot(e.to(c64), C[i], 1)[None]; D[i] = D[i] - e[:, None, None] * y[None]; ev[i] = s.one(C[i], i)
            if max(best) < OWN: break
            db = lambda q: round(float(10 * np.log10(max(q[HS > TALL].max(), 1e-30) / max(q[HS < TALL].max(), 1e-30))), 1)
            if all(np.hypot(*(s.v[m] - s.v[g["m"]])) > 0.8 for g in info):
                found.append([round(float(s.v[m, 0]), 2), round(float(s.v[m, 1]), 2), round(top - thr, 2), round(sorted(best)[-2], 1), db(r)])
                info.append(dict(m=int(m), z=int(z), rate=round(float(RATES[f]), 3), ev=ES, own=[round(b, 1) for b in best], h_sum=db(rs.max((0, 1))), h_coh=db(cs.max((0, 1))), prof=np.round(r, 1).tolist()))
        return found, info


def main():
    t0 = time.time(); H = House(); cmd = sys.argv[1]; print(f"# {PA.NAME} T={T} mode={MODE} spots={len(H.P)} grid={H.V} K={H.K} set-up {time.time() - t0:.0f} s", flush=True)
    if cmd == "check":
        torch.manual_seed(1)
        for k in range(2):
            real, ids, D, C, own = H.draw(k, NP, NC, npr=True); f, info = H.find(D, C, 0.0); print(json.dumps(dict(draw=k, people=H.P[real[:NP]].round(2).tolist(), found=f)), f"{time.time() - t0:.0f} s", flush=True)
    if cmd in ("null", "run"):
        cf = E_("NULLF", f"/content/p3/null_{PA.NAME}_{T:.0f}_{MODE}_{E_('TAG', '')}.npy"); torch.manual_seed(1); n = int(E_("NULLS", 200)); x = np.load(cf) if os.path.exists(cf) else H.null(n); np.save(cf, x); q0 = np.quantile(x, 0.8); s0 = (x[x > q0] - q0).mean(); g = lambda q: float(q0 + s0 * np.log(0.2 / q)); thr = {q: g(q) for q in (1e-1, 1e-2, 1e-3)}      # exponential tail over the highest fifth
        print("# empty houses", len(x), "highest", x.max().round(2), "slope", s0.round(2), "levels", {q: round(t, 2) for q, t in thr.items()}, f"{time.time() - t0:.0f} s", flush=True)
    if cmd == "run":
        lim = thr[float(E_("PFA", 1e-3))]; alone = bool(E_("ALONE")); N = len(H.P) if alone else int(E_("DRAWS", 24)); np_, nc = (1, 0) if alone else (NP, NC); torch.manual_seed(2)
        with open(E_("OUT3"), "w") as fh:
            for k in range(N):
                real, ids, D, C, own = H.draw(k, np_, nc, alone=alone); J = H.total([H.one(C[i], i) for i in range(NS)]).amax((0, 1)).cpu().numpy(); P = H.P
                lev = [round(float(J[np.hypot(*(H.v - P[r]).T) < 0.5].max()) - lim, 2) for r in real[:np_]]; found, info = H.find(D, C, lim)
                rec = dict(status="simulated", mode=MODE, villa=PA.NAME, T=T, draw=k, level=lev, people=P[real[:np_]].round(2).tolist(), cat=P[real[3]].round(2).tolist() if nc else [-9, -9], shoe=P[real[4]].round(2).tolist(), found=found, info=info)
                if own[0] is not None:
                    for g in info: g["from"] = [[round(float(o[b, g["z"], g["m"]]), 1) for o in own] for b in range(len(ids))]          # signal of each body at this spot, per stop
                    rec["own"] = [[round(float(o[b][:, np.hypot(*(H.v - P[p]).T) < 0.5].max()), 1) for o in own] for b, (_, _, p) in enumerate(ids)]
                fh.write(json.dumps(rec) + "\n"); fh.flush()
        print(f"# done {N} houses {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__": main()
