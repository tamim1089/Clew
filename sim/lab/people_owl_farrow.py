"""Owl: does the antenna row make the false marks? A lone point in empty space at the person's spot (same energy and movement pattern as
Wolf's traced echo), heard by two rows of 4 send and 4 listen antennas, two units on neighbouring sides, 8 minutes, 12 dBi as before.
"old" = the traced row: send at -70, -30, 30, 70 cm, listen at -50, -10, 10, 50 cm (all sums 20 cm apart, 1.6 wavelengths).
"new" = listen 12 cm apart, send 48 cm apart (sums 12 cm apart, one wavelength). "weighted" = tones and antennas tapered (Hamming).
Multipath is not in this test: a new row needs a new trace for that.
Usage, from the repo root: python sim/lab/people_owl_farrow.py <geo dir> <cache folder> <folder with slim_G501.npz>"""
import sys, time
import numpy as np
sys.path.insert(0, "sim/lab")
import wolf_people_far as W, people_owl_still as M

folder = sys.argv[3]
S, B = W.load(f"{folder}/slim_G501.npz"), W.patterns()
P, STOPS, POSTS = S["P"], (1, 4, 7, 10), ("standing", "sitting", "lying")
PAIRS, ROWS, GAIN = [0, 2, 1, 3], {0: "2.8 m", 1: "6 m"}, {"25 mW": 4, "2.5 W": 24}
LAYOUT = {"old": ((-.7, -.3, .3, .7), (-.5, -.1, .1, .5)), "new": ((-.72, -.24, .24, .72), (-.18, -.06, .06, .18))}
D = float(max(P[:, 1].max() + .8, 11))
gx, gy = np.meshgrid(np.arange(.3, 15, .6), np.arange(.3, D, .6)); CELLS = np.c_[gx.ravel(), gy.ravel(), np.ones(gx.size)]


def positions(st, row, layout):
    a = S["ant"][st][8 * row:8 * row + 8]; mid = a.mean(0); along = (a[7] - a[0]) / np.linalg.norm(a[7] - a[0])
    return [mid + np.array(o)[:, None] * along for o in LAYOUT[layout]]


def channels(pts, st, row, layout):
    """[pair x tone, point]: what each point sends into the 16 send-listen pairs and 13 tones (unit size per point)."""
    tx, rx = positions(st, row, layout)
    r = lambda ant: np.linalg.norm(pts[:, None] - ant[None], axis=2) + 0.25
    R = (r(tx).T[:, None, :] + r(rx).T[None, :, :]).reshape(16, -1)
    return (np.exp(-2j * np.pi / W.C0 * W.F[None, :, None] * R[:, None, :]).reshape(208, -1) / np.sqrt(208)).astype(np.complex64)


def taper(layout):
    tx, rx = [np.array(o) for o in LAYOUT[layout]]
    v = (tx[:, None] + rx[None, :]).ravel()
    hamming = lambda u: .54 + .46 * np.cos(np.pi * u)
    return (hamming(v / (np.abs(v).max() * 1.05))[:, None] * hamming((W.F - W.F.mean()) / (np.ptp(W.F) / 2 * 1.05))[None, :]).ravel().astype(np.float32)


F = {}
for layout in LAYOUT:
    for weighted in (False, True):
        for k, st in enumerate(STOPS):
            for row in ROWS:
                a = channels(CELLS, st, row, layout).conj()
                if weighted:
                    a = a * taper(layout)[:, None]
                    a = a / np.linalg.norm(a, axis=0)
                F[layout, weighted, k, row] = a
G = {key: a.conj().T @ a for key, a in F.items()}
noise = W.SIG1 * np.sqrt(2) * np.sqrt(1e-6 / 0.025) / np.sqrt(2)
T_, Wt = M.null_samples([(120, p, False) for p in ([0, 2], [1, 3])], (), 9000)
LEVEL = M.level_at(T_, Wt, 6.9e-8)[0]


def marks(c, key, remove):
    out, shut, c, stat = [], np.zeros(len(CELLS), bool), dict(c), None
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
                c[k] = c[k] - c[k][:, i:i + 1] @ G[key[0], key[1], k, key[2]][i:i + 1]
    return out


rng = np.random.default_rng(5)
bodies = []
for j, post in enumerate(POSTS):
    r = np.random.default_rng([11, j])
    bodies += [(post, W.body(r, post), spot) for spot in range(len(P))]
got, t0 = {}, time.time()
for n_, (post, b, spot) in enumerate(bodies):
    y = [W.echo(S, st, spot, b, B) for st in STOPS]
    for row, rname in ROWS.items():
        seen = [y[k][:, row].reshape(len(B), 208) / noise for k in range(4)]
        pattern = [np.linalg.svd(s, full_matrices=False)[0][:, :1] * np.linalg.norm(s) for s in seen]
        for layout in LAYOUT:
            true = [channels(np.r_[P[spot][:2], 1.0][None], st, row, layout)[:, 0] for st in STOPS]
            for gname, gdb in GAIN.items():
                z = [(pattern[k] * true[k][None, :] * 10 ** (gdb / 20) + M.noise(rng, len(B), 208)).astype(np.complex64) for k in range(4)]
                for weighted in (False, True):
                    c = {k: z[k] @ F[layout, weighted, k, row] for k in PAIRS}
                    for remove in (False, True):
                        m = marks(c, (layout, weighted, row), remove)
                        d = [float(np.hypot(*(q - P[spot][:2]))) for q in m]
                        got.setdefault((gname, rname, layout, weighted, remove, post), []).append(d)
print(f"level {LEVEL:.1f}, {len(bodies)} points, {time.time() - t0:.0f} s")
for gname in GAIN:
    for rname in ROWS.values():
        for layout in LAYOUT:
            for weighted in (False, True):
                for remove in (False, True):
                    line = []
                    for post in POSTS:
                        tr = got[gname, rname, layout, weighted, remove, post]
                        line.append(f"{post} {np.mean([bool(t) and t[0] <= 2.5 for t in tr]):.2f} / {np.mean([sum(d > 2.5 for d in t) for t in tr]):.1f}")
                    print(f"ROW | {gname:5s} | {rname:5s} | {layout} | {'weighted' if weighted else 'plain   '} | {'remove' if remove else 'keep  '} | " + " | ".join(line))
