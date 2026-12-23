"""Claude: what does one changed thing in the house do to the picture from 20 m? Reads fast scans (claude_far_windows.py) with the frozen far rule (crane_far_v4) and sets each beside the plain scan of the same side. Simulated.
  python sim/lab/claude_variant_read.py docs/debate/mass/maps <plain file> <changed file> [<changed file> ...]
Prints per scan: metres drawn, share of the PLAIN house's inner walls shown, share wrong, the same with walls moved 1 m, share shown per wall, metres of line that went and came, and how far the map moved per metre of depth.
TRUTH IS THE PLAIN HOUSE for every scan: where a change takes walls away or puts new things in, read the lines yourself. Saves <folder>/<name>.npz: u (metres along the side), d (metres behind the face), map (dB against the face echo, 0 = as loud as the face),
lines (n x 2: metres along, metres behind the face), floor (their label), walls (name, depth from the face, from, to, upstairs?)."""
import sys, os, io, contextlib, json; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as V4
V, R = V4.V, V4.R; both = ("ground", "up"); out, *files = sys.argv[1:]; os.makedirs(out, exist_ok=True); B = None
for f in files:
    talk = io.StringIO()
    with contextlib.redirect_stdout(talk): q, M = V.face(f, say=True); tags = V.floor_of(f, q, M) if len(M) else []
    u, d = q["u"], np.array([float(V.from_face(q, p)) for p in q["v"]]); A = q["Az"]; o = np.argsort(d); d, A = d[o], A[:, o]; L = np.array([(float(u[k]), float(V.from_face(q, p))) for k, p in M]).reshape(-1, 2)
    P = lambda W: R.places(dict(q, W=W)); G = {}
    for k, p in M: G.setdefault(k, []).append(p)
    per = {}
    for w in q["W"]:
        m = P([w]); n = sum(map(len, m)); per[w["name"]] = (sum(any(abs(z - p) <= .2 for p in G.get(k, [])) for k, y in enumerate(m) for z in y) / max(n, 1), n * .1, abs(float(V.from_face(q, w["at"]))))
    a, m1 = V.score(q, M, both), V.score(q, M, both, 1.); name = os.path.basename(f)[11:-4].replace("_far20_pole_back10", ""); law = V.heard(f)
    print(f"== {name}: drawn {a[3] * .1:.1f} m | shown {a[0] / max(a[1], 1):.2f} of {a[1] * .1:.1f} m | wrong {a[2] / a[3] if a[3] else 0:.2f} | walls moved 1 m {m1[0] / max(m1[1], 1):.2f} | wall read as {q['type']}, face {law[3]:+.1f} dB on the mirror law" + ("" if q["heard"] else " | FACE NOT HEARD"))
    print("   per wall (depth): " + ", ".join(f"{k} {z:.1f} m: {s:.2f} of {n:.1f} m" for k, (s, n, z) in sorted(per.items(), key=lambda x: x[1][2])))
    if B is None: B = dict(A=A, d=d, L=L, u=u)
    else:
        assert np.allclose(B["u"], u); near = lambda X, Y: np.array([bool(len(Y)) and bool(np.any((np.abs(Y[:, 0] - x) < .05) & (np.abs(Y[:, 1] - z) <= .2))) for x, z in X], bool)
        g, c = B["L"][~near(B["L"], L)], L[~near(L, B["L"])]; hist = lambda X: " ".join(f"{int(z)}-{int(z) + 1} m: {np.sum((X[:, 1] >= z) & (X[:, 1] < z + 1)) * .1:.1f}" for z in range(15) if np.any((X[:, 1] >= z) & (X[:, 1] < z + 1))) or "none"
        print(f"   lines gone {len(g) * .1:.1f} m ({hist(g)}) | lines new {len(c) * .1:.1f} m ({hist(c)})")
        A2 = np.array([np.interp(B["d"], d, r) for r in A]); live = (np.maximum(A2, B["A"]) > -60) & np.isfinite(A2) & np.isfinite(B["A"]); D = np.where(live, A2 - B["A"], np.nan)
        with np.errstate(all="ignore"): print("   map change, dB, middle (middle size) per metre of depth: " + " ".join(f"{z}:{np.nanmedian(D[:, (B['d'] >= z) & (B['d'] < z + 1)]):+.1f}({np.nanmedian(np.abs(D[:, (B['d'] >= z) & (B['d'] < z + 1)])):.1f})" for z in range(0, 14)))
    np.savez_compressed(f"{out}/{name}.npz", u=u, d=d, map=A.astype(np.float32), lines=L, floor=np.array(tags, str), walls=np.array([(w["name"], f"{abs(float(V.from_face(q, w['at']))):.2f}", w["a"], w["b"], w["z"][0] > 3) for w in q["W"]], str))
