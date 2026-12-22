"""Hawk (upstairs): the frozen upstairs score (sim/lab/upstairs_score.py, unchanged) on scans from 20 m. Simulated.
Changed, because the frozen one was written for 1.0 m: the range is read modulo the tone repeat (the edits of crane_far_score.py);
each file is one side, so the opposite map is empty; walls running left to right (front file) are handed to the frozen scorer renamed
to axis y. The rule, the tolerances and the controls are the frozen ones.
  upstairs_far.py check                 ground walls, west pole file: must give the 0.68 / 0.50 reported for claude's rule
  upstairs_far.py score <file> [..]     upstairs walls, without and with the door lanes blanked (primary: without)
  upstairs_far.py heights <file>        where each line sits when only the lower or only the upper antenna pairs are used"""
import sys, os, re, inspect, importlib
import numpy as np
sys.path[:0] = ["sim", "sim/lab"]
import upstairs_score as U

S = "/tmp/claude-1000/s/314614984985/scratchpad/far"


def far_focus(blank_doors):
    src = inspect.getsource(U.H.focus_side_fullband)

    def put(a, b, n=1):
        nonlocal src
        assert src.count(a) == n, (a, src.count(a))
        src = src.replace(a, b)
    put("ds = np.arange(0.45, L_depth - 0.55, DG)", "ds = np.arange(-0.21, L_depth - 0.55, DG)")
    put("- cos_th)\n", "- cos_th) * (Dj[None, :] > 0)\n")
    if not blank_doors:
        put(' & ~near(xc, o.get("doors", []), 0.3)', "")
    put("idx = L_mat / dL\n", "idx = (L_mat / dL) % nfft\n")
    put("i0 = np.clip(np.floor(idx).astype(np.int64), 0, nfft - 2)", "i0 = np.floor(idx).astype(np.int64) % nfft", 2)
    put("np.take_along_axis(P, i0 + 1, 1)", "np.take_along_axis(P, (i0 + 1) % nfft, 1)")
    put("ok = (idx >= 0) & (idx < nfft - 1)\n", "ok = True\n")
    put("idx = L_tot / dL\n", "idx = (L_tot / dL) % nfft\n")
    put("np.take_along_axis(P_k, i0 + 1, 1)", "np.take_along_axis(P_k, (i0 + 1) % nfft, 1)")
    put("* ((idx >= 0) & (idx < nfft - 1))", "")
    ns = dict(U.H.__dict__)
    exec(src, ns)
    return ns["focus_side_fullband"]


FOCUS = {b: far_focus(b) for b in (False, True)}


def side_of(f):
    return re.search(r"raw_hollow_G502_(west|east|front|back)_", os.path.basename(f)).group(1)


def side_map(f, side, blank=False):
    """the steps of upstairs_score.sides, for one side"""
    V, x, d, M, _ = FOCUS[blank](f, "G502", side)
    Dp = V.OUT["depth"]
    along, deep = (15.0, Dp) if side in ("front", "back") else (Dp, 15.0)
    u = np.arange(.5, along - .5, .1); v = np.arange(.6, deep - .6, .03)
    col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
    wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u])
    A = np.array([col(p, deep - v if side in ("east", "back") else v) for p in u]) - wall[:, None]
    return u, v, np.nan_to_num(A, nan=-999.)


def walls(floor, side):
    os.environ.update(HARD="1", VILLA="G502", SIDE="west")
    import villa as V
    importlib.reload(V)
    axis = "x" if side in ("front", "back") else "y"
    pick = (lambda z: z > 3) if floor == "up" else (lambda z: z < .1)
    return [dict(w, axis="y") for w in V.WALLS if w.get("grp") == "in" and w["axis"] == axis and pick(w["z"][0])]


def score(f, floor, blank=False):
    side = side_of(f)
    assert side in ("front", "west"), "written for the front and west files"
    u, v, A = side_map(f, side, blank)
    W, G = walls(floor, side), walls("ground", side)
    tot = U.lanes(u, W).sum() * .1
    U.report(f"{os.path.basename(f)[11:-4]} {floor} walls ({tot:.1f} m){' [doors blanked]' if blank else ''}", u, v, A, np.full(A.shape, -999.), W, G if floor == "up" else None)
    lim, M = U.R.draw(u, v, A, np.full(A.shape, -999.))
    s = U.E.score(u, W, M)[0]
    print(f"    shown {s * tot:.1f} of {tot:.1f} m; per wall:", ", ".join(
        f"{w['name']} {sum(any(abs(p - w['at']) <= .2 for kk, p in M if kk == k) for k in np.flatnonzero(h)) * .1:.1f}/{h.sum() * .1:.1f}"
        for w, h in zip(W, U.lanes(u, W))), flush=True)


def heights(f):
    """same lane, peak depth of each wall's line, lower antenna pairs against upper ones"""
    os.makedirs(S, exist_ok=True)
    q = dict(np.load(f))
    zs = sorted({round(float(z), 2) for z in q["tx"][:, 2]})
    side = side_of(f)
    maps = {}
    for z in zs:
        m = (np.abs(q["tx"][:, 2] - z) < .01) & (np.abs(q["rx"][:, 2] - z) < .01)
        p = f"{S}/raw_hollow_G502_{side}_h{int(round(z * 10))}.npz"
        np.savez(p, H_hollow=q["H_hollow"][m], tx=q["tx"][m], rx=q["rx"][m], freqs=q["freqs"], dist=q["dist"])
        maps[z] = side_map(p, side)
        os.remove(p)
    u, v, A0 = maps[zs[0]]; _, _, A1 = maps[zs[1]]
    for floor, other in (("ground", "up"), ("up", "ground")):
        theirs = walls(other, side)
        for w in walls(floor, side):
            # only lanes where no wall of the other floor stands within 0.5 m of this one, or the line could be that wall's
            shared = np.zeros(len(u), bool)
            for q in theirs:
                if abs(q["at"] - w["at"]) <= .5:
                    shared |= (u > q["a"]) & (u < q["b"])
            lanes = np.flatnonzero(U.lanes(u, [w])[0] & ~shared)
            j = (v >= w["at"] - .3) & (v <= w["at"] + .9)
            if not j.any() or not len(lanes):
                continue
            got = []
            for k in lanes:
                a, b = A0[k, j], A1[k, j]
                ia, ib = int(a.argmax()), int(b.argmax())
                if 0 < ia < len(a) - 1 and 0 < ib < len(b) - 1 and max(a[ia], b[ib]) > -40:      # a real peak inside the window in both
                    fine = lambda y, i: v[j][i] + .03 * .5 * (y[i - 1] - y[i + 1]) / (y[i - 1] - 2 * y[i] + y[i + 1] - 1e-12)
                    got.append((fine(a, ia), fine(b, ib), a[ia], b[ib]))
            if len(got) >= 3:
                g = np.array(got)
                print(f"  {floor:6s} {w['name']:12s} at {w['at']:6.2f} m: {len(g):3d} lanes | depth {zs[0]} m {np.median(g[:, 0]):6.2f}, {zs[1]} m {np.median(g[:, 1]):6.2f}, "
                      f"lower minus upper {np.median(g[:, 0] - g[:, 1]):+.3f} (quarter to three quarters {np.percentile(g[:, 0] - g[:, 1], 25):+.3f} to {np.percentile(g[:, 0] - g[:, 1], 75):+.3f}) | level {np.median(g[:, 2]):.0f} / {np.median(g[:, 3]):.0f} dB", flush=True)
            else:
                print(f"  {floor:6s} {w['name']:12s} at {w['at']:6.2f} m: no line in the window ({len(lanes)} own lanes)", flush=True)


if __name__ == "__main__":
    mode, files = sys.argv[1], sys.argv[2:]
    if mode == "check":
        score("results/neon/raw_hollow_G502_west_far20_pole.npz", "ground", blank=True)
    for f in files:
        if mode == "score":
            score(f, "up")
            score(f, "up", blank=True)
        else:
            heights(f)
