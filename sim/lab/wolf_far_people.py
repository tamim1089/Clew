"""Wolf: people traced from 20 m outside the garden wall, G501, both floors, antennas at 2.3, 2.8, 4.5 and 6.0 m. SIMULATED (card), nothing measured.
  python3 -u sim/lab/wolf_far_people.py run 6     card, from the repo root: traces 24 pieces with 6 processes (own file each, a stopped run goes on), then scores and prints
  python3 -u sim/lab/wolf_far_people.py more       card, after run: extra bodies on the stored paths (things that move, two people at once, other strengths), no new trace
  python3 -u sim/lab/wolf_far_people.py seedtest   card: why two seeds differ, ground floor, one place, one process
  python3 -u sim/lab/wolf_far_people.py strength   card (T4 is enough): the strength-only reading, one process at a time, writes strength.txt as it goes; laptop check: drystrength
  python3 sim/lab/wolf_far_people.py dry          laptop: builds the house, runs the scoring on made-up straight paths, no trace
Bodies are POINTS with a set echo strength on traced one-way paths (no body mesh in the scene, so no flat facet acts as a mirror). Movement is computed on the kept
paths, so the moved and the still look of a pair share one trace exactly. Seed test: the same places traced again with seed 43; the two echoes of a standing person must
differ by at least 15 dB less than the echo itself in 9 of 10 spot and place pairs, else nothing below is quotable.
Not in it: one body shading another, clutter, shake of the unit, radio interference. Walls solid (sim/walk.py), traced at 3.2 GHz."""
import os, sys, time, inspect, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SIM = os.path.dirname(HERE); sys.path[:0] = [SIM, HERE]
WORK = os.path.abspath(os.environ.get("WOLF_WORK", "results/neon/wolf_people")); VILLA = "G501"; ROWS = (2.3, 2.8, 4.5, 6.0); F1 = 3.5
C0, FC, F = 299792458.0, 3.2e9, np.linspace(2.400e9, 2.4835e9, 13); TX, RX = [0, 2, 5, 7], [1, 3, 4, 6]; n = 480; t = np.arange(n) / 4.0; NPAT = 96
SIDES = ("front", "back"); PLACES = [(s, o) for s in SIDES for o in (-8, 0, 8)]; PIECES = [(fl, p, seed) for seed in (42, 43) for fl in (0, 1) for p in range(6)]
ENV = dict(VILLA=VILLA, HARD="1", NOPEOPLE="1", SHORT_BOUNCES="1", ELEMENT="tr38901", DIFFRACTION="1", FB_DB="20", SPEC_TABLE="134217728", RAY_PASS="0.8", RAYS="8000000", DEPTH="8",
           MAX_PATHS="2240000", ANTS="1,5", NSPOT="8", NA="1", NB="16", AIM="0.9", EVEN="1", UNION="2", TOP="300", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MPLCONFIGDIR="/tmp")
ENV = {k: os.environ.get("WOLF_" + k, v) for k, v in ENV.items()}          # a setting chosen after seedtest is passed as WOLF_RAYS, WOLF_SPEC_TABLE, ... on the queue line
name = lambda fl, p, seed: f"{WORK}/slim_f{fl}_p{p}_s{seed}.npz"


def house(fl, seed=42):
    """Loads the villa for one floor with the far stand: unit 20 m outside the garden wall, garden walls kept, neighbours and car removed."""
    os.environ.update(ENV, FLOOR=str(fl), SEED=str(seed))
    fl = int(fl)                                                    # comes as text from the command line
    import people_v4_paths as PP
    V, PA = PP.V, PP.PA; V.DISTS = {s: 20.0 + V.GAPS[s] for s in ("front", "back", "west", "east")}; V.BEHIND[:] = [w for w in V.BEHIND if w["name"].startswith("plot_")]
    V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] != "car"]; PA.ZA = ROWS; old = PP.ants
    PP.ants = lambda side, q, z: old(side, q, z - fl * F1)          # main() raises the antennas with the floor; from 20 m the pole and the mast stay where they are
    mid = {s: (15.0 if s in ("front", "back") else PP.D) / 2 for s in SIDES}; return PP, [(s, float(mid[s] + o)) for s, o in PLACES]


def slim(full, out, z0):
    P = np.load(full)["P"]; slim_at(full, out, np.r_[np.c_[P, np.full(len(P), z0 + 1.2)], np.c_[P, np.full(len(P), z0 + .2)]])


def slim_at(full, out, body):
    """As wolf_people_far.slim (all 8 antennas of a row by the mirror point rule), with body points at the floor's own height."""
    Z = np.load(full); I, a, tau, v, nn = Z["I"].astype(int), Z["a"], Z["tau"], Z["verts"], Z["n"]; A = Z["ant"]; P = Z["P"]; body = np.r_[body, body] if len(body) == len(P) else body
    tones = Z["tones"]; fac = Z["fac"][:, [int(np.argmin(abs(tones - 2.4e9))), int(np.argmin(abs(tones - 2.6e9)))]]; have = sorted(set((I[:, 1] % 8).tolist())); got = []
    for j in range(8):
        near = min(have, key=lambda q: abs(q - j)); k = np.flatnonzero(I[:, 1] % 8 == near); J = I[k].copy(); J[:, 1] += j - near; p, p2 = A[I[k, 0], I[k, 1]], A[J[:, 0], J[:, 1]]
        last = np.where((nn[k] > 0)[:, None], v[k, 0], body[I[k, 2]]); u = last - p; u /= np.linalg.norm(u, axis=1)[:, None]; R = tau[k].real * C0; d = np.linalg.norm(p + R[:, None] * u - p2, axis=1) - R
        end = np.where((nn[k] > 0)[:, None], v[k, np.maximum(nn[k] - 1, 0)], p2) - body[I[k, 2]]; end /= np.linalg.norm(end, axis=1)[:, None]
        got.append((J, a[k] * np.exp(-2j * np.pi * FC * d / C0) * R / (R + d), tau[k] + d / C0, fac[k], end))
    J, a, tau, fac, u = (np.concatenate([g[q] for g in got]) for q in range(5))
    np.savez_compressed(out + ".tmp.npz", I=J.astype(np.int16), a=a.astype(np.complex64), tau=tau.astype(np.complex64), fac=fac.astype(np.complex64), u=u.astype(np.float16), ant=A[0], P=P); os.replace(out + ".tmp.npz", out)


def trace(fl, p, seed):
    PP, stops = house(fl, int(seed)); fl, p, seed = int(fl), int(p), int(seed); import sionna.rt, aim_rays, walk as K, wolf_far_aim
    assert aim_rays.S > 0 and sionna.rt.RadioMaterial._even_done
    path = f"{WORK}/rw_{os.getpid()}.py"; open(path, "w").write(wolf_far_aim.patched(inspect.getsource(K.run_window))); exec(compile(open(path).read(), path, "exec"), K.__dict__)
    PP.fits = lambda *a: None          # six processes share the card; a call that finds no room waits 30 s and tries again (people_v4_paths.window)
    PP.STOPS = [stops[p]]; PP.OUTDIR = f"{WORK}/full_{fl}_{p}_{seed}"; os.environ["VILLA"] = f"{VILLA}_wfp{fl}{p}{seed}"; PP.main()
    full = f"{PP.OUTDIR}/paths_{VILLA}_{fl}.npz"; slim(full, name(fl, p, seed), fl * F1); os.remove(full); os.remove(path)


def run(N):
    os.makedirs(WORK + "/log", exist_ok=True); todo = [q for q in PIECES if not os.path.exists(name(*q))]; live, fails, t0 = {}, {}, time.time()
    while todo or live:
        while todo and len(live) < int(N):
            q = todo.pop(0); live[subprocess.Popen([sys.executable, "-u", "-W", "ignore", __file__, "trace", *map(str, q)], stdout=open(f"{WORK}/log/{q[0]}_{q[1]}_{q[2]}.txt", "w"), stderr=subprocess.STDOUT)] = q
        for pr in [x for x in live if x.poll() is not None]:
            q = live.pop(pr); ok = os.path.exists(name(*q)); print(f"piece floor {q[0]} place {q[1]} seed {q[2]}: {'ok' if ok else 'FAILED'} {time.time() - t0:.0f} s", flush=True)
            if not ok:
                fails[q] = fails.get(q, 0) + 1
                if fails[q] > 1: raise SystemExit(f"FAILED twice, see {WORK}/log/{q[0]}_{q[1]}_{q[2]}.txt")
                todo.append(q)
        time.sleep(1)
    for mode, out in (("score", "result.txt"), ("more", "more.txt"), ("free", "free.txt")):
        r = subprocess.run([sys.executable, "-u", __file__, mode], capture_output=True, text=True); open(f"{WORK}/{out}", "w").write(r.stdout + ("" if not r.returncode else "\nFAILED\n" + r.stderr[-2000:])); print(r.stdout + r.stderr[-2000:], f"{out} written {time.time() - t0:.0f} s", flush=True)


# ---------------------------------------------------------------- score
SWAY = [(3.56, 1.45), (2.33, 0.74), (6.4, 2.55), (2.89, 1.64), (4.67, 2.82), (1.58, 2.07), (8.15, 1.87), (5.14, 4.63), (3.72, 2.37), (2.98, 1.65)]          # ten of the 48 people in people_v4_run.SWAY, mm rms
TYPES = ("standing", "sitting", "lying", "child", "cat", "curtain", "fan")


def body(rng, kind):
    b = dict(kind=kind, face=rng.uniform(0, 2 * np.pi), hz=rng.uniform(.2, .33), db=float(np.clip(rng.normal(-11, 3), -17, -6)), lat=rng.uniform(-.1, .1, 3), chest=float(np.clip(rng.normal(3.1, 1.1), .8, 6)), belly=float(np.clip(rng.normal(9, 2.5), 3, 15)), rms=(0, 0), seed=int(rng.integers(2 ** 31)))
    if kind in ("standing", "child"): b["rms"] = SWAY[int(rng.integers(len(SWAY)))]
    if kind == "sitting": b["rms"] = tuple(np.array([.7, .6]) * np.exp(.42 * rng.standard_normal()))
    if kind == "child": b.update(db=b["db"] - 6, hz=rng.uniform(.35, .5), chest=b["chest"] * .7)          # made up: 6 dB weaker, faster
    if kind == "cat": b.update(db=float(rng.normal(-15, 2)), chest=float(rng.uniform(1, 3)), hz=rng.uniform(.15, .6))
    if kind in ("curtain", "fan"): b.update(db=-11.0)          # made up: as strong as an adult
    return b


def parts(b, c):
    """[(floor point or not, offset m, weight, sway gain, breathing mm)]; c = level direction from the body to the unit."""
    if "move" in b: return [(b.get("low", 0), np.r_[0, 0, b.get("up", 0.0)] + b.get("at", 0), 1.0, 0, 0)]
    if "at" in b or "up" in b: return [(q[0], q[1] + b.get("at", 0) + np.r_[0, 0, b.get("up", 0.0)], *q[2:]) for q in parts({k: v for k, v in b.items() if k not in ("at", "up")}, c)]
    k = b["kind"]; e = np.array([-c[1], c[0]]); fc = np.array([np.cos(b["face"]), np.sin(b["face"])]); l = b["lat"]
    if k == "lying": return [(1, np.r_[fc * .15, .35], .3, 0, b["chest"]), (1, np.r_[-fc * .15, .35], .3, 0, b["belly"]), (1, np.r_[-fc * .6, .35], .3, 0, 0), (1, np.r_[fc * .5, .35], .1, 0, 0)]
    if k == "cat": return [(1, np.r_[c * .05 + e * .1, 0], .5, 0, b["chest"]), (1, np.r_[c * .05 - e * .1, 0], .5, 0, b["chest"])]
    if k in ("curtain", "fan"): return [(0, np.zeros(3), 1., 0, 0)] if k == "curtain" else [(0, np.r_[0, 0, 0.], 1 / 3, i + 1, 0) for i in range(3)]
    g, z = ((.95, .1, 1.3), (-.4, -.75, 0)) if k == "sitting" else ((1.2, .7, 1.6), (0, -.5, .4))
    if k == "child": z = tuple(q - .45 for q in z)
    return [(0, np.r_[c * r + e * l[j], z[j]], w, g[j] / .95, b["chest"] if j == 0 else 0) for j, (r, w) in enumerate(((.13, .6), (.08, .3), (.08, .1)))]


def moving(kind, rng):
    """Extra kinds for mode more: things that move, as strong as an adult (upper end), motions made up. Returns a body with move(t) -> [look, 3] metres."""
    b = body(rng, "curtain"); ph = rng.uniform(0, 6.28); fc = np.r_[np.cos(b["face"]), np.sin(b["face"]), 0]; up = np.r_[0, 0, 1.]; side = np.cross(up, fc); r = np.random.default_rng(b["seed"]); b["kind"] = kind
    sine = lambda amp, hz, axis: lambda t: amp * np.sin(2 * np.pi * hz * t + ph)[:, None] * axis
    def drift(mm):
        def f(t):
            q = np.fft.rfftfreq(len(t), .25); x = np.stack([np.fft.irfft(np.fft.rfft(r.standard_normal(len(t))) * np.where(q > 0, 1 / np.maximum(q, .05), 0) * (q < .5), len(t)) for _ in range(3)], 1); return x / x.std(0) * mm / 1000
        return f
    turn = lambda rad, ang, a1, a2: lambda t: rad * (np.cos(ang(t))[:, None] * a1 + np.sin(ang(t))[:, None] * a2)
    b.update({"toy": dict(move=sine(.05, .3, fc), low=1), "vacuum": dict(move=lambda t: (2 / np.pi * np.arcsin(np.sin(2 * np.pi * .05 * t + ph)))[:, None] * fc, low=1),
              "chair": dict(move=turn(.25, lambda t: ph + 30 * (1 - np.exp(-t / 5)), fc, side)), "balloon": dict(move=drift(30), up=.8), "coat": dict(move=drift(5), up=.3),
              "pendulum": dict(move=sine(.1, .7, fc), up=1.0), "drum": dict(move=sine(.001, 15.1, fc), low=1), "pump": dict(move=sine(.0005, 48.1, fc), low=1),
              "speaker": dict(move=sine(.0005, 50.1, fc)), "ceilfan": dict(move=turn(.6, lambda t: ph + 2 * np.pi * 200 / 60 * t, fc, side), up=1.5)}[kind])
    return b


MOVERS = ("toy", "vacuum", "chair", "balloon", "coat", "pendulum", "drum", "pump", "speaker", "ceilfan")
MORE_KINDS = ("standing", "sitting", "strong", "weak", "sit_deep", "two_apart", "two_floors", "cat_many") + MOVERS


def more_body(kind, rng, nspot):
    """Bodies of mode more. "also": (other floor, spots further on, body) added to the same picture; found means the FIRST body, a sitter, is found."""
    if kind in MOVERS: return moving(kind, rng)
    if kind in ("standing", "sitting"): return body(rng, kind)
    if kind == "cat_many": return body(rng, "cat")
    if kind in ("strong", "weak"): return dict(body(rng, "standing"), db=-8.0 if kind == "strong" else -15.0)
    b = body(rng, "sitting")
    if kind == "sit_deep": b.update(chest=b["belly"])          # the belly depth on every breathing part
    if kind == "two_apart": b["also"] = [(0, 1 + int(rng.integers(nspot - 1)), body(rng, "standing"))]
    if kind == "two_floors": b["also"] = [(1, 0, body(rng, "standing"))]
    return b


# ---------------------------------------------------------------- mode free: rows the stored paths settle, no new trace
def free_body(kind, rng):
    if kind in MOVERS: return moving(kind, rng)
    if kind in ("standing", "sitting", "lying", "cat"): return body(rng, kind)
    if kind.startswith("cat_"): return dict(body(rng, "cat"), up=dict(cat_bed=.35, cat_table=.55, cat_ward=1.9)[kind])
    if kind in ("ceilfan_shuf", "drum_shuf"):
        b = moving(kind[:-5], rng); f = b["move"]; jit = rng.uniform(-.125, .125, n); b["move"] = lambda t: f(t + jit); return b
    if kind == "aquarium":
        b = moving("coat", rng); f = b["move"]; b.update(move=lambda t: f(t) * .6, up=-.2); return b
    if kind == "shift":
        b = moving("toy", rng); d = np.r_[np.cos(b["face"]), np.sin(b["face"]), 0]; b.update(move=lambda t: (.05 / (1 + np.exp(-(t - 60))))[:, None] * d, low=0); return b
    if kind == "spread": return dict(body(rng, "sitting"), db=float(np.clip(rng.normal(-11, 6), -22, -2)), up=float(rng.uniform(-.2, .2)))


def free_part(g):
    import torch
    S, echo, maps, noise, sig, energy, ct, nc, places, thr, kf, dev, gate, dry = (g[k] for k in "S echo maps noise sig energy ct nc places thr kf dev gate dry".split())
    nspot = g["nspot"]; C = g["C"]; T2 = "4.5/6.0 m"; rows = (2, 3); Tm = 8; th = thr[T2, "two opposite 8 min"]; band = slice(39, NPAT); floors = g["floors"]
    zg = np.arange(0, 2.61, .1); draws = 1 if dry else 2
    def steer(cells, p, q):
        ant = torch.as_tensor(S[floors[0], p, 42][2], dtype=torch.float32, device=dev); r = torch.cdist(torch.as_tensor(cells, dtype=torch.float32, device=dev), ant) + .25
        ph = (torch.stack([r[:, i + 8 * q] + r[:, j + 8 * q] for i in TX for j in RX])[:, None, :] * kf[None, :, None]).reshape(16 * len(F), -1); return torch.polar(torch.ones_like(ph), ph)
    def mean_map(Y, use, pat=slice(None)):
        out = []
        for p in use:
            c = maps(Y[p], p); e = (c[rows[0]] + c[rows[1]])[pat].abs().pow(2).sum(0) / (2 * 16 * len(F) * len(range(*pat.indices(NPAT)))); out.append(e)
        return sum(out) / len(out)
    def peaks(m, limit, r=1.5):
        m = m.clone(); got = []
        while len(got) < 8 and float(m.max()) > limit:
            i = int(m.argmax()); got.append((i, float(m[i]))); m[torch.cdist(ct[i:i + 1], ct)[0] < r] = 0
        return got
    top = []
    for _ in range(20 if dry else 200): top.append(float(mean_map({p: noise() for p in places}, places, band).max()))
    th_band = float(np.quantile(top, .99))
    front, back = [p for p in places if p < 3], [p for p in places if p >= 3] or places[:1]
    res = {}; put_ = lambda k, v: res.setdefault(k, []).append(v)
    for fl in floors:
        P = S[fl, 0, 42][3]; inner = [w for w in V_WALLS if w.get("grp") == "in" and w["z"][0] < fl * F1 + 1 < w["z"][1]]
        def walled(a, b_):
            for w in inner:
                k = 1 if w["axis"] == "x" else 0; d = b_[k] - a[k]
                if abs(d) > 1e-9 and 0 < (w["at"] - a[k]) / d < 1 and w["a"] <= a[1 - k] + (w["at"] - a[k]) / d * (b_[1 - k] - a[1 - k]) <= w["b"]: return True
            return False
        for spot in range(nspot):
            xy = P[spot]; flat = torch.hypot(ct[:, 0] - float(xy[0]), ct[:, 1] - float(xy[1])); own = torch.zeros(len(C), dtype=torch.bool, device=dev); own[fl * nc:(fl + 1) * nc] = True
            near = own & (flat <= 1.5); col = np.c_[np.full(len(zg), xy[0]), np.full(len(zg), xy[1]), fl * F1 + zg]; H = {p: [steer(col, p, q) for q in range(4)] for p in places}
            def picture(b, also=()):
                Y = {}
                for p in places:
                    y = echo(S[fl, p, 42], spot, b) + sum(echo(S[fl, p, 42], (spot + sh) % nspot, b2) for sh, b2 in also); Y[p] = y / sig(Tm) + noise()
                return Y
            def height(Y, use_rows):
                e = 0
                for p in places:
                    c = sum(Y[p][:, q].reshape(NPAT, -1) @ H[p][q] for q in use_rows); e = e + c.abs().pow(2).sum(0)
                return float(zg[int(e.argmax())])
            def true_z(b): 
                c = np.r_[0., -1.]; q = parts(b, c); return float(sum(w * ((.2 if low else 1.2) + off[2]) for low, off, w, *_ in q) / sum(w for _, _, w, *_ in q))
            for draw in range(draws):
                rng = lambda k: np.random.default_rng([80, fl, spot, draw, k])
                for ki, kind in enumerate(("standing", "sitting", "lying", "cat", "cat_bed", "cat_table", "cat_ward", "spread", "shift", "aquarium", "ceilfan", "ceilfan_shuf", "drum", "drum_shuf")):
                    b = free_body(kind, rng(ki)); Y = picture(b); m = mean_map(Y, places); hit = float(m[near].max()) > th; pk = peaks(m, th); ghost = [i for i, _ in pk if not bool(near[i])]
                    put_(("found", kind), hit); put_(("ghost", kind), len(ghost))
                    if kind in ("standing", "sitting", "lying"): put_(("band", kind), float(mean_map(Y, places, band)[near].max()) > th_band)
                    if kind in ("standing", "sitting"):
                        clean = {p: echo(S[fl, p, 42], spot, b) / sig(Tm) for p in places}; e = np.array([float(mean_map(clean, [p])[near].max()) for p in places])
                        put_("top2", np.sort(e)[::-1][:2].sum() / e.sum()); put_("best", 10 * np.log10(e.max() / e.mean()))
                        if hit:
                            i = int(torch.where(near, m, torch.zeros_like(m)).argmax()); put_("walled", walled(xy, C[i, :2]))
                        a_, c_ = peaks(mean_map(Y, front), th), peaks(mean_map(Y, back), th); ga = [i for i, _ in a_ if not bool(near[i])]; gc = [i for i, _ in c_ if not bool(near[i])]
                        put_("one_side", (len(ga) + len(gc)) / 2); put_("both", sum(any(float(torch.dist(ct[i], ct[j])) < 1.5 for j in gc) for i in ga))
                    if kind in ("lying", "cat") and hit:
                        i = int(torch.where(near, m, torch.zeros_like(m)).argmax()); put_(("area", kind), float(((torch.cdist(ct[i:i + 1], ct)[0] < 3) & own & (m > m[i] / 2)).sum()) * .16)
                    if kind.startswith(("standing", "sitting", "lying", "cat")):
                        for label, use in (("pole", (0, 1)), ("all four", (0, 1, 2, 3))):
                            z = height(Y, use); put_(("herr", label, "near" if xy[1] < P[:, 1].mean() else "deep"), abs(z - true_z(b))); put_(("high", label, kind), z > .6)
                for d, second in ((.3, "sitting"), (.6, "sitting"), (1.0, "sitting"), (2.0, "sitting"), (.7, "cat")):
                    b = body(rng(30), "standing"); b2 = dict(body(rng(31), second), at=np.r_[d, 0, 0]); m = mean_map(picture(b, [(0, b2)]), places)
                    put_(("pair", d, second), sum(float(torch.hypot(ct[i, 0] - float(xy[0]) - d / 2, ct[i, 1] - float(xy[1]))) <= d / 2 + 1.0 for i, _ in peaks(m, th, .5)) >= 2)
                for name_, extra_ in (("alone", []), ("two", [(1 + int(rng(40).integers(nspot - 1)), body(rng(41), "standing"))])):          # copy rule
                    b = body(rng(42), "standing"); Y = picture(b, extra_); m = mean_map(Y, places); pk = peaks(m, th)
                    Q = [P[(spot + sh) % nspot] for sh in [0] + [sh for sh, _ in extra_]]; real = [any(np.hypot(C[i, 0] - q[0], C[i, 1] - q[1]) <= 1.5 and bool(own[i]) for q in Q) for i, _ in pk]
                    sign = {}
                    for p in places: c = maps(Y[p], p); v = (c[rows[0]] + c[rows[1]])[:, [i for i, _ in pk]]; sign[p] = v / torch.clamp(v.norm(dim=0), min=1e-12)
                    same = sum((sign[p].conj().T @ sign[p]).abs() for p in places) / len(places)
                    for rule in (1, 2):          # peaks come strongest first; 2 = the weaker mark must also lie farther from the house front than the stronger
                        keep = []
                        for a in range(len(pk)):
                            if not any(float(same[a, k]) > .8 and (rule == 1 or abs(C[pk[a][0], 1] - S[fl, 1, 42][2][:, 1].mean()) > abs(C[pk[k][0], 1] - S[fl, 1, 42][2][:, 1].mean())) for k in keep): keep.append(a)
                        put_(("copy", name_, rule), (sum(not r for r in real), sum(not real[a] for a in keep), sum(real), sum(real[a] for a in keep)))
            print(f"floor {fl} spot {spot} free", flush=True)
    s = lambda k, f=np.mean: f"{f(res[k]):.2f}" if res.get(k) else "none"
    print(f"\nSIMULATED, {VILLA}, one house, 20 m, 2.4 GHz 25 mW, stored paths, {T2} rows, two sides 8 min. Sizes and motions of things are made up. Heights are read at the true place (best case).")
    print(f"PLACES  (P6.5.10 5.11) best 2 of {len(places)} places hold {s('top2', np.median)} of the summed echo; best over average {s('best', np.median)} dB")
    print("BAND    (P6.5.20) found, all patterns / breathing band: " + " ".join(f"{k} {s(('found', k))}/{s(('band', k))}" for k in ("standing", "sitting", "lying")))
    print("SHUFFLE (P6.6.3) marked, even / shuffled looks: " + " ".join(f"{k} {s(('found', k))}/{s(('found', k + '_shuf'))}" for k in ("ceilfan", "drum")))
    print(f"OTHER   (P6.6.20) aquarium marked {s(('found', 'aquarium'))} | (P6.11.5 11.6) one 5 cm shift found {s(('found', 'shift'))} against sitting breathing {s(('found', 'sitting'))} | (P6.12.13) sitting with size spread {s(('found', 'spread'))}")
    print("PAIRS   (P6.9.20 7.20) pictures with two marks: " + " ".join(f"{w} at {d} m {s(('pair', d, w))}" for d, w in ((.3, 'sitting'), (.6, 'sitting'), (1.0, 'sitting'), (2.0, 'sitting'), (.7, 'cat'))))
    for rule in (1, 2):
        a, t_ = np.array(res["copy", "alone", rule]).sum(0), np.array(res["copy", "two", rule]).sum(0)
        print(f"COPY    (P6.9.1 9.5 9.15 9.16) rule {rule}{' (match only)' if rule == 1 else ' (match and farther)'}: false marks {a[0] + t_[0]} -> {a[1] + t_[1]}, real marks with two people {t_[2]} -> {t_[3]}")
    print(f"SIDES   (P6.10.4) false marks a picture, one side {s('one_side')}, seen by both sides {s('both')}")
    print(f"ROOM    (P6.12.2) found people whose mark is behind an inner wall from them {s('walled')}")
    print(f"FALSE   (P6.12.10) false marks a one-body picture: standing {s(('ghost', 'standing'))} sitting {s(('ghost', 'sitting'))} lying {s(('ghost', 'lying'))} (noise only: 0.01 by the threshold)")
    la, ca = res.get(("area", "lying"), []), res.get(("area", "cat"), [])
    print(f"SIZE    (P6.8.7) mark area m2, middle: lying {s(('area', 'lying'), np.median)} cat {s(('area', 'cat'), np.median)}; cats at least as large as the smaller tenth of lying {np.mean(np.array(ca) >= np.quantile(la, .1)) if la and ca else float('nan'):.2f}")
    for label in ("pole", "all four"):
        print(f"HEIGHT  (P6.10.1 10.11) {label} rows, median error m: front half {s(('herr', label, 'near'), np.median)} back half {s(('herr', label, 'deep'), np.median)}")
        print(f"HEIGHT  (P6.8.1 10.10) {label} rows, read above 0.6 m: " + " ".join(f"{k} {s(('high', label, k))}" for k in ("standing", "sitting", "lying", "cat", "cat_bed", "cat_table", "cat_ward")))
    if not gate: print("SEED TEST FAILED: none of the lines above may be quoted")


# ---------------------------------------------------------------- run2: one more trace job for the rows that need other points
def points(fl, PP):
    """[(group, x, y, height above the floor)] in house coordinates; groups name what stands there."""
    V = PP.V; D = PP.D; rng = np.random.default_rng([91, fl]); Q = []; st = V.STAIRS
    base = PP.few(PP.spots(fl))
    for x, y in base[:6]: Q += [("seat", x, y, .8), ("bedh", x, y, .55)]
    Q += [("stairs", float(np.mean(st["x"])), st["y0"] + st["run"] * k, min(st["rise"] * k + 1.0, 3.4)) for k in (3, 7, 11)]
    if fl == 0:
        g = V.GAPS["front"]; Q += [("yard", x, -g / 2, z) for x in (3.0, 11.0) for z in (1.0, .2)] + [("street", x, -g - 4, z) for x in (3.0, 11.0) for z in (1.2, .2)] + [("tree", 5.0, -g / 2, 3.0), ("neighbour", 7.5, D + 7, 1.2)]
        Q += [("track", 2.0 + .5 * k, float(base[0][1]), z) for k in range(8) for z in (1.2, .2)]
        Q += [("furn", float((f["box"][0] + f["box"][1]) / 2), float((f["box"][2] + f["box"][3]) / 2), float(min(f["box"][5] + .35, 1.2))) for f in V.FURNITURE if f["cls"] in ("sofa", "bed") and f["box"][4] < 1][:4]
    return Q


def trace2(fl, p, ground):
    PP, stops = house(int(fl)); fl, p = int(fl), int(p); import sionna.rt, aim_rays, walk as K, wolf_far_aim
    path = f"{WORK}/rw_{os.getpid()}.py"; open(path, "w").write(wolf_far_aim.patched(inspect.getsource(K.run_window))); exec(compile(open(path).read(), path, "exec"), K.__dict__); PP.fits = lambda *a: None
    W, V, PA = PP.W, PP.V, PP.PA; side, q = stops[p]; Q = points(fl, PP); tag = "" if ground == "1" else "_nog"
    if ground != "1": os.environ["NO_GROUND"] = "1"; Q = [("base", x, y, z) for z in (1.2, .2) for x, y in PP.few(PP.spots(fl))]
    W.short_bounces(True); PP.patch(W, PP.store); os.environ["VILLA"] = f"{VILLA}_wf2{fl}{p}{ground}"; h = V.HARD_INFO["garden_wall_m"]; xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0
    R = sionna.rt; keep, cnt = R.PlanarArray, [0]
    def arr(**k): cnt[0] += 1; return keep(**(dict(k, pattern="iso", polarization="V") if cnt[0] % 2 == 0 else k))
    R.PlanarArray = arr; B = [(x, y, z + fl * F1, "p") for _, x, y, z in Q]; got = []; W.YAW_DEG = PA.A.YAW[side]
    for r, z in enumerate(ROWS):
        an = [(*a, "p") for a in PP.ants(side, q, z + fl * F1)]
        for a0 in PP.ANTS:
            for b0 in range(0, len(B), PP.NB):
                PP.KEEP.clear(); PP.window(xml, objs, [an[a0]], B[b0:b0 + PP.NB], cnt)
                for j, i, a, t_, vv, nn, sh, fa in PP.KEEP: m = len(a); got.append((np.c_[np.zeros(m), np.full(m, r * 8 + a0), np.full(m, b0 + i)].astype(np.int16), a.astype(np.complex64), t_.astype(np.complex128), np.moveaxis(vv, 0, 1).astype(np.float32), nn.astype(np.int8), fa))
    I, a, tau, verts, nn, fac = (np.concatenate([g_[k] for g_ in got]) for k in range(6)); ant = np.concatenate([PP.ants(side, q, z + fl * F1) for z in ROWS])
    # both "levels" of the body index hold the same points, so that bodies of any kind can stand on any of them
    N = len(Q); I2 = I.copy(); I2[:, 2] += N; Ia = np.r_[I, I2]; two = lambda x: np.r_[x, x]
    full = f"{WORK}/full2_{fl}_{p}{tag}.npz"; np.savez(full, I=Ia, a=two(a), tau=two(tau), fac=two(fac), tones=PP.TONES, verts=two(verts), n=two(nn), ant=ant[None], P=np.array([(x, y) for _, x, y, _ in Q]))
    out = f"{WORK}/slim2_f{fl}_p{p}{tag}.npz"; slim_at(full, out, np.array([(x, y, z + fl * F1) for _, x, y, z in Q])); np.save(out + ".groups.npy", np.array([g_ for g_, *_ in Q])); os.remove(full); os.remove(path)


PIECES2 = [(fl, p, 1) for fl in (0, 1) for p in range(6)] + [(0, p, 0) for p in range(6)]
name2 = lambda fl, p, ground: f"{WORK}/slim2_f{fl}_p{p}{'' if ground else '_nog'}.npz"


def run2(N):
    os.makedirs(WORK + "/log", exist_ok=True); todo = [q for q in PIECES2 if not os.path.exists(name2(*q) + ".groups.npy")]; live, fails, t0 = {}, {}, time.time()
    while todo or live:
        while todo and len(live) < int(N):
            q = todo.pop(0); live[subprocess.Popen([sys.executable, "-u", "-W", "ignore", __file__, "trace2", *map(str, q)], stdout=open(f"{WORK}/log/r2_{q[0]}_{q[1]}_{q[2]}.txt", "w"), stderr=subprocess.STDOUT)] = q
        for pr in [x for x in live if x.poll() is not None]:
            q = live.pop(pr); ok = os.path.exists(name2(*q) + ".groups.npy"); print(f"run2 piece {q}: {'ok' if ok else 'FAILED'} {time.time() - t0:.0f} s", flush=True)
            if not ok:
                fails[q] = fails.get(q, 0) + 1
                if fails[q] > 1: raise SystemExit(f"FAILED twice, see {WORK}/log/r2_{q[0]}_{q[1]}_{q[2]}.txt")
                todo.append(q)
        time.sleep(1)
    r = subprocess.run([sys.executable, "-u", __file__, "score2"], capture_output=True, text=True); open(f"{WORK}/result2.txt", "w").write(r.stdout); print(r.stdout + r.stderr[-2000:], flush=True)


def part2(g):
    import torch
    load, echo, sig, noise, kf, dev, gate, dry, folder = (g[k] for k in "load echo sig noise kf dev gate dry folder".split())
    S, G = {}, {}
    for fl, p, ground in PIECES2:
        f = f"{folder}/slim2_f{fl}_p{p}{'' if ground else '_nog'}.npz"
        if os.path.exists(f): S[fl, p, ground] = load(f, fl); G[fl, ground] = np.load(f + ".groups.npy")
    places = sorted({p for fl, p, gr in S if gr == 1 and fl == 0}); D = g["D"]
    gx, gy = np.meshgrid(np.arange(.2, 15, .4), np.arange(-7, D + 9, .4)); C = np.concatenate([np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, fl * F1 + 1.0)] for fl in (0, 1)]); nc = gx.size; ct = torch.as_tensor(C, dtype=torch.float32, device=dev)
    house_ = (ct[:, 0] > 0) & (ct[:, 0] < 15) & (ct[:, 1] > 0) & (ct[:, 1] < D)
    steer = {}
    for p in places:
        ant = torch.as_tensor(S[0, p, 1][2], dtype=torch.float32, device=dev); r = torch.cdist(ct, ant) + .25; steer[p] = {}
        for q in (2, 3): ph = (torch.stack([r[:, i + 8 * q] + r[:, j + 8 * q] for i in TX for j in RX])[:, None, :] * kf[None, :, None]).reshape(16 * len(F), -1); steer[p][q] = torch.polar(torch.ones_like(ph), ph)
    def mean_map(Y): return sum((Y[p][:, 2].reshape(NPAT, -1) @ steer[p][2] + Y[p][:, 3].reshape(NPAT, -1) @ steer[p][3]).abs().pow(2).sum(0) / (2 * 16 * len(F) * NPAT) for p in places) / len(places)
    th = float(np.quantile([float(mean_map({p: noise() for p in places}).max()) for _ in range(20 if dry else 200)], .99))
    def picture(fl, ground, things):
        Y = {}
        for p in places:
            y = sum(echo(S[fl, p, ground], i, b) for i, b in things); Y[p] = y / sig(8) + noise()
        return mean_map(Y)
    def near(fl, ground, i):
        q = S[fl, places[0], ground][3][i]; m = torch.hypot(ct[:, 0] - float(q[0]), ct[:, 1] - float(q[1])) <= 1.5; m[(1 - fl) * nc:(2 - fl) * nc] = False; return m
    res = {}; put_ = lambda k, v: res.setdefault(k, []).append(v); draws = 1 if dry else 8
    for draw in range(draws):
        rng = lambda k: np.random.default_rng([92, draw, k])
        for fl in (0, 1):
            if (fl, 1) not in G: continue
            names = list(G[fl, 1]); Pz = S[fl, places[0], 1][3]
            for i, gname in enumerate(names):
                if gname == "track": continue
                outside = gname in ("yard", "street", "tree", "neighbour")
                kind = "cat" if gname == "yard" and i % 2 else "coat" if gname == "tree" else "standing" if gname in ("street", "yard", "neighbour") else "sitting"
                b = moving("coat", rng(i)) if kind == "coat" else body(rng(i), kind); m = picture(fl, 1, [(i, b)])
                if outside: put_(("out", gname), bool((m[house_] > th).any()))
                else: put_(("in", gname), bool(m[near(fl, 1, i)].max() > th))
        if (0, 1) in G:          # walker and walking cat along the track: each look uses the nearest traced point, moved by the rest of the way
            names = list(G[0, 1]); xy = S[0, places[0], 1][3]
            for who, height, speed in (("standing", 1.2, 1.0), ("cat", .2, .8)):
                idx = [i for i, nm in enumerate(names) if nm == "track" and (i - names.index("track")) % 2 == (0 if height == 1.2 else 1)]
                xs = xy[idx, 0]; pos = xs.min() + (xs.max() - xs.min()) * (2 / np.pi * np.abs(np.arcsin(np.sin(np.pi * speed * t / (2 * (xs.max() - xs.min()))))))
                seg = []
                for k_, i in enumerate(idx):
                    on = (np.abs(pos[:, None] - xs[None]).argmin(1) == k_).astype(np.float32); b = body(rng(200), who)
                    seg.append((i, dict(b, kind="walk", move=(lambda t_, x0=xs[k_]: np.c_[pos - x0, np.zeros((n, 2))]), low=0, on=on)))
                m = picture(0, 1, seg); line = near(0, 1, idx[0])
                for i in idx[1:]: line = line | near(0, 1, i)
                put_(("walk", who), bool(m[line].max() > th))
                if who == "standing":
                    for i, nm in enumerate(names):
                        if nm == "seat" and not bool((near(0, 1, i) & line).any()):
                            b = body(rng(300 + i), "sitting"); put_("sit_alone", bool(picture(0, 1, [(i, b)])[near(0, 1, i)].max() > th)); put_("sit_walker", bool(picture(0, 1, [(i, b)] + seg)[near(0, 1, i)].max() > th))
        if (0, 0) in G and (0, 1) in G:
            for spot in range(len(G[0, 0]) // 2):
                b = body(rng(400 + spot), "standing")
                for ground in (1, 0):
                    if ground: continue
                    m = picture(0, 0, [(spot, b)]); put_("nog", int((m > th).logical_and(~near(0, 0, spot)).sum()))
                    Y = {p: echo(g["S"][0, p, 42], spot, b) / sig(8) + noise() for p in places}; put_("withg", int((mean_map(Y) > th).logical_and(~near(0, 0, spot)).sum()))
    s = lambda k: f"{np.mean(res[k]):.2f}" if res.get(k) else "none"
    print(f"SIMULATED, {VILLA}, one house, run2 points, 4.5/6.0 m rows, two sides 8 min, 2.4 GHz 25 mW. No neighbour house in the scene, only the garden wall between.")
    print("OUT    (P6.5.18 6.12 6.13 6.14 6.15 6.16 7.9 9.3 9.4 12.17) pictures with a mark INSIDE the house, mover in: " + " ".join(f"{k} {s(('out', k))}" for k in ("yard", "street", "tree", "neighbour")))
    print(f"WALK   (P6.7.1) walking cat marked {s(('walk', 'cat'))}, walker {s(('walk', 'standing'))} | (P6.9.10) sitter found alone {s('sit_alone')}, with a walker {s('sit_walker')}")
    print("INSIDE (P6.10.6 10.18 stairs, 10.12 seat and bed height, 10.9 11.15 on sofas and beds) found: " + " ".join(f"{k} {s(('in', k))}" for k in ("stairs", "seat", "bedh", "furn")))
    print(f"GROUND (P6.9.2) cells over the limit away from the person, ground on {s('withg')}, ground off {s('nog')}")
    if not gate: print("SEED TEST FAILED: none of the lines above may be quoted")


# ---------------------------------------------------------------- seedtest: why two seeds differ
SETTINGS = [("A as now", {}, (42, 43, "42 again")),
            ("B 32M rays, table 268M, path room as now and not grown", dict(WOLF_RAYS="32000000", WOLF_SPEC_TABLE="268435456", PATH_RETRY="0"), (42, 43)),
            ("C 32M rays, table 268M, path room 9M", dict(WOLF_RAYS="32000000", WOLF_SPEC_TABLE="268435456", WOLF_MAX_PATHS="9000000"), (42, 43))]


def seedpiece(out, seed):
    """One trace: ground floor, front middle place, the 4.5 m row, antenna 1, all 16 body points, every path kept."""
    global ROWS
    ROWS = (4.5,); PP, stops = house(0, int(seed)); import sionna.rt, aim_rays, walk as K, wolf_far_aim
    path = f"{WORK}/rw_{os.getpid()}.py"; open(path, "w").write(wolf_far_aim.patched(inspect.getsource(K.run_window))); exec(compile(open(path).read(), path, "exec"), K.__dict__); PP.fits = lambda *a: None
    PP.STOPS = [stops[1]]; PP.OUTDIR = out; os.environ["VILLA"] = f"{VILLA}_wfs{os.getpid()}"; PP.main(); os.remove(path)


def two_traces(fa, fb):
    """Still echo of each body point from two traces: (share of points with the difference 15 dB or more under the echo, middle difference dB, middle level difference dB), with 300 paths a link and with all."""
    def echoes(f, top):
        Z = np.load(f); I = Z["I"].astype(int); a, tau, fac, tones = Z["a"], Z["tau"].astype(np.complex128), Z["fac"], Z["tones"]; w = ((F - 2.4e9) / .2e9)[None]
        f0, f1 = fac[:, int(np.argmin(abs(tones - 2.4e9))), None], fac[:, int(np.argmin(abs(tones - 2.6e9))), None]; out = {}
        for body_ in np.unique(I[:, 2]):
            k = np.flatnonzero(I[:, 2] == body_); k = k[np.argsort(-np.abs(a[k]))][:top]
            G = (a[k, None] * np.exp(-2j * np.pi * tau[k, None] * (F - FC)[None]) * (f0[k] * (1 - w) + f1[k] * w) * (FC / F)[None]).sum(0); out[int(body_)] = G * G
        return out
    res = []
    for top in (300, 10 ** 9):
        x, y = echoes(fa, top), echoes(fb, top); left, lev = [], []
        for q in x:
            ex = float((np.abs(x[q]) ** 2).sum()); ey = y.get(q, 0 * x[q])
            if ex > 0: left.append(10 * np.log10(float((np.abs(x[q] - ey) ** 2).sum()) / ex + 1e-20)); lev.append(abs(10 * np.log10(float((np.abs(ey) ** 2).sum()) / ex + 1e-20)))
        res.append((float(np.mean(np.array(left) <= -15)), float(np.median(left)), float(np.median(lev))))
    return res


def seedtest():
    import shutil, threading
    d = f"{WORK}/seed"; os.makedirs(d, exist_ok=True); log = open(f"{WORK}/seedtest.txt", "w")
    def say(x): print(x, flush=True); log.write(x + "\n"); log.flush()
    def used():
        try: return int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout.split()[0])
        except Exception: return 0
    say("SEED TEST causes. G501 ground floor, front middle, 4.5 m row, one antenna, 16 body points, still echo. Gate for reading it: difference 15 dB under the echo in 0.90 of points. SIMULATED.")
    for label, env, seeds in SETTINGS:
        got = {}
        for seed in seeds:
            out = f"{d}/{label[0]}_{str(seed).replace(' ', '_')}"; t0 = time.time(); peak = [0]
            pr = subprocess.Popen([sys.executable, "-u", "-W", "ignore", __file__, "seedpiece", out, str(seed).split()[0]], env=dict(os.environ, WOLF_ANTS="1", WOLF_TOP="1000000", **env), stdout=open(out + ".log", "w"), stderr=subprocess.STDOUT)
            while pr.poll() is None: peak[0] = max(peak[0], used()); time.sleep(1)
            f = f"{out}/paths_{VILLA}_0.npz"
            if pr.returncode or not os.path.exists(f): say(f"{label} | seed {seed} | FAILED, {time.time() - t0:.0f} s, card memory {peak[0]} MiB | " + " / ".join(open(out + ".log").read().strip().splitlines()[-3:])[-300:]); continue
            Z = np.load(f); want = Z["paths_wanted"]; got[seed] = f
            say(f"{label} | seed {seed} | paths wanted {int(want[:, 0].sum()):,} in {len(want)} calls, list full in {int((want[:, 0] >= want[:, 1]).sum())}, kept {len(Z['a']):,} | card memory {peak[0]} MiB | {time.time() - t0:.0f} s")
        for other in seeds[1:]:
            if 42 in got and other in got:
                (s3, m3, l3), (sa, ma, la) = two_traces(got[42], got[other])
                say(f"{label} | 42 against {other} | 300 paths a link: {s3:.2f} of points pass, middle {m3:.1f} dB, level {l3:.2f} dB | all paths: {sa:.2f} pass, {ma:.1f} dB, level {la:.2f} dB")
        for seed in got: shutil.rmtree(os.path.dirname(got[seed]))


# ---------------------------------------------------------------- strength: the reading that uses only how strong the echo is (changed question, 2026-12-23, after the wave failed the seed test twice)
CSET = dict(WOLF_RAYS="32000000", WOLF_SPEC_TABLE="268435456", WOLF_MAX_PATHS="9000000", WOLF_ANTS="1", WOLF_TOP="1000000")          # setting C of seedtest (12.3 GiB of card memory there)
SROWS = (2.3, 4.5); SPL = (1, 4)          # antenna row on a pole and on a mast; front middle and back middle
SIG1 = float(np.sqrt(1.380649e-23 * 290 * 10 ** .6 / ((120 / 2 / 32 / 13) * 1e-6 * 10 ** .6)))          # noise per tone at 1 microwatt, as in wolf_people_far.py (from sim/oneside.add_noise)
HEARD = 82.0          # summed echo at which today's rule finds half (sim/lab/wolf_far.py, noise only)


def levels(full):
    """[place 2, row 2, body point, tone]: power of the one-way field of antenna 1, weighted as in load()."""
    Z = np.load(full); I = Z["I"].astype(int); a, tau, fac, tones = Z["a"], Z["tau"].astype(np.complex128), Z["fac"], Z["tones"]; w = ((F - 2.4e9) / .2e9)[None]; npt = 2 * len(Z["P"])
    f0, f1 = fac[:, int(np.argmin(abs(tones - 2.4e9))), None], fac[:, int(np.argmin(abs(tones - 2.6e9))), None]
    G = np.zeros((2, 2, npt, len(F)), complex)
    for k in np.array_split(np.arange(len(a)), max(len(a) // 100000, 1)):
        np.add.at(G, (I[k, 0], I[k, 1] // 8, I[k, 2]), a[k, None] * np.exp(-2j * np.pi * tau[k, None] * (F - FC)[None]) * (f0[k] * (1 - w) + f1[k] * w) * (FC / F)[None])
    return np.abs(G) ** 2


def strengthpiece(fl, seed):
    """One process: one floor, one seed, two places, two antenna rows, one antenna."""
    global ROWS
    ROWS = SROWS; fl, seed = int(fl), int(seed); PP, stops = house(fl, seed); import sionna.rt, aim_rays, walk as K, wolf_far_aim, resource
    path = f"{WORK}/rw_{os.getpid()}.py"; open(path, "w").write(wolf_far_aim.patched(inspect.getsource(K.run_window))); exec(compile(open(path).read(), path, "exec"), K.__dict__); PP.fits = lambda *a: None
    PP.STOPS = [stops[p] for p in SPL]; PP.OUTDIR = f"{WORK}/strength/full_{fl}_{seed}"; os.environ["VILLA"] = f"{VILLA}_wfq{fl}{seed}"; PP.main(); os.remove(path)
    full = f"{PP.OUTDIR}/paths_{VILLA}_{fl}.npz" if os.path.exists(f"{PP.OUTDIR}/paths_{VILLA}_{fl}.npz") else f"{PP.OUTDIR}/smoke.npz"
    np.savez(f"{WORK}/strength/lev_{fl}_{seed}.npz", L=levels(full), P=np.load(full)["P"], main_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20); os.remove(full)


def strength_report(folder, fl, say):
    """Gate, then for each spot: summed echo over the line, for two units 8 minutes each at 25 mW."""
    A, B = (np.load(f"{folder}/lev_{fl}_{seed}.npz") for seed in (42, 43)); P = A["P"]; ns = len(P)
    two = lambda Z: (Z["L"] ** 2).sum(0)          # [row, point, tone]: there and back, both places added
    x, y = two(A), two(B); lx, ly = x.sum(-1), y.sum(-1); seen = (lx > 0) & (ly > 0); d = np.abs(10 * np.log10(lx[seen] / ly[seen])); share = float((d <= 3).sum() / max(((lx > 0) | (ly > 0)).sum(), 1)); ok = share >= .9
    say(f"floor {fl} GATE level within 3 dB between seeds 42 and 43: {share:.2f} of {int(((lx > 0) | (ly > 0)).sum())} body points and rows (need 0.90), middle {np.median(d) if len(d) else 0:.1f} dB, no path at all {int((~(lx > 0) & ~(ly > 0)).sum())}: {'PASS' if ok else 'STOP, quote nothing of this floor'}")
    s2 = (SIG1 * np.sqrt(2) * np.sqrt(1e-6 / .025) * np.sqrt(120 / (8 * 60))) ** 2          # 25 mW, 8 minutes at one place
    am2 = (10 ** (-14 / 20) * np.sqrt(4 * np.pi) * F / C0) ** 2
    change = lambda pp_mm: (4 * np.pi * pp_mm / 2 * 1e-3 / (C0 / 2.44e9)) ** 2 / 2          # share of the echo that changes, for breathing with this peak to peak depth
    def summed(row, point, dbsm, m):          # 16 antenna pairs and two rows (the second taken equal to the traced one), 4 = the look sum of people_v4 (2 / sqrt(n) squared times n)
        return (x[row, point] * am2).sum() * 10 ** (dbsm / 10) * 4 * m * 16 * 2 / s2
    CASES = (("person moving", 0, -11, 1.0), ("person only breathing", 0, -11, change(3.1)), ("lying person only breathing", 1, -11, change(9.0)), ("cat moving", 1, -15, 1.0), ("cat only breathing", 1, -15, change(2.0)))
    for r, row in enumerate(("2.3 m pole", "4.5 m mast")):
        for spot in range(ns):
            say(f"floor {fl} {row} spot {spot} at ({P[spot, 0]:.1f}, {P[spot, 1]:.1f}) dB over the line: " + ", ".join(f"{nm} {10 * np.log10(summed(r, spot + ns * low, db, m) / HEARD + 1e-30):.0f}" for nm, low, db, m in CASES))
        for nm, low, db, m in CASES:
            v = np.array([summed(r, spot + ns * low, db, m) for spot in range(ns)]); say(f"floor {fl} {row} HEARD {nm}: {np.mean(v >= HEARD):.2f} of {ns} spots, middle {10 * np.log10(np.median(v) / HEARD + 1e-30):.0f} dB over the line")
        q = [10 * np.log10(summed(r, sp, -11, 1.0) / summed(r, sp + ns, -15, 1.0)) for sp in range(ns) if summed(r, sp + ns, -15, 1.0) > 0 and summed(r, sp, -11, 1.0) > 0]
        say(f"floor {fl} {row} PERSON OVER CAT, both moving, same spot: middle {np.median(q):.1f} dB, 9 in 10 spots above {np.quantile(q, .1):.1f} dB (4 dB of it is the assumed body size)" if q else f"floor {fl} {row} PERSON OVER CAT: no spot with both")


def strength():
    d = f"{WORK}/strength"; os.makedirs(d, exist_ok=True); log = open(f"{WORK}/strength.txt", "w"); t0 = time.time()
    def say(x): print(x, flush=True); log.write(x + "\n"); log.flush()
    say("SIMULATED, G501 (a seen house), one house. Strength only: how strong each body point echoes, no wave compared between traces. 25 mW, two units 20 m outside the garden wall, front and back middle, 8 minutes each.")
    say("This is no detector: no walls echo, leak, clutter or false mark is in it, no place in the house is found, and it names nothing person or cat. 'Heard' = summed echo over the line 82 (noise only).")
    for fl in (0, 1):
        for seed in (42, 43):
            f = f"{d}/lev_{fl}_{seed}.npz"
            if not os.path.exists(f):
                r = subprocess.run([sys.executable, "-u", "-W", "ignore", __file__, "strengthpiece", str(fl), str(seed)], env=dict(os.environ, **CSET), stdout=open(f"{d}/log_{fl}_{seed}.txt", "w"), stderr=subprocess.STDOUT)
                if r.returncode or not os.path.exists(f): say(f"floor {fl} seed {seed} FAILED: " + open(f"{d}/log_{fl}_{seed}.txt").read().strip()[-300:]); continue
            say(f"floor {fl} seed {seed} traced, peak main memory {float(np.load(f)['main_gib']):.1f} GiB, {time.time() - t0:.0f} s")
        if all(os.path.exists(f"{d}/lev_{fl}_{s_}.npz") for s_ in (42, 43)): strength_report(d, fl, say)


def score(folder=WORK, dry=False, more=False, hook=None):
    import torch
    dev = "cuda" if torch.cuda.is_available() else "cpu"; T = lambda x, ty=torch.float32: torch.as_tensor(np.ascontiguousarray(x), dtype=ty, device=dev); Ft = T(F); kf = T(2 * np.pi * F / C0)
    B = np.array([np.cos(np.pi * q * (np.arange(n) + .5) / n) for q in range(1, NPAT + 1)]); B = T(B / np.linalg.norm(B, axis=1)[:, None], torch.complex64); wf = (Ft - 2.4e9) / .2e9
    def load(f, fl):
        """Per body point: field factor of every path [antenna 32, path, tone] and arrival direction [antenna, path, 3]."""
        Z = np.load(f); I = Z["I"].astype(int); P = Z["P"]; npt = 2 * len(P); key = I[:, 2] * 32 + I[:, 1]; cnt = np.bincount(key, minlength=npt * 32); M = max(int(cnt.max()), 1)
        o = np.argsort(key, kind="stable"); slot = np.arange(len(key)) - np.repeat(np.cumsum(cnt) - cnt, cnt); A = np.zeros((npt * 32, M, len(F)), np.complex64); U = np.zeros((npt * 32, M, 3), np.float32)
        a, tau, fac, u = Z["a"][o], Z["tau"][o].astype(np.complex128), Z["fac"][o], Z["u"][o].astype(np.float32); u /= np.maximum(np.linalg.norm(u, axis=1)[:, None], 1e-6); w = ((F - 2.4e9) / .2e9)[None]
        A[key[o], slot] = a[:, None] * np.exp(-2j * np.pi * tau[:, None] * (F - FC)[None]) * (fac[:, :1] * (1 - w) + fac[:, 1:] * w) * (FC / F)[None]; U[key[o], slot] = u
        return A.reshape(npt, 32, M, len(F)), U.reshape(npt, 32, M, 3), Z["ant"], P
    def echo(S, spot, b):
        """[pattern, row 4, pair 16, tone] of one body over 120 s."""
        A, U, ant, P = S; npt = len(P); c = ant[:, :2].mean(0) - P[spot]; c = c / np.linalg.norm(c); rng = np.random.default_rng([b["seed"], spot]); k = b["kind"]
        def slow():
            q = np.fft.rfftfreq(n, .25); x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * np.where(q > 0, 1 / np.maximum(q, .05), 0) * (q < .5), n); return x / x.std()
        fc = np.array([np.cos(b["face"]), np.sin(b["face"])]); sd = np.array([-fc[1], fc[0]]); face = np.r_[fc, 0.] if k in ("standing", "sitting", "child") else np.array([0, 0, 1.])
        wave = np.sin(2 * np.pi * b["hz"] * t * (1 + .03 * rng.standard_normal()) + rng.uniform(0, 6.28)) / 2e3; sw = (slow()[:, None] * b["rms"][0] * fc + slow()[:, None] * b["rms"][1] * sd) * 1e-3
        am = T(10 ** (-14 / 20) * np.sqrt(4 * np.pi) * F / C0 * 10 ** (b["db"] / 20) * 2 / np.sqrt(n), torch.complex64); tot = torch.zeros((4, 16, n, len(F)), dtype=torch.complex64, device=dev)
        for low, off, wgt, gain, mm in parts(b, c):
            pt = spot + npt // 2 * low; a = T(A[pt], torch.complex64); u = T(U[pt]); br = (.2 + .8 * torch.clamp(u @ T(face), min=0)) if k not in ("curtain", "fan") else torch.ones(u.shape[:2], device=dev)
            if "move" in b: move = b["move"](t)
            elif k == "curtain": move = .02 * np.sin(2 * np.pi * .25 * t + b["face"])[:, None] * np.r_[fc, 0]          # made up: 2 cm to and fro, 4 s
            elif k == "fan": ph = 2 * np.pi * (1100 / 60) * t + 2 * np.pi * gain / 3; move = .2 * np.c_[np.cos(ph) * sd[0], np.cos(ph) * sd[1], np.sin(ph)]          # made up: 3 blade points, 0.2 m, 1100 turns a minute
            else: move = np.c_[sw * gain, np.zeros(n)]
            d = u @ T(move).T + br[..., None] * T(wave * mm) + (u @ T(off))[..., None]
            for r in range(4):
                s = slice(8 * r, 8 * r + 8); ph = d[s][..., None] * kf; G = torch.einsum("apnf,apf->anf", torch.complex(torch.cos(ph), torch.sin(ph)), a[s])          # [antenna, look, tone]
                tot[r] += torch.stack([G[i] * G[j] for i in TX for j in RX]) * float(wgt ** .5)
        if "on" in b: tot = tot * T(b["on"])[None, None, :, None]
        return (B @ (tot * am).permute(2, 0, 1, 3).reshape(n, -1)).reshape(NPAT, 4, 16, len(F))
    S = {(fl, p, seed): load(f"{folder}/slim_f{fl}_p{p}_s{seed}.npz", fl) for fl, p, seed in PIECES if os.path.exists(f"{folder}/slim_f{fl}_p{p}_s{seed}.npz")}
    nspot = len(S[0, 0, 42][3]); places = sorted({p for fl, p, s in S if s == 42}); floors = sorted({fl for fl, p, s in S})
    # seed test
    left, lev = [], []
    for fl, p, seed in S:
        if seed != 43: continue
        for spot in range(nspot):
            b = body(np.random.default_rng(5), "standing"); x, y = echo(S[fl, p, 42], spot, b), echo(S[fl, p, 43], spot, b); ex = float((x.abs() ** 2).sum())
            if ex > 0: left.append(10 * np.log10(float(((x - y).abs() ** 2).sum()) / ex + 1e-20)); lev.append(abs(10 * np.log10(float((y.abs() ** 2).sum()) / ex + 1e-20)))
    good = float(np.mean(np.array(left) <= -15)) if left else 0.0; gate = good >= .9
    print(f"SEED test (seed 42 against 43, standing person, {len(left)} spot and place pairs): leftover at least 15 dB down in {good:.2f} of pairs (need 0.90), middle {np.median(left) if left else 0:.1f} dB, level differs {np.median(lev) if lev else 0:.2f} dB: {'PASS' if gate else 'STOP, quote nothing below'}")
    # maps
    def grid(fl, D):
        gx, gy = np.meshgrid(np.arange(.2, 15, .4), np.arange(.2, D, .4)); return np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, fl * F1 + 1.0)]
    D = float(max(max(S[fl, 0, 42][3][:, 1].max() for fl in floors) + .8, 11)); C = np.r_[grid(0, D), grid(1, D)]; nc = len(C) // 2; ct = T(C)
    steer = {}
    for p in places:
        ant = T(S[floors[0], p, 42][2]); r = torch.cdist(ct, ant) + .25; steer[p] = [torch.polar(torch.ones((16 * len(F), len(C)), device=dev), (torch.stack([r[:, i + 8 * q] + r[:, j + 8 * q] for i in TX for j in RX])[:, None, :] * kf[None, :, None]).reshape(16 * len(F), -1)) for q in range(4)]
    maps = lambda y, p: [y[:, q].reshape(NPAT, -1) @ steer[p][q] for q in range(4)]
    PAIR = {"2.3/2.8 m": (0, 1), "4.5/6.0 m": (2, 3)}; UNIT = {"one unit 2 min": ([p for p in places if p < 3], 2), "two opposite 8 min": (places, 8)}
    SIG1 = float(np.sqrt(1.380649e-23 * 290 * 10 ** .6 / ((120 / 2 / 32 / len(F)) * 1e-6 * 10 ** .6))); sig = lambda Tm: SIG1 * np.sqrt(2) * np.sqrt(1e-6 / .025) * np.sqrt(120 / (Tm * 60 / 3))
    gen = torch.Generator(dev).manual_seed(81); noise = lambda: torch.randn((NPAT, 4, 16, len(F)), dtype=torch.complex64, generator=gen, device=dev)
    energy = lambda c, rows: (c[rows[0]] + c[rows[1]]).abs().pow(2).sum(0) / (2 * 16 * len(F) * NPAT)
    tops = {(h, u): [] for h in PAIR for u in UNIT}
    for _ in range(20 if dry else 200):
        cn = {p: maps(noise(), p) for p in places}
        for h, rows in PAIR.items():
            for u, (use, Tm) in UNIT.items(): tops[h, u].append(float(sum(energy(cn[p], rows) for p in use).max() / len(use)))
    thr = {k: float(np.quantile(v, .99)) for k, v in tops.items()}
    # Gate 2, written 2026-12-23 11:10 before any such number: the detector never subtracts two traces, it asks found or not. Same answer with seed 42 and seed 43 (same body, same noise)
    # in at least 0.90 of pictures, AND of the pictures found with either seed at least 0.80 found with both. Standing and sitting, both antenna sets, both ways of using the units.
    if any(q[2] == 43 for q in S):
        same, either, both_ = [], 0, 0; pics = 1 if dry else 2
        for fl in floors:
            ps = [p for p in places if (fl, p, 43) in S]
            for spot in range(min(len(S[fl, ps[0], 42][3]), len(S[fl, ps[0], 43][3]))):
                xy = S[fl, ps[0], 42][3][spot]; near = torch.hypot(ct[:, 0] - float(xy[0]), ct[:, 1] - float(xy[1])) <= 1.5; near[(1 - fl) * nc:(2 - fl) * nc] = False
                for ki, kind in enumerate(("standing", "sitting")):
                    for draw in range(pics):
                        b = body(np.random.default_rng([93, fl, spot, ki, draw]), kind); cn = {p: maps(noise(), p) for p in ps}; cs = {seed: {p: maps(echo(S[fl, p, seed], spot, b), p) for p in ps} for seed in (42, 43)}
                        for h, rows in PAIR.items():
                            for u, (use, Tm) in UNIT.items():
                                use = [p for p in use if p in ps]; hit = [bool(float((sum(energy([cs[seed][p][q] / sig(Tm) + cn[p][q] for q in range(4)], rows) for p in use) / len(use))[near].max()) > thr[h, u]) for seed in (42, 43)]
                                same.append(hit[0] == hit[1]); either += any(hit); both_ += all(hit)
        a_, b_ = float(np.mean(same)), both_ / max(either, 1)
        print(f"GATE 2 (found or not, seed 42 against 43, {len(same)} pictures): same answer {a_:.2f} (need 0.90), found with both among found with either {b_:.2f} of {either} (need 0.80): {'PASS' if a_ >= .9 and b_ >= .8 else 'STOP'}")
    if hook: return hook(dict(locals()))
    def walls(fl, spot):
        P = S[fl, 0, 42][3]; q = P[spot]; a0 = S[fl, 1, 42][2][:, :2].mean(0) if (fl, 1, 42) in S else S[fl, 0, 42][2][:, :2].mean(0); k_ = 0
        for w in V_WALLS:
            k = 1 if w["axis"] == "x" else 0; d = q[k] - a0[k]
            if w["z"][0] < fl * F1 + 1 < w["z"][1] and abs(d) > 1e-9 and .01 < (w["at"] - a0[k]) / d < .999 and w["a"] <= a0[1 - k] + (w["at"] - a0[k]) / d * (q[1 - k] - a0[1 - k]) <= w["b"]: k_ += 1
        return max(k_ - 1, 0)
    res = []; t0 = time.time()
    for fl in floors:
        for spot in range(nspot):
            P = S[fl, 0, 42][3][spot]; dist = torch.hypot(ct[:, 0] - float(P[0]), ct[:, 1] - float(P[1])); near = (dist <= 1.5); near[(1 - fl) * nc:(2 - fl) * nc] = False
            for ki, kind in enumerate(MORE_KINDS if more else TYPES):
                for draw in range(1 if dry else (10 if kind == "cat_many" else int(os.environ.get("DRAWS", 2)))):
                    rng_ = np.random.default_rng([79 if more else 78, fl, spot, ki, draw]); b = more_body(kind, rng_, nspot) if more else body(rng_, kind); cs, cn = {}, {}; also = b.get("also", [])
                    far = ~near
                    for flip, sh, _ in also:          # a second real person is not a false mark
                        g = fl ^ flip; Q = S[g, 0, 42][3][(spot + sh) % nspot]; there = torch.hypot(ct[:, 0] - float(Q[0]), ct[:, 1] - float(Q[1])) <= 1.5; there[(1 - g) * nc:(2 - g) * nc] = False; far &= ~there
                    for p in places: y = echo(S[fl, p, 42], spot, b) + sum(echo(S[fl ^ flip, p, 42], (spot + sh) % nspot, b2) for flip, sh, b2 in also); cs[p] = maps(y, p); cn[p] = maps(noise(), p)
                    front = S[fl, min(1, places[-1]), 42][2][:, :2].mean(0) - P; side = abs(np.cos(b["face"] - np.arctan2(front[1], front[0]))) < .5
                    for h, rows in PAIR.items():
                        for u, (use, Tm) in UNIT.items():
                            m = sum(energy([cs[p][q] / sig(Tm) + cn[p][q] for q in range(4)], rows) for p in use) / len(use); hit = float(m[near].max()); other = float(m[far].max())
                            res.append((h, u, kind, fl, spot, walls(fl, spot), side, hit > thr[h, u], other > thr[h, u], float(m[fl * nc:(fl + 1) * nc].max()) >= float(m[(1 - fl) * nc:(2 - fl) * nc].max()), 10 * np.log10(hit / thr[h, u])))
            print(f"floor {fl} spot {spot} scored, {time.time() - t0:.0f} s", flush=True)
    if more:
        print(f"\nSIMULATED, {VILLA}, one house, 20 m, 2.4 GHz 25 mW, extra bodies on the stored paths. Motions and sizes of things are made up, as strong as an adult. two_apart and two_floors: share of the SITTER found while a standing person is there too.")
        for h in PAIR:
            for u in UNIT:
                R = [r for r in res if r[0] == h and r[1] == u]
                print(f"MORE   {h} | {u:18s} | " + " ".join(f"{k} {np.mean([r[7] for r in R if r[2] == k]):.2f}" for k in MORE_KINDS))
                print(f"GHOST  {h} | {u:18s} | pictures with a mark where nobody is: " + " ".join(f"{k} {np.mean([r[8] for r in R if r[2] == k]):.2f}" for k in ("standing", "sitting", "two_apart", "two_floors")))
        if not gate: print("SEED TEST FAILED: none of the lines above may be quoted")
        return
    share = lambda R, i: f"{np.mean([r[i] for r in R]):.2f}" if R else "none"
    print(f"\nSIMULATED, {VILLA}, one house, 20 m outside the garden wall, 2.4 GHz 25 mW, one body at a time, {nspot} spots a floor, threshold: 1 noise-only picture in 100 marks. Found = mark within 1.5 m on the right floor.")
    for h in PAIR:
        for u in UNIT:
            R = [r for r in res if r[0] == h and r[1] == u]; K = lambda k: [r for r in R if r[2] == k]; people = [r for r in R if r[2] in TYPES[:4]]
            print(f"FOUND  {h} | {u:18s} | " + " ".join(f"{k} {share(K(k), 7)}" for k in TYPES))
            print(f"FLOOR  {h} | {u:18s} | ground {share([r for r in people if r[3] == 0], 7)} upstairs {share([r for r in people if r[3] == 1], 7)} | found people with the right floor the stronger {share([r for r in people if r[7]], 9)}")
            print(f"WALLS  {h} | {u:18s} | people found by inner walls between: " + " ".join(f"{w}:{share([r for r in people if r[5] == w], 7)}({len([r for r in people if r[5] == w])})" for w in sorted({r[5] for r in people})))
            ad = [r[10] for r in R if r[2] in ("standing", "sitting", "lying") and r[7]]; cat = [r[10] for r in K("cat")]
            print(f"CAT    {h} | {u:18s} | strength line keeping 9 in 10 found adults passes {np.mean(np.array(cat) >= np.quantile(ad, .1)):.2f} of cats" if ad else f"CAT    {h} | {u:18s} | no adult found, no line")
            print(f"FALSE  {h} | {u:18s} | share of one-body pictures with a mark farther than 1.5 m: people {share(people, 8)} curtain {share(K('curtain'), 8)} fan {share(K('fan'), 8)}")
    R = [r for r in res if r[1] == "one unit 2 min" and r[2] in ("standing", "sitting")]
    print(f"SIDE   one unit, standing and sitting: side-on found {share([r for r in R if r[6]], 7)} ({len([r for r in R if r[6]])}), facing or back {share([r for r in R if not r[6]], 7)} ({len([r for r in R if not r[6]])})")
    if not gate: print("SEED TEST FAILED: none of the lines above may be quoted")


V_WALLS = []


def walls_of_house():
    """Walls for the WALLS line; reading the villa again costs nothing."""
    os.environ.update(VILLA=VILLA, HARD="1"); import villa as V; V_WALLS[:] = V.WALLS; return V


def dry():
    """Laptop: build the house for both floors, then the scoring on made-up straight paths for two places and two spots."""
    import tempfile
    w = tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp")); PP, stops = house(0); V = PP.V; V_WALLS[:] = V.WALLS
    import wolf_far_aim, walk as K
    src = wolf_far_aim.patched(inspect.getsource(K.run_window)); compile(src, "rw", "exec"); assert src.count("u, h = fast_sum.tone_sums(n, a[i, j, :, k], tau[i, j, k] + dtau[i, j, k], FREQS, FC); H[rows[u], cols[u]] = h") == 1
    spots = {}
    for fl in (0, 1):
        P = PP.few(PP.spots(fl)) if fl == 0 else None
        if P is None: PP.FL = 1; P = PP.few(PP.spots(1))
        spots[fl] = P; inner = [q for q in V.WALLS if q.get("grp") == "in" and q["z"][0] < fl * F1 + 1 < q["z"][1]]
        def apart(a, b): return any((lambda k, d: abs(d) > 1e-9 and 0 < (q["at"] - a[k]) / d < 1 and q["a"] <= a[1 - k] + (q["at"] - a[k]) / d * (b[1 - k] - a[1 - k]) <= q["b"])(1 if q["axis"] == "x" else 0, b[1 if q["axis"] == "x" else 0] - a[1 if q["axis"] == "x" else 0]) for q in inner)
        rooms = []
        for a in P:
            if all(apart(a, b) for b in rooms): rooms.append(a)
        print(f"floor {fl}: {len(P)} spots, at least {len(rooms)} parts of the floor separated by inner walls; stops {stops}; garden walls kept {[q['name'] for q in V.BEHIND if q['name'].startswith('plot_')]}")
    xml, objs = K.build("A_bnd"); print("house built:", len(objs), "objects")
    for seed in (42, 43):
        for fl in (0, 1):
            for p in (0, 1):
                side, q = stops[p]; P = spots[fl][:2]; A = np.concatenate([np.array(PP.ants(side, q, z + fl * F1)) for z in ROWS]); body_ = np.r_[np.c_[P, np.full(2, fl * F1 + 1.2)], np.c_[P, np.full(2, fl * F1 + .2)]]
                I, a, tau = [], [], []
                for r_ in range(4):
                    for j in (1, 5):
                        for bi in range(4): r = np.linalg.norm(A[8 * r_ + j] - body_[bi]); I.append((0, 8 * r_ + j, bi)); a.append(C0 / FC / (4 * np.pi * r) * 8 ** .5 * np.exp(-2j * np.pi * FC * r / C0)); tau.append(r / C0)
                m = len(I); full = f"{w}/full.npz"; np.savez(full, I=np.array(I), a=np.array(a), tau=np.array(tau), fac=np.ones((m, 17)), tones=np.linspace(1.6e9, 4.8e9, 17), verts=np.zeros((m, 8, 3)), n=np.zeros(m, int), ant=A[None], P=P); slim(full, f"{w}/slim_f{fl}_p{p}_s{seed}.npz", fl * F1)
    score(w, dry=True); score(w, dry=True, more=True); score(w, dry=True, hook=free_part)
    for fl, p, ground in [(0, 0, 1), (0, 1, 1), (1, 0, 1), (1, 1, 1), (0, 0, 0), (0, 1, 0)]:
        PP.FL = fl; side, q = stops[p]; Q = points(fl, PP) if ground else [("base", x, y, z) for z in (1.2, .2) for x, y in spots[0][:2]]
        A = np.concatenate([np.array(PP.ants(side, q, z + fl * F1)) for z in ROWS]); B3 = np.array([(x, y, z + fl * F1) for _, x, y, z in Q]); N = len(Q); I, a, tau = [], [], []
        for r_ in range(4):
            for j in (1, 5):
                for bi in range(N):
                    r = np.linalg.norm(A[8 * r_ + j] - B3[bi])
                    for half in (0, N): I.append((0, 8 * r_ + j, bi + half)); a.append(C0 / FC / (4 * np.pi * r) * 8 ** .5 * np.exp(-2j * np.pi * FC * r / C0)); tau.append(r / C0)
        m = len(I); full = f"{w}/full.npz"; np.savez(full, I=np.array(I), a=np.array(a), tau=np.array(tau), fac=np.ones((m, 17)), tones=np.linspace(1.6e9, 4.8e9, 17), verts=np.zeros((m, 8, 3)), n=np.zeros(m, int), ant=A[None], P=np.array([(x, y) for _, x, y, _ in Q]))
        out = f"{w}/slim2_f{fl}_p{p}{'' if ground else '_nog'}.npz"; slim_at(full, out, B3); np.save(out + ".groups.npy", np.array([g_ for g_, *_ in Q]))
    score(w, dry=True, hook=part2)
    fz = f"{w}/seed.npz"; np.savez(fz, I=np.array([(0, 1, b_) for b_ in (0, 0, 1, 1)]), a=np.array([1, .1, .5, .05], complex), tau=np.array([7e-8, 8e-8, 7.5e-8, 9e-8]), fac=np.ones((4, 17)), tones=np.linspace(1.6e9, 4.8e9, 17))
    assert two_traces(fz, fz)[0][0] == 1.0; print("seed comparison: same file against itself passes"); import shutil; shutil.rmtree(w)


def drystrength():
    """Laptop: made-up straight paths through levels() and the report. No house, no trace."""
    import tempfile, shutil
    w = tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp")); P = np.array([(2.0 + 1.5 * k, 3.0) for k in range(8)]); pts = np.r_[np.c_[P, np.full(8, 1.2)], np.c_[P, np.full(8, .2)]]
    for fl in (0, 1):
        for seed in (42, 43):
            I, a, tau = [], [], []
            for st, y in enumerate((-22.0, 34.0)):
                for r_, z in enumerate(SROWS):
                    for b_, q in enumerate(pts): r = np.linalg.norm(q - (7.5, y, z)); I.append((st, 8 * r_ + 1, b_)); a.append(C0 / FC / (4 * np.pi * r) * np.exp(-2j * np.pi * FC * r / C0)); tau.append(r / C0)
            np.savez(f"{w}/full.npz", I=np.array(I), a=np.array(a), tau=np.array(tau), fac=np.ones((len(I), 17)), tones=np.linspace(1.6e9, 4.8e9, 17), P=P); np.savez(f"{w}/lev_{fl}_{seed}.npz", L=levels(f"{w}/full.npz"), P=P, main_gib=0.0)
        strength_report(w, fl, lambda x: print(x) if ("GATE" in x or "HEARD" in x or "OVER" in x or "spot 0 " in x) else None)
    shutil.rmtree(w)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "trace": trace(*sys.argv[2:])
    elif mode == "run": run(sys.argv[2] if len(sys.argv) > 2 else 6)
    elif mode == "score": walls_of_house(); score()
    elif mode == "more": walls_of_house(); score(more=True)          # after run: extra bodies on the stored paths, no new trace
    elif mode == "free": walls_of_house(); score(hook=free_part)
    elif mode == "run2": run2(sys.argv[2] if len(sys.argv) > 2 else 6)
    elif mode == "trace2": trace2(*sys.argv[2:])
    elif mode == "score2": walls_of_house(); score(hook=part2)
    elif mode == "seedtest": os.makedirs(WORK, exist_ok=True); seedtest()
    elif mode == "seedpiece": seedpiece(*sys.argv[2:])
    elif mode == "strength": os.makedirs(WORK, exist_ok=True); strength()
    elif mode == "strengthpiece": strengthpiece(*sys.argv[2:])
    elif mode == "drystrength": drystrength()
    elif mode == "dry": dry()
