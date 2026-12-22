"""Owl: my detector (one-pixel copy, per place likelihood) run on Wolf's traced far echoes (slim_G501.npz from 22 m). 8 spots, 2 m from the
front or back wall, ground floor; places = the middle one of each side; 120 s a place; 25 mW. Not converged by Wolf's own test (about 2 dB).
Usage, from the repo root: python sim/lab/people_owl_farcheck2.py <geo dir> <cache folder> <folder with slim_G501.npz>   (run again until DONE)"""
import sys, os, time
import numpy as np
sys.path.insert(0, "sim/lab")
import wolf_people_far as W, people_owl_still as M

folder, cache = sys.argv[3], f"{sys.argv[2]}/pix.npz"
S, B = W.load(f"{folder}/slim_G501.npz"), W.patterns()
P, STOPS, POSTS, DRAWS = S["P"], (1, 4, 7, 10), ("standing", "sitting", "lying", "cat"), 3
bodies = {}
for j, post in enumerate(POSTS):
    rng = np.random.default_rng([11, j])
    for d in range(DRAWS):
        for spot in range(len(P)):
            bodies[f"{post}_{d}_{spot}"] = (W.body(rng, post), spot)


def steer(st, row, spot):
    g = np.arange(-1.0, 1.01, 0.4)
    cells = np.array([(P[spot][0] + a, P[spot][1] + b, 1.0) for a in g for b in g])
    ant = S["ant"][st]
    r = np.linalg.norm(cells[:, None] - ant[None], axis=2) + 0.25
    R = np.array([r[:, i + 8 * row] + r[:, j + 8 * row] for i in W.TX for j in W.RX])       # [pair, cell]
    return np.exp(2j * np.pi / W.C0 * W.F[None, :, None] * R[:, None, :]).astype(np.complex64).reshape(len(W.TX) * len(W.RX) * len(W.F), -1)


got = dict(np.load(cache)) if os.path.exists(cache) else {}
t0 = time.time()
for key, (b, spot) in bodies.items():
    if key in got:
        continue
    if time.time() - t0 > 50:
        break
    c = np.zeros((len(STOPS), 2, len(B)), np.complex64)
    for k, st in enumerate(STOPS):
        e = W.echo(S, st, spot, b, B)
        for row in (0, 1):
            img = e[:, row].reshape(len(B), -1) @ steer(st, row, spot)
            c[k, row] = img[:, np.argmax((np.abs(img) ** 2).sum(0))] / np.sqrt(e[0, row].size)
    got[key] = c
np.savez(cache, **got)
print(f"{len(got)} of {len(bodies)} bodies traced, {time.time() - t0:.0f} s", flush=True)
if len(got) < len(bodies):
    sys.exit()

alpha = 6.9e-8
noise = W.SIG1 * np.sqrt(2) * np.sqrt(1e-6 / 0.025)                                          # per pattern, 25 mW, 120 s (Wolf's score())
PLANS = {"two units 2 min": [[0, 1]], "two units 4 min": [[0, 1], [2, 3]], "two units 8 min": [[0, 1], [2, 3]] * 2,
         "two units 16 min": [[0, 1], [2, 3]] * 4}                                   # longer: more 120 s windows at the same places
rng = np.random.default_rng(3)
for name, plan in [("two units 8 min", PLANS["two units 8 min"])]:
    T, Wt = M.null_samples([(120, p, False) for p in plan], (), 9000)
    level = M.level_at(T, Wt, alpha)[0]
    for ant_db, aname in ((0, "25 mW 8 dBi"), (4, "25 mW 12 dBi"), (24, "2.5 W 12 dBi")):   # over the traced radio: 25 mW e.i.r.p., 8 dBi listen antenna
        for row, h in enumerate((2.8, 6.0)):
            out = []
            for post in POSTS:
                hit = []
                for key, c in got.items():
                    if not key.startswith(post):
                        continue
                    s = (c[:, row] / noise * 10 ** (ant_db / 20)).T                              # [K, place]
                    win = [(120, s[:, p][:, :, None] + M.noise(rng, len(B), len(p) * 60).reshape(len(B), len(p), 60), None, False) for p in plan]
                    hit.append((M.statistic(M.evidence(win, ())) > level).mean())
                out.append(f"{post} {np.mean(hit):.2f}")
            print(f"TRACED | {name} | {aname:15s} | {h} m | " + " ".join(out), flush=True)
print("DONE")
