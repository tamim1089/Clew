"""Which paths differ between two traces of the far pole window? G502 west from 22.49 m, pole rows, the window of badger_far_check.py
(6.7 m along, inner walls behind). Simulated.
Runs, one batch: seed 42, seed 43, seed 42 with 16e6 rays (no aiming), then seed 42 and seed 43 with AIM=0.9 (sim/aim_rays.py).
Every valid path is kept (kind of each interaction, surface, point, strength, delay) and the runs are compared as sets of paths.
A path is the same path when sender, receiver, kinds and points (to 1 cm) agree.
Card: python3 -u sim/lab/badger_far_paths.py        -> the log, and /content/neon_out/badger_far_paths.npz
Laptop: python badger_far_paths.py read <npz>  (the same tables from the saved file)   |   python badger_far_paths.py dry
"""
import os, sys, time, runpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
C0, FC = 299792458.0, 3.2e9
RUNS = [("42", 42, 8_000_000, ""), ("43", 43, 8_000_000, ""), ("42 x2rays", 42, 16_000_000, ""), ("aim 42", 42, 8_000_000, "0.9"), ("aim 43", 43, 8_000_000, "0.9")]
WRAP = 18.737                                   # metres of depth after which the range profile repeats (8 MHz tones)
SHORT = {1: "R", 2: "S", 4: "T", 8: "D"}        # Sionna interaction codes: mirror, scatter, through, edge
OUT = "/content/neon_out/badger_far_paths.npz"


class Done(Exception):
    pass


def depth_of(q, run):
    """metres behind the face for each path of a run: (path length - the face's path) / 2, wrapped"""
    tx, rx = q["tx"][run["tx"]], q["rx"][run["rx"]]
    d0 = np.sqrt((2 * q["dist"]) ** 2 + (rx[:, 1] - tx[:, 1]) ** 2 + (rx[:, 2] - tx[:, 2]) ** 2)
    return ((C0 * run["tau"] - d0) / 2 + .3) % WRAP - .3


def keys(run):
    v = np.round(np.nan_to_num(run["v"]) * 100).astype(np.int64)
    return [(int(t), int(r), k.tobytes(), p.tobytes()) for t, r, k, p in zip(run["tx"], run["rx"], run["k"], v)]


def kind_of(q, run, i):
    names = q["names"]
    return " ".join(SHORT.get(int(k), "?") + ":" + str(names[o]) for k, o in zip(run["k"][i], run["o"][i]) if k)


def band(q, run, pick, z, f, zlo, zhi):
    """power of the picked paths' sum in depth zlo..zhi, mean over pairs: each pair's H from its paths, Blackman-Harris range profile"""
    from scipy.signal.windows import blackmanharris
    w = blackmanharris(len(f)); w = w / w.mean(); npair = len(q["tx"]) * len(q["rx"]); grid = np.arange(zlo, zhi, .02)
    pair = run["tx"] * len(q["rx"]) + run["rx"]; tx, rx = q["tx"][run["tx"]], q["rx"][run["rx"]]
    d0 = np.sqrt((2 * q["dist"]) ** 2 + (rx[:, 1] - tx[:, 1]) ** 2 + (rx[:, 2] - tx[:, 2]) ** 2)
    idx = np.flatnonzero(pick)
    if not len(idx):
        return np.zeros(len(grid))
    H = np.zeros((npair, len(f)), complex)
    for s in range(0, len(idx), 2000):
        j = idx[s:s + 2000]; np.add.at(H, pair[j], run["a"][j, None] * np.exp(-2j * np.pi * (f[None] - FC) * run["tau"][j, None]))
    first = np.zeros(npair); first[pair] = d0
    used = np.unique(run["tx"] * len(q["rx"]) + run["rx"]); n = 8192; dL = C0 / (n * (f[1] - f[0]))
    P = np.abs(np.fft.ifft(H[used] * w, n=n, axis=1)) ** 2
    i = ((first[used, None] + 2 * grid[None]) / dL) % n; i0 = i.astype(int) % n; a = i - np.floor(i)
    return ((1 - a) * np.take_along_axis(P, i0, 1) + a * np.take_along_axis(P, (i0 + 1) % n, 1)).mean(0)


def say(x=""):
    print(x, flush=True)


def tables(q):
    f = q["freqs"]; runs = q["runs"]; names = list(runs)
    z = {n: depth_of(q, runs[n]) for n in names}; K = {n: keys(runs[n]) for n in names}
    ref_run = names[0]; inner = (z[ref_run] > .6) & (z[ref_run] < 14.4)
    Pref = band(q, runs[ref_run], inner, z[ref_run], f, .6, 14.4); ref = Pref.max(); zref = np.arange(.6, 14.4, .02)[Pref.argmax()]
    say(f"loudest inner echo of run {ref_run}: {zref:.2f} m depth; all levels below are dB against it")
    say("run            paths    same path twice   paths with an edge")
    for n in names:
        say(f"{n:10s} {len(K[n]):9,d} {len(K[n]) - len(set(K[n])):12,d} {int((runs[n]['k'] == 8).any(1).sum()):16,d}")
    bins = [(.6, 4), (4, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 12), (12, 14.4)]
    for A, Bn in (("43", "42"), ("42 x2rays", "42"), ("aim 43", "aim 42"), ("aim 42", "42")):
        if A not in runs or Bn not in runs:
            continue
        sa, sb = set(K[A]), set(K[Bn]); ua = np.array([k not in sb for k in K[A]]); ub = np.array([k not in sa for k in K[Bn]])
        say(f"\n=== {A} against {Bn}: {ua.sum():,} paths only in {A}, {ub.sum():,} only in {Bn}, {len(sa & sb):,} in both")
        say("depth m      " + " ".join(f"{lo:g}-{hi:g}".rjust(8) for lo, hi in bins))
        for label, run, pick, zz in ((f"only {A}", runs[A], ua, z[A]), (f"only {Bn}", runs[Bn], ub, z[Bn]), (f"all of {Bn}", runs[Bn], np.ones(len(K[Bn]), bool), z[Bn])):
            v = [10 * np.log10(band(q, run, pick & (zz > lo - .4) & (zz < hi + .4), zz, f, lo, hi).max() / ref + 1e-30) for lo, hi in bins]
            say(f"{label[:13]:13s}" + " ".join(f"{x:8.0f}" for x in v))
        for lo, hi in ((6, 7), (8, 10), (12, 14.4)):
            rows = {}
            for run, pick, zz, sign in ((runs[A], ua, z[A], A), (runs[Bn], ub, z[Bn], Bn)):
                for i in np.flatnonzero(pick & (zz >= lo) & (zz < hi)):
                    k = kind_of(q, run, i); r = rows.setdefault(k, dict(n=0, p=0., best=0., zz=[], v=None, per={}))
                    mag = abs(run["a"][i]) ** 2; r["n"] += 1; r["p"] += mag; r["zz"].append(zz[i]); r["per"][sign] = r["per"].get(sign, 0) + 1
                    if mag > r["best"]:
                        r["best"] = mag; r["v"] = run["v"][i][run["k"][i] > 0]
            strongest = max(np.abs(runs[n]["a"][(z[n] > .6) & (z[n] < 14.4)]).max() ** 2 for n in names)
            total = sum(r["p"] for r in rows.values())
            say(f"\n depth {lo}-{hi} m: {sum(r['n'] for r in rows.values()):,} unshared paths of {len(rows):,} kinds; the 6 strongest kinds hold "
                f"{sum(sorted((r['p'] for r in rows.values()), reverse=True)[:6]) / (total + 1e-30):.0%} of their power")
            for k, r in sorted(rows.items(), key=lambda kv: -kv[1]["p"])[:6]:
                pts = " > ".join("(" + ",".join(f"{c:.1f}" for c in p) + ")" for p in r["v"])
                say(f"  {r['n']:4d} paths ({', '.join(f'{m} only in {s}' for s, m in r['per'].items())}), strongest one {10 * np.log10(r['best'] / strongest + 1e-30):4.0f} dB "
                    f"under the strongest inner path, at {np.median(r['zz']):.2f} m\n        {k}\n        points (house x,y,z) {pts}")


def capture_setup(K, got):
    """keep a copy of the per-path arrays run_window hands to seams.apply and slab_delay"""
    import seams
    app, sd = seams.apply, K.slab_delay

    def apply(a, inter, verts, objects, tau, valid, scene_xml, sc, names, *r):
        out = app(a, inter, verts, objects, tau, valid, scene_xml, sc, names, *r)
        got.append(dict(a=np.array(out), inter=np.array(inter), verts=np.array(verts), objects=np.array(objects), tau=np.array(tau), valid=np.array(valid),
                        ids={sc.get(n).object_id: n for n in names}))
        return out

    def slab_delay(objects, inter, verts, tx, idmap):
        d = sd(objects, inter, verts, tx, idmap)
        if got and "extra" not in got[-1] and np.shape(d) == got[-1]["tau"].shape:         # hollow_rims.py calls slab_delay too, with its own arrays
            got[-1]["extra"] = np.array(d)
        return d
    seams.apply, K.slab_delay = apply, slab_delay


def pack(got, names):
    """the valid paths of one run (one capture per sender) as flat arrays"""
    parts = {k: [] for k in ("tx", "rx", "k", "o", "v", "a", "tau")}
    for t, g in enumerate(got):
        a = g["a"][:, :, 0]; use = g["valid"] & (np.abs(a) > 0); i, j, p = np.nonzero(use)
        lut = np.zeros(max(g["ids"]) + 2, np.int64)                                 # object id -> place in names; 0 = "?"
        for oid, n in g["ids"].items():
            if n not in names:
                names.append(n)
            lut[oid] = names.index(n)
        obj = g["objects"][:, i, j, p].astype(np.int64).T
        parts["tx"].append(np.full(len(i), t)); parts["rx"].append(i)
        parts["k"].append(g["inter"][:, i, j, p].T.astype(np.int8)); parts["o"].append(np.where(obj < len(lut), lut[np.minimum(obj, len(lut) - 1)], 0).astype(np.int16))
        parts["v"].append(np.where(g["inter"][:, i, j, p].T[..., None] > 0, g["verts"][:, i, j, p].transpose(1, 0, 2), 0).astype(np.float32))
        parts["a"].append(a[i, j, p].astype(np.complex64)); parts["tau"].append((g["tau"][i, j, p] + g["extra"][i, j, p] / C0).astype(np.float64))
    return {k: np.concatenate(v) for k, v in parts.items()}


def save(q, path):
    np.savez_compressed(path, tx=q["tx"], rx=q["rx"], dist=q["dist"], freqs=q["freqs"], names=np.array(q["names"]), order=np.array(list(q["runs"])),
                        **{f"{n}|{k}": v for n, r in q["runs"].items() for k, v in r.items()})


def load(path):
    d = np.load(path)
    q = dict(tx=d["tx"], rx=d["rx"], dist=float(d["dist"]), freqs=d["freqs"], names=[str(x) for x in d["names"]], runs={})
    for n in d["order"]:
        q["runs"][str(n)] = {k: d[f"{n}|{k}"] for k in ("tx", "rx", "k", "o", "v", "a", "tau")}
    return q


def probe(K, xml, objs, th, rh):
    th, rh = np.asarray(th, float), np.asarray(rh, float)
    zero = np.zeros((len(rh), len(th), len(K.FREQS)), np.complex64)
    if not (abs(th[0, 1] - 6.7) < .01 and sorted({round(float(v), 2) for v in th[:, 2]}) == [2.3, 2.8]):
        K.H_HOLLOW = zero; return zero, 0
    got = []; capture_setup(K, got)
    q = dict(tx=th, rx=rh, dist=float(-th[0, 0]), freqs=np.asarray(K.FREQS, float), names=["?"], runs={})
    for name, seed, rays, aim in RUNS:
        if aim:
            os.environ["AIM"] = aim                       # aim_rays is imported by run_window at the first aimed run
        K.SEED = seed; got.clear(); K.PATH_COUNT.clear(); t = time.time()
        K.run_split(xml, objs, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, rays)
        q["runs"][name] = pack(got, q["names"])
        say(f"traced {name}: {len(q['runs'][name]['tx']):,} valid paths, most wanted by one sender {max(w for w, _ in K.PATH_COUNT):,} of room {max(r for _, r in K.PATH_COUNT):,}, {time.time() - t:.1f} s")
        os.makedirs(os.path.dirname(OUT), exist_ok=True); save(q, OUT)
    K.SEED = 42; tables(q)
    raise Done


def main():
    s_argv = sys.argv; was = os.environ.get("DRY")
    sys.argv = ["claude_far_card.py", "G502", "west", "20", "paths"]; os.environ["DRY"] = "1"
    C = runpy.run_path(os.path.join(HERE, "claude_far_card.py")); sys.argv = s_argv
    os.environ.pop("DRY") if was is None else os.environ.__setitem__("DRY", was)
    s, dist = C["s"], C["dist"]
    a = 'h_, _ = K.run_split(xml, objs, [(*p, "p") for p in th], [(*p, "p") for p in rh], 8, int(rays))'
    assert s.count(a) == 1, "the scan loop has changed"; s = s.replace(a, "h_, _ = PROBE(K, xml, objs, th, rh)")
    g = dict(__name__="far_paths", __file__=os.path.join(HERE, "neon_hood_test.py"), PROBE=probe); exec(compile(s, "far_paths_scan", "exec"), g)
    try:
        g["trace_hood_side"]("G502", "west", dist, 40.0, rays=8_000_000, rows_list=((2.3, 2.8),), tag_extra="paths", mode="far")
    except Done:
        return
    raise SystemExit("the pole window was not found")


def dry():
    """made-up captures with known differences, to test pack(), keys and the tables"""
    rng = np.random.default_rng(1); f = np.linspace(1.6e9, 4.8e9, 401); tx = np.array([[-22.49, 6.7, 2.3], [-22.49, 6.7, 2.8]]); rx = np.array([[-22.49, 6.5 + .05 * i, z] for z in (2.3, 2.8) for i in range(8)])
    def cap(t, drop):
        D, P = 8, 40; inter = np.zeros((D, len(rx), 1, P), int); verts = np.zeros((D, len(rx), 1, P, 3)); objects = np.zeros((D, len(rx), 1, P), int)
        a = np.zeros((len(rx), 1, 1, P), complex); tau = np.zeros((len(rx), 1, P)); valid = np.zeros((len(rx), 1, P), bool)
        for i in range(len(rx)):
            for p in range(P):
                x = .5 + .3 * p; inter[:3, i, 0, p] = (4, 1, 4); objects[:3, i, 0, p] = (11, 12, 11); verts[:3, i, 0, p] = [[0, 6.6, 2], [x, 6.7, 2], [0, 6.8, 2]]
                a[i, 0, 0, p] = 1e-4 / (1 + p % 7); tau[i, 0, p] = (2 * (22.49 + x)) / C0; valid[i, 0, p] = not (drop and p in (28, 3))
        return dict(a=a, inter=inter, verts=verts, objects=objects, tau=tau, valid=valid, extra=np.zeros_like(tau), ids={11: "wall_out_y_0.20", 12: "wall_in_y_0.20"})
    q = dict(tx=tx, rx=rx, dist=22.49, freqs=f, names=["?"], runs={})
    for name, _, _, aim in RUNS:
        q["runs"][name] = pack([cap(0, name == "43"), cap(1, name == "43")], q["names"])
    p = os.path.join(os.environ.get("DRY_DIR", "/tmp/badger_dry"), "paths_dry.npz"); os.makedirs(os.path.dirname(p), exist_ok=True); save(q, p); tables(load(p))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "read":
        tables(load(sys.argv[2]))
    elif len(sys.argv) > 1 and sys.argv[1] == "dry":
        dry()
    else:
        main()
