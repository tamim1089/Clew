"""Far scorer, fourth version: crane_far_v3.py (unchanged) with the wall type read from the face echo. Simulated. Truth only scores.
1. Colour: the echo of the house face alone (-0.4 to +0.6 m, close pairs) over 1.9 to 4.5 GHz, its shape set against two calculated curves (hollow block, even solid block, 20 cm).
   The nearer curve names the wall. Trusted only when the face echoes like a flat wall (within 3 dB of the mirror law); otherwise the stricter hollow limit stands.
   (Added after G503 front, a hollow house with a face 9.6 dB under the law, was read as solid and drew 28 m of wrong lines. So G503 front is not an unseen test of this guard.) Limit against the face: hollow -32 dB (rule C, as before), solid -32 - 12.6 = -44.6 dB (12.6 dB: calculated, sim/lab/otter_solid_split.py).
2. Nothing nearer than 1.2 m is drawn (a hollow block echoes in itself there).
3. (Raven) A line with no wall among the places looked at, but within 0.30 m of a true wall inside the unseen strip, is NOT JUDGED: the scorer declared that wall unseen, so it cannot call the line wrong, and calling it right would pay for a place declared unseen. Printed both ways.
  python sim/lab/crane_far_v4.py <far20 file> [<other faces> ...]"""
import sys, hashlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v3 as V
assert hashlib.sha256(open("sim/lab/crane_far_v3.py", "rb").read()).hexdigest()[:8] == "10239786"
R, T = V.R, V.T; CURVES = np.load("docs/debate/agents/crane/colour_curves.npz")
LIMIT = {"hollow": -32., "solid": -32. - 12.6}; NEAR = 1.2; CLEAN = 3.

def colour(f):
    """(wall type, misfit to hollow dB, misfit to solid dB)"""
    q = np.load(f); H = q["H_hollow"].astype(complex); tx, rx, fr = q["tx"].astype(float), q["rx"].astype(float), q["freqs"].astype(float); a = float(q["dist"])
    c = np.abs(rx[:, 0] - tx[:, 0]) < .15; n = 8192; dL = 299792458. / (n * (fr[1] - fr[0]))
    L0 = np.sqrt(((rx[c] - tx[c])**2)[:, [0, 2]].sum(1) + (2 * a)**2)
    rel = ((np.arange(n) * dL - L0[:, None] + n * dL / 2) % (n * dL) - n * dL / 2) / 2
    gate = np.clip((rel + .4) / .2 + 1, 0, 1) * np.clip((.6 - rel) / .2 + 1, 0, 1)
    s = np.median(np.abs(np.fft.fft(np.fft.ifft(H[c], n=n, axis=1) * gate, axis=1)[:, :len(fr)]), 0) * fr
    k = (fr > 1.9e9) & (fr < 4.5e9); m = 20 * np.log10(s[k] + 1e-30); m -= m.mean(); miss = {}
    for name in LIMIT:
        r = 20 * np.log10(np.interp(fr[k], CURVES["f"], CURVES[name]) + 1e-9); miss[name] = float(np.sqrt(np.mean((m - r + r.mean())**2)))
    return min(miss, key=miss.get), miss["hollow"], miss["solid"]

_load, _lines = R.load, R.lines
def load(f):
    q = _load(f); q["type"], mh, ms = colour(f); law = V.heard(f)[3]
    if abs(law) > CLEAN: q["type"] = "hollow"; print(f"   face is {law:+.1f} dB against the mirror law: colour not trusted")
    q["lim"] = LIMIT[q["type"]]
    print(f"   wall read from the face echo: {q['type']} (misfit hollow {mh:.2f} dB, solid {ms:.2f} dB), limit {q['lim']:.1f} dB"); return q
def lines(q, rule, lim=None, cut=None):
    M = _lines(q, rule, q["lim"] if lim is None else lim, cut); return [(k, p) for k, p in M if V.from_face(q, p) >= NEAR]
R.load, R.lines = load, lines

def not_judged(q, M, floors, shift=0.):
    W = [w for w in q["W"] if ("up" if w["z"][0] > 3 else "ground") in floors]; every = R.places(dict(q, W=W), shift)
    seen = [[z for z in m if not V.unseen_depth(q, V.from_face(q, z - shift))] for m in every]
    return sum(not any(abs(z - p) <= .3 for z in seen[k]) and any(abs(z - p) <= .3 for z in every[k]) for k, p in M)

_score = V.score; BOTH = []
def score(q, M, floors, shift=0.):
    a = _score(q, M, floors, shift); n = not_judged(q, M, floors, shift)
    if not shift and len(floors) == 2: BOTH.append((a[2], a[3], n))
    a[2] -= n; a[3] -= n; return a
V.score = score

if __name__ == "__main__":
    V.main(sys.argv[1:])
    for w, d, n in BOTH:
        print(f"wrong, Raven's case counted as wrong (v3's way): {w / d if d else 0:.2f} of {d * .1:.1f} m | not judged (this file): {(w - n) / (d - n) if d - n else 0:.2f} of {(d - n) * .1:.1f} m")
