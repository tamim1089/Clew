"""Crow: the P10.3 controls on the stored 20 m rule C lines (crane/far_lines_*_pole.json). Ground floor, one side each. Simulated.
  mirror    the same lines mirrored (depth -> house depth minus depth)
  anywhere  same number of marks in each lane, random depths, 1000 draws
  shuffled  each lane's depths given to another lane at random, 1000 draws"""
import sys, os, json; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, villa as V, importlib, crane_controls as C, claude_wall_rule_fb as FB
rng = np.random.default_rng(1)
for h, side, tag in (("G502", "west", ""), ("G502", "front", ""), ("G503", "front", ""), ("G502", "west", "_aim"), ("G502", "front", "_aim")):
    os.environ.update(VILLA=h); importlib.reload(V)
    deep, along = (float(V.OUT["depth"]), 15.) if side in ("front", "back") else (15., float(V.OUT["depth"]))
    u = np.arange(.5, along - .5, .1); W = [w for w in C.plan(h) if w["axis"] == ("x" if side == "front" else "y")]
    L = json.load(open(f"docs/debate/agents/crane/far_lines_{h}_{side}_pole{tag}.json"))
    M = [(int(np.argmin(np.abs(u - m["u"]))), m["v"]) for m in L if m["floor"] == "ground"]
    lanes = np.array([k for k, _ in M]); depth = np.array([p for _, p in M])
    s, w = FB.score(u, W, M)[:2]; mir = FB.score(u, W, [(k, deep - p) for k, p in M])[:2]
    def many(f):
        a = np.array([FB.score(u, W, f())[:2] for _ in range(1000)]); return f"shown {a[:,0].mean():.2f} (95 % under {np.quantile(a[:,0], .95):.2f}) wrong {a[:,1].mean():.2f}"
    moved = [FB.score(u, W, M, z)[0] for z in (1., 2.5)]
    anyw = many(lambda: list(zip(lanes, rng.uniform(.6, deep - .6, len(M)))))
    shuf = many(lambda: list(zip(rng.permutation(len(u))[lanes], depth)))
    print(f"{h} {side}{tag}: walls moved 1.0 m {moved[0]:.2f} 2.5 m {moved[1]:.2f} | {len(M)*.1:.1f} m drawn | rule shown {s:.2f} wrong {w:.2f} | mirrored {mir[0]:.2f}/{mir[1]:.2f} | anywhere {anyw} | shuffled {shuf}", flush=True)
