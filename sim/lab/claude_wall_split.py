"""Splits the wrong metres of the frozen wall rule in two: a line drawn across a doorway of a true wall (within 0.3 m of that wall's line), and a line where no wall line stands at all. Simulated. The frozen verdicts stay as they are; this explains them.
  python sim/lab/claude_wall_split.py G501 G502 G503 G504 G505"""
import sys, os; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_wall_rule as R, claude_wall_rule_fb as B, claude_own_level as O, crane_controls as C
def split(u, W, M):
    at = np.array([w["at"] for w in W]); inn = np.array([(u > w["a"] - .05) & (u < w["b"] + .05) for w in W]); door = np.array([(u > w["a"]) & (u < w["b"]) & C.near(u, w["doors"], 0) for w in W]); has = inn & ~door; ok = dr = no = 0; dh = set()
    for k, p in M:
        e = np.abs(at - p) <= .3
        if (e & has[:, k]).any(): ok += 1
        elif (e & door[:, k]).any(): dr += 1; [dh.add((n, k)) for n in np.flatnonzero(e & door[:, k])]
        else: no += 1
    return ok * .1, dr * .1, no * .1, len(dh) / max(door.sum(), 1), door.sum() * .1
if __name__ == "__main__":
    for h in sys.argv[1:]:
        S = []
        for name, ax, mp, sc in (("front to back", "y", O.maps, B.score), ("left to right", "x", B.maps, B.score)):
            if ax == "x" and not (os.path.exists(f"results/neon/raw_hollow_{h}_front_d100_noext_fb40.npz") and os.path.exists(f"results/neon/raw_hollow_{h}_back_d100_noext_fb40.npz")): continue
            u, v, a, b = mp(h); W = [w for w in C.plan(h) if w["axis"] == ax]; lim, M = R.draw(u, v, a, b); s, w, t, d, _ = sc(u, W, M); ok, dr, no, dc, dt = split(u, W, M); S.append((s * t, t, ok, dr, no))
            print(f"{h} {name}: shown {s:.2f} of {t:.1f} m; drawn {d:.1f} m = {ok:.1f} on a wall, {dr:.1f} across a doorway, {no:.1f} where nothing stands ({no / max(d, .1):.2f}); {dc:.2f} of {dt:.1f} m doorway covered", flush=True)
        if len(S) == 2: z = np.sum(S, 0); print(f"{h} BOTH: shown {z[0] / z[1]:.2f} of {z[1]:.1f} m; drawn {z[2:].sum():.1f} m: across doorways {z[3] / z[2:].sum():.2f}, nothing there {z[4] / z[2:].sum():.2f}", flush=True)
