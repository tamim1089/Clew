"""Bat: does a piece of furniture change the far wall map where it stands? Simulated. Written before the scans it reads; nothing is tuned. Truth only says where the pieces are.
Per piece: loudest map point within 0.4 m of its footprint, scan with the piece minus scan without it (dB). Limit: 95th percentile of the same difference at 200 empty places of the same size, so 5 % false.
  python sim/lab/bat_box_test.py <with.npz> <variant or -> <without.npz> <variant or ->     e.g.  A_furnfront.npz furn_front  B_nofurn.npz no_furn
Map: crane_far_score's far rule B map (depth zero on the face echo of the scan without the piece, used for both). Ground floor only.
Kill (docs/debate/agents/bat/check.md): under half of the pieces pass."""
import sys, os, copy, tempfile, shutil, atexit
sys.path[:0] = ["sim", "sim/lab"]
fa, va, fb, vb = sys.argv[1:5]; assert os.path.abspath(fa) != os.path.abspath(fb), 'same file twice'
side = str(__import__("numpy").load(fa)["side"]); os.environ.setdefault("VILLA", "G502"); os.environ.setdefault("HARD", "1"); os.environ.setdefault("SIDE", side)
import numpy as np, crane_far_score as S, villa as V
assert side == "front", "piece coordinates are only mapped for the front side"

def house(variant):
    H = type("H", (), {})(); 
    for k in dir(V):
        if k.isupper(): setattr(H, k, copy.deepcopy(getattr(V, k)))
    if variant != "-": exec(open(f"sim/lab/variants/{variant}.py").read(), dict(V=H, np=np, os=os))
    return [f for f in H.FURNITURE if f["cls"] not in ("door", "gate", "car", "unit") and f["box"][4] < 2.5 and f["box"][2] >= 0]
A, B = house(va), house(vb)
key = lambda f: (f["name"], tuple(np.round(f["box"], 2)))
pieces = [f for f in A if key(f) not in {key(g) for g in B}]; assert pieces, "no piece differs"
tmp = tempfile.mkdtemp(prefix="bat_box_", dir="/dev/shm"); atexit.register(shutil.rmtree, tmp, True)
z0 = S.face_delay(fb)

def amap(path, tag):
    q = dict(np.load(path)); q["dist"] = float(q["dist"]) + z0; p = f"{tmp}/{tag}.npz"; np.savez(p, **q)
    _, x, d, M, _ = S.ns["focus_side_fullband"](p, "G502", "front"); os.remove(p)
    deep = float(V.OUT["depth"]); u = np.arange(.5, 15 - .5, .1); v = np.arange(.6, deep - .6, .03)
    I = [int(np.argmin(np.abs(x - p_))) for p_ in u]; col = lambda i, g: np.interp(g, d, M[i], left=np.nan, right=np.nan)
    wall = np.array([np.nanmax(col(i, np.arange(-.15, .25, .03))) for i in I])
    return u, v, deep, np.nan_to_num(np.array([col(i, v) for i in I]) - wall[:, None], nan=-999.)

u, v, deep, MA = amap(fa, "a"); _, _, _, MB = amap(fb, "b")
U, W = np.meshgrid(u, v, indexing="ij")

def delta(x0, x1, y0, y1):
    m = np.hypot(np.maximum(np.maximum(x0 - U, U - x1), 0), np.maximum(np.maximum(y0 - W, W - y1), 0)) <= .4
    return MA[m].max() - MB[m].max() if m.any() else np.nan

every = [f["box"][:4] for f in A + B]
rng = np.random.default_rng(1); got = []
for f in pieces:
    x0, x1, y0, y1 = f["box"][:4]; w, h = x1 - x0, y1 - y0; empty = []
    for _ in range(40000):
        a, b = rng.uniform(.3, 14.7 - w), rng.uniform(.3, max(.31, deep - .3 - h))
        if all(a + w + .5 < c0 or a - .5 > c1 or b + h + .5 < c2 or b - .5 > c3 for c0, c1, c2, c3 in every):
            empty.append(delta(a, a + w, b, b + h))
            if len(empty) == 200: break
    empty = np.array(empty)[np.isfinite(empty)]; lim = float(np.quantile(empty, .95)) if len(empty) >= 40 else np.nan
    d = delta(x0, x1, y0, y1); got.append((f, d, lim, d > lim))
    wall_gap = min([x0, 15 - x1, y0, deep - y1] + [max(wl["at"] - (y1 if wl["axis"] == "x" else x1), (y0 if wl["axis"] == "x" else x0) - wl["at"], 0) for wl in V.WALLS if wl.get("grp") == "in" and wl["z"][0] < 3 and wl["a"] < ((x0 + x1) / 2 if wl["axis"] == "x" else (y0 + y1) / 2) < wl["b"]])
    got[-1] += (wall_gap,)
    print(f"{f['name']:16s} {f['mat']:14s} at x {(x0+x1)/2:5.1f} depth {y0:5.1f} m | change {d:+6.1f} dB, limit {lim:+6.1f} dB ({len(empty)} empty places) | {'HIT' if d > lim else 'no'}")

rows = f"z {sorted(set(np.round(np.load(fa)['tx'][:, 2], 1).tolist()))} m, {va} against {vb}"
def line(label, sel, settles):
    s = [g for g in got if sel(g) and np.isfinite(g[2])]
    if s: print(f"RESULT | {label} | {rows} | {sum(g[3] for g in s)} of {len(s)} pass at 5 % false | {'under half: dead' if sum(g[3] for g in s) < len(s) / 2 else 'half or more: not dead'} | G502 only, simulated | rows {settles}")
line("all pieces", lambda g: True, "P5.8.1")
line("metal", lambda g: "metal" in g[0]["mat"], "P5.9.1")
line("bed (mattress)", lambda g: g[0]["mat"] == "mattress", "P5.9.2")
line("wood table", lambda g: "table" in g[0]["name"] or "desk_top" in g[0]["name"], "P5.9.5")
line("marble", lambda g: "marble" in g[0]["mat"], "P5.9.6")
line("within 0.3 m of a wall", lambda g: g[4] <= .3, "P5.10.11 P5.10.19")
line("over 0.3 m from a wall", lambda g: g[4] > .3, "P5.10.20")
