"""Mole: G502 with 16 missing pieces, one trace per side, and each piece's own echo kept apart by the object the path touched.
"rest" = the full scan minus the paths that touched that piece (same trace, so nothing is subtracted between two traces; the piece's shadow stays in both).
Built on neon_p5p6_lowrows.py (read, not edited). Needs sim/lab/things_score.py beside it. Rows 0.5 0.8 1.2 1.5 and 2.3 m, 1.0 m from the wall.
  card:    python3 -u sim/lab/mole_things_card.py G502 east        (and west)          --tiny = 2 minute try
  laptop:  python sim/lab/mole_things_card.py G502 east --fake=<folder>                no tracing: made-up one-bounce paths through the same code
Output: mole_things_<side>.json (numbers) and .npz (small image patches)."""
import os, sys, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
ROWS = ((0.5, 0.8, 1.2, 1.5), (2.3,))


def B(x0, x1, y0, y1, z0, z1, mat):
    return (x0, x1, y0, y1, z0, z1), mat


# name: (where the size comes from, prediction, boxes)
PIECES = {
    "armchair": ("IKEA Lycksele 0.80 x 1.00 x 0.87 m", "not seen", [B(13.85, 14.85, 0.30, 1.10, 0.0, 0.87, "sofa")]),
    "cushions": ("assumed 0.6 x 0.6 x 0.2 m", "not seen", [B(1.20, 1.80, 9.50, 10.10, 0.0, 0.20, "sofa")]),
    "metalchair": ("as G502's own metal chair, 0.43 x 0.43 x 0.9 m, assumed", "seen", [B(14.30, 14.73, 5.40, 5.83, 0.0, 0.90, "itu_metal")]),
    "bunk": ("IKEA Mydal 2.06 x 0.97 x 1.57 m", "seen", [B(0.20, 1.17, 0.25, 2.31, 0.35, 0.50, "mattress"), B(0.20, 1.17, 0.25, 2.31, 1.20, 1.35, "mattress"),
                                                      B(0.20, 1.17, 0.25, 0.30, 0.0, 1.57, "itu_wood"), B(0.20, 1.17, 2.26, 2.31, 0.0, 1.57, "itu_wood")]),
    "cot": ("assumed 1.2 x 0.6 x 0.9 m", "not seen", [B(0.20, 1.40, 5.65, 6.25, 0.35, 0.45, "mattress"), B(0.20, 1.40, 5.65, 5.67, 0.0, 0.90, "itu_wood"), B(0.20, 1.40, 6.23, 6.25, 0.0, 0.90, "itu_wood")]),
    "desk": ("IKEA Smastad desk part 1.48 x 0.60 x 0.73 m", "not seen", [B(0.20, 0.80, 7.50, 8.98, 0.70, 0.73, "itu_wood"), B(0.20, 0.80, 7.50, 7.53, 0.0, 0.70, "itu_wood"), B(0.20, 0.80, 8.95, 8.98, 0.0, 0.70, "itu_wood")]),
    "tv": ("55 inch 16:9 = 1.22 x 0.69 m (computed)", "seen", [B(13.43, 13.48, 0.50, 1.72, 1.00, 1.69, "itu_metal")]),
    "sink": ("fixture sheet, rough, 0.8 x 0.5 x 0.18 m", "not seen", [B(0.20, 0.70, 2.38, 3.04, 0.72, 0.90, "itu_metal")]),
    "bath": ("standard 1.53 x 0.76 m, height 0.55 assumed, steel", "seen", [B(14.10, 14.86, 8.40, 9.93, 0.0, 0.55, "itu_metal")]),
    "shower": ("enclosure 0.81 x 0.81 m, 2.0 m glass", "not seen", [B(12.60, 13.41, 8.20, 9.01, 0.0, 0.05, "itu_metal"), B(12.60, 12.61, 8.20, 9.01, 0.05, 2.0, "itu_glass"), B(12.60, 13.41, 9.00, 9.01, 0.05, 2.0, "itu_glass")]),
    "lamp": ("assumed: 3 cm pole 1.5 m, fabric shade", "not seen", [B(14.60, 14.63, 4.60, 4.63, 0.0, 1.35, "itu_metal"), B(14.45, 14.80, 4.45, 4.80, 1.35, 1.60, "sofa")]),
    "plant": ("assumed 0.5 x 0.5 x 1.2 m", "not seen", [B(14.30, 14.80, 3.60, 4.10, 0.0, 1.20, "plant")]),
    "column_w": ("0.3 m square, 3.5 m (assumed)", "seen", [B(3.00, 3.30, 3.00, 3.30, 0.0, 3.50, "itu_concrete")]),
    "column_e": ("0.3 m square, 3.5 m (assumed)", "seen", [B(12.00, 12.30, 3.00, 3.30, 0.0, 3.50, "itu_concrete")]),
    "board": ("assumed 0.4 x 0.6 x 0.12 m steel", "seen", [B(14.78, 14.90, 7.50, 7.90, 1.20, 1.80, "itu_metal")]),
    "lift": ("2-person home lift car 0.8 x 0.7 m, 2.2 m high", "seen", [B(2.50, 3.30, 5.70, 6.40, 0.0, 2.20, "itu_metal")]),
    "pipes": ("two 11 cm pipes, floor to ceiling, assumed metal", "seen", [B(14.75, 14.86, 10.10, 10.21, 0.0, 3.50, "itu_metal"), B(14.55, 14.66, 10.10, 10.21, 0.0, 3.50, "itu_metal")]),
}
NAMES = list(PIECES)


def add_pieces(V):
    V.CUSTOM["plant"] = (2.5, 0.30, 0.10)                       # wet foliage, assumed
    for name, (_, _, boxes) in PIECES.items():
        V.FURNITURE.extend(dict(name=f"new_{name}_{i}", box=b, mat=m, cls="added") for i, (b, m) in enumerate(boxes))


def overlaps(V):
    old = [f for f in V.FURNITURE if f["cls"] != "added" and f["box"][4] < 3.0]; bad = []
    walls = [(w["name"], (w["a"], w["b"], w["at"] - w["t"] / 2, w["at"] + w["t"] / 2) if w["axis"] == "x" else (w["at"] - w["t"] / 2, w["at"] + w["t"] / 2, w["a"], w["b"])) for w in V.WALLS if w["z"][0] == 0]
    for f in V.FURNITURE:
        if f["cls"] != "added": continue
        b = f["box"]
        for g in old:
            c = g["box"]
            if all(min(b[2 * k + 1], c[2 * k + 1]) - max(b[2 * k], c[2 * k]) > 0.005 for k in range(3)): bad.append((f["name"], g["name"]))
        for n, c in walls:
            if all(min(b[2 * k + 1], c[2 * k + 1]) - max(b[2 * k], c[2 * k]) > 0.005 for k in range(2)): bad.append((f["name"], n))
    return bad


def hook(K):
    """each pair's result becomes (1 + pieces, tones): the full echo, then each piece's own paths"""
    import hollow
    orig_sums, orig_window, orig_split = hollow.sums, K.run_window, K.run_split
    got, calls, ids = {}, [], {}

    def sums(W, sc, objs, xml, n, a, tau, inter, objects, verts, start):
        for k in NAMES:
            own = [sc.get(o).object_id for o in objs if o.startswith(f"furn_new_{k}_")]
            assert own, k
            hit = (np.isin(objects, own) & (inter > 0)).any(0)
            if hit.any():
                got[k] = orig_sums(W, sc, objs, xml, n[hit], a[hit], tau[hit], inter[:, hit], objects[:, hit], verts[:, hit], start[hit])
        return orig_sums(W, sc, objs, xml, n, a, tau, inter, objects, verts, start)

    def run_window(xml, objs, txw, rxw, depth, rays, *a, **kw):
        got.clear()
        out = orig_window(xml, objs, txw, rxw, depth, rays, *a, **kw)
        rx = np.array([p[:3] for p in rxw]); tx = np.array([p[:3] for p in txw])
        rows, cols = np.nonzero((np.abs(rx[:, None, 0] - tx[None, :, 0]) <= K.PANEL_W) & (np.array([p[3] for p in rxw])[:, None] == np.array([p[3] for p in txw])[None, :]))
        lab = np.zeros((len(rxw), len(txw), len(NAMES), K.NF), np.complex64)
        for g, k in enumerate(NAMES):
            if k in got:
                u, h = got[k]; lab[rows[u], cols[u], g] = h[:, 0]
        calls.append(lab)
        return out

    def run_split(*a, **kw):
        calls.clear()
        out = orig_split(*a, **kw)
        lab = np.concatenate(calls, 1)
        K.H_HOLLOW = np.concatenate([K.H_HOLLOW[:, :, None], lab], 2)
        return out

    hollow.sums, K.run_window, K.run_split = sums, run_window, run_split


def house_to_side(side, box):
    x0, x1, y0, y1 = box
    return ((y0, y1), (15 - x1, 15 - x0)) if side == "east" else ((y0, y1), (x0, x1))       # (along the wall), (behind the wall)


def score(H, tx, rx, freqs, side, out):
    import things_score as S
    full = H[:, 0].astype(np.complex64)
    sig = S.noise_sigma(tx, len(freqs)); rng = np.random.default_rng(1)
    noise = ((rng.standard_normal(full.shape) + 1j * rng.standard_normal(full.shape)) * sig / np.sqrt(2)).astype(np.complex64)
    Pn, dL, f0 = S.compress(noise, freqs); table, patch = [], {}
    u = np.arange(0.0, 11.45, 0.05)
    for g, k in enumerate(NAMES):
        own = H[:, g + 1].astype(np.complex64)
        Po = S.compress(own, freqs)[0]; Pr = S.compress(full - own + noise, freqs)[0]
        boxes = np.array([b for b, _ in PIECES[k][2]])
        (u0, u1), (d0, d1) = house_to_side(side, (boxes[:, 0].min(), boxes[:, 1].max(), boxes[:, 2].min(), boxes[:, 3].max()))
        d = np.arange(max(d0 - 0.25, 0.05), d1 + 0.25, 0.04)
        inu = np.flatnonzero((u >= u0 - 0.2) & (u <= u1 + 0.2)); wide = len(inu)
        for row in [z for grp in ROWS for z in grp]:
            mask = (np.abs(tx[:, 2] - row) < 0.01) & (np.abs(rx[:, 2] - row) < 0.01)
            if not mask.any(): continue
            V3 = np.array([S.focus_column([Po, Pr, Pn], dL, f0, tx, rx, 1.0, ui, d, np.full(len(d), row), mask) for ui in u])      # (u, 3, d)
            piece = np.abs(V3[inu, 0]).max(); col = np.abs(V3[:, 1]).max(1)
            clutter = np.percentile([col[i:i + wide].max() for i in range(len(col) - wide + 1)], 90)
            nz = np.sqrt((np.abs(V3[inu, 2]) ** 2).mean())
            db = lambda v: round(float(20 * np.log10(v + 1e-30)), 1)
            table.append(dict(piece=k, side=side, row=row, behind_wall_m=round(float(d0), 2), echo_db=db(piece), over_rest_db=round(db(piece) - db(clutter), 1),
                              over_noise_db=round(db(piece) - db(nz), 1),
                              over_rest_here_db=round(db(piece) - db(np.abs(V3[inu, 1]).max()), 1), predicted=PIECES[k][1], status="simulated"))
            patch[f"{k}_{row}"] = V3[inu][:, :2].astype(np.complex64)
    seen = {k: any(r["over_rest_db"] > 0 and r["over_noise_db"] > 10 for r in table if r["piece"] == k) for k in NAMES}
    json.dump(dict(side=side, seen=seen, rows=table, sizes={k: v[0] for k, v in PIECES.items()}), open(out + ".json", "w"), indent=0)
    np.savez_compressed(out + ".npz", **patch)
    print("seen on", side, ":", [k for k in NAMES if seen[k]], flush=True)
    print("not seen:", [k for k in NAMES if not seen[k]], flush=True)
    print("wrote", out + ".json", os.path.getsize(out + ".json"), "bytes,", out + ".npz", os.path.getsize(out + ".npz"), "bytes", flush=True)


def fake_window(K, V, side):
    """stand-in for the tracer: one bounce per piece per pair, off the nearest point of its first box"""
    import hollow

    class O:
        def __init__(s, i): s.object_id = i

    def plain(W, sc, objs, xml, n, a, tau, inter, objects, verts, start):
        u, s = np.unique(n, return_index=True); e = np.r_[s[1:], len(n)]
        ph = np.exp(-2j * np.pi * np.outer(tau, W.FREQS))
        return u, np.stack([(a[i:j, 0, None] * ph[i:j]).sum(0) for i, j in zip(s, e)])[:, None]
    hollow.sums = plain

    def run_window(xml, objs, txw, rxw, depth, rays):
        order = {n: i + 1 for i, n in enumerate(objs)}
        sc = type("S", (), {"get": lambda s, n: O(order[n])})()
        rows, cols = np.nonzero(np.abs(np.array([p[0] for p in rxw])[:, None] - np.array([p[0] for p in txw])[None]) <= K.PANEL_W)
        n, a, tau, obj = [], [], [], []
        for q, (i, j) in enumerate(zip(rows, cols)):
            t = np.array(txw[j][:3]); r = np.array(rxw[i][:3])
            for f in V.FURNITURE:
                if f["cls"] != "added" or not f["name"].endswith("_0"): continue
                b = f["box"]; p = np.clip((t + r) / 2, b[0::2], b[1::2])
                d = (p[0] if side == "west" else 15 - p[0])
                L = np.linalg.norm(t - p) + np.linalg.norm(r - p) + 2 * 0.2 * (3.15 ** 0.5 - 1)
                n.append(q); a.append([3e-3 / L ** 2]); tau.append(L / 299792458.0); obj.append(order["furn_" + f["name"]])
        n = np.array(n); obj = np.array(obj)[None]
        u, h = hollow.sums(K, sc, objs, xml, n, np.array(a, np.complex64), np.array(tau), np.ones_like(obj), obj, np.zeros((1, len(n), 3)), np.zeros((len(n), 3)))
        H2 = np.zeros((len(rxw), len(txw), K.NF), np.complex64); H2[rows[u], cols[u]] = h[:, 0]
        K.H_HOLLOW = H2
        return np.zeros((len(rxw), len(txw), K.NF), np.complex64), len(n)

    def run_split(xml, objs, txw, rxw, depth, rays):
        q = [K.run_window(xml, objs, [t], rxw, depth, rays) + (K.H_HOLLOW,) for t in txw]
        K.H_HOLLOW = np.concatenate([x[2] for x in q], 1)
        return np.concatenate([x[0] for x in q], 1), 0
    K.run_window, K.run_split = run_window, run_split


if __name__ == "__main__":
    villa, side = sys.argv[1:3]
    assert villa == "G502" and side in ("east", "west")
    folder = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--fake=")), None)
    tiny = "--tiny" in sys.argv
    out_dir = folder or "/content/neon_out/p5p6"; os.makedirs(out_dir, exist_ok=True)
    out = f"{out_dir}/mole_things_{side}" + ("_tiny" if tiny else "")
    if not folder and os.path.exists(out + ".json"):
        sys.exit(print("SKIP existing", out))
    path = os.path.join(HERE, "neon_p5p6_lowrows.py"); src = open(path).read()

    def swap(old, new):
        global src
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    swap('    if variant == "v1_base":\n        pass\n', '    if variant == "v1_base":\n        ADD(V)\n')
    swap('xml, objs = K.build("A_nob")', 'xml, objs = K.build("A_nob")\n    CHANGE(V, K)')
    swap('f"{villa}_p5p6_{side}_{variant}"', 'f"{villa}_p5p6_{side}_{variant}_things"')
    a = src.index('    out_dir = "/content/neon_out/p5p6"'); b = src.index('    gc.collect()\n    return out_raw')
    src = src[:a] + "    SAVE((np.array(HH_list) * K.ELEMENT_SCALE).astype(np.complex64), np.array(T_list, np.float32), np.array(R_list, np.float32), K.FREQS, side, OUT)\n    out_raw = OUT\n" + src[b:]
    if folder:
        swap("import walk_hollow as K; importlib.reload(K)", "import walk_hollow as K; importlib.reload(K); K.DATA = OUTDIR")

    def change(V, K):
        bad = overlaps(V)
        assert not bad, bad
        if folder:
            K.TX_DX *= 4; K.RX_DX *= 2; fake_window(K, V, side)
        if tiny:
            K.TX_DX *= 8
        hook(K)
    g = dict(__name__="neon_patched", __file__=path, ADD=add_pieces, CHANGE=change, SAVE=score, OUT=out, OUTDIR=folder)
    exec(compile(src, path, "exec"), g)
    g["run_variant"](villa, side, "v1_base", rows_list=ROWS)
