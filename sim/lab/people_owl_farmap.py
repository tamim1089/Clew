"""Owl: does the mark land where the person is, and how many marks are false? My detector per floor cell (0.6 m) on Wolf's traced far echoes
(slim_G501.npz, 22 m), one person at a time, two units on neighbouring sides (front+west, then back+east), 8 minutes (240 s a place, taken as
4 dB over the traced 120 s noise). A mark = a cell over the level, others within 1.5 m dropped. Found = a mark within 1.5 m of the person.
Not converged by Wolf's own test (about 2 dB). One floor, 8 spots 2 m from the front or back wall.
Usage, from the repo root: python sim/lab/people_owl_farmap.py <geo dir> <cache folder> <folder with slim_G501.npz>   (run again until DONE)"""
import sys, os, time, json
import numpy as np
sys.path.insert(0, "sim/lab")
import wolf_people_far as W, people_owl_still as M

MIN = int(sys.argv[4]) if len(sys.argv) > 4 else 8                      # 2: front+west for 120 s; 8 and 16: all four sides, 240 and 480 s
UNITS = int(sys.argv[5]) if len(sys.argv) > 5 else 2                    # 1 unit: one place at a time (2 min: the west side, open at 20 m on G501)
ANTS = sys.argv[6] if len(sys.argv) > 6 else "row"                      # per unit: row = 4 send, 4 listen; taper = with Hamming weights; 2x2; 1x1; new, newtaper = the new row
tag = "" if (UNITS, ANTS) == (2, "row") else f"_{UNITS}u_{ANTS}"
folder, store = sys.argv[3], f"{sys.argv[2]}/map{'' if MIN == 8 else MIN}{tag}.json"
S, B = W.load(f"{folder}/slim_G501.npz"), W.patterns()
if ANTS.startswith("new"):                                             # same traced paths, rebuilt for listen 12 cm and send 48 cm apart
    import people_owl_newrow as NR
    S, W.TX, W.RX, W.ANT = NR.load(f"{folder}/slim_G501.npz"), NR.TX, NR.RX, NR.OFFSETS
P, STOPS, POSTS, DRAWS, TRIALS = S["P"], (1, 4, 7, 10), ("standing", "sitting", "lying"), 3, 3       # places: front, back, west, east
SEL = [k for k, (i, j) in enumerate((i, j) for i in W.TX for j in W.RX) if ANTS in ("row", "taper", "new", "newtaper") or (i, j) in {"2x2": ((0, 1), (0, 6), (7, 1), (7, 6)), "1x1": ((2, 3),)}[ANTS]]
PAIRS, ROWS, GAIN = [[0, 2], [1, 3]], {0: "2.8 m pole", 1: "6 m mast"}, {"25 mW 8 dBi": 0, "25 mW 12 dBi": 4, "2.5 W 12 dBi": 24}      # e.i.r.p., listen antenna; the trace has 8 dBi
D = float(max(P[:, 1].max() + .8, 11))
gx, gy = np.meshgrid(np.arange(.3, 15, .6), np.arange(.3, D, .6)); CELLS = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)]
bodies = {}
for j, post in enumerate(POSTS):
    rng = np.random.default_rng([11, j])
    for d in range(DRAWS):
        for spot in range(len(P)):
            bodies[f"{post}_{d}_{spot}"] = (W.body(rng, post), spot)


def steer(st, row):
    r = np.linalg.norm(CELLS[:, None] - S["ant"][st][None], axis=2) + 0.25
    R = np.array([r[:, i + 8 * row] + r[:, j + 8 * row] for i in W.TX for j in W.RX])
    N = len(SEL) * len(W.F)
    a = np.exp(2j * np.pi / W.C0 * W.F[None, :, None] * R[SEL][:, None, :]).reshape(N, -1)
    if ANTS.endswith("taper"):                                                     # weight down the outer antenna pairs and the edge tones: lower sidelobes
        ham = lambda u: .54 + .46 * np.cos(np.pi * u)
        v = (W.ANT[W.TX][:, None] + W.ANT[W.RX][None, :]).ravel()
        a = a * (ham(v / np.abs(v).max() / 1.05)[:, None] * ham((W.F - W.F.mean()) / (np.ptp(W.F) / 2 * 1.05))[None, :]).reshape(-1, 1)
    return (a / np.linalg.norm(a, axis=0)).astype(np.complex64)


A = {(k, row): steer(st, row) for k, st in enumerate(STOPS) for row in (0, 1)}
SECS = {2: {2: 120, 8: 240, 16: 480}, 1: {2: 120, 8: 120, 16: 240}}[UNITS][MIN]                    # seconds a place
noise = W.SIG1 * np.sqrt(2) * np.sqrt(1e-6 / 0.025) / np.sqrt(SECS / 120) / np.sqrt(16 / len(SEL))      # fewer pairs: each gets more time
if UNITS == 1:
    PAIRS = [[2]] if MIN == 2 else [[0], [1], [2], [3]]
elif MIN == 2:
    PAIRS = [[0, 2]]
T_, Wt = M.null_samples([(120, p, False) for p in PAIRS], (), 9000)
LEVEL = M.level_at(T_, Wt, 6.9e-8)[0]


def marks(stat):
    left, out = stat.copy(), []
    while len(out) < 8 and left.max() > LEVEL:
        i = int(left.argmax()); out.append((CELLS[i, :2], float(left[i]))); left[np.hypot(*(CELLS[:, :2] - CELLS[i, :2]).T) < 1.5] = -1e9
    return out


got = json.load(open(store)) if os.path.exists(store) else {}
t0, rng = time.time(), np.random.default_rng(int(1000 * time.time()) % 2 ** 31)
for key, (b, spot) in bodies.items():
    if key in got:
        continue
    if time.time() - t0 > 45:
        break
    y = [W.echo(S, st, spot, b, B) for st in STOPS]
    res = {}
    for row, rname in ROWS.items():
        for gname, gdb in GAIN.items():
            sig = [y[k][:, row][:, SEL].reshape(len(B), -1) * (10 ** (gdb / 20) / noise) for k in range(len(STOPS))]
            trials = []
            for t in range(TRIALS):
                L = 0
                for k in sum(PAIRS, []):
                    z = sig[k] + M.noise(rng, len(B), sig[k].shape[1]).astype(np.complex64)
                    c = z @ A[k, row]                                                   # [pattern, cell]
                    L = L + M.mix(M.raw(c, 120))                                        # [rate, cell]
                st_ = M.lse(L, 0) - np.log(len(M.RATES))
                trials.append([[round(float(np.hypot(*(q - P[spot][:2]))), 2), round(v, 1)] for q, v in marks(st_)])   # [distance to the person, score], strongest first
            res[f"{rname}|{gname}"] = trials
    got[key] = res
    json.dump(got, open(store, "w"))
print(f"{len(got)} of {len(bodies)} mapped, level {LEVEL:.1f}, {len(CELLS)} cells, {time.time() - t0:.0f} s", flush=True)
if len(got) == len(bodies):
    for rname in ROWS.values():
        for gname in GAIN:
            for post in POSTS:
                tr = [t for k, v in got.items() if k.startswith(post) for t in v[f"{rname}|{gname}"]]
                print(f"MAP | {UNITS} unit {ANTS} | {MIN} min | {rname:11s} | {gname:10s} | {post:8s} | a mark within 1.5 m {np.mean([any(d <= 1.5 for d, _ in t) for t in tr]):.2f}"
                      f" | strongest mark within 2.5 m {np.mean([bool(t) and t[0][0] <= 2.5 for t in tr]):.2f}"
                      f" | other marks per person: over 2.5 m away {np.mean([sum(d > 2.5 for d, _ in t) for t in tr]):.2f}, over 4 m {np.mean([sum(d > 4 for d, _ in t) for t in tr]):.2f}", flush=True)
    print("DONE")
