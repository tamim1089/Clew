"""Owl: the card check of my far numbers (people_owl_far.py). Reads Wolf's traced far paths (slim_G501.npz, made by sim/lab/wolf_people_far.py)
and gets, for each body spot, the movement energy over noise of a sitting person at the best of his 12 places: 25 mW, 120 s, rows 2.8 and 6.0 m.
MY PREDICTION, written 2026-12-22 before the far trace landed: median -6 dB at 2.8 m and +10 dB at 6 m (detection needs about 15 dB).
KILL: a median more than 10 dB under either number kills my far found numbers.
Usage, from the repo root: python sim/lab/people_owl_farcheck.py <folder with slim_G501.npz>"""
import sys
import numpy as np
sys.path.insert(0, "sim/lab")
import wolf_people_far as W

S, B, rng = W.load(f"{sys.argv[1]}/slim_G501.npz"), W.patterns(), np.random.default_rng(5)
noise2 = 2 * W.SIG1 ** 2 * (1e-6 / 0.025)          # noise power per pattern at 25 mW, 120 s a place, as in Wolf's score()
bodies = [W.body(rng, "sitting") for _ in range(len(S["P"]))]
for r, h in enumerate((2.8, 6.0)):
    best = [10 * np.log10(max(max(float((np.abs(W.echo(S, st, spot, b, B)[:, r]) ** 2).sum()) for st in range(len(S["ant"]))) / noise2, 1e-30))
            for spot, b in enumerate(bodies)]
    print(f"{h} m: sitting, best of {len(S['ant'])} places, median {np.median(best):.1f} dB over {len(best)} spots")
