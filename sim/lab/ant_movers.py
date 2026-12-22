"""Movers against people, from 20 m. CALCULATED on Wolf's old traced paths (slim_G501/G503); not converged, nothing measured. Sizes and motions of the movers are ASSUMED (table MOVERS below).
Echo, map, noise, threshold are wolf_people_far.py's. A mover sits on a traced body spot and uses that spot's paths; outside movers are free space in front of the radar (no walls).
Run, again and again until it prints DONE:  ... ant_movers.py <folder with slim_G501.npz, slim_G503.npz> <out.jsonl>
then:  ... ant_movers.py table <out.jsonl>. New trace: give the new folder and a new out file."""
import sys, os, json, time, numpy as np; sys.path.insert(0, "sim/lab")
import wolf_people_far as W
C0, F, t, n = W.C0, W.F, W.t, W.n
ST = (0, 1, 2, 3, 4, 5); POWER, MIN, T = .025, 8, W.T          # front and back units, 3 places each
def rng_of(*k): return np.random.default_rng([int(x) for x in k])
def slow(r, B): return W.slow(r, B)
def move3(x=0, y=0, z=0): return np.stack([np.zeros(n) + x, np.zeros(n) + y, np.zeros(n) + z], 1)
def rot(rad, hz, ph): a = 2 * np.pi * hz * t + ph; return np.stack([rad * np.cos(a), rad * np.sin(a), 0 * a], 1)
def mover(name, r, B):
    """-> (low: paths at 0.2 m instead of 1.2 m, [(dB m2, movement[n,3] in metres)])"""
    ang = r.uniform(0, 6.28); e = np.array([np.cos(ang), np.sin(ang), 0]); s = lambda hz, mm: (np.sin(2 * np.pi * hz * t + r.uniform(0, 6.28)) * mm * 1e-3)[:, None] * e
    if name == "fan": p = r.uniform(0, 6.28); return False, [(-18, rot(.4, 250 / 60, p + q * 2.094)) for q in range(3)]
    if name == "curtain": w = slow(r, B); return False, [(-13, move3() + (i - 1) * .25 * np.array([-e[1], e[0], 0]) + s(.25, 30) + .01 * w[:, None] * e) for i in range(3)]
    if name == "lamp": return False, [(-15, s(.5, 30))]
    if name == "washer": return True, [(0, s(14.2, 1) + 3e-4 * r.standard_normal(n)[:, None] * e)]
    if name == "cat": return True, [(-15, s(r.uniform(.3, .6), 2))]
    if name == "dog": return True, [(-12, s(.22, 5))]
    if name == "toy": return True, [(-20, .1 * slow(r, B)[:, None] * e + .1 * slow(r, B)[:, None] * np.array([-e[1], e[0], 0]))]
    if name == "chair": p = r.uniform(0, 6.28); return False, [(-11, rot(.25, .1, p)), (-11, rot(.25, .1, p + 3.14))]
    raise KeyError(name)
INSIDE = ("fan", "curtain", "lamp", "washer", "cat", "dog", "toy", "chair"); OUTSIDE = ("car", "tree", "passer-by")
def looks_in(S, st, spot, low, parts):
    """[look, row, pair of 16, tone] for one thing on one spot, as wolf_people_far.echo builds it"""
    np_ = len(S["P"]); k0 = (st * 2 * np_ + (np_ if low else 0) + spot) * 16; sl = slice(*np.searchsorted(S["key"], [k0, k0 + 16])); ant = S["I"][sl, 1].astype(int); u = S["u"][sl].astype(np.float32); u = u / np.linalg.norm(u, axis=1)[:, None]
    wf = (F - 2.4e9) / .2e9; a = (S["a"][sl][:, None] * np.exp(-2j * np.pi * S["tau"][sl][:, None].astype(np.complex128) * (F - W.FC)) * (S["fac"][sl][:, :1] * (1 - wf) + S["fac"][sl][:, 1:] * wf) * (W.FC / F)).astype(np.complex64)
    k_ = (2 * np.pi * F / C0).astype(np.float32); tot = np.zeros((n, 2, 16, len(F)), np.complex64); seen = np.unique(ant)
    for db, mv in parts:
        d = u @ mv.astype(np.float32).T; G = np.zeros((16, n, len(F)), np.complex64)
        for j in seen:
            m = ant == j; ph = d[m].T[:, :, None] * k_; G[j] = np.einsum("tpf,pf->tf", np.cos(ph) + 1j * np.sin(ph), a[m], optimize=True)
        am = (10 ** (-14 / 20) * np.sqrt(4 * np.pi) * F / C0 * 10 ** (db / 20) * 2 / np.sqrt(n)).astype(np.float32)
        for row in (0, 1):
            for p, (i, j) in enumerate((i, j) for i in W.TX for j in W.RX): tot[:, row, p] += G[i + 8 * row] * G[j + 8 * row] * am
    return tot
def project(B, tot): return (B @ tot.reshape(n, -1)).reshape(len(B), 2, 16, len(F))
def walker(S, st, r, B):
    """a person on foot: another traced spot every 4 s, sway 50 mm"""
    order = r.integers(0, len(S["P"]), int(np.ceil(T / 4))); step = int(4 * W.RATE); mv = .05 * slow(r, B)[:, None] * np.array([1, 0, 0]) + .05 * slow(r, B)[:, None] * np.array([0, 1, 0]); tot = None
    for sp in np.unique(order):
        x = looks_in(S, st, int(sp), False, [(-11, mv)]); m = np.repeat(order == sp, step)[:n]; tot = x * m[:, None, None, None] if tot is None else tot + x * m[:, None, None, None]
    return project(B, tot)
def outside(S, st, name, dist, r, B):
    """free space, `dist` m ahead of the radar: amplitude of the radar equation with the same factor as the bodies, no walls"""
    A = S["ant"][st]; c = A[:, :2].mean(0); into = S["P"].mean(0) - c; into /= np.linalg.norm(into); side = np.array([-into[1], into[0]])
    X = np.r_[c + into * dist, 1.0]; w = lambda: slow(r, B)[:, None]
    if name == "car": db, mv = 10, move3() + 1e-4 * np.sin(2 * np.pi * 13.3 * t)[:, None] * np.r_[into, 0] + 5e-4 * w() * np.r_[into, 0]
    if name == "tree": db, mv = -5, .03 * w() * np.r_[into, 0] + .03 * w() * np.r_[side, 0]
    if name == "passer-by": db, mv = -5, ((t - T / 2) * .03)[:, None] * np.r_[side, 0] + .05 * w() * np.r_[into, 0]
    y = np.zeros((n, 2, 16, len(F)), np.complex64); am = 10 ** (-14 / 20) * np.sqrt(4 * np.pi) * F / C0 * 10 ** (db / 20) * 2 / np.sqrt(n)
    for row in (0, 1):
        for p, (i, j) in enumerate((i, j) for i in W.TX for j in W.RX):
            R = [np.linalg.norm(A[q + 8 * row][None] - (X + mv), axis=1) for q in (i, j)]
            leg = [C0 / F[None] / (4 * np.pi * R[q][:, None]) * np.sqrt(6.3) * np.exp(-2j * np.pi * F[None] * R[q][:, None] / C0) for q in (0, 1)]; y[:, row, p] = leg[0] * leg[1] * am[None]
    return project(B, y)
def run(folder, out):
    B = W.patterns(); shape = (len(B), 2, 16, len(F)); t0 = time.time(); done = {tuple(json.loads(l)["id"]) for l in open(out)} if os.path.exists(out) else set()
    for v in W.VILLAS:
        S = W.load(f"{folder}/slim_{v}.npz"); D = float(max(S["P"][:, 1].max() + .8, 11)); gx, gy = np.meshgrid(np.arange(.2, 15, .4), np.arange(.2, D, .4)); cells = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)]
        def mapper(st):
            r = np.linalg.norm(cells[:, None] - S["ant"][st][None], axis=2) + .25; R = np.array([[r[:, i + 8 * q] + r[:, j + 8 * q] for i in W.TX for j in W.RX] for q in (0, 1)])
            A = [np.exp(2j * np.pi / C0 * F[None, :, None] * R[q][:, None, :]).astype(np.complex64).reshape(16 * len(F), -1) for q in (0, 1)]
            return lambda y: [y[:, q].reshape(len(B), -1) @ A[q] for q in (0, 1)]
        M = [mapper(st) for st in ST]; per_k = lambda c, row: np.abs(c[row]) ** 2 / (16 * len(F)); s = np.float32(W.SIG1 * np.sqrt(2) * np.sqrt(1e-6 / POWER) * np.sqrt(T / (MIN * 60 / 3)))
        pf = f"{out}.pool_{v}.npz"
        if os.path.exists(pf): thr = np.load(pf)["thr"]
        else:
            pool = np.zeros((len(ST), 40, 2, len(cells)), np.float32)
            for a, st in enumerate(ST):
                for i in range(40):
                    c = M[a](W.noise_of([180, int(v[1:]), st, i], shape))
                    for row in (0, 1): pool[a, i, row] = per_k(c, row).sum(0) / len(B)
            r = np.random.default_rng(81); thr = np.array([np.quantile([np.mean([pool[a, r.integers(40), row] for a in range(len(ST))], 0).max() for _ in range(400)], .99) for row in (0, 1)]); np.savez(pf, thr=thr)
        def echo_of(kind, spot, a, st):
            seed = [7, int(v[1:]), spot, sum(map(ord, kind))]
            if kind == "person": return W.echo(S, st, spot, W.body(rng_of(*seed), "sitting", -11.0), B)
            if kind == "standing": return W.echo(S, st, spot, W.body(rng_of(*seed), "standing", -11.0), B)
            if kind == "walking person": return walker(S, st, rng_of(*seed, st), B)
            if kind in OUTSIDE: return outside(S, st, kind, (4, 8, 12)[spot % 3], rng_of(*seed, st), B)
            low, parts = mover(kind, rng_of(*seed), B); return project(B, looks_in(S, st, spot, low, parts))
        def judge(ys, seed):
            maps = [M[a](ys[a] / s + W.noise_of([181, int(v[1:]), *seed, a], shape)) for a in range(len(ST))]; res = {}
            for row, h in ((0, "2.8 m"), (1, "6 m")):
                E = sum(per_k(c, row) for c in maps) / len(ST); m = E.sum(0) / len(B); marks = W.peaks(m, cells, thr[row]); info = []
                for x, y in marks:
                    i = int(np.argmin(np.hypot(cells[:, 0] - x, cells[:, 1] - y))); e = E[:, i]; fr = np.arange(1, len(B) + 1) / (2 * T); k = int(e.argmax()); share = float(e[np.abs(fr - fr[k]) <= .03].sum() / e.sum())
                    info.append([x, y, round(float(fr[k]), 3), round(share, 2)])
                res[h] = info
            return res
        kinds = ["person", "standing", *INSIDE, "walking person", *OUTSIDE]
        for spot in range(len(S["P"])):
            other = (spot + 3) % len(S["P"]); person = None
            for kind in kinds:
                key = (v, kind, spot)
                if key in done: continue
                if time.time() - t0 > 70: print("more to do"); return
                ys = [echo_of(kind, spot, a, st) for a, st in enumerate(ST)]; rec = dict(id=list(key), at=None if kind in OUTSIDE or kind == "walking person" else S["P"][spot].tolist(), alone=judge(ys, [spot, kinds.index(kind)]))
                if kind != "person":
                    person = person or [echo_of("person", other, a, st) for a, st in enumerate(ST)]
                    rec["person_at"] = S["P"][other].tolist(); rec["with_person"] = judge([a + b for a, b in zip(ys, person)], [spot, 50 + kinds.index(kind)])
                open(out, "a").write(json.dumps(rec) + "\n"); print(v, kind, spot, flush=True)
    print("DONE")
def table(out):
    R = [json.loads(l) for l in open(out)]; kinds = list(dict.fromkeys(r["id"][1] for r in R))
    near = lambda mk, p: [m for m in mk if np.hypot(m[0] - p[0], m[1] - p[1]) <= 1.5]; breath = lambda m: .15 <= m[2] <= .40 and m[3] >= .40
    for h in ("2.8 m", "6 m"):
        print(f"\nCALCULATED on the old trace, {h}, 25 mW, two opposite units 8 min each, {len([r for r in R if r['id'][1] == kinds[0]])} placements a kind")
        print("thing | marked where it is | breathing-like among those | other marks a run | runs with any mark | sitting person beside it found")
        for k in kinds:
            X = [r for r in R if r["id"][1] == k]; own = [near(r["alone"][h], r["at"]) if r["at"] else [] for r in X]; hit = np.mean([bool(o) for o in own]) if X[0]["at"] else float("nan")
            br = sum(breath(o[0]) for o in own if o); nh = sum(bool(o) for o in own)
            other = np.mean([len(r["alone"][h]) - len(o) for r, o in zip(X, own)]); anym = np.mean([bool(r["alone"][h]) for r in X])
            found = np.mean([bool(near(r["with_person"][h], r["person_at"])) for r in X]) if "with_person" in X[0] else float("nan")
            print(f"{k} | {hit:.2f} | {br}/{nh} | {other:.2f} | {anym:.2f} | {found:.2f}")
if __name__ == "__main__": table(sys.argv[2]) if sys.argv[1] == "table" else run(sys.argv[1], sys.argv[2])
