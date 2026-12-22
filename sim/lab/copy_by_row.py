"""Garden wall copy by antenna row: level at depth GAP (and at GAP + 0.6 m and GAP - 0.6 m as a comparison without a copy), dB under the outer wall, from the small copies of the scans at home. Simulated. No plan of the inner walls is used; an inner wall at the same depth would count as copy.
Row 2.0/2.3 m is under the top of the garden walls of G501 and G504 (2.57 and 2.64 m), row 2.9/3.2 m is above them.
RESULT 13:12, G501 to G504, 12 sides, no subtraction: row 2.0/2.3 m has the copy at -25 to -41 dB (middle); row 2.9/3.2 m at -45 to -55 dB on 9 sides and -29 to -33 dB on 3 sides (G502 east, G504 west and back).
On these 3 sides it is the neighbour's house, not the garden wall: peaks at 1.86, 2.04, 2.31 m; neighbour distance minus standing distance is 1.85, 2.03, 2.32 m; second peak at the neighbour distance itself. G501 east shows the same pair at 2.88 and 4.86 m (2.87, 4.85), away from its garden wall depth.
FAILED 13:15 (sim/lab/wall_by_row.py, upper floor agent, G501): in row 2.9/3.2 m the inner walls get weaker too; 2 of 12 visible raw, 3 of 12 after the neighbour rule, against 8 of 11 in the cleaned 2 m row. Upper row dropped."""
import numpy as np, glob, os, re
GAPS = dict(G501=dict(west=2.01, east=2.23, back=3.04), G502=dict(west=2.49, east=2.08, back=3.54), G503=dict(west=2.26, east=2.62, back=2.42), G504=dict(west=1.95, east=3.02, back=2.03)); TOP = dict(G501=2.567, G502=1.959, G504=2.644)
for f in sorted(glob.glob("results/oneside/around/profile/G50[1-4]_*.npz")):
    v, s = os.path.basename(f)[:-4].split("_")
    if s not in ("west", "east", "back"): continue
    b = np.load(f, allow_pickle=True); S, d, z = b["S"], b["d"], b["z"]
    if s == "west" and v == "G501": print("keys", {k: b[k].shape for k in b.files}, "z", np.round(z, 2).tolist())
    P = (abs(S) ** 2).mean(-1) if S.ndim == 4 else abs(S) ** 2; g = GAPS[v][s]; out = []
    for k in range(P.shape[0]):
        q = P[k]; wall = q[:, abs(d) < .25].max(1); ref = np.median(wall); lv = lambda c: 10 * np.log10(q[:, abs(d - c) < .15].max(1) / ref + 1e-12); a, lo, hi = lv(g), lv(g - .6), lv(g + .6)
        out.append(f"{str(np.round(np.atleast_1d(z[k]), 2).tolist()):12s} copy {np.median(a):5.1f} (95 % {np.percentile(a, 95):5.1f})  beside it {np.median(np.r_[lo, hi]):5.1f}")
    print(f"{v} {s:5s} gap {g:.2f} m, garden wall {TOP.get(v, float('nan')):.2f} m high"); [print("    row", o) for o in out]
