"""Per inner wall and side: how strong its echo should be (flat slabs, straight in, wall_budget.py) and how strong the map is there. Says whether a missing wall is too weak or covered. Saved places of wall_ceiling_band.py, all four band parts, 2.0/2.3 m row, garden wall and neighbour taken out. Simulated; expected values calculated.
Usage: VILLA=G502 python sim/lab/wall_missing.py"""
import os, pickle, numpy as np, villa as V
from wall_budget import slab, g
v = os.environ["VILLA"]; W, C = pickle.load(open(f"/tmp/claude-1000/s/314614984985/scratchpad/wcb_{v}_0123{os.environ.get('TAG', '')}.pkl", "rb")); Dp = V.OUT["depth"]; f = np.linspace(1.6e9, 4.8e9, 321); amp = lambda x: 10 * np.log10(np.mean(abs(x) ** 2)); (ro, to), (ri, ti) = slab(f, *g("out"), .2), slab(f, *g("in"), .1)
pos = dict(west=lambda q: q, east=lambda q: 15. - q, back=lambda q: Dp - q, front=lambda q: q); at = {w["name"]: w["at"] for w in V.WALLS}; print(f"{v}  dB against the outer wall's echo. usual = middle of places without a wall at that depth\n  side  wall            in front  depth  metres | should be   is (10 / 50 / 90 %)   usual | 7.7 dB over usual")
R = []
for s, n, k in sorted({t[:3] for t in W}):
    A = [t for t in W if t[:3] == (s, n, k) and t[3] == "plain" and t[5]]
    if len(A) < 3: continue
    p = pos[s](at[n]); a = V.DISTS[s]; e = amp((to * ti ** k) ** 2 * ri) - amp(ro) - 20 * np.log10((a + p) / a); L = np.array([t[4] if t[4] > -900 else np.nan for t in A]); r = np.median([t[5][0] for t in A]); sh = np.mean([t[4] >= max(t[5][0] + 7.7, t[5][1]) for t in A]); q = np.nanpercentile(L, (10, 50, 90)) if not np.isnan(L).all() else (np.nan,) * 3; R.append((k, len(A), q[1] - e, r - e, sh)); print(f"  {s:5s} {n:16s} {k:4d}   {p:5.1f}  {len(A) / 10:5.1f}   |  {e:6.1f}   {q[0]:6.1f} {q[1]:6.1f} {q[2]:6.1f}   {r:6.1f} | {sh:.2f}")
R = np.array(R)
for k in (0, 1, 2):
    m = R[:, 0] == k
    if m.any(): w = R[m, 1]; print(f"  {k} walls in front, weighted by metres: is minus should {np.nansum(w * R[m, 2]) / w[~np.isnan(R[m, 2])].sum():.1f} dB, usual minus should {np.sum(w * R[m, 3]) / w.sum():.1f} dB, shown {np.sum(w * R[m, 4]) / w.sum():.2f}")
