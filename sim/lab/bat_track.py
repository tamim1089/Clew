"""Bat: attack on Ant's frozen change-of-place rule (ant_track.judge), with his mover(), echoes, noise and threshold. CALCULATED on Wolf's old trace; sizes and motions assumed.
Run until DONE:  python sim/lab/bat_track.py <folder with slim_G501.npz, slim_G503.npz> <out.jsonl>    then: ... table <out.jsonl>"""
import sys, os, json, time, hashlib, numpy as np; sys.path.insert(0, "sim/lab")
import ant_track as A
W, M, F, C0, STS, NT = A.W, A.M, A.F, A.C0, A.STS, A.NT
KINDS = ("turns once", "turns each minute", "toy driving", "curtain", "gets up once")
NAMES = dict(curtain="curtain", chair="chair", toy="toy")
def scene(kind, v, spot, npos):
    """10 windows of (thing, spot)"""
    other = (spot + 3) % npos
    if kind == "turns once": return [("curtain", spot)] * 5 + [("chair", other)] * 5
    if kind == "turns each minute": return [("curtain", spot), ("chair", other)] * 5
    if kind == "curtain": return [("curtain", spot)] * 10
    if kind == "gets up once": return [("sitter", spot)] * 5 + [("sitter", other)] * 5
    r = np.random.default_rng([13, int(v[1:]), spot]); out = [spot]
    while len(out) < 10: out.append(int(r.choice([q for q in range(npos) if q != out[-1]])))
    return [("toy", q) for q in out]
def run(folder, out):
    A.B = B = W.patterns(); shape = (len(B), 2, 16, NT); t0 = time.time(); done = {tuple(json.loads(l)["id"]) for l in open(out)} if os.path.exists(out) else set()
    taper = np.hanning(NT + 2)[1:-1].astype(np.float32); s = np.float32(A.SIG1 * np.sqrt(2) * np.sqrt(1e-6 / A.POWER) * np.sqrt(120.0 / 20.0))
    for v in W.VILLAS:
        S = W.load(f"{folder}/slim_{v}.npz"); npos = len(S["P"])
        if all((v, k, q) in done for k in KINDS for q in range(npos)): continue
        D = float(max(S["P"][:, 1].max() + .8, 11)); gx, gy = np.meshgrid(np.arange(.2, 15, .4), np.arange(.2, D, .4)); cells = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)]
        def mapper(st):
            d = np.linalg.norm(cells[:, None] - S["ant"][st][None], axis=2) + .25; R = np.array([[d[:, i + 8 * q] + d[:, j + 8 * q] for i in W.TX for j in W.RX] for q in (0, 1)])
            G = [(np.exp(2j * np.pi / C0 * F[None, :, None] * R[q][:, None, :]) * taper[None, :, None]).astype(np.complex64).reshape(16 * NT, -1) for q in (0, 1)]
            return lambda y, q: y[:, q].reshape(len(B), -1) @ G[q]
        Mp = [mapper(st) for st in STS]
        def emap(ys, seed, row):
            E = 0
            for st in STS:
                y = ys[st] / s + W.noise_of([*seed, st], shape); E = E + (np.abs(Mp[st](y, row)) ** 2).sum(0)
            return E / (len(STS) * 16 * NT * len(B))
        pf = f"{out}.thr_{v}.npy"
        if os.path.exists(pf): thr = np.load(pf)
        else:
            pool = np.array([[[(np.abs(Mp[st](W.noise_of([280, int(v[1:]), st, i], shape), row)) ** 2).sum(0) / (16 * NT * len(B)) for i in range(40)] for st in STS] for row in (0, 1)])
            r = np.random.default_rng(81); thr = np.array([np.quantile([np.mean([pool[row, st, r.integers(40)] for st in STS], 0).max() for _ in range(4000)], .999) for row in (0, 1)]); np.save(pf, thr)
        for spot in range(npos):
            for kind in KINDS:
                if (v, kind, spot) in done: continue
                if time.time() - t0 > 55: print("more to do", flush=True); return
                seq = scene(kind, v, spot, npos); cache = {}; marks = {"2.8 m": [], "6 m": []}
                for win, (thing, q) in enumerate(seq):
                    key = (thing, q, win % A.VAR)
                    if key not in cache:
                        if thing == "sitter": cache[key] = [A.person_at(S, st, q, "sitting", [31, int(v[1:]), spot, win % A.VAR]) for st in STS]
                        else:
                            sd = int(np.random.default_rng([23, int(v[1:]), q, win % A.VAR, A.KINDS.index(thing)]).integers(1e9)); cache[key] = [A.thing(S, st, q, thing, sd) for st in STS]
                    for row, h in ((0, "2.8 m"), (1, "6 m")):
                        m = emap(cache[key], [283, int(v[1:]), spot, KINDS.index(kind), win], row)
                        marks[h].append([[x, y, round(float(m[int(np.argmin(np.hypot(cells[:, 0] - x, cells[:, 1] - y)))] / thr[row]), 2)] for x, y in W.peaks(m, cells, thr[row])])
                open(out, "a").write(json.dumps(dict(id=[v, kind, spot], marks=marks)) + "\n"); print(v, kind, spot, flush=True)
    print("DONE")
def table(out):
    R = [json.loads(l) for l in open(out)]
    for h in ("2.8 m", "6 m"):
        print(f"\nCALCULATED on the old trace, {h}, 25 mW, 10 windows of 1 min\nscene | runs | passes | by moved-once | by walking | windows with any mark")
        for k in KINDS:
            X = [r for r in R if r["id"][1] == k]; J = [A.judge(r["marks"][h]) for r in X]
            if X: print(f"{k} | {len(X)} | {np.mean([a or b for a, b in J]):.2f} | {np.mean([a for a, _ in J]):.2f} | {np.mean([b for _, b in J]):.2f} | {np.mean([sum(bool(m) for m in r['marks'][h]) for r in X]):.1f}")
if __name__ == "__main__": table(sys.argv[2]) if sys.argv[1] == "table" else run(sys.argv[1], sys.argv[2])
