"""Where do the false wall echoes come from, part 2: trace the picked places again with the settings of the villa scans and add up every path in the depth cell (upper-floor agent, 2026-12-22). Simulated.
Each path gets its own share of the picture of fake_spots.py (same pairs, weights, band), with its edge factor per tone. Check 1: the traced pairs against the raw scan. Check 2: the paths near the depth against the whole picture value.
Paths with the same surfaces in the same order form one group (walls crossed are kept as an example only). One sender position at a time: the card lock is taken and given back for each.
Usage: SIDE=west VILLA=G501 HARD=1 ... python fake_paths.py <folder of raw scans> <spots.json> <out folder> <first place> <last place + 1>      (place numbers count the spots of the villa; other sides are skipped)"""
import os, sys, json, time, fcntl, subprocess; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, villa as V, fake_spots as S
C0 = 299792458.; HALF = .25; KIND = {1: "mirror", 4: "through", 8: "edge"}
PLANES = list(V.WALLS) + list(V.BEHIND) + [V.BOUNDARY]

def touch(kind, obj, p):
    """Readable name of one touch: wall name from the point, and for an edge which rim it is."""
    q = obj.split("_"); ax = q[2] if obj.startswith(("wall_", "rc_", "win_")) and len(q) > 2 else None
    if ax not in ("x", "y"): return f"{kind} {obj}" + (f" z{p[2]:.1f}" if obj in ("slabs", "ceilings") else "")
    n, s = (1, 0) if ax == "x" else (0, 1); W = [w for w in PLANES if w["axis"] == ax and abs(w["at"] - p[n]) < .03 and w["a"] - .05 <= p[s] <= w["b"] + .05]
    if len(W) > 1: W = [w for w in W if w["z"][0] - .05 <= p[2] <= w["z"][1] + .05] or W
    if not W: return f"{kind} {obj} at {p[n]:.2f}"
    w = W[0]; nm = w["name"] + (" window" if obj.startswith("win_") else ""); near = lambda a, b: abs(a - b) < .04
    if kind != "edge": return f"{kind} {nm}"
    for u in w.get("windows", []):
        if u[2] - .04 < p[2] < u[3] + .04 and u[0] - .04 < p[s] < u[1] + .04:
            if near(p[s], u[0]) or near(p[s], u[1]): return f"edge {w['name']} window side"
            if near(p[2], u[2]) or near(p[2], u[3]): return f"edge {w['name']} window sill or head"
    for u in w.get("doors", []):
        if (near(p[s], u[0]) or near(p[s], u[1])) and p[2] - w["z"][0] < 2.4: return f"edge {w['name']} door side"
        if u[0] < p[s] < u[1] and 1.9 < p[2] - w["z"][0] < 2.4: return f"edge {w['name']} door head"
    if near(p[2], w["z"][1]) or near(p[2], w["z"][0]): return f"edge {w['name']} " + ("top" if near(p[2], w["z"][1]) else "foot")
    if near(p[s], w["a"]) or near(p[s], w["b"]): return f"edge {w['name']} end"
    return f"edge {w['name']} other"

def edge_factor(W, tones):
    """Factor of every path of the present call at the given tones, 1 without an edge (as people_v4_paths.py, copied because its import changes the walk module). (path, tone)"""
    import hollow_rims as X; H = X._H; Q = X.Q; inter, objects, verts, start = H["paths"]; n = H["pair"]; TT = []; mode = (Q.MODE, X.DELAY[0]); Q.MODE, X.DELAY[0] = "solid", True
    try: got = X.factors(W, H["sc"], H["objs"], H["xml"], n, None, inter, objects, verts, start, TT)
    finally: Q.MODE, X.DELAY[0] = mode
    r = np.ones((len(n), len(tones)), np.complex64)
    if not got: return r
    p, d, T, (an, a2, a3), C = got; assert not np.abs(C[5]).any(), "corners are on: not built in here"; y = np.repeat(C[0][:, None], len(tones), 1)
    for h in range(4):
        x = np.clip((an if h < 2 else a3) / (Q.ANG[1] - Q.ANG[0]), 0, len(Q.ANG) - 1.001); i = x.astype(int); w = (x - i)[:, None]
        for t in np.unique(T[h]): m = T[h] == t; q = TT[t]; y[m] += C[h + 1][m, None] * (q[i[m]] * (1 - w[m]) + q[i[m] + 1] * w[m])
    r[p] = y * np.minimum(1, X.CAP / np.maximum(np.abs(y), 1e-9)); return r

def groups(N, got, F, dist, D, W, off, room):
    """N = pair number of each receiver of this sender (-1 = not used). Adds the paths near depth D to room[key] = [complex (3,), paths, strongest, example]."""
    import hollow_rims as X, walk_hollow as K
    n, a, tau, names = got["n"], got["a"], got["tau"], got["names"]; I, O, Y, st = got["paths"]; pair = N[n]; ok = pair >= 0; L = tau.real * C0; o = np.where(ok, off[pair], 0); dep = np.sqrt(np.maximum(L ** 2 - o ** 2, 0)) / 2 - dist; k = np.flatnonzero(ok & (abs(dep - D) < HALF) & (W[:, pair].any(0)))
    if not len(k): return np.zeros(3, complex)
    keep = X._H["paths"], X._H.get("pair"); X._H["paths"] = I[:, k], O[:, k], Y[:, k], st[k]; X._H["pair"] = n[k]
    try: fac = edge_factor(K, F)
    finally: X._H["paths"], X._H["pair"] = keep
    c = np.zeros((len(k), 3), complex); K_ = {}
    for i in range(0, len(k), 2000):
        j = k[i:i + 2000]; ker = np.array([K_.setdefault(q, S.kern(q, D, dist, F)[0]) for q in np.round(off[pair[j]], 4)]); v = (np.exp(-2j * np.pi * tau[j][:, None] * (F - got["fc"])) * fac[i:i + 2000] * ker).sum(1) * a[j]; c[i:i + 2000] = v[:, None] * W[:, pair[j]].T
    T = c.sum(0); s = abs(c).max(1); big = np.zeros(len(k), bool)
    for m in np.unique(pair[k]): q = np.flatnonzero(pair[k] == m); big[q[np.argsort(-s[q])[:400]]] = True
    for i in np.flatnonzero(big):
        p = k[i]; h = [(KIND.get(int(I[e, p]), str(int(I[e, p]))), names.get(int(O[e, p]), "?"), Y[e, p]) for e in range(len(I)) if I[e, p]]; full = [touch(*t) for t in h]; key = " > ".join(t for t in full if not t.startswith("through")) or "straight"; r = room.setdefault(key, [np.zeros(3, complex), 0, 0., None]); r[0] += c[i]; r[1] += 1
        if s[i] > r[2]: r[2], r[3] = s[i], dict(depth=round(float(dep[p]), 3), way=[[t, np.round(q[2], 2).tolist()] for t, q in zip(full, h)])
    r = room.setdefault("(many small paths)", [np.zeros(3, complex), 0, 0., None]); r[0] += c[~big].sum(0); r[1] += int((~big).sum()); return T

def main():
    import walk_hollow as K, around_hollow as A, fast_sum, sionna.rt
    raw, spots, out, i0, i1 = sys.argv[1], json.load(open(sys.argv[2]))["spots"], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); os.makedirs(out, exist_ok=True); v, side = os.environ["VILLA"], os.environ["SIDE"]; todo = [(i, s) for i, s in enumerate(spots) if s["side"] == side and i0 <= i < i1]
    if not todo: print(v, side, "no place"); return
    q = np.load(f"{raw}/walk_A_bnd_h_{side}_v{v}.npz"); tx, rx, F, dist = q["tx"].astype(float), q["rx"].astype(float), q["freqs"], float(q["dist"]); H = q["H"]; H = H.reshape(len(tx), -1, H.shape[-1])[:, 0]; lo = np.flatnonzero((tx[:, 2] < 2.5) & (rx[:, 2] < 2.5)); tx, rx, H = tx[lo], rx[lo], H[lo]; assert abs(dist - V.DIST) < 1e-6; off = np.hypot(tx[:, 0] - rx[:, 0], tx[:, 2] - rx[:, 2])
    os.environ["VILLA"] += f"_fake_{side}"; os.environ["HOLLOW"] = "0"; K.YAW_DEG = A.YAW[side]; xml, objs = K.build("A_bnd"); K.edge_tones_on(); got = {}; inner = fast_sum.tone_sums
    def sums(n, a, tau, f, fc, *k):
        r = inner(n, a, tau, f, fc, *k); X = sys.modules["hollow_rims"]
        if a.shape[0] == len(n): got.update(n=np.asarray(n), a=np.asarray(a)[:, 0].astype(complex), tau=np.asarray(tau).astype(complex), fc=fc, paths=X._H["paths"], names={int(o.object_id): nm for nm, o in X._H["sc"].objects.items()})
        return r
    fast_sum.tone_sums = sums; W = {i: S.weights(tx, rx, s["x"]) for i, s in todo}; room = {i: {} for i, _ in todo}; near = {i: np.zeros(3, complex) for i, _ in todo}; mine = np.zeros_like(H, complex); done = np.zeros(len(tx), bool); free = lambda: int(subprocess.run("nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits", shell=True, capture_output=True, text=True).stdout.split()[0]); need = np.any([w.any(0) for w in W.values()], 0); print(f"{v} {side}: places {[i for i, _ in todo]}, {len(np.unique(tx[need, 0]))} sender positions, {need.sum()} pairs", flush=True)
    for x in np.unique(tx[need, 0]):
        t0 = time.time()
        with open(os.environ.get("LOCK", "/content/gpu_test.lock"), "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            for _ in range(60):
                if free() > 6500: break
                time.sleep(5)
            else: raise SystemExit("no memory on the card for 5 minutes, stopped")
            t1 = time.time()
            for z in (2.0, 2.3):
                m = np.flatnonzero((tx[:, 0] == x) & (abs(tx[:, 2] - z) < .01)); th, rh = A.to_house(side, tx[m[:1]]), A.to_house(side, rx[m]); got.clear(); h, _ = K.run_split(xml, objs, [(*p, "p") for p in np.round(th, 4)], [(*p, "p") for p in np.round(rh, 4)], 8, int(os.environ["RAYS"])); mine[m] = h[:, 0] * K.ELEMENT_SCALE; done[m] = True; got["a"] = got["a"] * K.ELEMENT_SCALE
                rows = np.flatnonzero(abs(np.round(rh, 4)[:, 0] - np.round(th, 4)[0, 0]) <= K.PANEL_W); N = m[rows]
                for i, s in todo:
                    if W[i][:, m].any(): near[i] += groups(N, got, F, dist, s["d"], W[i], off, room[i])
            import gc, drjit as dr; gc.collect(); dr.flush_malloc_cache()
        e = done & (tx[:, 0] == x); print(f"  sender {x:.2f} m: waited {t1 - t0:.0f} s, card and sum {time.time() - t1:.0f} s, difference from the scan {10 * np.log10((abs(mine[e] - H[e]) ** 2).sum() / (abs(H[e]) ** 2).sum()):.1f} dB of all energy", flush=True); time.sleep(1)
    for i, s in todo:
        a, b = S.image(H, tx, rx, F, dist, s["x"], s["d"])[:, 0], S.image(np.where(done[:, None], mine, 0), tx, rx, F, dist, s["x"], s["d"])[:, 0]; R = sorted(room[i].items(), key=lambda k: -(abs(k[1][0]) ** 2).sum()); json.dump(dict(s, place=i, status="simulated", scan=[[z.real, z.imag] for z in a], traced=[[z.real, z.imag] for z in b], near=[[z.real, z.imag] for z in near[i]], groups=[dict(key=k, c=[[z.real, z.imag] for z in r[0]], paths=r[1], example=r[3]) for k, r in R[:400]], left_out=len(R[400:])), open(f"{out}/{v}_{i:02d}.json", "w"))
        E = lambda z: 10 * np.log10((abs(z) ** 2).sum() + 1e-30); print(f"  place {i}: x {s['x']} depth {s['d']}: scan {E(a):.1f} dB, traced {E(b):.1f}, difference {E(a - b) - E(a):.1f}; paths near the depth miss {E(b - near[i]) - E(b):.1f} dB; {len(R)} groups", flush=True)
        P = 0
        for k, r in R[:5]: P = P + r[0]; print(f"     {E(r[0]) - E(b):6.1f} dB, rest after it {(abs(b - P) ** 2).sum() / (abs(b) ** 2).sum():.2f}, {r[1]} paths: {k[:170]}", flush=True)
if __name__ == "__main__": main()
