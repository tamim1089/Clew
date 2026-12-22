"""P2: what a square absorbing screen behind the antennas leaves of the mirrored yard, for all four sides of G502, antennas 1.0 m and 0.5 m from the house. Calculated with claude_p2_screen.py (Fresnel, ideal absorber).
Levels are against the outer wall: mirrored garden wall -25 dB and mirrored neighbour -17 dB without a screen (east side, claude_p1_shield.py), other sides scaled by nothing. Wanted: 10 dB under an inner wall, taken as -35 dB (east, 1.63 m deep), so -45 dB."""
import os, sys, io, contextlib; sys.path[:0] = ["sim/lab"]; sys.argv = ["x", "none"]
import claude_p2_screen as P
G = dict(front=1.82, west=2.49, east=2.08, back=3.54); N = dict(west=5.65, east=4.15, back=5.85); A = float(os.environ.get("A", "1.0"))
for s in G:
    t = []
    for nm, g, l0 in (("garden", G[s], -25), ("neighbour", N.get(s), -17)):
        if g: t.append(nm + " " + " ".join(f"{W:.1f} m: {l0 + P.rest(W, A, g)[0]:.0f}" for W in (1.2, 1.6, 2.)))
    print(f"{s:5s} antennas {A} m from the house, dB against the outer wall for screen size | " + " | ".join(t), flush=True)
