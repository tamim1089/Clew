"""Crane's frozen factory limit, imported untouched, with every map read deeper by a wall delay CALCULATED per house (Otter). Simulated. Truth only scores.
Run: ... otter_factory_delay.py <G5xx>      uses results/neon/raw_hollow_<house>_{west,east}_d100_noext_fb40.npz

The delays (cm per side, first inner wall) come from the simulator's own block models as one pulse (sim/lab/otter_delay.py, "whole chain, 0 inner walls"),
minus what the focusing already removes. Nothing is fitted and nothing is taken from the scan.
What an officer would have to know for this: the make of the outer wall AND of the inner block (thickness, solid share, material), or have a way to measure the
delay from outside. Without that the shift cannot be set: across three houses it runs from 6 to 25 cm.
Declared measure of the offset: for each inner wall and side, only spots with no other inner wall in front (a doorway counts as no wall), the strongest peak of
that side's map from 0.35 m short of the plan wall to 0.65 m past it; median per wall and side (at least 5 spots), then the middle of those medians.
Kill line: measured middle more than 5 cm from the calculated delay on G503 or G504."""
import sys, hashlib; sys.path[:0] = ["sim", "sim/lab"]
assert hashlib.sha256(open("sim/lab/crane_factory.py", "rb").read()).hexdigest() .startswith("96e000a9690e75ec"), "Crane's frozen file changed"
import numpy as np, crane_factory as F
DELAY = dict(G502=.105, G503=.250, G504=.057)   # m

villa = sys.argv[1]; c = DELAY[villa]; files = [f"results/neon/raw_hollow_{villa}_{s}_d100_noext_fb40.npz" for s in ("west", "east")]
u, v, _, walls = F.load(villa, files); C = F.C; W = [w for w in walls if w["axis"] == "y"]
M = {}
for s, f in zip(("west", "east"), files):
    _, x, d, m, _ = F.ns["focus_side_fullband"](f, villa, s); M[s] = (x, d, m)

def side_map(s, shift):
    x, d, m = M[s]; col = lambda p, g: np.interp(g, d, m[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
    wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u]); return np.array([col(p, (15. - v if s == "east" else v) + shift) for p in u]) - wall[:, None]

med = np.median(u)
for tag, shift in (("plain", 0.), (f"corrected {c*100:.1f} cm", c)):
    A = np.nan_to_num(np.fmax(side_map("west", shift), side_map("east", shift)), nan=-999.)
    for name, sel, mv in (("whole", u > -1, 0.), ("first half", u < med, 0.), ("second half", u >= med, 0.), ("walls moved 1.0 m", u > -1, 1.0), ("walls moved 2.5 m", u > -1, 2.5)):
        sh, wr, dr = F.score(u, v, A, [dict(w, at=w["at"] + mv) for w in walls], F.LIMIT, sel); print(f"{villa} {tag:18s} {name:18s} shown {sh:.2f} wrong {wr:.2f}, {dr:.1f} m drawn")

g = np.arange(-.35, .651, .01); clear = []
for s in ("west", "east"):
    x, d, m = M[s]
    for w in W:
        depth = 15. - w["at"] if s == "east" else w["at"]; off = {0: [], 1: []}
        for p in u[(u > w["a"]) & (u < w["b"]) & ~C.near(u, w["doors"], 0)]:
            front = sum(o is not w and o["a"] < p < o["b"] and not C.near(np.array([p]), o["doors"], 0)[0] and (o["at"] < w["at"] if s == "west" else o["at"] > w["at"]) for o in W)
            y = np.interp(depth + g, d, m[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan); pk = np.flatnonzero((y[1:-1] >= y[:-2]) & (y[1:-1] > y[2:])) + 1
            if len(pk): off[min(front, 1)].append(g[pk[np.argmax(y[pk])]])
        for k, o in off.items():
            if len(o) >= 5:
                print(f"  {w['name']:12s} {s}, {'clear' if k == 0 else 'behind another wall'}: median offset {np.median(o)*100:+.0f} cm, {len(o)} spots")
                if k == 0: clear.append(np.median(o))
mid = np.median(clear) * 100
print(f"{villa}: measured offset {mid:+.1f} cm (west and east, {len(clear)} wall-sides), calculated {c*100:+.1f} cm, apart {abs(mid - c*100):.1f} cm:", "DEAD" if abs(mid - c * 100) > 5 else "holds")
