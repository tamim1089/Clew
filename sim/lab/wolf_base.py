"""Wolf: the people detector (people_v4_run.SimM, unchanged search and decision) on one laptop core. Only change: the table 'which spots lie near spot m' is made row by row (the full table does not fit in the memory limit)."""
import os, numpy as np, torch
import people_v4_run as R4
Q, V3, PA, F, C0, T, RATE, dev, c64 = R4.Q, R4.V3, R4.PA, R4.F, R4.C0, R4.T, R4.RATE, R4.dev, R4.c64; F1 = 3.5
class Tables:
    """The image table of a place, made when asked for (the last one is kept): the full set does not fit."""
    def __init__(s, H, paths): s.H, s.p, s.last = H, paths, (None, None)
    def __getitem__(s, i):
        if s.last[0] != i: s.last = (None, None); s.last = (i, s.H.table(s.p[i]))
        return s.last[1]
class Disk:
    """A list of tensors kept in shared memory files; one in the program at a time."""
    def __init__(s, names, tag): s.n, s.tag, s.last = list(names), tag, (None, None)
    def __len__(s): return len(s.n)
    def __iter__(s): return (s[i] for i in range(len(s.n)))
    def __getitem__(s, i):
        if s.last[0] != i: s.last = (None, None); s.last = (i, torch.load(s.n[i]))
        return s.last[1]
    def __setitem__(s, i, x): s.n[i] = f"{s.tag}{i}.pt"; torch.save(x.clone(), s.n[i]); s.last = (i, x)
R4.V3.list = lambda x: Disk(x.n, x.tag + "w") if isinstance(x, Disk) else list(x)
class Near:
    def __init__(s, v): s.x = torch.tensor(v[:, 0]); s.y = torch.tensor(v[:, 1]); s.h = (V3.POOL // 2 + .5) * .15
    def __getitem__(s, m): return ((s.x - s.x[m]).abs() < s.h) & ((s.y - s.y[m]).abs() < s.h)
class Lab(R4.SimM):
    def __init__(s, villa, floor, places=32):
        Q.House4.__init__(s, villa, floor); f = s.f; places = R4.choose(f.stops, places); s.pl = places; V3.NS = len(places); s.P = f.P; n = int(T * RATE); s.K = int(np.ceil(2 * V3.WS.FMAX * T))
        B = np.array([np.cos(np.pi * k * (np.arange(n) + .5) / n) for k in range(1, s.K + 1)]); s.B = B / np.linalg.norm(B, axis=1)[:, None]
        rel = [f.ant[p] - np.array([0, 0, floor * F1]) for p in places]; zz = [np.c_[s.v, np.full(len(s.v), z)] for z in PA.ZP.values()]; s.path = lambda w, a: Q.House4.path(s, w, a, a); s.S = [(a, [s.path(w, a) for w in zz]) for a in rel]
        pos = [q for q in s.S]; s.S = [(a, None) for a, _ in pos]; paths = [np.concatenate(x[1], 1) for x in pos]; s.nx = len(np.arange(0.2, 15, 0.15)); s.V = len(s.v); s.ny = s.V // s.nx
        s.far = [torch.tensor(np.stack([q.mean(0) for q in x[1]]), device=dev) for x in pos]; s.order = [q.argsort(1) for q in s.far]; s.tab = Tables(s, paths); del pos
        s.near = Near(s.v); s.WB = V3.WS.weights(10, s.B); s.shares(); s.paths = None
        mu = f"/dev/shm/wolf/mu{floor}.pt"
        if os.path.exists(mu): s.mu = torch.load(mu)
        else: torch.manual_seed(7); s.mu = torch.stack([(s.image(s.noise(16), i).abs() ** 2).mean() for i in range(V3.NS)]); torch.save(s.mu, mu)
    def image(s, y, i): return torch.cat([R4.V3.House.image(s, y[k:k + 4], i) for k in range(0, len(y), 4)])          # same sums, 4 patterns at a time

    def echo(s, i, b, spot, others, rng, d=None):
        """SimM.echo, same numbers; the sum over time uses that the patterns are real (4 times less work)."""
        st = s.pl[i]; c = s.f.ant[st][:, :2].mean(0) - s.P[spot]; c = c / np.linalg.norm(c); e = np.array([-c[1], c[0]]); n = s.B.shape[1]; t = np.arange(n) / RATE; fc = np.array([np.cos(b["face"]), np.sin(b["face"])]); sd = np.array([-fc[1], fc[0]]); po = b["post"]
        base, z0, up = {"standing": (0, 1.2, (0, 0, 0)), "sitting": (0, 1.2, (-.4, -.75, 0)), "lying": (s.f.np, .2, (.35, .35, .35))}[po]; face = np.r_[fc, 0.] if po != "lying" else np.array([0, 0, 1.]); wave = np.sin(2 * np.pi * b["hz"] * t * (1 + .03 * rng.standard_normal()) + rng.uniform(0, 6.28)) / 2 * 1e-3; sw = (s.slow(rng)[:, None] * b["rms"][0] * fc + s.slow(rng)[:, None] * b["rms"][1] * sd) * 1e-3
        if po == "lying": parts = [(np.r_[fc * .15, up[0]], .3, 0., b["chest"]), (np.r_[-fc * .15, up[1]], .3, 0., b["belly"]), (np.r_[-fc * .6, up[2]], .3, 0., 0.), (np.r_[fc * .5, up[2]], .1, 0., 0.)]
        else: q = (1.2, .7, 1.6) if po == "standing" else (.95, .1, 1.3); zz = (0, -.5, .4) if po == "standing" else (-.4, -.75, 0); parts = [(np.r_[c * r + e * b["lat"][j], zz[j]], w, q[j] / .95, b["chest"] if j == 0 else 0.) for j, (r, w) in enumerate(((.13, .6), (.08, .3), (.08, .1)))]
        am = s.amp0 * 10 ** (b["db"] / 20); y = 0
        for off, w, gain, mm in parts:
            if not gain and not mm: continue
            x = sw * gain; q = wave * mm; M = Q.ft(np.stack([x[:, 0] ** i_ * x[:, 1] ** j_ * q ** l_ for i_, j_, l_ in R4.ORD], 1), torch.float32).to(c64); W = s.field(st, spot + base, off, others, face); G = (M @ W.reshape(len(R4.ORD), -1)).reshape(n, 16, len(F))
            y = y + (G[:, s.pi] * G[:, s.pj]) * w ** .5
        return rmul(Q.ft(s.B, torch.float32), y) * (am * 2 / np.sqrt(n))
def rmul(A, x):
    """A (real, rows by cols) times x (complex, first axis cols)."""
    r = torch.view_as_real(x.contiguous()); return torch.view_as_complex((A @ r.reshape(r.shape[0], -1)).reshape((len(A),) + r.shape[1:]))
