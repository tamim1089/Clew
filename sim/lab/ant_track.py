"""Who changes place? The rule in docs/debate/agents/ant/track.md, run on Wolf's traced far paths. CALCULATED on the old trace; not converged, nothing measured. Sizes and motions are assumed.
Prior work used: moving-target indication by dropping what stays (through-wall change detection, DRDC report https://apps.dtic.mil/sti/pdfs/ADA582991.pdf) and Wi-Vi's idea of nulling static things and following what moves (https://www.mit.edu/~fadel/papers/wivi-paper.pdf).
One command, again and again until DONE:  ... ant_track.py <folder with slim_G501.npz, slim_G503.npz> <out.jsonl>
then  ... ant_track.py table <out.jsonl>      and  ... ant_track.py pets <folder>"""
import sys, os, json, time, numpy as np; sys.path.insert(0, "sim/lab")
import wolf_people_far as W, ant_movers as M
W.T, W.n = 20.0, 80; W.t = np.arange(W.n) / W.RATE; M.t, M.n = W.t, W.n                       # one look: 20 s at one place
NT = 21; SIG1 = W.SIG1 * np.sqrt(NT / len(W.F)); W.F = M.F = F = np.linspace(2.400e9, 2.4835e9, NT)
C0 = W.C0; STS = range(6); NWIN = 10; VAR = 3; POWER = .025
def person_at(S, st, spot, post, seed):
    return W.echo(S, st, spot, W.body(np.random.default_rng(seed), post, -11.0), B)
def thing(S, st, spot, kind, seed):
    r = np.random.default_rng([seed, st])
    if kind in M.OUTSIDE: return M.outside(S, st, kind, (4, 8, 12)[spot % 3], r, B)
    low, parts = M.mover(kind, r, B); return M.project(B, M.looks_in(S, st, spot, low, parts))
def walking(S, st, spot, size, seed):
    """someone on foot at one spot: whole body, 50 mm jitter"""
    r = np.random.default_rng(seed); db, low = dict(person=(-11, False), dog=(-14, True), cat=(-15, True))[size]
    mv = .05 * W.slow(r, B)[:, None] * np.array([1, 0, 0]) + .05 * W.slow(r, B)[:, None] * np.array([0, 1, 0]); return M.project(B, M.looks_in(S, st, spot, low, [(db, mv)]))
KINDS = ("empty", "never moves", "gets up once", "walking person", "walking dog", "walking cat", *M.INSIDE, *M.OUTSIDE)
def scene(kind, v, spot, npos):
    """-> what stands where in each of the 10 windows: (spot or None)"""
    r = np.random.default_rng([11, int(v[1:]), spot, KINDS.index(kind)])
    if kind == "empty": return [None] * NWIN
    if kind == "gets up once": return [spot] * 5 + [(spot + 3) % npos] * 5
    if kind.startswith("walking"):
        out = [spot]
        while len(out) < NWIN: out.append(int(r.choice([q for q in range(npos) if q != out[-1]])))
        return out
    return [spot] * NWIN
def run(folder, out):
    global B; B = W.patterns(); shape = (len(B), 2, 16, NT); t0 = time.time(); done = {tuple(json.loads(l)["id"]) for l in open(out)} if os.path.exists(out) else set()
    taper = np.hanning(NT + 2)[1:-1].astype(np.float32); s = np.float32(SIG1 * np.sqrt(2) * np.sqrt(1e-6 / POWER) * np.sqrt(120.0 / 20.0))
    for v in W.VILLAS:
        S = W.load(f"{folder}/slim_{v}.npz"); npos = len(S["P"]); D = float(max(S["P"][:, 1].max() + .8, 11)); gx, gy = np.meshgrid(np.arange(.2, 15, .4), np.arange(.2, D, .4)); cells = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)]
        def mapper(st):
            d = np.linalg.norm(cells[:, None] - S["ant"][st][None], axis=2) + .25; R = np.array([[d[:, i + 8 * q] + d[:, j + 8 * q] for i in W.TX for j in W.RX] for q in (0, 1)])
            A = [(np.exp(2j * np.pi / C0 * F[None, :, None] * R[q][:, None, :]) * taper[None, :, None]).astype(np.complex64).reshape(16 * NT, -1) for q in (0, 1)]
            return lambda y, q: y[:, q].reshape(len(B), -1) @ A[q]
        Mp = [mapper(st) for st in STS]
        def emap(ys, seed, row):
            E = 0
            for st in STS:
                y = W.noise_of([*seed, st], shape) if ys is None else ys[st] / s + W.noise_of([*seed, st], shape)
                E = E + (np.abs(Mp[st](y, row)) ** 2).sum(0)
            return E / (len(STS) * 16 * NT * len(B))
        pf = f"{out}.thr_{v}.npy"
        if os.path.exists(pf): thr = np.load(pf)
        else:
            pool = np.array([[[(np.abs(Mp[st](W.noise_of([280, int(v[1:]), st, i], shape), row)) ** 2).sum(0) / (16 * NT * len(B)) for i in range(40)] for st in STS] for row in (0, 1)])          # [row, st, draw, cell]
            r = np.random.default_rng(81); thr = np.array([np.quantile([np.mean([pool[row, st, r.integers(40)] for st in STS], 0).max() for _ in range(4000)], .999) for row in (0, 1)]); np.save(pf, thr)
        for spot in range(npos):
            for kind in KINDS:
                if (v, kind, spot) in done: continue
                if time.time() - t0 > 60: print("more to do", flush=True); return
                seq = scene(kind, v, spot, npos); cache = {}
                def echoes(win):
                    q = seq[win]
                    if q is None: return None
                    key = (q, win % VAR)
                    if key not in cache:
                        seed = [21, int(v[1:]), q, win % VAR, KINDS.index(kind)]
                        if kind in ("never moves", "gets up once"): cache[key] = [person_at(S, st, q, "sitting", [31, int(v[1:]), spot, win % VAR]) for st in STS]
                        elif kind.startswith("walking"): cache[key] = [walking(S, st, q, kind.split()[1], seed + [st]) for st in STS]
                        else: cache[key] = [thing(S, st, q, kind, int(np.random.default_rng(seed).integers(1e9))) for st in STS]
                    return cache[key]
                marks = {"2.8 m": [], "6 m": []}
                for win in range(NWIN):
                    ys = echoes(win)
                    for row, h in ((0, "2.8 m"), (1, "6 m")):
                        m = emap(ys, [281, int(v[1:]), spot, KINDS.index(kind), win], row); pk = W.peaks(m, cells, thr[row])
                        marks[h].append([[x, y, round(float(m[int(np.argmin(np.hypot(cells[:, 0] - x, cells[:, 1] - y)))] / thr[row]), 2)] for x, y in pk])
                open(out, "a").write(json.dumps(dict(id=[v, kind, spot], seq=seq, marks=marks)) + "\n"); print(v, kind, spot, flush=True)
    print("DONE")
def judge(wins):
    """the frozen rule: (moved once, walking)"""
    places = []                                    # [xy, set of windows]
    for w, mk in enumerate(wins):
        for x, y, lv in mk:
            p = next((p for p in places if np.hypot(x - p[0][0], y - p[0][1]) < 1.0), None)
            if p is None: places.append([(x, y), {w}])
            else: p[1].add(w)
    keep = [p for p in places if len(p[1]) < 6]
    once = any(len(a[1]) >= 2 and len(b[1]) >= 2 and max(a[1]) < min(b[1]) and np.hypot(a[0][0] - b[0][0], a[0][1] - b[0][1]) >= 1 for a in keep for b in keep)
    top = []
    for mk in wins:
        c = [(lv, x, y) for x, y, lv in mk if any(np.hypot(x - p[0][0], y - p[0][1]) < 1.0 for p in keep)]; top.append(max(c)[1:] if c else None)
    walk = any(all(top[i + k] is not None for k in range(3)) and all(np.hypot(top[i + k][0] - top[i + k - 1][0], top[i + k][1] - top[i + k - 1][1]) >= 1 for k in (1, 2)) for i in range(len(top) - 2))
    return once, walk
def table(out):
    R = {tuple(r["id"]): r for r in map(json.loads, open(out))}.values()
    for h in ("2.8 m", "6 m"):
        print(f"\nCALCULATED on the old trace, {h}, 25 mW, 10 windows of 1 min\nthing | runs | passes 'someone moved' | by moved-once | by walking | windows with any mark")
        for k in KINDS:
            X = [r for r in R if r["id"][1] == k]; J = [judge(r["marks"][h]) for r in X]
            if X: print(f"{k} | {len(X)} | {np.mean([a or b for a, b in J]):.2f} | {np.mean([a for a, _ in J]):.2f} | {np.mean([b for _, b in J]):.2f} | {np.mean([sum(bool(m) for m in r['marks'][h]) for r in X]):.1f}")
def pets(folder):
    """echo level at the same spot: traced path energy (upper height 1.2 m for people, 0.2 m for animals) plus the assumed size; sizes spread by their own range and by how the body is turned"""
    r = np.random.default_rng(3); size = dict(adult=(-11, 3, False), child=(-14, 2, False), dog=(-14, 3, True), cat=(-19, 2, True))          # dB m2: adult team value; child, dog by body area (assumed); cat 8 dB under (assumed)
    lv = {k: [] for k in size}
    for v in W.VILLAS:
        S = W.load(f"{folder}/slim_{v}.npz"); P = len(S["P"])
        for spot in range(P):
            G = {}
            for low in (False, True):
                e = []
                for st in STS:
                    k0 = (st * 2 * P + (P if low else 0) + spot) * 16; sl = slice(*np.searchsorted(S["key"], [k0, k0 + 16])); e.append(float(np.sum(np.abs(S["a"][sl]) ** 2)))
                G[low] = 20 * np.log10(np.mean(e) + 1e-30)          # both legs
            for k, (db, sd, low) in size.items():
                lv[k] += list(G[low] - G[False] + r.normal(db, sd, 300) + r.normal(0, 3, 300))          # the adult's level at that spot is the zero of depth
    print("echo level at equal place, dB (path gain and assumed size; calculated on the old trace)\nwho | middle | 10 to 90 %")
    for k, x in lv.items(): print(f"{k} | {np.median(x):.0f} | {np.percentile(x, 10):.0f} to {np.percentile(x, 90):.0f}")
    a = np.array(lv["adult"])
    for k in ("child", "dog", "cat"):
        b = np.array(lv[k]); ths = np.linspace(-40, 5, 451); e = [( (a < t).mean() + (b >= t).mean()) / 2 for t in ths]; i = int(np.argmin(e))
        print(f"adult against {k}: best single line at {ths[i]:.0f} dB still gets {100 * e[i]:.0f} % wrong (50 % is a coin)")
if __name__ == "__main__":
    a = sys.argv[1]
    if a == "table": table(sys.argv[2])
    elif a == "pets": B = W.patterns(); pets(sys.argv[2])
    else: run(a, sys.argv[2])
