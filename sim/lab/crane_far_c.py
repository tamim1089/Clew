"""Rule C for the far scans: a line means "a wall is here, floor unknown"; a second height gives it a floor. Simulated. Truth only scores. Tuned on G502 west and front pole only.
  Lines: the frozen far rule B's maps (depth zero on the face's own echo), one fixed limit C_LIMIT against the face, drawn 15 cm nearer.
  Ping-pong between garden wall and house dropped at 1 and 2 garden depths; garden depth = distance to the house minus the 20 m the radar stands from the garden wall (a tape measure gives it), not guessed from the echoes.
  Floor: a line also in the same side's low file (1.2 and 1.5 m, its beam never reaches 3.5 m) is "ground"; also in the drone file (4.5 and 6.0 m) is "upstairs"; both or neither is "floor unknown". Same lane, within 0.2 m.
Scored against the walls of both floors: shown = share of the true wall places (per lane, places within 0.2 m counted once) with a line within 0.20 m; wrong = lines with no wall of either floor within 0.30 m.
  python sim/lab/crane_far_c.py tune                          the limit, on G502 west and front pole
  python sim/lab/crane_far_c.py <far20 file> [more files]     A, B, C scored against both floors, with the walls-cut control; floors where a low or drone file of that side is given"""
import sys, re; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings, crane_far_score as S, crane_controls as C; warnings.filterwarnings("ignore")
C_LIMIT = -32.; STAND = 20.

def load(f):
    h, side, kind = re.search(r"raw_hollow_(\w+?)_(west|east|front|back)_far20_(\w+)\.npz", f).groups()
    u, v, deep, flip, A0, Az, z0, g = S.one(f, h, side); W = S.walls_of(h, side) + S.walls_of(h, side, True)
    return dict(h=h, side=side, kind=kind, u=u, v=v, deep=deep, flip=flip, A0=A0, Az=Az, g=g, W=W, gap=float(np.load(f)["dist"]) - STAND)

def lines(q, rule, lim=C_LIMIT, cut=None):
    A = q["A0"] if rule == "A" else q["Az"]
    if cut is not None: A = np.where(cut, -999., A)
    none = np.full(A.shape, -999.); maps = (none, A) if q["flip"] else (A, none)
    g = q["gap"] if rule == "C" else q["g"]; gh = [(0, q["deep"]), (g, q["deep"])] if q["flip"] else [(g, q["deep"]), (0, q["deep"])]
    if rule != "C": return S.draw(rule, q["u"], q["v"], *maps, gh)[1]
    old = S.B_LIMIT; S.B_LIMIT = lim; M = S.draw("B", q["u"], q["v"], *maps, gh)[1]; S.B_LIMIT = old; return M

def places(q, shift=0.):
    out = []
    for k, x in enumerate(q["u"]):
        p = sorted(w["at"] + shift for w in q["W"] if w["a"] < x < w["b"] and not C.near(np.array([x]), w["doors"], 0)[0]); m = []
        for z in p:
            if not m or z - m[-1] > .2: m.append(z)
        out.append(m)
    return out

def score(q, M, shift=0.):
    P = places(q, shift); got = {}
    for k, p in M: got.setdefault(k, []).append(p)
    n = sum(map(len, P)); hit = sum(any(abs(z - p) <= .2 for p in got.get(k, [])) for k, m in enumerate(P) for z in m)
    wrong = [not any(abs(z - p) <= .3 for z in P[k]) for k, p in M]
    return hit / n, float(np.mean(wrong)) if M else 0., n * .1, len(M) * .1

def walls_cut(q):
    cut = np.zeros(q["A0"].shape, bool)
    for w in q["W"]: cut |= ((q["u"] > w["a"]) & (q["u"] < w["b"]))[:, None] & (np.abs(q["v"] - w["at"]) <= .4)[None, :]
    return cut

if __name__ == "__main__":
    if sys.argv[1] == "tune":
        Q = [load(f"results/neon/raw_hollow_G502_{s}_far20_pole.npz") for s in ("west", "front")]
        for lim in (-34, -32, -30, -28, -26, -24, -22):
            out = []
            for q in Q:
                s, w, t, d = score(q, lines(q, "C", lim)); e = len(lines(q, "C", lim, walls_cut(q))) * .1; out.append(f"{q['side']}: shown {s:.2f} wrong {w:.2f}, {d:.1f} m drawn, walls cut {e:.1f} m")
            print(f"limit {lim}: " + " | ".join(out))
    else:
        Q = [load(f) for f in sys.argv[1:]]
        for q in Q:
            if q["kind"] != "pole": continue
            for rule in "ABC":
                M = lines(q, rule); s, w, t, d = score(q, M); m = [score(q, M, z)[0] for z in (1., 2.5)]
                print(f"{q['h']} {q['side']} pole {rule}: both floors shown {s:.2f} of {t:.1f} m, wrong {w:.2f} of {d:.1f} m | walls moved 1.0 m {m[0]:.2f}, 2.5 m {m[1]:.2f} | walls cut: {len(lines(q, rule, cut=walls_cut(q)))*.1:.1f} m drawn")
            others = {o["kind"]: lines(o, "C") for o in Q if o["h"] == q["h"] and o["side"] == q["side"] and o["kind"] in ("low", "drone")}
            if others:
                M = lines(q, "C"); tag = {}
                for k, p in M:
                    seen = [kd for kd, N in others.items() if any(j == k and abs(r - p) <= .2 for j, r in N)]
                    tag[(k, p)] = "ground" if seen == ["low"] else "upstairs" if seen == ["drone"] else "unknown"
                for name, upper in (("ground", False), ("upstairs", True)):
                    mine = [x for x, t_ in tag.items() if t_ == name]; W = S.walls_of(q["h"], q["side"], upper)
                    right = sum(any(w["a"] < q["u"][k] < w["b"] and abs(w["at"] - p) <= .3 for w in W) for k, p in mine)
                    print(f"   labelled {name}: {len(mine)*.1:.1f} m, on a wall of that floor {right*.1:.1f} m")
