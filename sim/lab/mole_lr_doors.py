"""Mole: doorways in left-to-right walls (axis x) from the front and back walks. Frozen solver (doors6_solve / doors9_front, only places in front), frozen 3 dB mark line, widths 0.9 to 1.5 m.
  python mole_lr_doors.py predict              table and predictions from the house plan alone, no scan read
  python mole_lr_doors.py score G503           once per house, when its files are in results/neon (G503, G504: front and back rows 2.0 and 2.3 m; G502: front low rows)
  python mole_lr_doors.py score G503 --axis=y  code check on the up-down walls from the west and east files"""
import os, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
W = 15.0


def villa(v):
    os.environ.update(VILLA=v, HARD="1", JOINT="1")
    import doors5_vol as T
    return T.truth()


def predict():
    import subprocess
    from scipy.special import fresnel
    tot = {}
    for v in ("G502", "G503", "G504", "G505"):
        t = json.loads(subprocess.check_output([sys.executable, __file__, "plan", v]))
        D = t["D"]
        for q in t["doors"]:
            if q["axis"] != "x":
                continue
            m, w = (q["a"] + q["b"]) / 2, q["b"] - q["a"]
            between = {s: sum(1 for z in t["walls"] if z["axis"] == "x" and z["a"] < m < z["b"] and (z["at"] < q["at"] - .1 if s == "front" else z["at"] > q["at"] + .1)) for s in ("front", "back")}
            depth = dict(front=q["at"], back=D - q["at"])
            first = min(("front", "back"), key=lambda s: (between[s], depth[s]))
            R = depth[first] + 1.0
            dips = []
            for row in (2.0, 2.3):
                S, C = fresnel((2.1 - row) * 2 / np.sqrt(0.094 * R))
                a = np.hypot(0.5 - C, 0.5 - S) / np.sqrt(2)          # share of the wall echo left: the part above the door top
                r = 0.74 if q["shut"] else 0.0                        # wood leaf against block wall, -2.6 dB
                dips.append(-20 * np.log10(np.hypot(a, r * (1 - a))))
            call = "mark" if between[first] == 0 and dips[0] >= 3 else "no mark"
            print(f"{v} wall y={q['at']:5.2f} door at x={m:5.2f} width {w:.2f} {'shut' if q['shut'] else 'open'} | first: {first:5s} {depth[first]:4.1f} m deep, {between[first]} wall(s) before it | dip at 2.0 m {dips[0]:4.1f} dB, at 2.3 m {dips[1]:4.1f} dB | predict: {call}")
            tot.setdefault(v, []).append(call == "mark")
    for v, c in tot.items():
        print(v, "left-to-right doorways", len(c), "predicted marked", sum(c))


def load(path, rows_wanted, rng):
    import oneside as O
    z = np.load(path); tx, rx, f = z["tx"].astype(float), z["rx"].astype(float), z["freqs"]; H = z["H_hollow"]; out, dz = {}, {}
    for h in rows_wanted:
        m = (np.abs(tx[:, 2] - h) < .01) & (np.abs(rx[:, 2] - h) < .01)
        assert m.any(), (path, h)
        out[h] = (O.add_noise(H[m], f, O.t_eq(tx, m), rng)[0], tx[m, 0], rx[m, 0], f, float(z["dist"])); dz[h] = np.zeros(m.sum())
    return out, dz


def score(v, axis):
    t = villa(v)
    import doors6_wall as D, doors9_front as F
    D.S.joint = F.joint
    sides = ("front", "back") if axis == "x" else ("west", "east")
    rng = np.random.default_rng(int(v[1:])); SC = {}
    for s in sides:
        low_file = v == "G502"
        p = f"results/neon/raw_hollow_{v}_{s}_low_v1_base.npz" if low_file else f"results/neon/raw_hollow_{v}_{s}_d100_noext_fb40.npz"
        if not os.path.exists(p):
            print("no file for", s, p); continue
        SC[s], dz = load(p, (0.5, 0.8, 1.2, 1.5) if low_file else (2.0, 2.3), rng)
        D.DZ.update({(s, h): x for h, x in dz.items()})
    assert SC, "nothing to score"
    lo_rows = (0.5, 0.8, 1.2, 1.5) if v == "G502" else (2.0,)
    Dp = t["D"]; own = lambda s, at: dict(west=at, east=W - at, back=Dp - at, front=at)[s]
    L = [(w["axis"], w["at"], w["a"], w["b"]) for w in t["walls"]]; cands, per = [], {}
    for ax, at, a, b in L:
        if ax != axis or b - a < 1.5:
            continue
        sees = []
        for s in SC:
            d = own(s, at)
            if d > 12.2:
                continue
            fr = [(own(s, q), p, r) for x, q, p, r in L if x == ax]
            u, P, _, _ = D.solved_joint(SC[s], s, d, a, b, fr, list(lo_rows), [] if v == "G502" else [2.3])
            lo = [h for h in lo_rows if h in P]
            if lo:
                sees.append((s, u, P, lo))
        drop = lambda m, w: [np.nanmean([D.drop(P[h], u, m, w) for h in lo]) for s, u, P, lo in sees]
        for i, q in enumerate(t["doors"]):
            if q["axis"] == ax and abs(q["at"] - at) < .35 and a - .3 < (q["a"] + q["b"]) / 2 < b + .3:
                x = drop((q["a"] + q["b"]) / 2, q["b"] - q["a"]) if sees else []
                per[i] = {s: round(float(y), 1) for (s, *_), y in zip(sees, x)}
        if not sees:
            continue
        for w in D.WID:
            for m in np.arange(a + w / 2 + .05, b - w / 2, .1):
                x = drop(m, w)
                if np.isfinite(x).any():
                    cands.append((float(np.nanmean(x)), ax, at, float(m), w))
    marks, used, false = [], set(), 0
    for sc, ax, at, m, w in sorted(cands, reverse=True):
        if sc < 3:
            break
        if any(q[0] == ax and abs(q[1] - at) < .3 and abs(q[2] - m) < (q[3] + w) / 2 for q in marks):
            continue
        marks.append((ax, at, m, w))
        k = next((k for k, q in enumerate(t["doors"]) if k not in used and q["axis"] == ax and abs(q["at"] - at) < .35 and abs((q["a"] + q["b"]) / 2 - m) < .5), None)
        false += k is None
        if k is not None:
            used.add(k)
    n = 0
    for i, q in enumerate(t["doors"]):
        if q["axis"] != axis:
            continue
        n += 1
        print(f"  wall {q['at']:5.2f} door at {(q['a'] + q['b']) / 2:5.2f} {'shut' if q['shut'] else 'open'}: dip by side {per.get(i, 'wall not shown')}  {'NAMED' if i in used else 'missed'}")
    print(f"{v} axis {axis}: {len(used)} of {n} doorways named, {false} false marks")
    out = f"docs/debate/agents/mole/lr_{v}_{axis}.json"
    json.dump(dict(villa=v, axis=axis, named=len(used), doorways=n, false=false, per=per, marks=marks), open(out, "w"), default=float)


if __name__ == "__main__":
    if sys.argv[1] == "predict":
        predict()
    elif sys.argv[1] == "plan":
        t = villa(sys.argv[2]); print(json.dumps(dict(D=t["D"], doors=t["doors"], walls=t["walls"]), default=float))
    else:
        score(sys.argv[2], next((x.split("=")[1] for x in sys.argv if x.startswith("--axis=")), "x"))
