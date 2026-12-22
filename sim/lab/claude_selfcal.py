"""How much too deep do walls read? Taken from the scan alone, no truth, no wall make. Simulated. Truth only scores at the end.
A wall seen from the west at depth a and from the east at depth b must give a + b = width of the house. The outer wall slows the wave, so both read
too deep by the same c and a + b = width + 2 c. The width (15.0 m) is what a laser metre gives outside. So c = (a + b - width) / 2.
Two different walls A (first from the west) and B (first from the east) give a + b < width + 2 c, never more, so the same-wall pairs are the upper edge.
Rule: per lane all peaks of each side's map over Crane's frozen limit; all pairs with c between 0 and 0.45 m; the 6 cm wide bin with the most LANES wins; c = median in it.
Refuses (no correction) when fewer than 8 lanes support it or when a false width (15.0 + 1.0, 1.7, 2.5 and - 1.0, 1.7, 2.5 m) gets as many lanes.
Practice: G502 and G503 (both offsets were known when this was written, 2026-12-22 21:1x). Test: G504, frozen before its east scan exists.
Run: slot.sh .venv/bin/python -W ignore sim/lab/claude_selfcal.py <G5xx>"""
import sys, hashlib; sys.path[:0] = ["sim", "sim/lab"]
assert hashlib.sha256(open("sim/lab/crane_factory.py", "rb").read()).hexdigest().startswith("96e000a9690e75ec"), "Crane's frozen file changed"
import numpy as np, crane_factory as F
WIDTH = 15.; villa = sys.argv[1]; files = [f"results/neon/raw_hollow_{villa}_{s}_d100_noext_fb40.npz" for s in ("west", "east")]
u, v, _, walls = F.load(villa, files); W = [w for w in walls if w["axis"] == "y"]; M = {}
for s, f in zip(("west", "east"), files): _, x, d, m, _ = F.ns["focus_side_fullband"](f, villa, s); M[s] = (x, d, m)

def lane(s, p):
    x, d, m = M[s]; y = m[np.argmin(np.abs(x - p))]; ref = np.interp(np.arange(-.15, .25, .03), d, y, left=np.nan, right=np.nan).max(); y = y - ref
    k = np.flatnonzero((y[1:-1] >= y[:-2]) & (y[1:-1] > y[2:]) & (y[1:-1] > F.LIMIT) & (d[1:-1] > .6) & (d[1:-1] < WIDTH - .3)) + 1; return d[k]
P = [(lane("west", p), lane("east", p)) for p in u]

def vote(width):
    c = [((a[:, None] + b[None] - width) / 2).ravel() for a, b in P]; best = (0, 0., np.array([]))
    for lo in np.arange(0, .3901, .01):
        inn = [q[(q >= lo) & (q < lo + .06)] for q in c]; n = sum(len(q) > 0 for q in inn)
        if n > best[0]: best = (n, lo, np.concatenate(inn))
    return best
n, lo, q = vote(WIDTH); fake = {o: vote(WIDTH + o)[0] for o in (-2.5, -1.7, -1., 1., 1.7, 2.5)}; ok = n >= 8 and n > max(fake.values()); c = float(np.median(q)) if ok else 0.
print(f"{villa}: from the scan alone walls read {np.median(q)*100 if len(q) else np.nan:.1f} cm too deep, {n} of {len(u)} lanes agree; false widths get {fake}:", "used" if ok else "REFUSED, no correction")

def side_map(s, shift):                                            # as Otter's, so that the two corrections can be compared
    x, d, m = M[s]; col = lambda p, g: np.interp(g, d, m[np.argmin(np.abs(x - p))], left=np.nan, right=np.nan)
    wall = np.array([col(p, np.arange(-.15, .25, .03)).max() for p in u]); return np.array([col(p, (WIDTH - v if s == "east" else v) + shift) for p in u]) - wall[:, None]
for tag, shift in (("plain", 0.), (f"corrected by the scan {c*100:.1f} cm", c)):
    A = np.nan_to_num(np.fmax(side_map("west", shift), side_map("east", shift)), nan=-999.)
    for name, mv in (("whole", 0.), ("walls moved 1.0 m", 1.), ("walls moved 2.5 m", 2.5)):
        sh, wr, dr = F.score(u, v, A, [dict(w, at=w["at"] + mv) for w in walls], F.LIMIT, u > -1); print(f"  {tag:34s} {name:18s} shown {sh:.2f} wrong {wr:.2f}, {dr:.1f} m drawn")
