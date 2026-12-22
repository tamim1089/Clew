"""The simple rival of echo5.py: throw away every mark at a depth where an outside echo of the outer wall is due (simulated). Those depths count as "cannot be seen" from that side.
Usage: python echo5_mask.py <in maps> <out maps> <villa> <garden wall m> <neighbour m or 0> [half width]   or   ... <villa> auto [half width]     depth list printed"""
import os, sys, numpy as np
C = .20 * (3.5 ** .5 - 1); src, dst, v = sys.argv[1:4]; auto = sys.argv[4] == "auto"; tol = float(sys.argv[6 - auto]) if len(sys.argv) > 6 - auto else .12
if auto: import villa as V                                                    # VILLA=<villa> HARD=1 set: every side has its own distances
for s in ("west", "east", "back", "front"):
    g, n = (V.GAPS[s], V.OUT["neighbours"].get(s, {}).get("d", 0)) if auto else (float(sys.argv[4]), 0 if s == "front" else float(sys.argv[5]))
    way = [(g, 0, 0)] + ([(n, 0, 2)] if n else [])                               # one trip: length, wall delays that may be missing or added
    S = {0.0: 1}; out = set()
    for trips in (1, 2, 3):                                                      # every mix of up to three trips to garden wall or neighbour
        S = {round(a + d, 3): 1 for a in S for d, *_ in way}; out |= {round(a + k * C, 3) for a in S for k in (-1, 0, 1) if (k < 1 or n)}
    S = sorted(q for q in out if q < 13); os.makedirs(dst, exist_ok=True)
    f = f"spray_{v}_h_{s}_cf0.3_rep.bin"
    if os.path.exists(f"{src}/{f}"): D = np.fromfile(f"{src}/{f}", np.float32).reshape(-1, 5); k = ~np.any([np.abs(D[:, 1] - q) < tol for q in S], 0); D[k].tofile(f"{dst}/{f}"); print(v, s, f"{k.mean():.2f} of marks kept")
    print(s, "blind share of 0.5 to 11 m:", round(float(np.mean(np.any([np.abs(np.arange(.5, 11, .01) - q) < tol for q in S], 0))), 2))
