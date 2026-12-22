"""Take the house face's own late echoes (hollow block echoing in itself, roof edge with a leg over the ground) out of a stored 20 m file, then map and score it. Simulated.
What is removed: face echo of that pair x a template S(f) of what follows the face by 0.25 to 1.5 m of depth. Templates: own = median over places of the same file, per antenna heights and spacing;
other = the same from another stored file (other side or other house, so this file's walls never enter); calc = the outer block alone from the block solver (knows the block exactly).
  python sim/lab/raven_remove.py level <file> <method> [source]   levels against the face by depth, before and after (files cached in my scratchpad)
  python sim/lab/raven_remove.py map <tag> <file or cached>      focus with Crane's scorer, keep the maps
  python sim/lab/raven_remove.py score <tag> ...                 true and false wall metres under 6 m"""
import os, sys, numpy as np; sys.path[:0] = ["sim", "sim/lab"]
C0 = 299792458.0; D = "/tmp/claude-1000/s/314614984985/scratchpad/raven"; os.makedirs(D, exist_ok=True)

def face_delay(X, tx, rx, f, a):
    """Crane's face_delay, same numbers, kept here so no scorer has to be imported"""
    c = np.abs(rx[:, 0] - tx[:, 0]) < .15; n = 8192; dL = C0 / (n * (f[1] - f[0])); P = np.abs(np.fft.ifft(X[c] * np.blackman(len(f)), n=n, axis=1))
    L0 = np.sqrt((rx[c, 0] - tx[c, 0])**2 + (rx[c, 2] - tx[c, 2])**2 + (2 * a)**2); off = np.arange(-.9, .9, .01); at = ((L0[:, None] + off[None, :]) / dL) % n; i = at.astype(int); w = at - i
    return float(np.median(off[((1 - w) * np.take_along_axis(P, i % n, 1) + w * np.take_along_axis(P, (i + 1) % n, 1)).argmax(1)])) / 2

def read(path):
    z = dict(np.load(path)); X = z["H_hollow"].astype(complex); tx, rx, f = z["tx"].astype(float), z["rx"].astype(float), z["freqs"].astype(float); a = float(z["dist"])
    across = np.abs(rx[:, :2] - tx[:, :2]).max(1); L = np.sqrt(across**2 + (rx[:, 2] - tx[:, 2])**2 + (2 * a)**2) + 2 * face_delay(X, tx, rx, f, a)
    G = X * np.exp(2j * np.pi * f * L[:, None] / C0); w = np.blackman(len(f)); A = (G * w).sum(1) / w.sum()
    keys = [(round(float(p), 1), round(float(q), 1), int(round(float(s) / .05))) for p, q, s in zip(tx[:, 2], rx[:, 2], across)]
    return z, X, G, A, L, f, keys

def late(T, f, d1=.25, d2=1.5):
    """the part of T(f) that arrives d1 to d2 metres of depth after the face: ridge fit on a 4 cm path grid, wide enough to hold the garden wall echo in front"""
    e = np.arange(-12., 9., .04); B = np.exp(-2j * np.pi * np.outer(f, e) / C0); c = np.linalg.solve(B.conj().T @ B + 2. * np.eye(len(e)), B.conj().T @ T)
    sel = (e >= 2 * d1) & (e <= 2 * d2); return B[:, sel] @ c[sel]

def templates(path):
    z, X, G, A, L, f, keys = read(path); good = np.abs(A) > .5 * np.median(np.abs(A)); out = {}
    for k in sorted(set(keys)):
        m = good & np.array([q == k for q in keys])
        if m.any(): R = G[m] / A[m, None]; out[k] = late(np.median(R.real, 0) + 1j * np.median(R.imag, 0), f)
    return out

def others(path, method):
    """mean: the plain average over places (0.25 to 6 m); rank1, rank3: the strongest 1 or 3 patterns over places (0.25 to 6 m); median6: my median, up to 6 m"""
    z, X, G, A, L, f, keys = read(path); e = np.arange(-12., 9., .04); B = np.exp(-2j * np.pi * np.outer(f, e) / C0); sel = (e >= .5) & (e <= 12.)
    op = B[:, sel] @ np.linalg.solve(B.conj().T @ B + 2. * np.eye(len(e)), B.conj().T)[sel]; R = (G / A[:, None]) @ op.T; good = np.abs(A) > .5 * np.median(np.abs(A)); T = np.zeros_like(G)
    for k in sorted(set(keys)):
        all_ = np.array([q == k for q in keys]); m = good & all_
        if method == "mean6": T[all_] = R[m].mean(0)
        elif method == "median6": T[all_] = np.median(R[m].real, 0) + 1j * np.median(R[m].imag, 0)
        else: V = np.linalg.svd(R[m], full_matrices=False)[2][:int(method[4:])]; T[all_] = R[all_] @ V.conj().T @ V
    return T

def calc():
    os.environ.update(HARD="1", VILLA="G502", SIDE="west"); g = {}
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()): exec(open("sim/lab/ant_ridge.py").read().split("for side in")[0], g)
    f, R = g["f"], g["table"](g["p"], g["L"]); n = 8192; w = np.blackman(len(f)); P = np.fft.ifft(R * w, n=n); d = np.fft.fftfreq(n, f[1] - f[0]) * C0
    near = np.abs(d) < .3; t0 = d[near][np.abs(P[near]).argmax()]; G = R * np.exp(2j * np.pi * f * t0 / C0); A = (G * w).sum() / w.sum()
    return late(G / A, f), float(t0)

def removed(path, method, source=None):
    z, X, G, A, L, f, keys = read(path)
    if method[:4] in ("mean", "medi", "rank"): T = others(path, method)
    elif method == "calc": S, t0 = calc(); T = np.tile(S, (len(X), 1))
    else: tab = templates(source or path); T = np.array([tab.get(k, 0 * f) for k in keys])
    z["H_hollow"] = (X - A[:, None] * T * np.exp(-2j * np.pi * f * L[:, None] / C0)).astype(np.complex64)
    return z

def levels(z):
    X = z["H_hollow"].astype(complex); tx, rx, f = z["tx"].astype(float), z["rx"].astype(float), z["freqs"].astype(float); a = float(z["dist"]); c = np.abs(rx[:, 0] - tx[:, 0]) < .15
    n = 8192; dL = C0 / (n * (f[1] - f[0])); P = np.abs(np.fft.ifft(X[c] * np.blackman(len(f)), n=n, axis=1)); d = np.arange(-.15, 1.51, .01)
    L0 = np.sqrt((rx[c, 0] - tx[c, 0])**2 + (rx[c, 2] - tx[c, 2])**2 + (2 * a)**2) + 2 * face_delay(X, tx, rx, f, a)
    at = ((L0[:, None] + 2 * d[None, :]) / dL) % n; i = at.astype(int); w = at - i; V = (1 - w) * np.take_along_axis(P, i % n, 1) + w * np.take_along_axis(P, (i + 1) % n, 1)
    face = V[:, np.abs(d) < .1].max(1); k = face > .5 * np.median(face); V = V[k] / face[k, None]
    return [20 * np.log10(np.median(V[:, np.abs(d - x) <= .05].max(1))) for x in (0., .3, .45, .6, .8, 1.0, 1.15, 1.25, 1.4)]

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "level":
        path, method = sys.argv[2], sys.argv[3]; source = sys.argv[4] if len(sys.argv) > 4 else None; z = removed(path, method, source)
        side = path.split("_far20_")[0].replace("results/neon/", ""); kind = path.split("_far20_")[1][:-4]
        tag = method if method != "other" else "other" + source.split("raw_hollow_")[1].split("_far20")[0].replace("_", "")
        np.savez(f"{D}/{os.path.basename(side)}_far20_{kind}_rv{tag}.npz", **z)
        print("depth m          0.0  0.3 0.45  0.6  0.8  1.0 1.15 1.25  1.4"); print("before       ", " ".join(f"{v:4.0f}" for v in levels(dict(np.load(path))))); print(f"after {tag:8s}", " ".join(f"{v:4.0f}" for v in levels(z)))
    if mode == "split":
        for path in sys.argv[2:]:
            z = dict(np.load(path)); side = path.split("raw_hollow_")[1].split("_far20")[0]; n = len(z["tx"])
            for h_ in (2.3, 2.8):
                m = (np.abs(z["tx"][:, 2] - h_) < .05) & (np.abs(z["rx"][:, 2] - h_) < .05)
                np.savez(f"{D}/{side}_h{int(h_*10)}.npz", **{k: (v[m] if getattr(v, "ndim", 0) and len(v) == n else v) for k, v in z.items()})
    if mode == "map":
        import io, contextlib, re
        with contextlib.redirect_stdout(io.StringIO()): import crane_far_c as C
        for tag, path in zip(sys.argv[2::2], sys.argv[3::2]):
            h, side = re.search(r"raw_hollow_(\w+?)_(west|east|front|back)_far20_", path).groups()
            tmp = f"{D}/raw_hollow_{h}_{side}_far20_rvm{tag}.npz"; q_ = dict(np.load(path)); np.savez(tmp, **q_)
            q = C.load(tmp); np.savez(f"{D}/map_{tag}.npz", u=q["u"], v=q["v"], Az=q["Az"], A0=q["A0"], g=q["g"], gap=q["gap"], deep=q["deep"], flip=q["flip"], h=h, side=side); os.remove(tmp); os.remove(f"{os.path.dirname(D)}/late_{os.path.basename(tmp)}"); os.remove(path) if path.startswith(D) else None
            print("mapped", tag, flush=True)
    if mode == "score":
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()): import crane_far_c as C, crane_far_score as S
        for tag in sys.argv[2:]:
            tag, _, second = tag.partition("+"); m = dict(np.load(f"{D}/map_{tag}.npz")); n2 = dict(np.load(f"{D}/map_{second}.npz")) if second else None; h, side = str(m["h"]), str(m["side"]); u = m["u"]
            q = dict(u=u, v=m["v"], Az=m["Az"], A0=m["A0"], g=float(m["g"]), gap=float(m["gap"]), deep=float(m["deep"]), flip=bool(m["flip"]), W=S.walls_of(h, side) + S.walls_of(h, side, True))
            P = [[z for z in p if z < 6] for p in C.places(q)]; n = sum(map(len, P)); out = []
            for lim in (-32, -36, -40, -44):
                M = [(k, p) for k, p in C.lines(q, "C", lim) if p < 6]; got = {}
                if second:
                    N = C.lines(dict(q, Az=n2["Az"], A0=n2["A0"], g=float(n2["g"])), "C", lim); M = [(k, p) for k, p in M if any(j == k and abs(r - p) <= .1 for j, r in N)]
                for k, p in M: got.setdefault(k, []).append(p)
                hit = sum(any(abs(z - p) <= .2 for p in got.get(k, [])) for k, pl in enumerate(P) for z in pl)
                bad = [p for k, p in M if not any(abs(z - p) <= .3 for z in C.places(q)[k])]
                out.append(f"{lim}: true {hit*.1:.1f}/{n*.1:.1f}, false {len(bad)*.1:.1f} (<0.9 m {sum(p < .9 for p in bad)*.1:.1f}, 0.9-1.4 {sum(.9 <= p < 1.4 for p in bad)*.1:.1f})")
            print(f"{tag + ('+' + second if second else ''):20s}| " + " | ".join(out))
