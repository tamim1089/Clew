"""The inside picture: stand in a room at 1.5 m height and draw the true villa and the radar's model at 256 by 144 pixels.
Score per pixel: same kind of surface, and distance within 10 cm or 5 percent. Colour means kind of surface; a radar gives
no paint or texture. Floor, ceiling and the two end walls are ASSUMED in the model (house outline and 3.5 m storeys).
Usage: VILLA=A inside_view.py <dots.bin or none> <side walls json or none> <out name>
       VILLA=A inside_view.py joined <dots.bin> <side walls json> <out name>   one wall per real wall (radar_rows.py), gaps joined and marked INFERRED
       inside_view.py selftest"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [os.path.dirname(HERE), HERE, os.path.join(ROOT, "tools")]
import numpy as np, villa as V
W, H, FOV, EYE = 256, 144, 90.0, 1.5
KIND = ["nothing", "wall", "floor", "ceiling", "furniture", "person"]
COL = np.array([[235, 240, 245], [214, 203, 186], [150, 120, 92], [244, 242, 238], [72, 110, 150], [200, 60, 50]], float)
ASSUMED = np.array([226, 226, 226], float); INFERRED = np.array([240, 205, 150], float)      # measured 1, assumed 0, inferred 2
REACH = 2.0      # m a measured wall may be carried on to the next wall; set on villas A and B, 2026-12-16


def shell(top):
    """Floor and ceiling slabs for both storeys."""
    return [((0, 15, 0, 12.5, -0.2, 0), 2, 0), ((0, 15, 0, 12.5, 3.4, 3.5), 3, 0), ((0, 15, 0, 12.5, 3.5, 3.5001), 2, 0), ((0, 15, 0, 12.5, 7.0, 7.2), 3, 0)]


def truth_boxes():
    B = shell(7)
    for w in V.WALLS:
        h = w["t"] / 2
        for s0, s1, z0, z1 in V.wall_pieces(w):
            B.append((((s0, s1, w["at"] - h, w["at"] + h, z0, z1) if w["axis"] == "x" else (w["at"] - h, w["at"] + h, s0, s1, z0, z1)), 1, 1))
    B += [(f["box"], 4, 1) for f in V.FURNITURE] + [(f["box"], 4, 1) for f in V.SHOES] + [(p["box"], 5, 1) for p in V.PEOPLE]
    return B


def model_boxes(facing, side, floor=0, ends=True):
    """facing: (y, x0, x1), side: (x, y0, y1), both measured. The end walls are the ends of the house front (assumed depth)."""
    z0, z1 = (0, 3.5) if floor == 0 else (3.5, 7.0); B = shell(7)
    B += [((a, b, y - 0.05, y + 0.05, z0, z1), 1, 1) for y, a, b in facing] + [((x - 0.05, x + 0.05, a, b, z0, z1), 1, 1) for x, a, b in side]
    if ends:
        B += [((-0.1, 0.1, 0, 12.5, 0, 7), 1, 0), ((14.9, 15.1, 0, 12.5, 0, 7), 1, 0)]
    return B


def joined(D, side, width=15.0):
    """Measured runs at one depth per wall, then INFERRED pieces: gaps inside a wall, and the last stretch (up to REACH) to the next wall."""
    import radar_rows as RR, export_model as X
    R = RR.rows(D); F = [(w["start"][1], *sorted((w["start"][0], w["end"][0]))) for w in X.find_walls(D)[0] if w["axis"] == "x" and w["floor_index"] == 0]
    sx = [0.0, width] + [x for x, _, _ in side]; ys = [0.0] + [r[0] for r in R]; B = []
    def line(runs, stops):
        """runs (a, b) measured along one wall; returns pieces (a, b, flag)"""
        runs = sorted((max(a, min(stops)), min(b, max(stops))) for a, b in runs); out, e = [], None
        for a, b in runs:
            if b - a < 0.02: continue
            if e is not None and a > e: out.append((e, a, 2))
            if e is None or b > e: out.append((a if e is None else max(a, e), b, 1)); e = b if e is None else max(e, b)
        if not out: return out
        lo, hi = out[0][0], e; l = [q for q in stops if lo - REACH <= q < lo]; h = [q for q in stops if hi < q <= hi + REACH]
        return ([(max(l), lo, 2)] if l else []) + out + ([(hi, min(h), 2)] if h else [])
    for y, *_ in [(0.0,)] + R:
        runs = [(a, b) for q, a, b in F if abs(q - y) <= RR.JOIN + 0.1]
        B += [((a, b, y - 0.05, y + 0.05, 0, 3.5), 1, m) for a, b, m in (line(runs, sx) if y else [(0.0, width, 1)])]
    for x in sorted({round(x, 2) for x, _, _ in side}):
        B += [((x - 0.05, x + 0.05, a, b, 0, 3.5), 1, m) for a, b, m in line([(a, b) for q, a, b in side if abs(q - x) < 0.01], ys)]
    deep = max(ys) if len(ys) > 1 else 12.0
    return shell(7) + [((-0.1, 0.1, 0, 12.5, 0, 7), 1, 0), ((width - 0.1, width + 0.1, 0, 12.5, 0, 7), 1, 0)] + B, deep


def look(B, eye, yaw):
    """Ray cast axis-aligned boxes (slab method). Returns kind, distance, measured flag and shade for each pixel."""
    f = W / 2 / np.tan(np.radians(FOV / 2)); u, v = np.meshgrid(np.arange(W) + 0.5 - W / 2, H / 2 - np.arange(H) - 0.5)
    a = np.radians(yaw); fw, rt = np.array([np.sin(a), np.cos(a), 0]), np.array([np.cos(a), -np.sin(a), 0])
    d = fw[None, None] * f + rt[None, None] * u[..., None] + np.array([0, 0, 1.0])[None, None] * v[..., None]; d /= np.linalg.norm(d, axis=-1, keepdims=True); d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    best = np.full((H, W), 1e9); kind = np.zeros((H, W), int); meas = np.ones((H, W), int); ax = np.zeros((H, W), int)
    for (x0, x1, y0, y1, z0, z1), k, m in B:
        lo, hi = np.array([x0, y0, z0]), np.array([x1, y1, z1]); t0, t1 = (lo - eye) / d, (hi - eye) / d
        n, r = np.minimum(t0, t1), np.maximum(t0, t1); tn, tf = n.max(-1), r.min(-1); hit = (tn < tf) & (tn > 1e-6) & (tn < best)
        best[hit] = tn[hit]; kind[hit] = k; meas[hit] = m; ax[hit] = n.argmax(-1)[hit]
    sh = np.array([0.86, 1.0, 0.94])[ax] * np.clip(1.08 - best / 40, 0.6, 1.08); return kind, best, meas, sh


def picture(kind, dist, meas, sh):
    c = COL[kind].copy(); c[(meas == 0) & (kind == 1)] = ASSUMED; c[(meas == 2) & (kind == 1)] = INFERRED; c = c * sh[..., None]; c[kind == 0] = COL[0]
    e = np.zeros((H, W), bool); g = np.log(np.minimum(dist, 60)); e[1:] |= (np.abs(np.diff(g, axis=0)) > 0.12) | (np.diff(kind, axis=0) != 0); e[:, 1:] |= (np.abs(np.diff(g, axis=1)) > 0.12) | (np.diff(kind, axis=1) != 0)
    c[e] *= 0.45; return np.clip(c, 0, 255).astype(np.uint8)


def same(T, M):
    ok = (T[0] == M[0]) & ((T[0] == 0) | (np.abs(T[1] - M[1]) <= np.maximum(0.10, 0.05 * T[1]))); return ok


def spots(floor=0):
    """One eye per true room: walk a 1 m grid, keep free places at least 0.7 m from anything, one per room cell."""
    B = [b for b, k, m in truth_boxes() if k in (1, 4, 5)]; z = EYE + 3.5 * floor; out = []
    zc = 3.2 + 3.5 * floor; wl = [w for w in V.WALLS if w["z"][0] <= zc <= w["z"][1]]; seen = {}
    for x in np.arange(1.0, 14.6, 0.5):
        for y in np.arange(1.0, 11.6, 0.5):
            if y > next(w["at"] for w in V.WALLS if w["name"] == "back") - 0.7: continue          # outside the house
            if any(b[0] - 0.7 < x < b[1] + 0.7 and b[2] - 0.7 < y < b[3] + 0.7 and b[4] < z + 0.1 and b[5] > z - 1.4 for b in B): continue
            key = tuple((w["name"], (y > w["at"]) if w["axis"] == "x" else (x > w["at"])) for w in wl if w["name"] not in ("facade", "back", "west", "east") and (w["a"] <= (x if w["axis"] == "x" else y) <= w["b"]))
            seen.setdefault(key, []).append((x, y))
    for k, p in seen.items():
        p = np.array(p); c = p.mean(0); i = np.argmin(((p - c) ** 2).sum(1)); out.append((float(p[i, 0]), float(p[i, 1]), z))
    return out


def run(models, floor, name):
    from PIL import Image, ImageDraw
    T = truth_boxes(); S = spots(floor); rows, score = [], {k: [] for k in models}; part = {k: {q: [0, 0] for q in ('measured wall', 'inferred wall', 'assumed end wall')} for k in models}; inv = {k: [0, 0] for k in models}; by = {k: {q: [0, 0] for q in KIND} for k in models}
    for e in S:
        for yaw in (0, 90, 180, 270):
            t = look(T, np.array(e), yaw); ims = [picture(*t)]
            for k, B in models.items():
                m = look(B, np.array(e), yaw); ok = same(t, m); score[k].append(float(ok.mean())); ims.append(picture(*m))
                for q, g in (('measured wall', 1), ('inferred wall', 2), ('assumed end wall', 0)):
                    s = (m[0] == 1) & (m[2] == g); part[k][q][0] += int(ok[s].sum()); part[k][q][1] += int(s.sum())
                near = (m[0] == 1) & (m[2] > 0) & (m[1] < t[1] - np.maximum(0.10, 0.05 * t[1])); inv[k][0] += int(near.sum()); inv[k][1] += near.size
                for q, nme in enumerate(KIND):
                    s = t[0] == q; by[k][nme][0] += int(ok[s].sum()); by[k][nme][1] += int(s.sum())
            rows.append((e, yaw, ims))
    r = dict(status="simulated", villa=os.environ.get("VILLA", "A"), pixels=[W, H], rooms=len(S), views=len(rows), right_pixels={k: round(float(np.mean(v)), 3) for k, v in score.items()},
             right_where_model_says={k: {q: (round(a / n, 3) if n else None) for q, (a, n) in d.items()} for k, d in part.items()}, invented_wall_share={k: round(a / n, 3) for k, (a, n) in inv.items()},
             right_by_kind={k: {q: (round(a / n, 3) if n else None) for q, (a, n) in d.items()} for k, d in by.items()})
    os.makedirs(os.path.join(ROOT, "results", "figures", "progress"), exist_ok=True); n = len(models) + 1; z = 2
    im = Image.new("RGB", (n * (W * z + 8), len(rows) * (H * z + 20)), "white"); dr = ImageDraw.Draw(im)
    for i, (e, yaw, ims) in enumerate(rows):
        for j, a in enumerate(ims):
            im.paste(Image.fromarray(a).resize((W * z, H * z), 0), (j * (W * z + 8), i * (H * z + 20) + 18))
            dr.text((j * (W * z + 8) + 2, i * (H * z + 20) + 3), f"{(['true villa'] + list(models))[j]}   x {e[0]:.1f} y {e[1]:.1f}, looking {['in', 'right', 'out', 'left'][yaw // 90]}", fill=(20, 20, 20))
    im.save(os.path.join(ROOT, "results", "figures", "progress", f"inside_{name}.png")); json.dump(r, open(os.path.join(ROOT, "results", "oneside", f"inside_{name}.json"), "w"), indent=1); print(json.dumps(r)); return r


def selftest():
    T = truth_boxes(); e = np.array([3.0, 3.4, 1.5]); t = look(T, e, 0); assert same(t, look(T, e, 0)).all()
    B = [((-50, 50, 4.0, 4.1, -50, 50), 1, 1)]; k, d, _, _ = look(B, np.array([0, 0, 0.0]), 0); assert (k == 1).all() and abs(d[H // 2, W // 2] - 4.0) < 1e-3
    assert not same(look(B, np.zeros(3), 0), look([((-50, 50, 4.5, 4.6, -50, 50), 1, 1)], np.zeros(3), 0)).any(); print("inside_view selftest ok")


if __name__ == "__main__":
    if sys.argv[1] == "selftest": selftest(); sys.exit()
    if sys.argv[1] == "guesses":        # tougher opponents without radar: an empty house, and the true inner walls of villa A and of villa B
        import subprocess
        def plan(v):
            o = subprocess.run([sys.executable, "-W", "ignore", "-c", "import sys;sys.path[:0]=['%s'];import villa as V,json;print(json.dumps([(w['axis'],w['at'],w['a'],w['b']) for w in V.WALLS if w['z'][0]<=1.5<=w['z'][1]]))" % os.path.dirname(HERE)], env=dict(os.environ, VILLA=v), capture_output=True, text=True).stdout
            W_ = json.loads(o.strip().splitlines()[-1]); return model_boxes([(q[1], q[2], q[3]) for q in W_ if q[0] == "x"], [(q[1], q[2], q[3]) for q in W_ if q[0] == "y" and 0.3 < q[1] < 14.7])
        run({"empty house": model_boxes([(0, 0, 15), (12, 0, 15)], []), "plan of villa A": plan("A"), "plan of villa B": plan("B")}, 0, sys.argv[2]); sys.exit()
    if sys.argv[1] == "joined":
        D = np.fromfile(sys.argv[2], np.float32).reshape(-1, 5); J = json.load(open(sys.argv[3])); B, deep = joined(D, [tuple(q) for q in J["segments"]])
        run({"radar model, gaps joined": B, "no radar, walls every 5 m": model_boxes([(0, 0, 15), (5, 0, 15), (10, 0, 15), (12, 0, 15)], [(5, 0, 12), (10, 0, 12)])}, 0, sys.argv[4]); sys.exit()
    fac, side = [], []
    if sys.argv[1] != "none":
        import export_model as X
        D = np.fromfile(sys.argv[1], np.float32).reshape(-1, 5)
        fac = [(w["start"][1], w["start"][0], w["end"][0]) for w in X.find_walls(D)[0] if w["axis"] == "x" and w["floor_index"] == 0]
    if sys.argv[2] != "none": side = [tuple(s) for s in json.load(open(sys.argv[2]))["segments"]]
    print("facing", fac, "side", side); deep = max([f[0] for f in fac], default=12.0)
    run({"radar model": model_boxes(fac, side), "no radar, walls every 5 m": model_boxes([(0, 0, 15), (5, 0, 15), (10, 0, 15), (deep, 0, 15)], [(5, 0, 12), (10, 0, 12)])}, 0, sys.argv[3])
