"""Front and back faces, left-to-right walls, with lines written before those scans existed
(docs/debate/agents/proof/q8_front_back_before.md). Simulated. Truth only scores and sorts.
Primary: the edge rule with one fixed outer wall (proof_fixed_wall). Beside it: Crane's peak rule, house's own value.
  python sim/lab/proof_front_back.py G502"""
import json, sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_factory as F, proof_edge_rule as E, crane_controls as C, proof_fixed_wall as W

SWEEP = np.arange(-60.0, -4.9, 0.5)


def sides(house):
    out = []
    for side in ("front", "back"):
        f = f"results/neon/raw_hollow_{house}_{side}_d100_noext_fb40.npz"
        q = np.load(f); assert float(q["dist"]) == 1.0 and sorted({round(float(z), 2) for z in q["tx"][:, 2]}) == [2.0, 2.3]
        V, x, d, M, _ = F.ns["focus_side_fullband"](f, house, side)
        Dp = V.OUT["depth"]; u = np.arange(.5, 15. - .5, .1); v = np.arange(.6, Dp - .6, .03)
        col = lambda p, grid: np.interp(grid, d, M[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
        wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u])
        out.append(np.nan_to_num(np.array([col(p, Dp - v if side == "back" else v) for p in u]) - wall[:, None], nan=-999.))
    return u, v, out


def run(house):
    walls = [dict(w, axis="y" if w["axis"] == "x" else "x") for w in C.plan(house)]      # score() counts axis "y"
    moved = [dict(w, at=w["at"] + 2.5) for w in walls]
    good = []
    for name, eps, edge in (("edge, fixed wall", W.MID, True), ("peak, own wall", None, False)):
        W.use(eps); u, v, (Af, Ab) = sides(house); M = E.marks(u, v, Af, Ab, edge)
        s, w, d = E.score(u, walls, M); m = E.score(u, moved, M)[0]
        print(f"{house} {name:17s} at {E.LIMIT} dB: shown {s:.2f} wrong {w:.2f} ({d:.1f} m drawn), walls moved 2.5 m shown {m:.2f}")
        if edge:
            old = E.LIMIT
            for T in SWEEP:
                E.LIMIT = float(T); r = E.score(u, walls, E.marks(u, v, Af, Ab, True))
                if r[0] >= .5 and r[1] <= .3: good.append(float(T))
            E.LIMIT = old
            print(f"{house} edge rule passes at: " + (f"{good[0]} to {good[-1]} dB" if good else "no limit"))
            json.dump(dict(shown=s, wrong=w, moved=m, good=good), open(f"docs/debate/agents/proof/fb_{house}.json", "w"))


if __name__ == "__main__":
    run(sys.argv[1])
