"""Wolf: two people in one room (0.7, 1.5, 2.5 m), a ceiling fan and a curtain, rebuilt from the saved ray paths of the people runs (G501) and counted by the unchanged detector. Simulated.
Spots that were never traced are made from a traced spot with the mirror point rule (each path comes from one fixed point as seen from the body); walls and furniture at the new spot are not re-traced, people shade each other.
Body echo to 2nd order of the movement (runs use 4th). Fan and curtain: one scatterer each, one time series for all antennas and tones. Noise: stored per place, turned by a random rotation of the 96 patterns for each house.
Usage: wolf_two.py prep | build N | count N"""
import sys, os, json, time, numpy as np, torch
import wolf_base as WB
import people_v4_run as R4, people_v3_decide as DE
N_ = int(sys.argv[2]) if len(sys.argv) > 2 else 0
if N_ >= 200: R4.POST = ('standing',)          # second set: both stand, for the deletion count
R4.ORD = [(i, j, k) for i in range(3) for j in range(3 - i) for k in range(3 - i - j)]
Q, V3, PA, F, C0, RATE, c64 = WB.Q, WB.V3, WB.PA, WB.F, WB.C0, WB.RATE, WB.c64
S = "/dev/shm/wolf"; OUT = "docs/debate/agents/wolf"; T0 = time.time(); cmd = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 0
floor = N % 2; dist = (1.5, 2.5, 0.7, 1.5, 2.5)[(N // 2) % 5]
if N >= 200: dist = (1.5, 2.5)[N % 2]
STRONG = [(.63, 1.04), (12.94, 2.7), (.67, 5.96), (5.06, 5.55), (13.42, 7.96)] if not floor else [(.59, 11.63), (.63, 1.24), (3.13, 7.77), (9.18, 7.32), (13.4, .63), (13.88, 7.94), (6.76, 10.93)]          # spots where a standing person is usually heard (earlier G501 runs)
def scene(H, rng):
    """One room: spot sp, a direction of length `dist` that crosses no inner wall of this floor and stays in the house."""
    os.environ["HARD"] = "1"; import villa as VL
    ymax = float(H.v[:, 1].max()); W = [w for w in VL.WALLS if (w["z"][0] > 2) == bool(floor)]
    def free(p, q):
        if not (0.3 < q[0] < 14.7 and 0.3 < q[1] < ymax - .2): return False
        for w in W:
            k = 1 if w["axis"] == "x" else 0; d = q[k] - p[k]
            if abs(d) < 1e-9: continue
            t = (w["at"] - p[k]) / d
            if 0 <= t <= 1 and w["a"] <= p[1 - k] + t * (q[1 - k] - p[1 - k]) <= w["b"]: return False
        return True
    np_ = H.f.np
    for sp in rng.permutation([i for i in range(np_) if min(np.hypot(*(H.P[i] - q)) for q in np.array(STRONG)) < .05]):
        for ang in rng.permutation(24) * np.pi / 12:
            d = dist * np.array([np.cos(ang), np.sin(ang)]); q = H.P[sp] + d
            if free(H.P[sp], q):
                extra = []
                for r, z in ((1.2, 2.7), (1.5, 1.2)):          # fan (2.7 m), curtain (1.2 m), somewhere else in the same room
                    for a2 in rng.permutation(72) * np.pi / 36:
                        o = (r if r else 0) * np.array([np.cos(a2), np.sin(a2)])
                        if free(H.P[sp], H.P[sp] + o) and np.hypot(*(o - d)) > 0.7: break
                    else: o = o * 0.4
                    extra.append((o, z))
                return int(sp), d, extra
    raise SystemExit("no room")

def add_spots(H, sp, shifts):
    """New body spots made from traced spot sp by the mirror point rule. shifts: (dx, dy, dz) from the spot's two traced points (1.2 and 0.2 m)."""
    f = H.f; n0 = f.np; m = len(shifts); A = np.array(f.ant)
    base = [sp, sp + n0]; keep = np.isin(f.I[:, 2], base)
    I, a, tau, verts, nn, fac = (x[keep] for x in (f.I, f.a, f.tau, f.verts, f.n, f.fac))
    R = tau.real * C0; end = f.body[I[:, 2]]; ant = A[I[:, 0], I[:, 1]]; last = np.where((nn > 0)[:, None], verts[np.arange(len(I)), np.maximum(nn - 1, 0)], ant); u = last - end; u /= np.linalg.norm(u, axis=1)[:, None]; virt = end + R[:, None] * u
    np2 = 1 + m; J = I.copy(); J[:, 2] = np.where(I[:, 2] == sp, 0, np2); parts = [(J, a, tau, verts, nn, fac)]; keep = None
    for h in (0, 1):
        k = I[:, 2] == base[h]
        for j, (dx, dy, dz) in enumerate(shifts):
            new = f.body[base[h]] + [dx, dy, dz]; R2 = np.linalg.norm(virt[k] - new, axis=1); J = I[k].copy(); J[:, 2] = 1 + j + h * np2
            parts.append((J, a[k] * np.exp(-2j * np.pi * 3.2e9 * (R2 - R[k]) / C0) * R[k] / np.maximum(R2, .3), tau[k] + (R2 - R[k]) / C0, verts[k], nn[k], fac[k]))
    P = np.r_[H.P[sp:sp + 1], H.P[sp] + np.array([q[:2] for q in shifts])]; f.I = f.a = f.tau = f.verts = f.n = f.fac = None
    I, a, tau, verts, nn, fac = (np.concatenate([q[i] for q in parts]) for i in range(6)); del parts
    key = (I[:, 0] * 2 * np2 + I[:, 2]) * 16 + I[:, 1]; o = np.argsort(key, kind="stable")
    f.I, f.a, f.tau, f.verts, f.n, f.fac, f.key = I[o], a[o], tau[o], verts[o], nn[o], fac[o], key[o]
    f.P = H.P = P; f.np = np2
    f.body = np.r_[np.c_[P, np.full(np2, 1.2 + floor * 3.5)], np.c_[P, np.full(np2, 0.2 + floor * 3.5)]]

def low_image(H, y, i):
    """image() of a body echo through its few strong movement patterns (same sum, by linearity)."""
    U, sv, Vh = torch.linalg.svd(y.reshape(H.K, -1), full_matrices=False); r = max(1, min(10, int((sv > 3e-3 * sv[0]).sum())))
    z = H.image((sv[:r, None] * Vh[:r]).reshape(r, 32, len(F)), i); return torch.einsum("kr,rhv->khv", U[:, :r], z)

def build(H):
    rng = np.random.default_rng([91, N]); sp, d, ex = scene(H, rng)
    shifts = [(d[0], d[1], 0.)] + [(o[0], o[1], z - 1.2) for o, z in ex]; add_spots(H, sp, shifts)
    spots = [0, 1]; bod = [H.make(rng, False) for _ in spots]; rpm = rng.uniform(60, 300); phi = rng.uniform(0, 6.28); cur = [(rng.uniform(.05, .4), rng.uniform(0, 6.28)) for _ in range(4)]
    n = H.B.shape[1]; t = np.arange(n) / RATE; k0 = 2 * np.pi * 3.2e9 / C0; B = H.B
    amp = H.amp0 * 10 ** (-8 / 20); pass
    for i in range(32):
        if os.path.exists(f"{S}/h{N}_c{i}.pt"): continue
        if time.time() - T0 > 72: return None
        rng = np.random.default_rng([93, N, i]); tp = time.time()
        st = H.pl[i]; z = torch.load(f"{S}/noise{i}.pt"); y, C = z
        Qr = torch.tensor(np.linalg.qr(np.random.default_rng([92, N, i]).standard_normal((H.K, H.K)))[0].astype(np.float32))
        y = WB.rmul(Qr, y); C = WB.rmul(Qr, C); o = []
        e_all = 0
        for b, p in zip(bod, spots):
            b2 = dict(b, hz=float(b["hz"] * (1 + .08 * rng.standard_normal())))          # breathing rate wanders from place to place
            e = H.echo(i, b2, p, [H.P[q] for q in spots if q != p], rng); ce = low_image(H, e, i); y = y + e; C = C + ce
            h = int(b.get("post") == "lying"); o.append(float(((ce[:, h][:, torch.tensor(np.hypot(*(H.v - H.P[p]).T) < .5)].abs() ** 2).sum(0) / H.mu[i]).max()))
        # fan and curtain: one point each, one series
        for j, idx in enumerate((2, 3)):
            g = H.f.g(st, idx, ((0, 0, 0),), [H.P[q] for q in spots])[0, 0]; D = g[H.pi] * g[H.pj] * amp
            az = np.arctan2(*(H.f.ant[st][:, :2].mean(0) - H.P[idx])[::-1])
            if j == 0: w = sum(a_ * np.exp(2j * k0 * .4 * np.cos(2 * np.pi * rpm / 60 * t + phi + 2 * np.pi * q / 3 - az)) for q, a_ in enumerate((.37, .33, .3)))
            else: w = np.exp(2j * k0 * .02 / 1.4 * sum(np.sin(2 * np.pi * fq * t + ph) for fq, ph in cur))
            c = torch.tensor((B @ (w - w.mean()) * (2 / np.sqrt(n))).astype(np.complex64)); y = y + c[:, None, None] * D; C = C + c[:, None, None] * H.image(D[None], i)[0]
        torch.save(o, f"{S}/h{N}_o{i}.pt"); torch.save(y.clone(), f"{S}/h{N}_y{i}.pt"); torch.save(C.clone(), f"{S}/h{N}_c{i}.pt"); del y, C
        if i < 2: print("place", i, f"{time.time() - tp:.1f} s", flush=True)
    meta = dict(n=N, fan=(H.P[2]).round(2).tolist(), curtain=(H.P[3]).round(2).tolist(), floor=floor, dist=dist, post=[b["post"] for b in bod], people=[H.P[p].round(2).tolist() for p in spots], rpm=round(float(rpm)), body_echo=np.array([torch.load(f"{S}/h{N}_o{i}.pt", weights_only=False) for i in range(32)]).sum(0).round(1).tolist())
    return meta

def marks(H, ys, Cs, meta):
    found, info = H.find(ys, Cs, 6.0, nmax=10)
    W = H.WL; band = slice(35, 96); d = 61; ok = []
    for y, (m, i) in enumerate(zip(found, info)):
        if DE.W[0] + float(np.dot(DE.W[1:], DE.feat(m, i, "G501")[1])) >= DE.KCUT: ok.append(y)
    pats = {}
    for y in ok:
        f = int(np.argmin(abs(V3.RATES - info[y]["rate"]))); h, q0 = info[y]["z"], info[y]["m"]; out = []
        for i in range(32):
            q = H.local(H.one(Cs[i], i)[f, h], q0); x = Cs[i][:, h, q]; out.append((H.pattern(x, W[f]), x / H.mu[i].sqrt()))
        pats[y] = out
    test = {}
    for b in ok:
        for a in ok:
            if found[a][2] <= found[b][2]: continue
            sh = ot = al = 0.; n_ = 0
            for i in range(32):
                x = pats[b][i][1][band]
                if float((x.abs() ** 2).sum()) < d + 2 * np.sqrt(d): continue          # this place does not hear the weak mark
                s_ = pats[a][i][0][band]; s_ = (s_ / s_.norm()).to(c64); pr = s_ @ x; al += float(pr.abs() ** 2); sh += float(pr.abs() ** 2) - 1; ot += float(((x - pr * s_).abs() ** 2).sum()) - (d - 1); n_ += 1
            test[f"{a},{b}"] = (round(sh, 1), round(ot, 1), round(al, 1), n_)
    return dict(meta, found=[found[y][:3] + [round(float(sum(info[y]["own"])), 1)] for y in ok], rate=[info[y]["rate"] for y in ok], test={f"{ok.index(int(k.split(',')[0]))},{ok.index(int(k.split(',')[1]))}": v for k, v in test.items()}, all_marks=len(found), t=round(time.time() - T0))

if cmd == "prep":
    H = WB.Lab("G501", 0, 32); torch.manual_seed(11)
    for i in range(32):
        if os.path.exists(f"{S}/noise{i}.pt"): continue
        torch.manual_seed(1100 + i); y = H.noise(H.K); torch.save((y, H.image(y, i).clone()), f"{S}/noise{i}.pt")
        if time.time() - T0 > 75: break
    print("noise ready to place", i, f"{time.time() - T0:.0f} s")
else:
    torch.set_num_threads(1); H = WB.Lab("G501", floor, 32)
    if cmd == "build":
        meta = build(H)
        if meta: json.dump(meta, open(f"{S}/h{N}.json", "w")); print("built", f"{time.time() - T0:.0f} s", meta)
        else: print("more", len(__import__("glob").glob(f"{S}/h{N}_c*.pt")), "places done")
    else:
        meta = json.load(open(f"{S}/h{N}.json")); ys = WB.Disk([f"{S}/h{N}_y{i}.pt" for i in range(32)], f"{S}/h{N}_y"); Cs = WB.Disk([f"{S}/h{N}_c{i}.pt" for i in range(32)], f"{S}/h{N}_c")
        r = marks(H, ys, Cs, meta); open(f"{OUT}/two_{N}.json", "w").write(json.dumps(r)); print(json.dumps(r))
        import glob
        for q in glob.glob(f"{S}/h{N}_*.pt") + [f"{S}/h{N}.json"]: os.remove(q)
