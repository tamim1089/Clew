"""Two looks must agree: keep rule for wall lines from 20 m (table and reasons: docs/debate/agents/otter/far_ghosts.md). Simulated. Truth only scores.
  python sim/lab/otter_far_pair.py <villa> <west|east> <file> split          the 2.3 m and 2.8 m rows of one pole file as the two looks
  python sim/lab/otter_far_pair.py <villa> <west|east> <file1> <file2>       two files (other height, other band, other tone step)
Maps: crane_far_score.py's rule B maps (face echo = depth 0). A place in a lane is kept if both looks are over -34 dB within 0.15 m of each other in depth and
  same band: their levels differ by 4 dB or less;   other band: the lower band is not more than 3 dB weaker.
Then crane's run rule and 15 cm shift, as in rule B without its ping-pong mask."""
import sys, os, numpy as np
from scipy.ndimage import maximum_filter1d
sys.path[:0] = ["sim", "sim/lab"]
villa, side = sys.argv[1:3]; os.environ.update(HARD="1", VILLA=villa, SIDE=side)
g = dict(__name__="x", __file__="sim/lab/crane_far_score.py"); exec(open("sim/lab/crane_far_score.py").read().split("def draw(")[0], g)
C, FB = g["C"], g["FB"]; LIMIT, TOL, DB, BAND_DB, SHIFT = -34.0, 0.15, 4.0, 3.0, 0.15
T = "/tmp/claude-1000/s/314614984985/scratchpad/pair"; os.makedirs(T, exist_ok=True)


def split(path):
    q = dict(np.load(path)); out = []
    for z in (2.3, 2.8):
        k = (abs(q["tx"][:, 2] - z) < .01) & (abs(q["rx"][:, 2] - z) < .01); assert k.sum() > 100, (z, k.sum())
        p = f"{T}/{os.path.basename(path)[:-4]}_h{int(z * 10)}.npz"; np.savez(p, **{**q, "H_hollow": q["H_hollow"][k], "tx": q["tx"][k], "rx": q["rx"][k]}); out.append(p)
    return out


f1, f2 = split(sys.argv[3]) if sys.argv[4] == "split" else sys.argv[3:5]
centre = [float(np.mean(np.load(f)["freqs"])) for f in (f1, f2)]
looks = [g["one"](f, villa, side) for f in (f1, f2)]
u, v, deep, flip = looks[0][:4]; A1, A2 = looks[0][5], looks[1][5]; assert A1.shape == A2.shape
def peaks(A): return (A == maximum_filter1d(A, 17, axis=1)) & (A > LIMIT)
P1, P2 = peaks(A1), peaks(A2); n = int(round(TOL / (v[1] - v[0])))
both = np.zeros(P1.shape, bool); same = abs(centre[0] - centre[1]) < .1e9
for k, j in zip(*np.nonzero(P1)):                                       # a peak of look 1 is kept if look 2 has its own peak near it that agrees
    lo = max(j - n, 0); near = lo + np.flatnonzero(P2[k, lo:j + n + 1])
    for i in near:
        d = A2[k, i] - A1[k, j]
        if (abs(d) <= DB) if same else ((d >= -BAND_DB) if centre[1] < centre[0] else (-d >= -BAND_DB)): both[k, j] = True
W = [w for w in C.plan(villa) if w["axis"] == ("x" if side in ("front", "back") else "y")]
sv = -SHIFT if not flip else SHIFT
cut = np.zeros(both.shape, bool)
for q in W: cut |= ((u > q["a"]) & (u < q["b"]))[:, None] & (np.abs((deep - v if flip else v) - ((deep - q["at"]) if flip else q["at"])) <= .4)[None, :]


def marks(on):
    """crane_controls.on_at's run rule (8 lanes) on a set of peaks"""
    band = maximum_filter1d(on.astype(np.uint8), 5, axis=1); keep = np.zeros_like(on)
    for j in range(on.shape[1]):
        k = np.flatnonzero(band[:, j])
        for q in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1):
            if len(q) >= 8: keep[q, j] = True
    return [(k, v[j] + sv) for k, j in zip(*np.nonzero(on & keep))]


for name, on in (("look 1 alone", P1), ("look 2 alone", P2), ("both agree", both)):
    M = marks(on); s, w, t, d, _ = FB.score(u, W, M); moved = [FB.score(u, W, M, z)[0] for z in (1., 2.5)]
    print(f"{villa} {side} {name:13s}| shown {s:.2f} of {t:.1f} m, wrong {w:.2f} of {d:.1f} m drawn | walls moved 1.0 m {moved[0]:.2f}, 2.5 m {moved[1]:.2f} | walls cut out: {len(marks(on & ~cut)) * .1:.1f} m drawn", flush=True)
