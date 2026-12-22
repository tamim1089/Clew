"""Echo back to the radar near an edge: corrected edges (sim/edge_fix.py) against full weights (edge_full.py). Simulated, 3.2 GHz, 3 m away, V. Sheets of our materials, and thin metal boxes of facet_edges.py against its physical optics value."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edge_exact as X, facet_edges as F, numpy as np
name = {"1": "corrected", "2": "full"}[os.environ["EDGE_FIX"]]
for mat, th in (("plasterboard", .0125), ("wood", .04), ("brick", .1), ("concrete", .2), ("metal", .01)):
    o = []
    for x in (-1., -.5, -.25, -.1, .1, .25, .5, 1.):
        r = float(np.hypot(x, 3)); a = np.degrees(np.arctan2(3, x)); g = [abs(X.run(a, np.array([a + .1]), r, r, 0, p, mat=mat, th=th, los=False)[0][0]) for p in "VH"]; o.append(f"{x:+.2f}: " + "/".join(f"{20 * np.log10(q + 1e-9):.1f}" for q in g))
    print(f"{name:9} {mat:12} echo in dB of an endless mirror, along/across, at place x:", "  ".join(o), flush=True)
for n, w, h in (("door edge 0.04 x 2.0", .04, 2.0), ("board 0.2 x 0.2", .2, .2), ("chair back 0.45", .45, .45), ("washer 0.6 x 0.85", .6, .85)): print(f"{name:9} {n}: {F.echo(w, h, 3., True)[0]:.1f} dB, physical optics {F.po(w, h, 3.):.1f}", flush=True)
