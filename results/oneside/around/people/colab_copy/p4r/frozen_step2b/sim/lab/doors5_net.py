"""A small network that reads the unfiltered side pictures (doors5_vol.py) of all sides, heights and depths at once and marks doorways and furniture in the plan. Simulated.
Input: 3 sides x 12 heights x 2 apertures laid over the house plan (0.05 m grid), less the middle of that picture along the wall at each depth (that level is given as an extra map). Output (0.1 m grid): a centre map per class, box size, wall map as a side task.
Every number is measured on villas left out of the training. Usage: python doors5_net.py cv <stack folder> <out folder> [folds] [steps]      env HOLD="G101 ..." instead of folds: one split
Right: a doorway within 0.5 m along and 0.35 m across the wall; a piece strictly: centre within 0.3 m, both sizes within 0.3 m, name right; loosely: centre within 0.5 m, any name."""
import sys, os, glob, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
DEV = "cuda" if torch.cuda.is_available() else "cpu"; W = 15.0; G = .05; NX, NY = 304, 256; SIDES = ("west", "east", "back", "front")
DOORS = ["open_x", "open_y", "shut_x", "shut_y"]


def kind(n):
    n = n.rstrip("0123456789").rstrip("_"); return n


def load(p):
    z = np.load(p); T = json.loads(str(z["truth"])); D = T["D"]; X = np.full((4, 24, NX, NY), np.nan, np.float32); nx, ny = 300, int(D / G)
    for s, side in enumerate(SIDES):
        if side not in z.files: continue
        I = z[side]; I = I.reshape(24, *I.shape[2:]).astype(np.float32); I[I == 0] = np.nan; I = I / 2 - 200; deep = ny if side in ("back", "front") else nx; q = (np.arange(deep) + .5) * G / .04 - .5; j = np.clip(q.astype(int), 0, I.shape[2] - 2); w = np.clip(q - j, 0, 1); R = I[:, :, j] * (1 - w) + I[:, :, j + 1] * w; R[:, :, q > I.shape[2] - 1] = np.nan      # (24, along, own depth)
        if side == "front": m = min(ny, R.shape[2]); X[s, :, :nx, :m] = R[:, :nx, :m]
        elif side == "back": m = min(ny, R.shape[2]); X[s, :, :nx, ny - m:ny] = R[:, :nx, :m][:, :, ::-1]
        else: m = min(ny, R.shape[1]); R = R[:, :m].transpose(0, 2, 1); X[s, :, :nx, :m] = R if side == "west" else R[:, ::-1]
    return X, T


def objects(T, names):
    """[(class, cx, cy, wx, wy)]."""
    o = []
    for t in T["doors"]: m = (t["a"] + t["b"]) / 2; l = t["b"] - t["a"]; o.append((("shut_" if t["shut"] else "open_") + t["axis"], *((m, t["at"], l, .1) if t["axis"] == "x" else (t["at"], m, .1, l))))
    for f in T["things"] + T["people"]:
        b = f["box"]; n = "person" if f["name"][0] == "P" and f["name"][1:2].isdigit() else kind(f["name"])
        if n.startswith("door") or b[4] > 1. or b[2] < 0 or n not in (names or [n]): continue
        o.append((n, (b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[1] - b[0], b[3] - b[2]))
    s = T["stairs"]; o.append(("stairs", sum(s["x"]) / 2, s["y0"] + s["n"] * s["run"] / 2, s["x"][1] - s["x"][0], s["n"] * s["run"])); return o


def target(T, names):
    Y = np.zeros((len(names), NX // 2, NY // 2), np.float32); R = np.zeros((4, NX // 2, NY // 2), np.float32); M = np.zeros((NX // 2, NY // 2), np.float32); X, Z = np.meshgrid(np.arange(NX // 2), np.arange(NY // 2), indexing="ij"); L = np.zeros((2, NX // 2, NY // 2), np.float32)
    for n, x, y, a, b in objects(T, names):
        if n not in names: continue
        c, d = x / .1 - .5, y / .1 - .5; i, j = int(round(c)), int(round(d))
        if not (0 <= i < NX // 2 and 0 <= j < NY // 2): continue
        g = np.exp(-((X - i) ** 2 + (Z - j) ** 2) / (2 * 1.5 ** 2)); k = names.index(n); Y[k] = np.maximum(Y[k], g); q = (np.abs(X - i) <= 1) & (np.abs(Z - j) <= 1); M[q] = 1; R[:, q] = np.array([a, b, 0, 0])[:, None]; R[2, q] = (c - X[q]); R[3, q] = (d - Z[q])
    for w in T["walls"]:
        i = int(w["at"] / .1); a, b = int(w["a"] / .1), int(w["b"] / .1)
        if w["axis"] == "x": L[0, a:b, i] = 1
        else: L[1, i, a:b] = 1
    return Y, R, M, L


class Net(nn.Module):
    def __init__(s, cin, k, w=48):
        super().__init__(); B = lambda a, b, st=1: nn.Sequential(nn.Conv2d(a, b, 3, st, 1, bias=False), nn.GroupNorm(8, b), nn.SiLU(), nn.Conv2d(b, b, 3, 1, 1, bias=False), nn.GroupNorm(8, b), nn.SiLU())
        s.inp = nn.Conv2d(cin, w, 1); s.a = B(w, w); s.b = B(w, 2 * w, 2); s.c = B(2 * w, 4 * w, 2); s.d = B(4 * w, 6 * w, 2); s.e = B(6 * w, 6 * w, 2); s.u3 = B(12 * w, 4 * w); s.u2 = B(8 * w, 3 * w); s.u1 = B(5 * w, 2 * w); s.drop = nn.Dropout2d(.15); s.hm = nn.Conv2d(2 * w, k, 1); s.rg = nn.Conv2d(2 * w, 4, 1); s.wl = nn.Conv2d(2 * w, 2, 1); nn.init.constant_(s.hm.bias, -4.)

    def forward(s, x):
        a = s.a(s.inp(x)); b = s.b(a); c = s.c(b); d = s.d(c); e = s.drop(s.e(d)); up = lambda q, r: F.interpolate(q, size=r.shape[-2:], mode="bilinear", align_corners=False)
        q = s.u3(torch.cat([up(e, d), d], 1)); q = s.u2(torch.cat([up(q, c), c], 1)); q = s.drop(s.u1(torch.cat([up(q, b), b], 1))); return s.hm(q), s.rg(q), s.wl(q)



def prep(X, T):
    """Less the middle of each side picture along the wall at each depth, plus the absolute level; own depth of each side as extra maps."""
    ny = int(T["D"] / G); lv = []; out = []
    for s in range(4):
        ax = 2 if s < 2 else 1; m = np.nanmedian(X[s][:, :300, :ny], axis=ax, keepdims=True); r = np.full_like(X[s], np.nan); r[:, :300, :ny] = X[s][:, :300, :ny] - m; out.append(r / 12); lv.append(np.nanmedian(m, axis=0)[None] + 0 * X[s][:1, :300, :ny])
    gp = T.get("gaps") or {}; GP = np.stack([np.full((NX, NY), gp.get(k, 2.0) / 4) for k in SIDES])      # garden wall distance of every side, measured from outside
    A = np.concatenate(out); B = np.full((4, NX, NY), np.nan, np.float32); B[:, :300, :ny] = (np.concatenate(lv) + 130) / 30; x = (np.arange(NX) + .5) * G; y = (np.arange(NY) + .5) * G; P = np.stack([np.repeat(np.abs(x[:, None] - 7.5), NY, 1) / 7.5, np.repeat((T["D"] - y)[None], NX, 0) / 12, np.full((NX, NY), T.get("dist", 1.8)), ((y[None] < T["D"]) & (x[:, None] < 15)).astype(float)]); return np.nan_to_num(np.concatenate([A, B, GP, P]).astype(np.float32), nan=0., posinf=0., neginf=0.)


def mirror(x, Y, R, M, L, names):
    """Mirror the villa left to right (300 cells wide): west and east pictures swap."""
    f = lambda q, n: torch.cat([q[..., :n, :].flip(-2), q[..., n:, :]], -2); x = f(x, 300); x = torch.cat([x[24:48], x[:24], x[48:96], x[97:98], x[96:97], x[98:100], x[101:102], x[100:101], x[102:]]); Y, R, M, L = f(Y, 150), f(R, 150), f(M, 150), f(L, 150); R = R.clone(); R[2] *= -1; return x, Y, R, M, L


def train(tr, names, steps, seed=0, w=48):
    torch.manual_seed(seed); rng = np.random.default_rng(seed); net = Net(tr[0][0].shape[0], len(names), w).to(DEV); opt = torch.optim.AdamW(net.parameters(), 2e-3, weight_decay=1e-2); sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=steps, pct_start=.1); sc = torch.amp.GradScaler(DEV); net.train()
    D = [[torch.as_tensor(q).to(DEV, torch.float16 if DEV == "cuda" else torch.float32) for q in t] for t in tr]
    for it in range(steps):
        b = []
        for i in rng.integers(len(D), size=4):
            q = [k.float() for k in D[i]]
            if rng.random() < .5: q = mirror(*q, names)
            x = q[0].clone(); g = torch.as_tensor(np.repeat(rng.normal(0, .12, 48), 2).reshape(96, 1, 1), dtype=torch.float32, device=DEV); x[:96] += (g + .1 * torch.randn(96, NX, NY, device=DEV)) * (x[:96] != 0)
            if rng.random() < .5: k = rng.integers(48); r = np.r_[k // 12 * 24 + k % 12, k // 12 * 24 + 12 + k % 12]; x[r] = 0
            b.append((x, *q[1:]))
        x, Y, R, M, L = [torch.stack(q) for q in zip(*b)]
        with torch.autocast(DEV, dtype=torch.float16 if DEV == "cuda" else torch.bfloat16):
            h, r, l = net(x)
        h, r, l = h.float(), r.float(), l.float(); p = torch.sigmoid(h).clamp(1e-5, 1 - 1e-5); pos = Y > .999; lf = -(((1 - p) ** 2 * p.log())[pos]).sum() - ((1 - Y) ** 4 * p ** 2 * (1 - p).log())[~pos].sum(); loss = lf / pos.sum() + .5 * ((r - R).abs() * M[:, None]).sum() / M.sum() / 2 + F.binary_cross_entropy_with_logits(l, L, pos_weight=torch.tensor(4., device=DEV))
        opt.zero_grad(); sc.scale(loss).backward(); sc.unscale_(opt); nn.utils.clip_grad_norm_(net.parameters(), 5.); sc.step(opt); sc.update(); sch.step()
        if it % 500 == 0: print(it, round(float(loss), 3), time.strftime("%T"), flush=True)
    return net.eval()


@torch.no_grad()
def marks(nets, x, names):
    """[(p, class, cx, cy, wx, wy)] with the mirrored villa averaged in."""
    x = torch.as_tensor(x); z = torch.zeros(1, NX // 2, NY // 2); H = R = 0
    for n in nets:
        for f in (0, 1):
            q = mirror(x, z, z.expand(4, -1, -1), z[0], z, names)[0] if f else x; h, r, l = n(q[None].to(DEV)); h, r = torch.sigmoid(h.float())[0].cpu(), r.float()[0].cpu()
            if f: h, r = [mirror(x, k, z.expand(4, -1, -1), z[0], z, names)[1] for k in (h, r)]; r[2] *= -1
            H = H + h; R = R + r
    H, R = H / (2 * len(nets)), R / (2 * len(nets)); K = (F.max_pool2d(H[None], 5, 1, 2)[0] == H) & (H > .03); return sorted([(float(H[k, i, j]), names[k], float((i + .5 + R[2, i, j]) * .1), float((j + .5 + R[3, i, j]) * .1), float(R[0, i, j]), float(R[1, i, j])) for k, i, j in K.nonzero()], reverse=True)


def match(M, O, door, strict):
    """Greedy, strongest first. M marks (doors or pieces), O truth of one villa -> [(p, hit index or -1, kind right)]."""
    used, keep, out = set(), [], []
    for m in M:
        p, n, x, y, a, b = m
        if any(abs(x - q[2]) < .5 and abs(y - q[3]) < .5 and (not door or n[-1] == q[1][-1]) for q in keep): continue
        keep.append(m); best = -1
        for i, (on, ox, oy, oa, ob) in enumerate(O):
            if i in used: continue
            if door: ok = n[-1] == on[-1] and (abs(x - ox) < .5 and abs(y - oy) < .35 if on[-1] == "x" else abs(y - oy) < .5 and abs(x - ox) < .35)
            elif strict: ok = n == on and np.hypot(x - ox, y - oy) < .3 and abs(a - oa) < .3 and abs(b - ob) < .3
            else: ok = np.hypot(x - ox, y - oy) < .5 or (abs(x - ox) < oa / 2 and abs(y - oy) < ob / 2)
            if ok: best = i; break
        used.add(best); out.append((p, best, best >= 0 and n == O[best][0]))
    return out


def curve(R, n, what):
    """Found and right at several thresholds, and the most found at 0.9 and 0.7 right."""
    R = sorted(R, key=lambda r: -r[0]); h = np.cumsum([r[1] >= 0 for r in R]); k = np.arange(1, len(R) + 1); pr = h / k; s = f"{what}: {n} real;"
    for t in (.99, .9, .8, .7): i = np.flatnonzero(pr >= t); i = i[-1] if len(i) else None; s += f" {h[i] if i is not None else 0} found ({h[i] / n if i is not None else 0:.2f}) at {t:.2f} right;"
    print(s + f" most found {h[-1] if len(h) else 0} ({h[-1] / n if len(h) else 0:.2f}) with {len(R)} marks", flush=True)


if __name__ == "__main__":
    ps = sorted(glob.glob(sys.argv[2] + "/G*.npz")); ps = [p for p in ps if ".tmp" not in p]; VS = [os.path.basename(p)[:-4] for p in ps]; raw = [load(p) for p in ps]; cnt = {}
    for _, T in raw:
        for o in objects(T, None): cnt[o[0]] = cnt.get(o[0], 0) + 1
    names = DOORS + sorted(k for k, c in cnt.items() if k not in DOORS and c >= 5 and not any(q in k for q in ("gate", "unit", "car", "duct", "heater", "split_ac"))); print(len(VS), "villas", {k: cnt.get(k, 0) for k in names}); DATA = [(prep(X, T), *target(T, names)) for X, T in raw]; TR = [objects(T, names) for _, T in raw]; TR = [[o for o in q if o[0] in names] for q in TR]; del raw
    kf = int(sys.argv[4]) if len(sys.argv) > 4 else 3; steps = int(sys.argv[5]) if len(sys.argv) > 5 else 2500; ALL = {}; os.makedirs(sys.argv[3], exist_ok=True); hold = os.environ.get("HOLD", "").split(); folds = [[i for i, v in enumerate(VS) if v in hold]] if hold else [list(range(len(VS)))[k::kf] for k in range(kf)]
    for te in folds:
        net = train([DATA[i] for i in range(len(VS)) if i not in te], names, steps)
        for i in te: ALL[i] = marks([net], DATA[i][0], names)
    json.dump({VS[i]: dict(marks=m, truth=TR[i]) for i, m in ALL.items()}, open(sys.argv[3] + "/left_out.json", "w")); NOT = set(DOORS + ["stairs", "person", "cat"])
    def col(f, door, strict=False, keep=lambda n: True): return [(p, h, k) for i, m in ALL.items() for p, h, k in match([q for q in m if f(q[1])], [o for o in TR[i] if f(o[0]) and keep(o[0])], door, strict)]
    D = col(lambda n: n in DOORS, True); nd = sum(o[0] in DOORS for i in ALL for o in TR[i]); curve(D, nd, "doorways"); g = [r for r in D if r[1] >= 0 and r[0] > .3]; print("open or shut told right among marks over 0.3:", round(float(np.mean([r[2] for r in g])) if g else 0, 2))
    for s in ("open", "shut"): n = sum(o[0].startswith(s) for i in ALL for o in TR[i]); q = [r for i, m in ALL.items() for r in [(p, h, [o for o in TR[i] if o[0] in DOORS][h][0].startswith(s)) for p, h, _ in match([a for a in m if a[1] in DOORS], [o for o in TR[i] if o[0] in DOORS], True, False) if h >= 0]]; print("  ", s, n, "found over 0.3:", sum(r[2] and r[0] > .3 for r in q), "over 0.1:", sum(r[2] and r[0] > .1 for r in q))
    np_ = sum(o[0] not in NOT for i in ALL for o in TR[i]); curve(col(lambda n: n not in NOT, False), np_, "pieces, loose"); curve(col(lambda n: n not in NOT, False, True), np_, "pieces, strict with name")
    for n in names[4:]: c = sum(o[0] == n for i in ALL for o in TR[i]); curve(col(lambda q, n=n: q == n, False, True), c, "   " + n) if c else 0
