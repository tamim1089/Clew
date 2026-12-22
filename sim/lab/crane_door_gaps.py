"""What draws lines across doorways (P4.3.3/4, P4.8). G502 east+west at 1.0 m, yard removed. Simulated.
Same marks as claude_p1_score4.py. Variants are tried on the SAME villa they are scored on: not a result, a lead."""
import os, sys
os.environ.setdefault("TAG", "d100_noext_fb40"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_p1_score4 as S
from scipy.ndimage import maximum_filter1d
import inspect, neon_hood_reconstruct as H
BOX, HW = int(os.environ.get("BOX", "5")), int(os.environ.get("HW", "3"))     # along-wall smoothing: box of BOX places, median of 2*HW+1
if (BOX, HW) != (5, 3):
    src = inspect.getsource(H.focus_side_fullband)
    for a, b in (("(cs[5:] - cs[:-5]) / 5.0", f"(cs[{BOX}:] - cs[:-{BOX}]) / {BOX}.0"), ("M_pow[2:nx-2,", f"M_pow[{BOX//2}:nx-{BOX//2},"), ("max(0, i-3):i+4", f"max(0, i-{HW}):i+{HW+1}")):
        assert a in src; src = src.replace(a, b)
    exec(src, H.__dict__)
ZT = float(os.environ.get("ROW", "0"))                                           # ROW=2.0: only the pairs with both antennas at that height
if ZT:
    src = inspect.getsource(H.focus_side_fullband); a = 'a_dist = float(q["dist"])'
    exec(src.replace(a, a + f'\n    m = np.isclose(tx[:,2], {ZT}, atol=.05) & np.isclose(rx[:,2], {ZT}, atol=.05); H, tx, rx = H[m], tx[m], rx[m]'), H.__dict__)
u = np.arange(.5, S.Dp - .5, .1); v = np.arange(.6, 15. - .6, .03); B = []
for s, far in (("west", 0), ("east", 1)):
    x, d, M = S.contact(s, "x"); A = np.array([np.interp(15. - v if far else v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in u]); B.append(A - np.nanmedian(A))
A = np.nan_to_num(np.fmax(*B), nan=-999.); pk = (A == maximum_filter1d(A, 17, axis=1)) & (A > -900)
W = [w for w in S.WL if w["axis"] == "y"]; at = np.array([w["at"] for w in W]); near = S.near
has = np.array([(u > w["a"]) & (u < w["b"]) & ~near(u, w["doors"], 0) for w in W]); hd = np.array([(u > w["a"]) & (u < w["b"]) & near(u, w["doors"], .3) for w in W]); tot = has.sum() * .1
def marks(T, trim=0, drop=None):
    on = pk & (A > T); band = maximum_filter1d(on.astype(np.uint8), 5, axis=1); keep = np.zeros_like(on)
    for j in range(on.shape[1]):
        k = np.flatnonzero(band[:, j])
        for g in np.split(k, np.flatnonzero(np.diff(k) > 2) + 1):
            if len(g) < 8: continue
            if drop is not None:                       # cut where the level at this depth falls well under the line's own strong level
                lv = np.where(A[g, max(j-2,0):j+3] > -900, A[g, max(j-2,0):j+3], np.nan); lv = np.nanmax(lv, 1); g = g[lv > np.nanpercentile(lv, 75) - drop]
            for h in np.split(g, np.flatnonzero(np.diff(g) > 1) + 1) if drop is not None else [g]:
                keep[h[trim:len(h)-trim], j] = True
    return np.nonzero(on & keep)
def run(forgive, **kw):
    R = []
    for T in np.arange(3, 60, .5):
        i, j = marks(T, **kw)
        if not len(i): continue
        e = np.where(has[:, i].T, np.abs(at[None] - v[j][:, None]), 9.); ed = np.where(hd[:, i].T, np.abs(at[None] - v[j][:, None]), 9.).min(1) <= .35
        wr = (e.min(1) > .3) & ~(ed & forgive)
        hit = sum(sum((np.abs(v[j][i == k] - at[n]) <= .2).any() for k in np.flatnonzero(has[n])) for n in range(len(W)))
        R.append((hit * .1, len(i) * .1, wr.sum() * .1, T, i, j, wr, ed))
    return R
def best(R, wl):
    ok = [r for r in R if r[2] <= wl * r[1] and r[1] >= 1]; return max(ok, key=lambda r: r[0]) if ok else None
def line(name, **kw):
    R = run(False, **kw); print(f"{name:28s} shown at wrong 0.20/0.10/0.01: " + "/".join(f"{(best(R,w) or (0,))[0]/tot:.2f}" for w in (.2,.1,.01)), flush=True)
line("as it is")
if os.environ.get("ONLY"): sys.exit()
for t in (1, 2, 3): line(f"cut {t/10:.1f} m off both ends", trim=t)
for q in (3, 6, 10): line(f"cut where level drops {q} dB", drop=q)
r = best(run(True), .01); hit, dr, wr, T, i, j, _, _ = r; R0 = [x for x in run(False) if x[3] == T][0]; wrm = R0[6]
print(f"at the forgiven 1% limit T={T}: {dr:.1f} m drawn, {R0[2]:.1f} m wrong when doorways count, walls {tot:.1f} m")
for k in np.flatnonzero(wrm):
    q = u[i[k]]; n = int(np.argmin(np.abs(at - v[j[k]]))); d = W[n]["doors"]; inside = [min(q - a, b - q) for a, b in d if a < q < b]
    print(f"  wrong mark u={q:.1f} depth={v[j[k]]:.2f} wall {W[n]['name']} at {at[n]:.2f} doors {[(round(a,2),round(b,2)) for a,b in d]} inside door by {inside[0]:.2f} m" if inside else f"  wrong mark u={q:.1f} depth={v[j[k]]:.2f} not in a doorway (nearest wall {W[n]['name']} {at[n]:.2f})")
