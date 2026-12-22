"""Controls that must fail, for Crane's frozen rule C (crane_far_two.py). Simulated. Truth only scores; the plans of other houses only make controls.
  for f in results/neon/*far20_*_aim*.npz; do ~/ai-bridge/slot.sh .venv/bin/python sim/lab/otter_far_controls.py $f; done
Depth: under 6 m only, unless the file name holds "aim" (all depths).
  real       rule C lines against this house's own walls, both floors (crane_far_two.score); 95 % range from 1000 redraws of 1 m blocks of lanes
  moved      the truth moved 1.0 and 2.5 m
  other      the same lines against the walls of each other house G501 to G505
  average    no radar: the same number of lines put where walls stand most often in the other houses, same side
  tones      the scan with its tones in random order (one order for all pairs)
  places     the scan with the echoes dealt to random antenna places
  second     the real lines scored again by a separate few lines of code straight from the house file"""
import sys, os, re, importlib, hashlib; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_two as T
S, R = T.S, T.R
assert hashlib.sha256(open("sim/lab/crane_far_two.py", "rb").read()).hexdigest()[:8] == "049a1bee"
TMP = "/tmp/claude-1000/s/314614984985/scratchpad/ctl"; HOUSES = ("G501", "G502", "G503", "G504", "G505"); BOTH = ("ground", "up")


def walls(h, side): return S.walls_of(h, side) + S.walls_of(h, side, True)


for path in sys.argv[1:]:
    h, side, kind = re.search(r"raw_hollow_(\w+?)_(west|east|front|back)_far20_(\w+)\.npz", path).groups()
    LIM = 99.0 if "aim" in path else 6.0
    other = {o: walls(o, side) for o in HOUSES if o != h}

    def cut(q, M, W):
        """lines and walls under the depth limit"""
        d = lambda v: T.from_face(q, v)
        return dict(q, W=[w for w in W if d(w["at"]) < LIM]), [(k, p) for k, p in M if d(p) < LIM]

    q, M = T.face(path); own = q["W"]; Q, m = cut(q, M, own)
    real = T.score(Q, m, BOTH); sh = lambda a: a[0] / max(a[1], 1); wr = lambda a: a[2] / a[3] if a[3] else float("nan")
    block = (np.arange(len(q["u"])) // 10)
    P = [[z for z in zs if not T.unseen_depth(q, T.from_face(q, z))] for zs in R.places(Q)]; got = {}
    for k, p in m: got.setdefault(k, []).append(p)
    rows = np.array([[sum(any(abs(z - p) <= .2 for p in got.get(k, [])) for z in zs), len(zs), sum(not any(abs(z - p) <= .3 for z in zs) for p in got.get(k, [])), len(got.get(k, []))] for k, zs in enumerate(P)], float)
    by = np.array([rows[block == b].sum(0) for b in range(block.max() + 1)]); rng = np.random.default_rng(7)
    boot = np.array([by[rng.integers(0, len(by), len(by))].sum(0) for _ in range(1000)])
    lo = lambda x: f"{np.nanpercentile(x, 2.5):.2f} to {np.nanpercentile(x, 97.5):.2f}"
    with np.errstate(invalid="ignore", divide="ignore"):
        rs, rw = lo(boot[:, 0] / boot[:, 1]), lo(boot[:, 2] / boot[:, 3])
    print(f"== {h} {side} {kind}, depths under {LIM:g} m\nreal     shown {sh(real):.2f} ({rs}) of {real[1] * .1:.1f} m, wrong {wr(real):.2f} ({rw}) of {real[3] * .1:.1f} m")
    for z in (1., 2.5):
        a = T.score(Q, m, BOTH, z); print(f"moved {z} shown {sh(a):.2f}, wrong {wr(a):.2f}")
    for o, W in other.items():
        a = T.score(*cut(q, M, W), BOTH); print(f"other {o} shown {sh(a):.2f}, wrong {wr(a):.2f}")

    # average plan: share of the other houses with a wall at (lane, depth from the face, 0.2 m steps)
    depth = np.arange(.7, min(LIM, q["deep"] - .6), .2); score = np.zeros((len(q["u"]), len(depth)))
    for W in other.values():
        for k, zs in enumerate(R.places(dict(q, W=W))):
            for z in zs:
                score[k] += np.abs(depth - T.from_face(q, z)) <= .1
    score += 1e-3 * np.array([((score > 0).mean(0))] * len(q["u"]))
    score[:, [T.unseen_depth(q, d) for d in depth]] = 0
    order = np.argsort(-score, axis=None, kind="stable")[:len(m)]
    A = [(int(k), float(q["deep"] - depth[j] if q["flip"] else depth[j])) for k, j in zip(*np.unravel_index(order, score.shape))]
    a = T.score(Q, A, BOTH); print(f"average  shown {sh(a):.2f}, wrong {wr(a):.2f} ({a[3] * .1:.1f} m, no radar)")

    d = dict(np.load(path)); n = len(d["tx"])
    for name, key in (("tones", "freq"), ("places", "place")):
        r = np.random.default_rng(11); H = d["H_hollow"][:, r.permutation(d["H_hollow"].shape[1])] if key == "freq" else d["H_hollow"][r.permutation(n)]
        os.makedirs(f"{TMP}/{name}", exist_ok=True); p = f"{TMP}/{name}/{os.path.basename(path)}"; np.savez(p, **dict(d, H_hollow=H))
        q2, M2 = T.face(p); S.walls_of(h, side); a = T.score(*cut(q2, M2, own), BOTH); os.remove(p)
        print(f"{name:8s} shown {sh(a):.2f}, wrong {wr(a):.2f} ({a[3] * .1:.1f} m drawn)")

    # second scorer: own loop, straight from the house walls
    hit = total = wrong = 0
    for k, x in enumerate(q["u"]):
        zs = sorted(w["at"] for w in own if w["a"] < x < w["b"] and T.from_face(q, w["at"]) < LIM and not any(a0 < x < a1 for a0, a1 in w["doors"]) and min(abs(T.from_face(q, w["at"]) - g) for g in (q["gap"], 2 * q["gap"])) > .25)
        zs = [z for i, z in enumerate(zs) if i == 0 or z - zs[i - 1] > .2]
        mine = [p for kk, p in m if kk == k]; total += len(zs); hit += sum(any(abs(z - p) <= .2 for p in mine) for z in zs); wrong += sum(all(abs(z - p) > .3 for z in zs) for p in mine)
    print(f"second   shown {hit / max(total, 1):.2f}, wrong {wrong / len(m) if m else float('nan'):.2f}", flush=True)
