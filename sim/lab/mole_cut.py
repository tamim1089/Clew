"""Mole: cut doorways out of the lines the frozen wall rule draws from the high rows, by asking the low rows the same question. Simulated.
Lines: claude_wall_rule.py (frozen, sha 93b79533), rows 2.0 and 2.3 m. Along each line the front-only strip solver (doors9_front.joint) is run twice, on the high rows and on the low rows of the same side.
  python mole_cut.py solve G503 x|y      per line solve, kept in the scratchpad (y = walls seen from west and east, x = from front and back). Rerun until "done".
  python mole_cut.py try G502:y G503:y   practice table over choices"""
import os, sys, hashlib, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
C_DIR = "/tmp/claude-1000/s/314614984985/scratchpad/molecut"
LOW = (0.5, 0.8, 1.2, 1.5); SIDES = dict(y=("west", "east"), x=("front", "back"))


def villa(h):
    os.environ.update(VILLA=h, HARD="1", SIDE="west"); import importlib, villa as V; importlib.reload(V); return V


def drawn(h, axis):
    """marks of the frozen rule: (place along the wall, side, echo depth from that side, drawn depth in wall coordinates)"""
    assert hashlib.sha256(open("sim/lab/claude_wall_rule.py", "rb").read()).hexdigest()[:16] == "93b795336bb97c44"
    import claude_wall_rule as R
    if axis == "y":
        import claude_own_level as O; u, v, A, B = O.maps(h)
    else:
        import claude_wall_rule_fb as F; u, v, A, B = F.maps(h)
    lim, _ = R.draw(u, v, A, B); on = R.C.on_at(np.maximum(A, B), lim)
    V = villa(h); far = 15.0 if axis == "y" else float(V.OUT["depth"])
    out = []
    for k, j in zip(*np.nonzero(on)):
        first = A[k, j] >= B[k, j]; peak = v[j] if first else far - v[j]
        out.append((float(u[k]), SIDES[axis][0 if first else 1], float(peak), float(v[j] + (-R.SHIFT if first else R.SHIFT))))
    return out


def lines(M):
    """marks of one side into lines: one depth (gaps over 0.15 m split), then stretches (gaps over 0.45 m split)"""
    out = []
    for side in sorted({m[1] for m in M}):
        S = sorted((m for m in M if m[1] == side), key=lambda m: m[2]); g = [[S[0]]]
        for m in S[1:]:
            (g.append([m]) if m[2] - g[-1][-1][2] > 0.15 else g[-1].append(m))
        for q in g:
            q.sort(); t = [[q[0]]]
            for m in q[1:]:
                (t.append([m]) if m[0] - t[-1][-1][0] > 0.45 else t[-1].append(m))
            out += [(side, float(np.median([m[2] for m in s])), s) for s in t]
    return out


def scan(h, side, high, rng):
    import oneside as O
    p = f"results/neon/raw_hollow_{h}_{side}_d100_noext_fb40.npz" if high else f"results/neon/raw_hollow_{h}_{side}_low_v1_base.npz"
    z = np.load(p); tx, rx, f = z["tx"].astype(float), z["rx"].astype(float), z["freqs"]; H = z["H_hollow"]; out = {}
    for row in ((2.0, 2.3) if high else LOW):
        m = (np.abs(tx[:, 2] - row) < .01) & (np.abs(rx[:, 2] - row) < .01); assert m.any(), (p, row)
        out[row] = (O.add_noise(H[m], f, O.t_eq(tx, m), rng)[0], tx[m, 0], rx[m, 0], f, np.zeros(m.sum())), float(z["dist"])
    return out


def solve(h, axis):
    os.makedirs(C_DIR, exist_ok=True)
    p = f"{C_DIR}/{h}_{axis}.pkl"; L = lines(drawn(h, axis))
    got = pickle.load(open(p, "rb")) if os.path.exists(p) else {}
    V = villa(h)
    import doors9_front as F, doors6_solve as S
    SC = {}; rng = np.random.default_rng(int(h[1:]))
    for i, (side, D0, marks) in enumerate(L):
        if i in got:
            continue
        if side not in SC:
            SC[side] = scan(h, side, True, rng), scan(h, side, False, rng)
        hi, lo = SC[side]
        u = np.arange(min(m[0] for m in marks) - 0.35, max(m[0] for m in marks) + 0.36, 0.1)
        dist = hi[2.0][1]

        def g(sc, rows, off):
            return np.abs(F.joint([sc[r][0] for r in rows], D0 - 0.2 + off + dist, u, 0, V.HB_EPS, V.EXT_T, layers=S.LAYERS)) ** 2
        best = max((-0.1, 0.0, 0.1), key=lambda o: np.median(g(hi, (2.0, 2.3), o)))
        got[i] = dict(side=side, depth=D0, marks=marks, u=u, high=g(hi, (2.0, 2.3), best), low4=g(lo, LOW, best), low2=g(lo, (1.2, 1.5), best), off=best)
        pickle.dump(got, open(p + ".tmp", "wb")); os.replace(p + ".tmp", p)
        print(f"line {i + 1}/{len(L)} {side} depth {D0:.2f} along {u[0]:.1f}-{u[-1]:.1f}", flush=True)
    print("done", h, axis, len(L), "lines", flush=True)


def drops(q, low):
    """per mark: how far low-minus-high falls under the line's own solid parts, dB"""
    r = 10 * np.log10((q[low] + 1e-30) / (q["high"] + 1e-30))
    s = np.array([np.median(r[max(0, i - 2):i + 3]) for i in range(len(r))])
    ref = np.percentile(s, 75)
    return [(m, ref - np.interp(m[0], q["u"], s)) for m in q["marks"]]


def truth(h, axis, m):
    """what stands at a mark: doorway, wall, or neither"""
    V = villa(h) if truth.h != h else truth.V; truth.h, truth.V = h, V
    for w in V.WALLS:
        if w["z"][0] < .1 and w.get("grp") == "in" and w["axis"] == axis and abs(w["at"] - m[3]) <= .3:
            if any(a <= m[0] <= b for a, b in w["doors"]):
                return "door"
            if w["a"] < m[0] < w["b"]:
                return "wall"
    return "none"


truth.h = None


def call(h, axis, low, T, T2):
    got = pickle.load(open(f"{C_DIR}/{h}_{axis}.pkl", "rb")); out = []
    for q in got.values():
        for m, d in drops(q, low):
            out.append((truth(h, axis, m), "doorway" if d >= T else "can't tell" if d >= T2 else "wall", m, q["side"]))
    return out


def table(rows):
    c = {(t, k): sum(1 for a, b, *_ in rows if a == t and b == k) * 0.1 for t in ("door", "wall", "none") for k in ("wall", "can't tell", "doorway")}
    return c


if __name__ == "__main__":
    if sys.argv[1] == "solve":
        solve(sys.argv[2], sys.argv[3])
    else:
        houses = [a.split(":") for a in sys.argv[2:]]
        for low in ("low2", "low4"):
            for T in (4, 6, 8, 10, 12, 15):
                part = []
                for h, ax in houses:
                    c = table(call(h, ax, low, T, T))
                    dt = sum(c["door", k] for k in ("wall", "can't tell", "doorway")); wt = sum(c["wall", k] for k in ("wall", "can't tell", "doorway"))
                    part.append(f"{h}{ax}: doorway cut {c['door', 'doorway']:.1f} of {dt:.1f} m, wall cut {c['wall', 'doorway']:.1f} of {wt:.1f} m, nothing cut {c['none', 'doorway']:.1f}")
                print(f"{low} drop {T:2d} dB | " + " | ".join(part), flush=True)
