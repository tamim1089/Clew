"""Hawk (upstairs): people found per minute from 20 m. CALCULATED: Wolf's per-body echoes (simulated, G501, sim/lab/wolf_far.py,
same detector limit 82, same 25 mW gain of 46 dB and reference) with my straight-line losses for each station height (upstairs_moves.py),
so the garden wall counts only when the line really goes through it. Also how often it does.  Run:  upstairs_found.py <villa>"""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import upstairs_moves as M

R = [json.loads(l) for f in sorted(glob.glob(os.path.join(M.ROOT, "results/oneside/around/people/v4/s3/echo/own_G501_*.jsonl"))) for l in open(f)]
S = {k: np.array([sum(r["own"][x]) for r in R for x, p in enumerate(r["post"]) if p == k]) for k in ("standing", "sitting", "lying")}
H_SET = (2.8, 5.0, 6.5, 9.0)
H = M.House(sys.argv[1]); rng = np.random.default_rng(7)
CHEST = dict(standing=1.3, sitting=0.9, lying=0.6)
out = {}
for floor in (0, 1):
    pts, rid, keep = M.people_points(H, floor, step=0.55)
    face = rng.uniform(0, 2 * np.pi, len(pts)); e = np.column_stack([np.cos(face), np.sin(face)])
    br = lambda u, p: 0.2 + 0.8 * np.maximum(((u - p) * e).sum(1) / np.linalg.norm(u - p, axis=1), 0)
    for post, z0 in CHEST.items():
        z = z0 + 3.5 * floor; P1 = np.column_stack([pts, np.full(len(pts), z)])
        near = []
        D, W = H.D, H.W
        for side in M.SIDES:      # Wolf's reference: 1 m from the house, 8 places a side, one outer wall, 14 dB per further wall
            for a in np.linspace(.5, (W if side in ("front", "back") else D) - .5, 8):
                u = np.array({"front": (a, -1.0), "back": (a, D + 1.0), "west": (-1.0, a), "east": (W + 1.0, a)}[side])
                _, n_in, _ = M.losses(H, np.tile([*u, z], (len(pts), 1)), P1, 0.125)
                r = np.linalg.norm(u - pts, axis=1)
                near.append(r ** -4 * 10 ** (-1.4 * n_in) * br(u, pts) ** 2)
        N = np.mean(near, axis=0)
        for side in M.SIDES:
            for k, fr in enumerate((1 / 6, .5, 5 / 6)):
                for h in H_SET:
                    pos = np.array(H.radar(side, fr * H.length(side), h), float)
                    P0 = np.tile(pos, (len(pts), 1))
                    L, n_in, _ = M.losses(H, P0, P1, 0.125)
                    total = sum(L.values()); extra = 2 * (total - H.L["out"])
                    r = np.linalg.norm(P1 - P0, axis=1)
                    f = r ** -4 * 10 ** (-extra / 10) * br(pos[:2], pts) ** 2
                    out.setdefault((side, k, h, floor, post), (f / N, L["garden"] > 6))
np.savez(f"{M.SCRATCH}/found_{H.name}.npz", **{"|".join(map(str, k)): np.stack([v[0], v[1].astype(float)]) for k, v in out.items()}, **{f"S_{p}": S[p] for p in S})
g = {h: np.mean([out[(s, 1, h, f, "sitting")][1].mean() for s in M.SIDES for f in (0, 1)]) for h in H_SET}
print(H.name, "share of lines to a sitting person that go through the garden wall, by antenna height:", {h: round(float(v), 2) for h, v in g.items()})
