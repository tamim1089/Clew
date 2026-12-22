"""Wolf: people heard from 20 m outside the garden wall. Simulated (ray traced on the card), nothing measured.
Setup: G501 and G503, garden walls kept, neighbour houses and car removed; 12 standing places (3 a side, 16 m walk), 20 m outside the garden wall of that side; antenna rows 2.8 and 6.0 m; 13 tones 2.400 to 2.4835 GHz; people standing, sitting, lying; one cat.
Modes:  trace | convtrace | converge   card (folders and switches: wolf_people_far.sh)
        score <folder with slim_*.npz> <out.jsonl>     laptop, numpy: echoes over 120 s a place are computed from the kept paths, noise for 1 microwatt, 25 mW, 1 W added; resumable, run again until it prints DONE
        table <out.jsonl>        dry <frozen tree> <work folder>      laptop: same code on made-up straight paths
Echo: the motion of people_v4_run.SimM.echo (sway, breathing, parts), exact phase per path per look. Left out: shading of one body by another, shake of the unit, clutter from things that move, radio interference. Walls are traced at 3.2 GHz (lower loss at 2.4 GHz is not used).
PREDICTION (written 2026-12-22 23:02, before any run), found share at 25 mW, 2 minutes a place, two opposite sides:
  6 m: standing 0.7, sitting 0.25, lying 0.15.   2.8 m: standing 0.2, sitting 0.05, lying 0.03.   1 microwatt: under 0.1 for all.   Neighbouring sides: within 0.1 of opposite.
  false marks: 1 a house run at 25 mW and 6 m.
KILL: standing found under 0.3 at 25 mW and 6 m -> far people detection is not shown with this radio. Over 1.5 false marks a run -> the marks cannot be shown as people.
The converge test must pass (below) or no number from these paths may be quoted."""
import os, sys, json, glob, numpy as np
C0, FC, RATE, FMAX, T = 299792458.0, 3.2e9, 4.0, 0.4, 120.0; n = int(T * RATE); t = np.arange(n) / RATE
F = np.linspace(2.400e9, 2.4835e9, 13); SIDES = ("front", "back", "west", "east"); VILLAS = ("G501", "G503"); ROWS = (2.8, 6.0); ANT = np.linspace(-.7, .7, 8); TX, RX = [0, 2, 5, 7], [1, 3, 4, 6]
SWAY = [(3.56, 1.45), (2.33, .74), (2.43, .74), (6.4, 2.55), (3.01, 5.25), (2.89, 1.64), (2.83, 1.54), (9.13, 3.22), (4.67, 2.82), (3.62, .88), (4.16, 3.07), (1.58, 2.07)]          # first 12 of the 48 in people_v4_run.SWAY
POSTS = ("standing", "sitting", "lying")
def patterns():
    K = int(np.ceil(2 * FMAX * T)); B = np.array([np.cos(np.pi * k * (np.arange(n) + .5) / n) for k in range(1, K + 1)]); return (B / np.linalg.norm(B, axis=1)[:, None]).astype(np.float32)
# ---------------------------------------------------------------- card
def setup():
    import people_v4_paths as PP
    V, PA = PP.V, PP.PA; V.DISTS = {s: 20.0 + V.GAPS[s] for s in SIDES}; V.BEHIND[:] = [w for w in V.BEHIND if w["name"].startswith("plot_")]; V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] != "car"]; PA.ZA = ROWS
    PP.STOPS = [(s, float((15.0 if s in ("front", "back") else PP.D) / 2 + o)) for s in SIDES for o in (-8, 0, 8)]
    print("garden walls kept:", [w["name"] for w in V.BEHIND], "| unit distance from the house", V.DISTS, "| rows", ROWS, flush=True); return PP
def slim(full, out):
    """Keeps what the echo needs: stop, antenna, body, field, delay, edge factor at 2.4 and 2.6 GHz, arrival direction. All 8 antennas of a row (mirror point rule of people_v4.Field.fill)."""
    Z = np.load(full); I, a, tau, v, nn = Z["I"].astype(int), Z["a"], Z["tau"], Z["verts"], Z["n"]; A = Z["ant"]; P = Z["P"]; body = np.r_[np.c_[P, np.full(len(P), 1.2)], np.c_[P, np.full(len(P), .2)]]
    tones = Z["tones"]; fac = Z["fac"][:, [int(np.argmin(abs(tones - 2.4e9))), int(np.argmin(abs(tones - 2.6e9)))]]
    have = sorted(set((I[:, 1] % 8).tolist())); got = []
    for j in range(8):
        near = min(have, key=lambda q: abs(q - j)); k = np.flatnonzero(I[:, 1] % 8 == near); J = I[k].copy(); J[:, 1] += j - near; p, p2 = A[I[k, 0], I[k, 1]], A[J[:, 0], J[:, 1]]
        last = np.where((nn[k] > 0)[:, None], v[k, 0], body[I[k, 2]]); u = last - p; u /= np.linalg.norm(u, axis=1)[:, None]; R = tau[k].real * C0; d = np.linalg.norm(p + R[:, None] * u - p2, axis=1) - R          # first leg from the antenna, as Field.fill
        end = np.where((nn[k] > 0)[:, None], v[k, np.maximum(nn[k] - 1, 0)], p2) - body[I[k, 2]]; end /= np.linalg.norm(end, axis=1)[:, None]
        got.append((J, a[k] * np.exp(-2j * np.pi * FC * d / C0) * R / (R + d), tau[k] + d / C0, fac[k], end))
    J, a, tau, fac, u = (np.concatenate([g[q] for g in got]) for q in range(5))
    np.savez_compressed(out, I=J.astype(np.int16), a=a.astype(np.complex64), tau=tau.astype(np.complex64), fac=fac.astype(np.complex64), u=u.astype(np.float16), ant=A, P=P, stops=Z["stops"], switches=str(Z["switches"]))
    print(out, len(J), "paths", round(os.path.getsize(out) / 1e6, 1), "MB", flush=True)
def trace(work):
    PP = setup(); PP.OUTDIR = f"{work}/full"; PP.main(); v = os.environ["VILLA"].split("_")[0]; slim(f"{work}/full/paths_{v}_0.npz", f"{work}/slim_{v}.npz")
CONV = (("4M", 4000000, 42), ("8M", 8000000, 42), ("8Mb", 8000000, 43))          # name, rays, seed of the rays
def convtrace(work, tag):
    """One ray setting at the front and back middle place. Own process each: the tracer's hook can be set only once."""
    PP = setup(); PP.STOPS = [PP.STOPS[1], PP.STOPS[4]]; _, PP.RAYS, PP.W.SEED = next(c for c in CONV if c[0] == tag); PP.OUTDIR = f"{work}/conv_{tag}"; PP.main(); slim_of(PP.OUTDIR, work, tag)
def converge(work):
    """Is the number of rays enough? The echo of a sitting person at each of the 8 spots, at 4 million rays, 8 million, and 8 million with other random rays.
    PASS: 4 against 8 million and seed against seed both differ by under 1 dB in the middle and under 3 dB in 9 of 10, and 9 in 10 spots have a path. Below 8 million nothing larger can be asked of the shared card."""
    v = os.environ["VILLA"]; E = {}
    for tag, _, _ in CONV:
        S = load(f"{work}/conv_slim_{tag}.npz"); E[tag] = np.array([np.sum(np.abs(echo(S, st, b, body(np.random.default_rng(5), "sitting", -11.0), patterns())) ** 2) for st in range(2) for b in range(len(S["P"]))])
    txt = []; ok = True
    for x, y in (("4M", "8M"), ("8M", "8Mb")):
        seen = (E[x] > 0) & (E[y] > 0); d = np.abs(10 * np.log10(E[x][seen] / E[y][seen])); m, q = (float(np.median(d)), float(np.quantile(d, .9))) if seen.any() else (99, 99); ok &= m < 1 and q < 3 and seen.mean() > .9
        txt.append(f"{x} against {y}: sitting echo differs {m:.2f} dB in the middle, {q:.2f} dB for 9 in 10; {int((~seen).sum())} of {len(seen)} place and spot pairs have no path")
    txt.append("PASS" if ok else "NOT CONVERGED: quote no number from these paths"); open(f"{work}/converge_{v}.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt), flush=True)
def slim_of(d, work, tag):
    full = [f for f in glob.glob(f"{d}/*.npz") if ".tmp" not in f]; assert len(full) == 1, full; out = f"{work}/conv_slim_{tag}.npz"; slim(full[0], out); return out
# ---------------------------------------------------------------- echo (laptop and card)
def load(f):
    Z = np.load(f); S = {k: Z[k] for k in ("I", "a", "tau", "fac", "u", "ant", "P", "stops")}; key = (S["I"][:, 0].astype(int) * 2 * len(S["P"]) + S["I"][:, 2]) * 16 + S["I"][:, 1]; o = np.argsort(key, kind="stable")
    for k in ("I", "a", "tau", "fac", "u"): S[k] = S[k][o]
    S["key"] = key[o]; return S
def slow(rng, B):
    q = np.fft.rfftfreq(n, 1 / RATE); x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * np.where(q > 0, 1 / np.maximum(q, .05), 0) * (q < .5), n); return x / x.std()
def body(rng, post, db=None):
    b = dict(post=post, face=rng.uniform(0, 2 * np.pi), hz=rng.uniform(.2, .33), db=float(np.clip(rng.normal(-11, 3), -17, -6)) if db is None else db, lat=rng.uniform(-.1, .1, 3), chest=float(np.clip(rng.normal(3.1, 1.1), .8, 6)), belly=float(np.clip(rng.normal(9, 2.5), 3, 15)), seed=int(rng.integers(2 ** 31)))
    b["rms"] = SWAY[int(rng.integers(len(SWAY)))] if post == "standing" else tuple(np.array([.7, .6]) * np.exp(.42 * rng.standard_normal())) if post == "sitting" else (0, 0)
    if post == "cat": b.update(db=float(rng.normal(-15, 2)), chest=float(rng.uniform(1, 3)), hz=rng.uniform(.15, .6), rms=(0, 0))
    return b
def echo(S, st, spot, b, B):
    """[pattern, row, pair of 16, tone]: one body at one place, over 120 s."""
    np_ = len(S["P"]); po = b["post"]; rng = np.random.default_rng([b["seed"], st, spot]); A = S["ant"][st]; c = A[:, :2].mean(0) - S["P"][spot]; c = c / np.linalg.norm(c); e = np.array([-c[1], c[0]])
    fc = np.array([np.cos(b["face"]), np.sin(b["face"])]); sd = np.array([-fc[1], fc[0]]); face = np.r_[fc, 0.] if po in ("standing", "sitting") else np.array([0, 0, 1.])
    wave = np.sin(2 * np.pi * b["hz"] * t * (1 + .03 * rng.standard_normal()) + rng.uniform(0, 6.28)) / 2 * 1e-3; sw = (slow(rng, B)[:, None] * b["rms"][0] * fc + slow(rng, B)[:, None] * b["rms"][1] * sd) * 1e-3; l = b["lat"]
    if po == "lying": base, parts = np_, [(np.r_[fc * .15, .35], .3, 0., b["chest"]), (np.r_[-fc * .15, .35], .3, 0., b["belly"]), (np.r_[-fc * .6, .35], .3, 0., 0.), (np.r_[fc * .5, .35], .1, 0., 0.)]
    elif po == "cat": base, parts = np_, [(np.r_[c * .05 + e * .1, 0], .5, 0., b["chest"]), (np.r_[c * .05 - e * .1, 0], .5, 0., b["chest"])]
    else:
        g, z = ((1.2, .7, 1.6), (0, -.5, .4)) if po == "standing" else ((.95, .1, 1.3), (-.4, -.75, 0))
        base, parts = 0, [(np.r_[c * r + e * l[j], z[j]], w, g[j] / .95, b["chest"] if j == 0 else 0.) for j, (r, w) in enumerate(((.13, .6), (.08, .3), (.08, .1)))]
    k0 = (st * 2 * np_ + base + spot) * 16; sl = slice(*np.searchsorted(S["key"], [k0, k0 + 16])); ant = S["I"][sl, 1].astype(int); u = S["u"][sl].astype(np.float32); u = u / np.linalg.norm(u, axis=1)[:, None]
    wf = (F - 2.4e9) / .2e9; a = (S["a"][sl][:, None] * np.exp(-2j * np.pi * S["tau"][sl][:, None].astype(np.complex128) * (F - FC)) * (S["fac"][sl][:, :1] * (1 - wf) + S["fac"][sl][:, 1:] * wf) * (FC / F)).astype(np.complex64)
    br = (.2 + .8 * np.maximum(u @ face.astype(np.float32), 0)); tot = np.zeros((n, 2, 16, len(F)), np.complex64); k_ = (2 * np.pi * F / C0).astype(np.float32); seen = np.unique(ant)
    for off, w, gain, mm in parts:
        if not gain and not mm: continue
        q = (wave * mm).astype(np.float32); move = (sw * gain).astype(np.float32); d = u[:, :2] @ move.T + br[:, None] * q[None]          # [path, look], metres of one-way shortening
        d = d + (u @ off.astype(np.float32))[:, None]
        G = np.zeros((16, n, len(F)), np.complex64)
        for j in seen:
            m = ant == j; ph = d[m].T[:, :, None] * k_; G[j] = np.einsum("tpf,pf->tf", np.cos(ph) + 1j * np.sin(ph), a[m], optimize=True)
        for r in (0, 1):
            for p, (i, j) in enumerate((i, j) for i in TX for j in RX): tot[:, r, p] += G[i + 8 * r] * G[j + 8 * r] * np.float32(w ** .5)
    am = (10 ** (-14 / 20) * np.sqrt(4 * np.pi) * F / C0 * 10 ** (b["db"] / 20) * 2 / np.sqrt(n)).astype(np.float32)
    return (B @ tot.reshape(n, -1)).reshape(len(B), 2, 16, len(F)) * am
# ---------------------------------------------------------------- score (laptop)
POWER = {"1 microwatt": 1e-6, "25 mW": .025, "1 W": 1.0}; CONF = {"two opposite": (0, 1), "two neighbouring": (0, 2), "all four": (0, 1, 2, 3)}; HEIGHT = {"2.8 m": (0,), "6 m": (1,), "both": (0, 1)}
SIG1 = float(np.sqrt(1.380649e-23 * 290 * 10 ** .6 / ((T / 2 / 32 / len(F)) * 1e-6 * 10 ** .6)))          # noise per tone at 1 microwatt, sim/oneside.add_noise
def draw(S, v, k, people):
    rng = np.random.default_rng([78, int(v[1:]), 0, k]); real = []
    for i in rng.permutation(len(S["P"])):
        if all(np.hypot(*(S["P"][i] - S["P"][j])) > 1.5 for j in real): real.append(int(i))
    if not people: return []
    return [(body(rng, POSTS[(k + j) % 3]), p) for j, p in enumerate(real[:3])] + [(body(rng, "cat"), p) for p in real[3:4]]
MINUTES = (2, 8); UNITS = {"front": (0,), "back": (1,), "west": (2,), "east": (3,), "opposite": (0, 1), "neighbouring": (0, 2)}
def peaks(e, cells, thr):
    marks = []; left = e.copy()
    while len(marks) < 6 and left.max() > thr:
        i = int(left.argmax()); marks.append([round(float(cells[i, 0]), 1), round(float(cells[i, 1]), 1)]); left[np.hypot(*(cells[:, :2] - cells[i, :2]).T) < 1.5] = 0
    return marks
def noise_of(seed, shape):
    r = np.random.default_rng(seed); return ((r.standard_normal(shape) + 1j * r.standard_normal(shape)) / np.sqrt(2)).astype(np.complex64)
def score(folder, out, draws=12):
    """Signal and noise per place; the map is the mean over the places of |echo + noise|^2 / noise. Threshold and false alarms from noise alone (pool of 40 maps a place: 20 to set, 20 to test)."""
    B = patterns(); done = {(r["villa"], r["draw"]) for r in map(json.loads, open(out))} if os.path.exists(out) else set(); shape = (len(B), 2, 16, len(F))
    for v in VILLAS:
        f = f"{folder}/slim_{v}.npz"
        if not os.path.exists(f): print("missing", f); continue
        S = load(f); D = float(max(S["P"][:, 1].max() + .8, 11)); gx, gy = np.meshgrid(np.arange(.2, 15, .4), np.arange(.2, D, .4)); cells = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)]; N = len(S["ant"])
        def mapper(st):
            r = np.linalg.norm(cells[:, None] - S["ant"][st][None], axis=2) + .25; R = np.array([[r[:, i + 8 * q] + r[:, j + 8 * q] for i in TX for j in RX] for q in (0, 1)])          # [row, pair, cell]
            A = [np.exp(2j * np.pi / C0 * F[None, :, None] * R[q][:, None, :]).astype(np.complex64).reshape(16 * len(F), -1) for q in (0, 1)]
            return lambda y: [y[:, q].reshape(len(B), -1) @ A[q] for q in (0, 1)]
        energy = lambda c, rows: (np.abs(sum(c[q] for q in rows)) ** 2).sum(0) / (len(rows) * 16 * len(F) * len(B))
        pool_file = f"{out}.pool_{v}.npz"
        if os.path.exists(pool_file): pool = np.load(pool_file)["pool"]
        else:
            pool = np.zeros((N, 40, len(HEIGHT), len(cells)), np.float32)
            for st in range(N):
                m = mapper(st)
                for i in range(40):
                    c = m(noise_of([80, int(v[1:]), st, i], shape))
                    for h, rows in enumerate(HEIGHT.values()): pool[st, i, h] = energy(c, rows)
            np.savez(pool_file, pool=pool); print(v, "noise pool made", flush=True)
        places = {u: [st for st in range(N) if int(S["stops"][st][0]) in sides] for u, sides in UNITS.items()}; thr, alarm = {}, {}
        for h, name in enumerate(HEIGHT):
            for u, use in places.items():
                r = np.random.default_rng(81); top = lambda first: np.array([np.mean([pool[st, first + r.integers(20), h] for st in use], 0).max() for _ in range(400)])
                thr[name, u] = float(np.quantile(top(0), .99)); alarm[f"{name}|{u}"] = float((top(20) > thr[name, u]).mean())
        maps_of = [None] * N
        for k in range(draws):
            if (v, k) in done: continue
            bod = draw(S, v, k, True); maps = {(P, T_, h): np.zeros((N, len(cells)), np.float32) for P in POWER for T_ in MINUTES for h in HEIGHT}
            for st in range(N):
                y = sum((echo(S, st, p, b, B) for b, p in bod), np.zeros(shape, np.complex64)); maps_of[st] = maps_of[st] or mapper(st); cy, cn = maps_of[st](y), maps_of[st](noise_of([79, int(v[1:]), k, st], shape))
                for P, W_ in POWER.items():
                    for T_ in MINUTES:
                        s = np.float32(SIG1 * np.sqrt(2) * np.sqrt(1e-6 / W_) * np.sqrt(T / (T_ * 60 / 3))); c = [cy[q] / s + cn[q] for q in (0, 1)]          # a unit's minutes shared by its 3 places
                        for h, rows in HEIGHT.items(): maps[P, T_, h][st] = energy(c, rows)
            res = {f"{P}|{T_} min|{h}|{u}": peaks(m[use].mean(0), cells, thr[h, u]) for (P, T_, h), m in maps.items() for u, use in places.items()}
            open(out, "a").write(json.dumps(dict(villa=v, draw=k, status="simulated", people=[[b["post"], round(float(S["P"][p][0]), 2), round(float(S["P"][p][1]), 2)] for b, p in bod], alarm=alarm, res=res)) + "\n"); print(v, k, flush=True)
    print("DONE")
def table(out):
    R = [json.loads(l) for l in open(out)]
    print(f"SIMULATED, {len(R)} house runs, 3 places a side, found = mark within 1.5 m, threshold: 1 noise-only run in 100 marks. Empty-run share is noise only (no clutter, no shake).\n| power | minutes a unit | height | units | standing | sitting | lying | cat marked | false marks a run | empty runs with a mark |\n|---|---|---|---|---|---|---|---|---|---|")
    for P in POWER:
        for T_ in MINUTES:
            for h in HEIGHT:
                for name, us in (("one (mean of 4 sides)", ("front", "back", "west", "east")), ("two opposite", ("opposite",)), ("two neighbouring", ("neighbouring",))):
                    got = {p: [] for p in (*POSTS, "cat")}; false = []
                    for r in R:
                        for u in us:
                            marks = r["res"][f"{P}|{T_} min|{h}|{u}"]; used = set()
                            for post, x, y in r["people"]:
                                near = sorted((np.hypot(m[0] - x, m[1] - y), i) for i, m in enumerate(marks) if i not in used and np.hypot(m[0] - x, m[1] - y) <= 1.5); got[post].append(bool(near)); used |= {near[0][1]} if near else set()
                            false.append(len(marks) - len(used))
                    empty = np.mean([r["alarm"][f"{h}|{u}"] for r in R for u in us])
                    print(f"| {P} | {T_} | {h} | {name} | " + " | ".join(f"{np.mean(got[p]):.2f}" for p in got) + f" | {np.mean(false):.2f} | {empty:.3f} |")
    print("cat marked: a mark on the cat; it is not counted again under false marks. A person is matched before the cat.")
# ---------------------------------------------------------------- laptop check
def dry(tree, work):
    """Setup rules against the frozen villas, then made-up straight paths through slim, echo, score and table."""
    sys.path[:0] = [f"{tree}/sim", f"{tree}/sim/lab"]; import importlib
    src = open(f"{tree}/sim/lab/people_v4_paths.py").read()
    for old in ("for st, (side, q) in enumerate(stops):", "an = [(*p, \"p\") for p in ants(side, q, z + FL * F1)]", "def ants(side, q, z):", "d = V.DISTS[side]", "stops = [STOPS[k]", "for r, z in enumerate(PA.ZA):"): assert old in src, old
    for v in VILLAS:
        os.environ.update(VILLA=v, HARD="1", NOPEOPLE="1"); import villa as V; importlib.reload(V)
        print(v, "walls kept", [w["name"] for w in V.BEHIND if w["name"].startswith("plot_")], "removed", len([w for w in V.BEHIND if not w["name"].startswith("plot_")]), "| distances", {s: 20 + V.GAPS[s] for s in SIDES})
        D = float(next(w["at"] for w in V.WALLS if w["name"] == "back")); P = np.array([(2 + 3.6 * i, 2 + (D - 4) * j) for j in (0, 1) for i in range(4)]); body_ = np.r_[np.c_[P, np.full(8, 1.2)], np.c_[P, np.full(8, .2)]]
        A, stops = [], []
        for si, s in enumerate(SIDES):
            d = 20 + V.GAPS[s]
            for o in (-8, 0, 8):
                q = (15 if si < 2 else D) / 2 + o; A.append([dict(front=(q + a, -d, z), back=(q + a, D + d, z), west=(-d, q + a, z), east=(15 + d, q + a, z))[s] for z in ROWS for a in ANT]); stops.append((si, q))
        A = np.array(A); I, a, tau, vert, nn = [], [], [], [], []
        for st in range(12):
            for j in (1, 5, 9, 13):
                for b in range(16):
                    r = np.linalg.norm(A[st, j] - body_[b]); I.append((st, j, b)); a.append(C0 / FC / (4 * np.pi * r) * 8 ** .5 * np.exp(-2j * np.pi * FC * r / C0) * .05); tau.append(r / C0)
        m = len(I); full = f"{work}/fake_{v}.npz"; np.savez(full, I=np.array(I), a=np.array(a), tau=np.array(tau), fac=np.ones((m, 17)), tones=np.linspace(1.6e9, 4.8e9, 17), verts=np.zeros((m, 8, 3)), n=np.zeros(m, int), ant=A, P=P, stops=np.array(stops), switches="made up")
        slim(full, f"{work}/slim_{v}.npz"); os.remove(full)
    out = f"{work}/dry.jsonl"; os.path.exists(out) and os.remove(out); score(work, out, draws=int(os.environ.get("DRAWS", 1))); table(out)
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode in ("trace", "converge", "convtrace"): dict(trace=trace, converge=converge, convtrace=convtrace)[mode](*sys.argv[2:])
    elif mode == "score": score(sys.argv[2], sys.argv[3])
    elif mode == "table": table(sys.argv[2])
    elif mode == "dry": dry(os.path.abspath(sys.argv[2]), sys.argv[3])
