"""People, version 4, common part. Simulated. Works from the stored one-way paths of people_v4_paths.py, so any two of the places can be sender and receiver, a body has a size, moves in any direction and shades the bodies behind it.
Units as in version 3: y = (slow pattern of the movement in metres) * 2/sqrt(n) * change of echo per metre; noise from oneside.add_noise with the time T of one place."""
import os, sys, json, time
import numpy as np, torch, people_v3 as V3
PF, PA, O, F, C0, T, RATE, dev, c64 = V3.PF, V3.PA, V3.O, V3.F, V3.C0, V3.T, V3.RATE, V3.dev, V3.c64; E_ = os.environ.get; F1 = 3.5; FC = 3.2e9
ft = lambda x, w=torch.float32: torch.tensor(np.asarray(x), dtype=w, device=dev); fT = ft(F, torch.float64)
SIDES = ("front", "back", "west", "east")


class Field:
    def __init__(s, villa, floor, root=os.environ.get("P4ROOT", "/content/p4s3")):
        Z = np.load(f"{root}/paths_{villa}_{floor}.npz"); s.sw = str(Z["switches"]) if "switches" in Z else ""; assert s.sw or E_("OLD_FILES"), "path file without a record of the simulator switches (made before 09:00 on 22 Dec): set OLD_FILES=1 to read it on purpose"; assert E_("OLD_FILES") or [json.loads(s.sw).get(k) for k in ("s_fix", "edge_mix", "joints", "rim_pairs", "edge_tones", "short_bounces")] == ["1", "2", "1", "1", 1, 1], "path file made without all five edge repairs: set OLD_FILES=1 to read it on purpose"; s.P, s.fl = Z["P"], floor; s.stops = [(SIDES[int(a)], float(q)) for a, q in Z["stops"]]; I = Z["I"].astype(np.int64); s.np = len(s.P); s.ns = len(s.stops)
        s.ant = list(Z["ant"]) if "ant" in Z else [np.concatenate([PA.ants(sd, q, z + floor * F1) for z in PA.ZA]) for sd, q in s.stops]; I, a_, tau_, v_, n_, fa_ = s.fill(I, Z["a"], Z["tau"], Z["verts"], Z["n"], Z["fac"] if "fac" in Z else np.ones((len(I), 2), np.complex64)); s.tones = Z["tones"] if "fac" in Z else np.array([F[0], F[-1]]); key = (I[:, 0] * 2 * s.np + I[:, 2]) * 16 + I[:, 1]; o = np.argsort(key, kind="stable"); s.key = key[o]; s.I = I[o]; s.a, s.tau, s.verts, s.n, s.fac = a_[o], tau_[o], v_[o], n_[o], fa_[o]; x = np.interp(F, s.tones, np.arange(len(s.tones))); s.f0 = np.minimum(x.astype(int), len(s.tones) - 2); s.fw = (x - s.f0).astype(np.float32)
        s.body = np.r_[np.c_[s.P, np.full(s.np, 1.2 + floor * F1)], np.c_[s.P, np.full(s.np, 0.2 + floor * F1)]]
        if E_("PANEL", "one") != "one":          # 2 x 2 patches in place of one: both = at sender and receiver, rx = at the receivers only; direction of a path as it leaves the traced antenna next to this one
            import people_panel as PN; assert E_("PANEL") in ("both", "rx"); have = sorted(set((Z["I"][:, 1] % 8).tolist())); j = s.I[:, 1]; near = np.array([min(have, key=lambda q: abs(q - x)) for x in range(8)])[j % 8] + j // 8 * 8; A = np.array(s.ant); v = np.where((s.n > 0)[:, None], s.verts[:, 0], s.body[s.I[:, 2]]); u = v - np.where((s.n > 0)[:, None], A[s.I[:, 0], near], A[s.I[:, 0], j]); u = u / np.linalg.norm(u, axis=1)[:, None]
            look = np.array([dict(front=(0, 1), back=(0, -1), west=(1, 0), east=(-1, 0))[q[0]] for q in s.stops], float)[s.I[:, 0]]; g = PN.factor(u, look, s.tones, float(E_("FB_DB", 20))); g = g if E_("PANEL") == "both" else np.where(np.isin(j % 8, PA.RX)[:, None], g, 1.); s.fac = s.fac * g.astype(np.float32); s.sw = s.sw[:-1] + ', "panel": "' + E_("PANEL") + '"}'

    def fill(s, I, a, tau, verts, n, fac):
        """If only some antennas of a row were traced, give the others the paths of the nearest traced one, moved by the mirror point rule: seen from the antenna, a path comes from one fixed point, at the path length along its first direction."""
        have = sorted(set((I[:, 1] % 8).tolist())); A = np.array(s.ant)
        if len(have) == 8: return I, a, tau, verts, n, fac
        out = []
        for j in range(8):
            near = min(have, key=lambda q: abs(q - j)); k = np.flatnonzero(I[:, 1] % 8 == near); J = I[k].copy(); J[:, 1] += j - near; p, p2 = A[I[k, 0], I[k, 1]], A[J[:, 0], J[:, 1]]; body = np.r_[np.c_[s.P, np.full(s.np, 1.2 + s.fl * F1)], np.c_[s.P, np.full(s.np, 0.2 + s.fl * F1)]]
            v = np.where((n[k] > 0)[:, None], verts[k, 0], body[I[k, 2]]); u = v - p; u = u / np.linalg.norm(u, axis=1)[:, None]; R = tau[k].real * C0; d = np.linalg.norm(p + R[:, None] * u - p2, axis=1) - R; out.append((J, a[k] * np.exp(-2j * np.pi * FC * d / C0) * R / (R + d), tau[k] + d / C0, verts[k], n[k], fac[k]))
        return tuple(np.concatenate([o[q] for o in out]) for q in range(6))

    def rows(s, st, b): k = (st * 2 * s.np + b) * 16; return slice(*np.searchsorted(s.key, [k, k + 16]))

    def shade(s, st, b, sl, others, db=10.0, r0=0.2, r1=0.4, top=1.75):
        """Loss of each path that runs through another person (x, y of each in `others`): db inside r0, falling to none at r1."""
        k = s.I[sl]; v, n = s.verts[sl].astype(float), s.n[sl]; m = len(k); A = s.ant[st][k[:, 1]]; B = np.repeat(s.body[b][None], m, 0); q = np.concatenate([A[:, None], v, B[:, None]], 1); idx = np.arange(v.shape[1])[None] >= n[:, None]; q[:, 1:-1][idx] = np.repeat(B[:, None], v.shape[1], 1)[idx]; loss = np.zeros(m)
        p, d = q[:, :-1], np.diff(q, axis=1)
        for c in others:
            t = np.clip(((np.asarray(c) - p[..., :2]) * d[..., :2]).sum(-1) / np.maximum((d[..., :2] ** 2).sum(-1), 1e-9), 0, 1); w = p + d * t[..., None]; r = np.hypot(w[..., 0] - c[0], w[..., 1] - c[1]); z = w[..., 2] - s.fl * F1
            loss += (np.clip((r1 - r) / (r1 - r0), 0, 1) * ((z < top) & (z > 0) & ((d ** 2).sum(-1) > 1e-9))).max(1) * db
        return 10 ** (-loss / 20)

    def g(s, st, b, off=((0, 0, 0),), others=(), face=None):
        """One-way field at body point b (+ offsets): [1 + 3 axes, offset, antenna, tone]; entries 1 to 3 are the change per metre along x, y, z, entry 4 the change per metre of breathing for a body that faces `face`: the surface seen by a path moves outwards, fully at the front, one fifth at the side and back."""
        sl = s.rows(st, b); k = s.I[sl][:, 1]; m = len(k); out = torch.zeros(5, len(off), 16, len(F), dtype=c64, device=dev)
        if not m: return out
        n = s.n[sl]; last = np.where((n > 0)[:, None], s.verts[sl][np.arange(m), np.maximum(n - 1, 0)], s.ant[st][k]); u = last - s.body[b]; u = u / np.linalg.norm(u, axis=1)[:, None]          # moving towards u shortens the path
        a = s.a[sl] * (s.shade(st, b, sl, others) if len(others) else 1); W = ft(a, torch.complex128)[:, None] * torch.exp(-2j * np.pi * ft(s.tau[sl], torch.complex128)[:, None] * (fT - FC)); W = W * ft(s.fac[sl][:, s.f0] * (1 - s.fw) + s.fac[sl][:, s.f0 + 1] * s.fw, torch.complex128); br = ft(0.2 + 0.8 * np.maximum(u @ np.asarray(face if face is not None else (0, 0, 0), float), 0), torch.float64); U = ft(u, torch.float64); ka = ft(k, torch.int64); jk = 2j * np.pi * fT / C0
        for j, o in enumerate(off):
            X = W * torch.exp(jk * (U @ ft(o, torch.float64))[:, None])
            for x in range(5): out[x, j].index_add_(0, ka, (X if x == 0 else X * (U[:, x - 1:x] if x < 4 else br[:, None]) * jk).to(c64))
        return out


class House4(V3.House):
    """Imaging tools of version 3 on the field above; floor-relative heights."""
    def __init__(s, villa, floor):
        PF.T = T; s.f = Field(villa, floor); s.v = PF.grid(); s.pairs = [(i + 8 * r, j + 8 * r) for r in (0, 1) for i in PA.TX for j in PA.RX]; s.h = 16; s.sig = O.add_noise(np.zeros((1, len(F)), np.complex64), F, T / 2 / 32, np.random.default_rng(0))[1]
        nf = len(F); s.nfft = 1 << int(np.ceil(np.log2(nf * O.OS))); s.dL = C0 / (s.nfft * (F[1] - F[0])); s.gate = int(O.GATE_M / s.dL); s.win = torch.tensor(np.hanning(nf), dtype=torch.float32, device=dev); s.pi = torch.tensor([p[0] for p in s.pairs], device=dev); s.pj = torch.tensor([p[1] for p in s.pairs], device=dev)
        s.ex = PF.V.EXT_T * (np.sqrt(PF.V.HB_EPS) - 1); s.amp0 = ft(10 ** (-14 / 20) * np.sqrt(4 * np.pi) * F / C0)

    def path(s, w, A, B):
        r = lambda a: np.sqrt(((w[:, None] - a[None]) ** 2).sum(-1)) + s.ex
        a, b = r(A), r(B); return np.array([a[:, i] + b[:, j] for i, j in s.pairs], np.float32)

    def tables(s, w, p, q): return s.table(s.path(w, s.f.ant[p], s.f.ant[q]))

    def noise(s, n): return torch.randn(n, 32, len(F), dtype=c64, device=dev) * (s.sig * np.sqrt(2))
