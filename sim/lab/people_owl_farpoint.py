"""Owl: where do the false marks come from? Same map as people_owl_farmap.py (two units, 8 min, 12 dBi), run on
(a) Wolf's traced echo and (b) a single point in empty space at the person's spot with the same energy and the same movement pattern.
Marks in (b) are sidelobes of the antenna row and the 13 tones; marks only in (a) come from other paths in the house.
Also tried: "remove" = after each mark, take that point's own picture out of the data (CLEAN), then look for the next.
Usage, from the repo root: python sim/lab/people_owl_farpoint.py <geo dir> <cache folder> <folder with slim_G501.npz>   (run again until DONE)"""
import sys, os, time, json
import numpy as np
sys.path.insert(0, "sim/lab")
import wolf_people_far as W, people_owl_still as M

folder, store = sys.argv[3], f"{sys.argv[2]}/point.json"
S, B = W.load(f"{folder}/slim_G501.npz"), W.patterns()
P, STOPS, POSTS, TRIALS = S["P"], (1, 4, 7, 10), ("standing", "sitting", "lying"), 2
PAIRS, ROWS, GAIN = [0, 2, 1, 3], {0: "2.8 m", 1: "6 m"}, {"25 mW": 4, "2.5 W": 24}
D = float(max(P[:, 1].max() + .8, 11))
gx, gy = np.meshgrid(np.arange(.3, 15, .6), np.arange(.3, D, .6)); CELLS = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)]
bodies = {}
for j, post in enumerate(POSTS):
    rng = np.random.default_rng([11, j])
    for spot in range(len(P)):
        bodies[f"{post}_{spot}"] = (W.body(rng, post), spot)


def steer(st, row, pts):
    r = np.linalg.norm(pts[:, None] - S["ant"][st][None], axis=2) + 0.25
    R = np.array([r[:, i + 8 * row] + r[:, j + 8 * row] for i in W.TX for j in W.RX])
    return (np.exp(2j * np.pi / W.C0 * W.F[None, :, None] * R[:, None, :]).reshape(208, -1) / np.sqrt(208)).astype(np.complex64)


A = {(k, row): steer(st, row, CELLS) for k, st in enumerate(STOPS) for row in (0, 1)}
G = {key: a.conj().T @ a for key, a in A.items()}                                  # how one cell's echo shows in every other cell
noise = W.SIG1 * np.sqrt(2) * np.sqrt(1e-6 / 0.025) / np.sqrt(2)                  # per element per pattern, 25 mW, 240 s a place
T_, Wt = M.null_samples([(120, p, False) for p in ([0, 2], [1, 3])], (), 9000)
LEVEL = M.level_at(T_, Wt, 6.9e-8)[0]


def marks(c, row, remove):
    """c: per place [pattern, cell]. Returns cells marked, strongest first."""
    out, shut, c = [], np.zeros(len(CELLS), bool), dict(c)
    stat = None
    while len(out) < 8:
        if stat is None or remove:
            L = 0
            for k in PAIRS:
                L = L + M.mix(M.raw(c[k], 120))
            stat = M.lse(L, 0) - np.log(len(M.RATES))
        left = np.where(shut, -1e9, stat)
        i = int(left.argmax())
        if left[i] <= LEVEL:
            break
        out.append(CELLS[i, :2]); shut |= np.hypot(*(CELLS[:, :2] - CELLS[i, :2]).T) < 1.5
        if remove:
            for k in PAIRS:
                c[k] = c[k] - c[k][:, i:i + 1] @ G[k, row][i:i + 1]
    return out


got = json.load(open(store)) if os.path.exists(store) else {}
t0, rng = time.time(), np.random.default_rng(5 + len(got))
for key, (b, spot) in bodies.items():
    if key in got:
        continue
    if time.time() - t0 > 40:
        break
    y = [W.echo(S, st, spot, b, B) for st in STOPS]
    res = {}
    for row, rname in ROWS.items():
        traced = [y[k][:, row].reshape(len(B), 208) / noise for k in range(4)]
        point = []
        for k, st in enumerate(STOPS):
            u = np.linalg.svd(traced[k], full_matrices=False)[0][:, :1]                       # the movement pattern
            a = steer(st, row, np.r_[P[spot][:2], 1.0][None])[:, 0]
            point.append((u * np.linalg.norm(traced[k])) * a.conj()[None, :])
        for gname, gdb in GAIN.items():
            for src, sig in (("traced", traced), ("point", point)):
                got_ = {"keep": [], "remove": []}
                for t in range(TRIALS):
                    c = {k: (sig[k] * 10 ** (gdb / 20) + M.noise(rng, len(B), 208)).astype(np.complex64) @ A[k, row] for k in PAIRS}
                    for rule in got_:
                        got_[rule].append([round(float(np.hypot(*(q - P[spot][:2]))), 2) for q in marks(c, row, rule == "remove")])
                for rule, v in got_.items():
                    res[f"{rname}|{gname}|{src}|{rule}"] = v
    got[key] = res
    json.dump(got, open(store, "w"))
print(f"{len(got)} of {len(bodies)} done, level {LEVEL:.1f}, {time.time() - t0:.0f} s", flush=True)
if len(got) == len(bodies):
    for gname in GAIN:
        for rname in ROWS.values():
            for src in ("traced", "point"):
                for rule in ("keep", "remove"):
                    line = []
                    for post in POSTS:
                        tr = [t for k, v in got.items() if k.startswith(post) for t in v[f"{rname}|{gname}|{src}|{rule}"]]
                        line.append(f"{post} {np.mean([bool(t) and t[0] <= 2.5 for t in tr]):.2f} / {np.mean([sum(d > 2.5 for d in t) for t in tr]):.1f}")
                    print(f"POINT | {gname:5s} | {rname:5s} | {src:6s} | {rule:6s} | right place / false | " + " | ".join(line), flush=True)
    print("DONE")
