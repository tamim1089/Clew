"""Hawk (upstairs): can two antenna heights tell an upstairs line from a ground one? Simulated, pole files from 20 m.
Each wall: where its line sits in the lower antenna pairs alone and in the upper pairs alone (only lanes with no wall of the
other floor within 0.5 m). Each line the frozen rule draws (all pairs): called upstairs when the lower pairs read it more than
0.035 m deeper (half of the 0.07 m predicted in far_up_prediction.md), else ground; no answer without a peak in both halves.
Truth only grades. The G502 run was made after its score; the G503 run was predicted first (far_up_prediction3.md).
  upstairs_sign.py G502 west front        upstairs_sign.py G503 front"""
import sys, os, importlib
import numpy as np
sys.path[:0] = ["sim", "sim/lab"]
import upstairs_far as UF
import upstairs_score as U

LIMIT, NEAR = 0.035, 0.15


def side_map(f, villa, side):
    """upstairs_far.side_map for any villa (west or front)"""
    V, x, d, M, _ = UF.FOCUS[False](f, villa, side)
    along, deep = (15.0, V.OUT["depth"]) if side == "front" else (V.OUT["depth"], 15.0)
    u = np.arange(.5, along - .5, .1); v = np.arange(.6, deep - .6, .03)
    col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
    wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u])
    return u, v, np.nan_to_num(np.array([col(p, v) for p in u]) - wall[:, None], nan=-999.)


def walls(villa, floor, side):
    os.environ.update(HARD="1", VILLA=villa, SIDE="west")
    import villa as V
    importlib.reload(V)
    axis = "x" if side == "front" else "y"
    pick = (lambda z: z > 3) if floor == "up" else (lambda z: z < .1)
    return [dict(w, axis="y") for w in V.WALLS if w.get("grp") == "in" and w["axis"] == axis and pick(w["z"][0])]


def fine(col, v, k):
    a, b, c = col[k - 1], col[k], col[k + 1]
    return v[k] + .03 * .5 * (a - c) / (a - 2 * b + c - 1e-12)


def peak(col, v, at):
    """depth of the local peak nearest to `at`, refined between samples; None if there is none within NEAR"""
    i = np.flatnonzero((col[1:-1] >= col[:-2]) & (col[1:-1] > col[2:])) + 1
    i = i[np.abs(v[i] - at) <= NEAR]
    return fine(col, v, i[np.argmin(np.abs(v[i] - at))]) if len(i) else None


def per_wall(u, v, A0, A1, up, gr):
    for floor, mine, theirs in (("ground", gr, up), ("up", up, gr)):
        for w in mine:
            shared = np.zeros(len(u), bool)
            for q in theirs:
                if abs(q["at"] - w["at"]) <= .5:
                    shared |= (u > q["a"]) & (u < q["b"])
            lanes = np.flatnonzero(U.lanes(u, [w])[0] & ~shared)
            j = (v >= w["at"] - .3) & (v <= w["at"] + .9)
            got = []
            for k in lanes:
                a, b = A0[k, j], A1[k, j]
                ia, ib = int(a.argmax()), int(b.argmax())
                if 0 < ia < len(a) - 1 and 0 < ib < len(b) - 1 and max(a[ia], b[ib]) > -40:
                    got.append((fine(a, v[j], ia), fine(b, v[j], ib)))
            head = f"  {floor:6s} {w['name']:12s} at {w['at']:6.2f} m:"
            if len(got) < 3:
                print(f"{head} no line in the window ({len(lanes)} own lanes)")
                continue
            g = np.array(got); d = g[:, 0] - g[:, 1]
            print(f"{head} {len(g):3d} lanes | depth lower {np.median(g[:, 0]):6.2f}, upper {np.median(g[:, 1]):6.2f}, lower minus upper "
                  f"{np.median(d):+.3f} (quarter to three quarters {np.percentile(d, 25):+.3f} to {np.percentile(d, 75):+.3f})")


def main(villa, sides):
    total = {}
    for side in sides:
        f = f"results/neon/raw_hollow_{villa}_{side}_far20_pole.npz"
        u, v, A = side_map(f, villa, side)
        lim, M = U.R.draw(u, v, A, np.full(A.shape, -999.))
        q = dict(np.load(f))
        half = []
        os.makedirs(UF.S, exist_ok=True)
        for z in (2.3, 2.8):
            m = (np.abs(q["tx"][:, 2] - z) < .01) & (np.abs(q["rx"][:, 2] - z) < .01)
            p = f"{UF.S}/raw_hollow_{villa}_{side}_h{int(z * 10)}.npz"
            np.savez(p, H_hollow=q["H_hollow"][m], tx=q["tx"][m], rx=q["rx"][m], freqs=q["freqs"], dist=q["dist"])
            half.append(side_map(p, villa, side)[2])
            os.remove(p)
        up, gr = walls(villa, "up", side), walls(villa, "ground", side)
        print(f"{villa} {side}: frozen rule draws {len(M) * .1:.1f} m at limit {lim:.1f} dB")
        per_wall(u, v, half[0], half[1], up, gr)
        hu, hg = U.lanes(u, up), U.lanes(u, gr)
        for k, drawn in M:
            on = lambda W, has: any(has[n, k] and abs(drawn - w["at"]) <= .3 for n, w in enumerate(W))
            truth = {(True, False): "upstairs wall", (False, True): "ground wall", (True, True): "both floors", (False, False): "no wall"}[(on(up, hu), on(gr, hg))]
            a, b = (peak(h[k], v, drawn + U.R.SHIFT) for h in half)
            said = "no answer" if a is None or b is None else "upstairs" if a - b > LIMIT else "ground"
            total.setdefault(truth, {}).setdefault(said, 0)
            total[truth][said] += 1
    for truth, d in sorted(total.items()):
        n = sum(d.values())
        print(f"{truth:14s} {n * .1:5.1f} m drawn | " + ", ".join(f"called {s}: {c * .1:.1f} m ({c / n:.0%})" for s, c in sorted(d.items())))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
