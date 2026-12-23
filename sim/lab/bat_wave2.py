"""Bat wave 2: is any ground-floor piece louder than empty places at the same depth, in one stored 20 m front scan (no before and after)? Simulated.
python sim/lab/bat_wave2.py G501   -> one line a piece and a count. Map: crane_far_score's far rule B map. Limit: 95th percentile over empty places (no furniture within 0.5 m), same depth and size."""
import sys, os, tempfile, shutil, atexit
v = sys.argv[1]; os.environ.update(VILLA=v, HARD="1", SIDE="front"); sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_score as S, villa as V
f = f"results/neon/raw_hollow_{v}_front_far20_pole_back10_over.npz"; z = np.load(f)
tmp = tempfile.mkdtemp(prefix="bat_u_", dir="/dev/shm"); atexit.register(shutil.rmtree, tmp, True)
q = dict(z); q["dist"] = float(q["dist"]) + S.face_delay(f); np.savez(f"{tmp}/a.npz", **q)
_, x, d, M, _ = S.ns["focus_side_fullband"](f"{tmp}/a.npz", v, "front")
deep = float(V.OUT["depth"]); u = np.arange(.5, 14.5, .1); y = np.arange(.6, deep - .6, .03)
I = [int(np.argmin(np.abs(x - p))) for p in u]; col = lambda i, g: np.interp(g, d, M[i], left=np.nan, right=np.nan)
wall = np.array([np.nanmax(col(i, np.arange(-.15, .25, .03))) for i in I]); A = np.nan_to_num(np.array([col(i, y) for i in I]) - wall[:, None], nan=-999.)
U, Y = np.meshgrid(u, y, indexing="ij")
def top(x0, x1, y0, y1):
    m = np.hypot(np.maximum(np.maximum(x0 - U, U - x1), 0), np.maximum(np.maximum(y0 - Y, Y - y1), 0)) <= .4
    return A[m].max() if m.any() else np.nan
F = [p for p in V.FURNITURE if p["box"][4] < 2.5 and p["box"][2] >= 0 and p["cls"] not in ("door", "gate", "car", "unit")]
seen = n = 0
print(f"{v}: antennas {np.round(sorted(set(z['tx'][:, 2].tolist())), 2).tolist()} m, {float(z['dist']):.1f} m from the house, {len(z['tx'])} records")
for p in F:
    x0, x1, y0, y1 = p["box"][:4]; w = x1 - x0
    E = [top(a, a + w, y0, y1) for a in np.arange(.3, 14.7 - w, .1) if all(a + w + .5 < c[0] or a - .5 > c[1] or y1 + .5 < c[2] or y0 - .5 > c[3] for c in (g["box"][:4] for g in F))]
    E = np.array(E)[np.isfinite(E)]; t = top(x0, x1, y0, y1)
    if len(E) < 20 or not np.isfinite(t): print(f"  {p['name']}: not judged ({len(E)} empty places)"); continue
    n += 1; seen += t > np.quantile(E, .95); gap = min([x0, 15 - x1, y0, deep - y1] + [max(w_['at'] - (y1 if w_['axis'] == 'x' else x1), (y0 if w_['axis'] == 'x' else x0) - w_['at'], 0) for w_ in V.WALLS if w_.get('grp') == 'in' and w_['z'][0] < 3 and w_['a'] < ((x0 + x1) / 2 if w_['axis'] == 'x' else (y0 + y1) / 2) < w_['b']]); print(f"ROW {v} {p['name']} {p['mat']} gap {gap:.2f} seen {int(t > np.quantile(E, .95))}"); print(f"  {p['name']:12s} depth {y0:4.1f} m: {t:+.1f} dB, limit {np.quantile(E, .95):+.1f} dB, {'seen' if t > np.quantile(E, .95) else 'no'}")
print(f"COUNT {v} {seen} {n}")
