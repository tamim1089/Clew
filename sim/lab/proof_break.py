"""Own recount of sim/lab/claude_wall_rule.py, written to break it. Simulated. Only the focusing is shared (crane_factory);
peak picking, runs, limit, drawing and scoring are rewritten here from the rule's description.
  proof_break.py <what> G501 G505 ...      what: house | fixed | dist+10 | dist-10 | nomask | yard
house: outer wall from the house file (the rule as frozen). fixed: 0.20 m, permittivity 5.07 for every house.
auto: standoff read from the scan. width+10 / width-10: house width between the two scan lines wrong by 10 cm.
noise+10: receiver noise 10 dB worse than the 1 microwatt budget. dist+10 / dist-10: the focusing believes the antennas are 10 cm further / nearer. nomask: outer window and door positions
not taken from the house file. yard: the trace with the garden left in (files _none_, G502 only)."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, proof_fixed_wall as W
WIDTH = 15.


def est(H, tx, rx, freqs):
    """Standoff read from the scan itself: first strong echo of the near pairs."""
    d = rx - tx; close = np.abs(d[:, 0]) < .15; n = 8192; L = np.arange(n) * 299792458. / (n * (freqs[1] - freqs[0]))
    P = np.abs(np.fft.ifft(H[close] * np.blackman(H.shape[1])[None], n=n, axis=1)); k0, k1 = np.searchsorted(L, [.8, 4.]); out = []
    for p, (dx, _, dz) in zip(P[:, k0:k1], d[close]):
        j = next(i for i in range(1, len(p) - 1) if p[i] >= p[i - 1] and p[i] >= p[i + 1] and p[i] > p.max() / 2)
        out.append(np.sqrt(max(L[k0 + j] ** 2 - dx ** 2 - dz ** 2, 0)) / 2)
    a = float(np.median(out)); print(f"       standoff read from the scan: {a:.3f} m", flush=True); return a


def focus(what):
    src = F.src
    def sub(a, b, n=1):
        nonlocal src
        assert src.count(a) == n, (a, src.count(a)); src = src.replace(a, b)
    if what == "fixed":
        sub('eps_out = V.HB_EPS * V.EPSF.get("out", 1.0)', f"eps_out = {W.MID!r}"); sub("t_out = V.EXT_T", "t_out = 0.20")
    if what.startswith("dist"):
        sub('a_dist = float(q["dist"])', f'a_dist = float(q["dist"]) + {int(what[4:]) / 100}')
    if what == "nomask":
        sub('o.get("windows", [])', "[]"); sub('o.get("doors", [])', "[]", 2)
    if what == "auto":
        sub('a_dist = float(q["dist"])', "a_dist = EST(H, tx, rx, freqs)")
    if what.startswith("noise"):
        sub("P_INST, G_RX, NF_DB, KT = 1e-6,", f"P_INST, G_RX, NF_DB, KT = {10 ** (-6 - int(what[5:]) / 10):.3g},")
    ns = dict(F.ns); ns["EST"] = est; exec(src, ns)
    return ns["focus_side_fullband"]


def levels(fn, house, tag):
    out = {}
    for side in ("west", "east"):
        V, x, d, M, _ = fn(f"results/neon/raw_hollow_{house}_{side}_d100_{tag}_fb40.npz", house, side)
        u = np.arange(.5, V.OUT["depth"] - .5, .1); gx = np.arange(.6, 14.4, .03); A = np.full((len(u), len(gx)), -999.)
        for k, p in enumerate(u):
            col = M[int(np.argmin(np.abs(x - p)))]
            outer = np.nanmax(np.interp(np.arange(-.15, .25, .03), d, col, left=np.nan, right=np.nan))
            a = np.interp(gx if side == "west" else WIDTH - gx, d, col, left=np.nan, right=np.nan) - outer
            A[k] = np.where(np.isfinite(a), a, -999.)
        out[side] = A
    walls = [w for w in V.WALLS if w["axis"] == "y" and w["z"][0] < .1 and w.get("grp") == "in"]
    return u, gx, out["west"], out["east"], walls


def draw(u, gx, Aw, Ae):
    A = np.maximum(Aw, Ae); top = A.max(1); lim = max(np.percentile(top[top > -900], 75) - 7., -46.)
    n, m = A.shape
    peak = np.zeros((n, m), bool)
    for k in range(n):
        for j in np.flatnonzero(A[k] > lim):
            peak[k, j] = A[k, j] >= A[k, max(0, j - 8):j + 9].max()
    marks = []
    for j in range(m):
        lanes = [k for k in range(n) if peak[k, max(0, j - 2):j + 3].any()]
        run = []
        for k in lanes + [10 ** 9]:
            if run and k - run[-1] > 2:
                if len(run) >= 8:
                    marks += [(q, gx[j] + (-.15 if Aw[q, j] >= Ae[q, j] else .15)) for q in run if peak[q, j]]
                run = []
            run.append(k)
    return float(lim), marks


def score(u, walls, marks, move=0.):
    here = lambda p: [w["at"] + move for w in walls if w["a"] < p < w["b"] and not any(a < p < b for a, b in w["doors"])]
    door = lambda p: [w["at"] + move for w in walls if w["a"] < p < w["b"] and any(a < p < b for a, b in w["doors"])]
    by = {}
    for k, q in marks: by.setdefault(k, []).append(q)
    pairs = [(k, at) for k, p in enumerate(u) for at in here(p)]
    shown = sum(any(abs(q - at) <= .2 for q in by.get(k, [])) for k, at in pairs) / len(pairs)
    bad = [(k, q) for k, q in marks if not any(abs(q - at) <= .3 for at in here(u[k]))]
    atdoor = sum(any(abs(q - at) <= .3 for at in door(u[k])) for k, q in bad)
    return shown, len(bad) / max(len(marks), 1), len(marks) * .1, atdoor * .1, (len(bad) - atdoor) * .1


if __name__ == "__main__":
    what, houses = sys.argv[1], sys.argv[2:]
    if what.startswith("width"):
        WIDTH = 15. + int(what[5:]) / 100
    fn = focus(what)
    for h in houses:
        u, gx, Aw, Ae, walls = levels(fn, h, "none" if what == "yard" else "noext")
        lim, M = draw(u, gx, Aw, Ae); s, w, d, atd, noth = score(u, walls, M); a, b = score(u, walls, M, 1.)[0], score(u, walls, M, 2.5)[0]
        alive = s >= .5 and w <= .3 and max(a, b) < s / 2
        print(f"{what:6s} {h}: limit {lim:.1f}, shown {s:.3f} wrong {w:.3f}, drawn {d:.1f} m (wrong: {atd:.1f} m at doors, {noth:.1f} m where nothing is), moved {a:.2f}/{b:.2f} -> {'alive' if alive else 'dead'}", flush=True)
