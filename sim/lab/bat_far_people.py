"""Bat: postures, sizes, breathing and shifting from 20 m, one run for 15 rows. Simulated. Needs slim_G501.npz from a NEW `wolf_people_far.py trace` (card).
Detector and radio of people_owl_farcheck2.py; the two units stand at the two outer places of the street front only; 2 x 4 windows of 120 s (8 min), 25 mW, 8 spots x 10 draws, same draws for every case.
Postures are body parts moved relative to the two traced points (1.2 and 0.2 m), so blocking is that of the point, not of the part. Shift and turn sizes (20 and 50 mm) are assumed.
Usage, from the repo root: python sim/lab/bat_far_people.py <geo dir, e.g. docs/debate/agents/people/geo> <folder with slim_G501.npz> [first case [last case]]   (under 80 s a few cases; prints one line a case)"""
import sys, inspect
import numpy as np
sys.path.insert(0, "sim/lab")
import wolf_people_far as W, people_owl_still as M

src = inspect.getsource(W.echo)
def patch(a, b):
    global src; assert src.count(a) == 1, a; src = src.replace(a, b)
patch("    k0 = (st", "    if 'parts' in b: base, parts = b['base'] * np_, [(np.r_[c * f + e * s, z], w, 1.0, b['chest'] if m else 0.) for f, s, z, w, m in b['parts']]\n    if 'up' in b: face = np.r_[fc * (1 - b['up']), b['up']]\n    for at in (rng.uniform(0, W_T, rng.poisson(b.get('per_h', 0) * W_T / 3600))): sw = sw + (t >= at)[:, None] * b['mm'] * np.array([np.cos(at), np.sin(at)])\n    k0 = (st")
g = dict(vars(W), W_T=W.T); exec(src, g); echo = g["echo"]

# parts: (towards the units, sideways, height over the traced point, share of the echo, breathes)
def P(base, z, up=0.0): return dict(base=base, up=up, parts=[(.13, 0, z, .6, 1), (.08, .1, z - .25, .3, 0), (.08, -.1, z + .25, .1, 0)])
CASES = [  # rows, name, posture for Wolf's defaults, changes
    ("P6.2.1", "standing", "standing", {}), ("P6.2.6", "still sitting", "sitting", {}), ("P6.2.11 P6.2.14 P6.2.15", "lying on the back", "lying", {}),
    ("P6.1.3", "standing sway 2.5 mm", "standing", dict(rms=(2.5, 1.2))), ("P6.1.3", "standing sway 8 mm", "standing", dict(rms=(8., 4.))),
    ("P6.1.4", "sitting, 10 shifts an hour", "sitting", dict(per_h=10, mm=20.)), ("P6.1.5", "lying, 7 turns an hour", "lying", dict(per_h=7, mm=50.)),
    ("P6.2.7", "floor sitting, chest 0.5 m", "sitting", P(1, .3)), ("P6.2.9", "kneeling, chest 0.9 m", "sitting", P(0, -.3)), ("P6.2.10", "crouching, chest 0.6 m", "sitting", P(1, .4)),
    ("P6.2.12", "side lying, chest 0.35 m", "sitting", P(1, .15)), ("P6.2.13", "face down, chest 0.15 m", "sitting", dict(P(1, -.05, 1.0), chest=2.0)), ("P6.2.17", "curled, chest 0.3 m", "sitting", dict(P(1, .1, .5), db=-13.0)),
    ("P6.2.18", "tied sitter, no sway", "sitting", dict(rms=(0, 0))), ("P6.3.2", "sitting, breathing 3 mm", "sitting", dict(chest=3.0)), ("P6.3.5", "sitting, breathing 7 mm", "sitting", dict(chest=7.0)),
    ("P6.3.3", "child, 3.75 dB weaker", "sitting", dict(dbadd=-3.75)), ("P6.3.6", "large sitter, 2.5 dB stronger", "sitting", dict(dbadd=2.5)), ("P6.3.7", "45 kg sitter, 1.6 dB weaker", "sitting", dict(dbadd=-1.6)),
    ("P6.1.9", "sitting, typing hands 2 cm", "sitting", dict(hand=(20., 14.))), ("P6.1.8", "sitting, gesturing hands 5 cm", "sitting", dict(hand=(50., 35.))), ("P6.1.6", "sitting, forearm moving 10 cm", "sitting", dict(hand=(100., 70.)))]  # hand: extra part 10 dB under the body (assumed), slow motion rms in mm

S, B = W.load(f"{sys.argv[2]}/slim_G501.npz"), W.patterns()
n_p, STOPS = len(S["P"]), (0, 2); n_sp = min(8, n_p)                                     # front stops come first: SIDES[0] = front
noise = W.SIG1 * np.sqrt(2) * np.sqrt(1e-6 / 0.025)
plan = [[0, 1]] * 4
T, Wt = M.null_samples([(120, p, False) for p in plan], (), 9000); level = M.level_at(T, Wt, 6.9e-8)[0]

def steer(st, row, spot):
    a = np.arange(-1.0, 1.01, 0.4); cells = np.array([(S["P"][spot][0] + x, S["P"][spot][1] + y, 1.0) for x in a for y in a]); ant = S["ant"][st]
    r = np.linalg.norm(cells[:, None] - ant[None], axis=2) + 0.25; R = np.array([r[:, i + 8 * row] + r[:, j + 8 * row] for i in W.TX for j in W.RX])
    return np.exp(2j * np.pi / W.C0 * W.F[None, :, None] * R[:, None, :]).astype(np.complex64).reshape(len(W.TX) * len(W.RX) * len(W.F), -1)

A = {(st, row, s): steer(st, row, s) for st in STOPS for row in (0, 1) for s in range(n_sp)}
first = int(sys.argv[3]) if len(sys.argv) > 3 else 0; last = int(sys.argv[4]) if len(sys.argv) > 4 else len(CASES)
for rows, name, post, ch in CASES[first:last]:
    hit = {0: [], 1: []}; rng = np.random.default_rng(3)
    for d in range(10):
        for spot in range(n_sp):
            b = W.body(np.random.default_rng([11, d, spot]), post); b.update({k: v for k, v in ch.items() if k != "dbadd"}); b["db"] += ch.get("dbadd", 0.0)
            c = np.zeros((len(STOPS), 2, len(B)), np.complex64)
            for k, st in enumerate(STOPS):
                E = echo(S, st, spot, b, B)
                if 'hand' in b: E = E + echo(S, st, spot, dict(b, db=b['db'] - 10, rms=b['hand'], base=0, parts=[(.25, .1, -.2, 1.0, 0)], chest=0.0), B)
                for row in (0, 1):
                    img = E[:, row].reshape(len(B), -1) @ A[st, row, spot]; c[k, row] = img[:, np.argmax((np.abs(img) ** 2).sum(0))] / np.sqrt(E[0, row].size)
            for row in (0, 1):
                s = (c[:, row] / noise).T
                win = [(120, s[:, p][:, :, None] + M.noise(rng, len(B), len(p) * 60).reshape(len(B), len(p), 60), None, False) for p in plan]
                hit[row].append((M.statistic(M.evidence(win, ())) > level).mean())
    for row, h in ((0, 2.8), (1, 6.0)):
        x = np.array(hit[row]).reshape(10, n_sp)
        print(f"{rows} | {name} | {h} m, 25 mW 8 dBi | found {x.mean():.2f} | by spot " + " ".join(f"{v:.2f}" for v in x.mean(0)), flush=True)
