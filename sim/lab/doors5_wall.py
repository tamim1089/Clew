"""Doorways: a small network that slides along a wall line and sees only the strip around it, from both sides and at 12 heights (doors5_vol.py). Same weights at every place. Simulated.
Wall lines: the true ones (says how well doorways can be told when the walls are right) or found ones: WALLS=<folder of <villa>.json with walls {axis: [[at, from, to, ...]]}>.
Every villa is judged by networks that never saw it. Right: within 0.5 m along the wall (0.35 m across), at most one mark per doorway. The unit is the villa: ranges from drawing villas again.
Usage: python doors5_wall.py <stack folder> <out.json> [folds] [steps]"""
import sys, os, glob, json
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F, doors5_ceiling as C
DEV = "cuda" if torch.cuda.is_available() else "cpu"; DU = .05; N = 320; WALLS = os.environ.get("WALLS")


def strip(V, side, d, u, front):
    """(72, len(u)): strongest level at the line, just in front and just behind it, 12 heights x 2 apertures, over the picture's usual level at that depth; inner walls in front (found ones when WALLS is set) delay the echo."""
    I = V.I[side]; late = C.DELAY * sum(((u > a) & (u < b)).astype(float) for q, a, b in front if q < d - .1); i = np.clip((u / DU).astype(int), 0, I.shape[2] - 1); n = I.shape[3]; k = np.round((d + late) / C.DY - .5 + np.zeros(len(u))).astype(int)
    take = lambda lo, hi: np.max([I[:, :, i, np.clip(k + e, 0, n - 1)] for e in range(lo, hi + 1)], 0); base = np.median([I[:, :, i, np.clip(k + e, 0, n - 1)] for e in (-14, -12, -10, 10, 12, 14)], 0); out = np.concatenate([take(-3, 3) - base, take(-8, -5) - base, take(5, 8) - base], 1).reshape(72, len(u)); return (np.clip(out, -30, 45) / 12).astype(np.float32), (d < 12.3) * 1.


def lines(V):
    """[(axis, at, a, b)]"""
    if not WALLS: return [(w["axis"], w["at"], w["a"], w["b"]) for w in V.T["walls"]]
    p = f"{WALLS}/{V.v}.json"; return [(ax, r[0], r[1], r[2]) for ax, R in json.load(open(p))["walls"].items() for r in R] if os.path.exists(p) else []


def samples(V):
    out = []; L = lines(V); own = lambda s, ax, at: {"west": at, "east": 15. - at, "back": V.D - at, "front": at}[s]
    for ax, at, a, b in L:
        if b - a < .8: continue
        u = np.arange(np.floor(a / DU) * DU + DU / 2, b, DU)[:N]; X = np.zeros((2, 74, N), np.float32)
        for j, s in enumerate(("west", "east") if ax == "y" else ("back", "front")):
            if s not in V.I: continue
            f = [(own(s, ax, q), p, r) for x, q, p, r in L if x == ax]; d = own(s, ax, at); g, ok = strip(V, s, d, u, f); X[j, :72, :len(u)] = g * ok; X[j, 72] = ok; X[j, 73] = d / 12
        G = np.zeros((3, N), np.float32); G[0, :len(u)] = 1; G[1, :len(u)] = np.minimum(u - a, 1.5); G[2, :len(u)] = np.minimum(b - u, 1.5); Y = np.zeros((2, N), np.float32); H = np.zeros(N, np.float32); R = np.zeros((2, N), np.float32); T = []
        for q in V.T["doors"]:
            m = (q["a"] + q["b"]) / 2
            if q["axis"] != ax or abs(q["at"] - at) > .35 or not a - .3 < m < b + .3: continue
            T.append((m, q["b"] - q["a"], q["shut"], round(q["at"], 2))); c = (m - u[0]) / DU; x = np.arange(N); Y[int(q["shut"])] = np.maximum(Y[int(q["shut"])], np.exp(-(x - c) ** 2 / 18)); n = np.abs(x - c) < 4; H[n] = 1; R[0, n] = (c - x[n]) / 4; R[1, n] = q["b"] - q["a"]
        out.append(dict(v=V.v, axis=ax, at=at, a=a, b=b, u0=float(u[0]), n=len(u), X=X, G=G, Y=Y, H=H, R=R, T=T))
    return out


class Net(nn.Module):
    """Each side is read by the same layers; the two sides are joined by their mean and their larger value, so it does not matter which one is called first."""
    def __init__(s, w=40):
        super().__init__(); B = lambda a, b, d=1: nn.Sequential(nn.Conv1d(a, b, 5, padding=2 * d, dilation=d), nn.GroupNorm(4, b), nn.SiLU(), nn.Dropout(.25))
        s.one = nn.Sequential(nn.Dropout1d(.15), nn.Conv1d(74, w, 1), nn.SiLU(), B(w, w), B(w, w, 2)); s.two = nn.Sequential(B(2 * w + 3, w), B(w, w, 3), B(w, w, 6)); s.o = nn.Conv1d(w, 4, 1); nn.init.constant_(s.o.bias, -2.)

    def forward(s, X, G):
        n = len(X); h = s.one(X.reshape(2 * n, 74, -1)).reshape(n, 2, -1, X.shape[-1]); ok = X[:, :, 72:73]; m = (h * ok).sum(1) / ok.sum(1).clamp(min=1); x = (h * ok).amax(1); return s.o(s.two(torch.cat([m, x, G], 1)))


def train(S, steps, seed):
    torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Net().to(DEV); opt = torch.optim.AdamW(net.parameters(), 3e-3, weight_decay=.05); sch = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-3, total_steps=steps); D = [torch.as_tensor(np.stack([s[k] for s in S])).to(DEV) for k in ("X", "G", "Y", "H", "R")]; w = np.array([s["b"] - s["a"] for s in S]); w = w / w.sum()
    for it in range(steps):
        i = torch.as_tensor(rng.choice(len(S), 32, p=w), device=DEV); X, G, Y, H, R = [d[i].clone() for d in D]
        if rng.random() < .5: X, G, Y, H, R = [q.flip(-1) for q in (X, G, Y, H, R)]; G = G[:, [0, 2, 1]]; R[:, 0] *= -1
        X[:, :, :72] += .15 * torch.randn_like(X[:, :, :72]) + .25 * torch.randn(32, 2, 72, 1, device=DEV); k = torch.rand(32, 2, 1, 1, device=DEV) < .15; k = k & ~k.all(1, keepdim=True); X = X * ~k; o = net(X, G); p = torch.sigmoid(o[:, :2]).clamp(1e-5, 1 - 1e-5); m = G[:, :1]; pos = Y > .97
        l = -((1 - p) ** 2 * p.log() * pos).sum() - ((1 - Y) ** 4 * p ** 2 * (1 - p).log() * ~pos * m).sum(); l = l / pos.sum().clamp(min=1) + (((o[:, 2:] - R).abs()) * H[:, None]).sum() / H.sum().clamp(min=1); opt.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(net.parameters(), 2.); opt.step(); sch.step()
    return net.eval()


@torch.no_grad()
def find(nets, s):
    """[(p, middle, width, shut share)] strongest first, no two within half a width."""
    X, G = [torch.as_tensor(s[k])[None].to(DEV) for k in ("X", "G")]; o = 0
    for n in nets: q = n(X, G)[0]; o = o + torch.cat([torch.sigmoid(q[:2]), q[2:]]); f = n(X.flip(-1), G.flip(-1)[:, [0, 2, 1]])[0].flip(-1); o = o + torch.cat([torch.sigmoid(f[:2]), -f[2:3], f[3:]])
    o = (o / (2 * len(nets))).cpu().numpy(); p = 1 - (1 - o[0]) * (1 - o[1]); p[s["n"]:] = 0; out = []
    for i in np.argsort(-p):
        if p[i] < .03: break
        m = s["u0"] + (i + 4 * o[2, i]) * DU; w = float(np.clip(o[3, i], .6, 2.1))
        if s["a"] - .1 < m < s["b"] + .1 and all(abs(m - q[1]) > (w + q[2]) / 2 for q in out): out.append((float(p[i]), float(m), w, float(o[1, i] / (o[0, i] + o[1, i] + 1e-9))))
    return out


def score(P, S, V, th):
    """Per villa: marks, right, found open, found shut, real open, real shut, state right."""
    r = {}
    for v in V: r[v] = np.zeros(7); T = V[v].T["doors"]; r[v][4] = sum(not t["shut"] for t in T); r[v][5] = sum(t["shut"] for t in T)
    used = set(); allm = sorted(((p, s, m, w, sh) for s, q in zip(S, P) for p, m, w, sh in q), key=lambda t: -t[0])
    for p, s, m, w, sh in allm:
        if p < th: break
        q = r[s["v"]]; q[0] += 1; hit = next((k for k, t in enumerate(V[s["v"]].T["doors"]) if (s["v"], k) not in used and t["axis"] == s["axis"] and abs(t["at"] - s["at"]) < .35 and abs((t["a"] + t["b"]) / 2 - m) < .5), None)
        if hit is not None: used.add((s["v"], hit)); t = V[s["v"]].T["doors"][hit]; q[1] += 1; q[3 if t["shut"] else 2] += 1; q[6] += (sh > .5) == t["shut"]
    return r


def show(P, S, V, luck=None):
    for th in (.1, .2, .3, .4, .5, .6, .7):
        r = np.array(list(score(P, S, V, th).values())); t = r.sum(0); g = np.random.default_rng(0); B = np.array([r[g.integers(len(r), size=len(r))].sum(0) for _ in range(2000)]); ci = lambda a, b: "{:.2f} to {:.2f}".format(*np.nanpercentile(a / np.maximum(b, 1), (2.5, 97.5)))
        print(f"over {th}: {t[0]:.0f} marks, right {t[1] / max(t[0], 1):.2f} ({ci(B[:, 1], B[:, 0])}); open {t[2]:.0f} of {t[4]:.0f} = {t[2] / t[4]:.2f} ({ci(B[:, 2], B[:, 4])}); shut {t[3]:.0f} of {t[5]:.0f} = {t[3] / t[5]:.2f} ({ci(B[:, 3], B[:, 5])}); open or shut told right {t[6] / max(t[1], 1):.2f}", flush=True)


if __name__ == "__main__":
    V = {}
    for p in sorted(glob.glob(sys.argv[1] + "/G*.npz")):
        z = np.load(p); v = C.Villa(p)
        if "front" in z.files and np.any(z["front"][:, 3:6]): v.I["front"] = np.where(z["front"] > 0, z["front"].astype(np.float32) / 2 - 200, -200)
        V[v.v] = v
    S = [s for v in V.values() for s in samples(v)]; vs = list(V); kf = int(sys.argv[3]) if len(sys.argv) > 3 else 5; steps = int(sys.argv[4]) if len(sys.argv) > 4 else 1500; P = [None] * len(S); print(len(vs), "villas", len(S), "wall lines", "found walls" if WALLS else "TRUE wall lines", sum(s["n"] for s in S) * DU, "m; doorways on a line", len({(s["v"], s["axis"], t[3], round(t[0], 2)) for s in S for t in s["T"]}), "of", sum(len(v.T["doors"]) for v in V.values()))
    for k in range(kf):
        te = set(vs[k::kf]); nets = [train([s for s in S if s["v"] not in te], steps, q) for q in range(3)]
        for i, s in enumerate(S):
            if s["v"] in te: P[i] = find(nets, s)
    only = os.environ.get("ONLY", "").split()                             # judge on these villas only (all are still trained on in turn)
    if only: k = [i for i, s in enumerate(S) if s["v"] in only]; S, P, V = [S[i] for i in k], [P[i] for i in k], {v: V[v] for v in only}; print("judged on", len(only), "villas")
    show(P, S, V); ths = sorted({q[0] for p in P for q in p}, reverse=True); best = {}
    for th in ths[::2]:
        t = sum(score(P, S, V, th).values())
        for need in (.69, .76, .9): best[need] = max(best.get(need, (0, 0)), (int(t[1]), round(float(th), 2))) if t[0] and t[1] / t[0] >= need else best.get(need, (0, 0))
    print("most doorways found with at least this share right:", {k: f"{b[0]} of {int(t[4] + t[5])} (score over {b[1]})" for k, b in best.items()}, flush=True); g = np.random.default_rng(1); print("chance: the same marks moved to a random place on their own line"); show([[(p, s["a"] + g.random() * (s["b"] - s["a"]), w, sh) for p, m, w, sh in q] for s, q in zip(S, P)], S, V)
    json.dump([dict(v=s["v"], axis=s["axis"], at=s["at"], a=s["a"], b=s["b"], marks=q) for s, q in zip(S, P)], open(sys.argv[2], "w"))
