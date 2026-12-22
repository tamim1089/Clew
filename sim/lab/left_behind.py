"""Left-behind transmitter: one transmitter stands still at each end of the house, the officer walks on with the receivers.
Geometry (angle theta off the wall normal, D = distance between transmitter and receiver along the walk):
  a side wall at x = c that meets a facing wall at y = yw sends the wave back parallel to how it came in. Path length
  L = 2 sqrt((c - m)^2 + (yw - y0)^2), m = the midpoint of the two antennas. The wave touches the facing wall at
  x = c - D/2 and the side wall at s = (D/2) (yw - y0) / |c - m| in front of the corner. With both antennas together s = 0,
  so only the corner shows. When the receiver walks away, s slides along the side wall, and a door leaves a gap.
  This path gets shorter as the receiver walks away from the transmitter; a facing wall's own echo gets longer.
Usage: VILLA=A left_behind.py trace <tag> [noside]   |   VILLA=A left_behind.py image <tag> [yw,yw..]   |   selftest"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE)]
import numpy as np, villa as V, oneside as O
ENDS = {"left": (-2.0, 40.0), "right": (17.0, -40.0)}              # x of the standing transmitter, panel turn (deg) toward the house
ROWS = tuple(float(z) for z in os.environ.get("ROWS", "3.0,3.4").split(","))
DX = float(os.environ.get("DX", "0.05")); T_PAIR = DX / 1.0 / 4                                   # 1 m/s walk, time shared by 2 heights x 2 standing units


def trace(tag, noside):
    import walk as W
    if noside:
        V.WALLS[:] = [w for w in V.WALLS if w["axis"] == "x" or w["name"] in ("west", "east")]
        os.environ["VILLA"] = os.environ.get("VILLA", "A") + "_noside"
    W.PANEL_W, W.COUPLING_RESIDUAL_DB = 99.0, -20.0                # direct path: both antennas look away from each other (modelled)
    xml, objs = W.build("A_bnd"); H, T, R = [], [], []; t0 = time.time(); n = 0
    for end, (xt, yaw) in ENDS.items():
        W.YAW_DEG = yaw; tx = [(xt, V.WALK_Y, z, "p") for z in ROWS]
        xs = np.arange(-2.0, 17.0, DX) + DX / 2; k = int(os.environ.get("NRX", "30"))
        for a in range(0, len(xs), k):
            rx = [(x, V.WALK_Y, z, "p") for x in xs[a:a + k] for z in ROWS]
            h, m = W.run_window(xml, objs, tx, rx, 8, int(os.environ.get("RAYS", "200000"))); n += m
            for j, t in enumerate(tx):
                H += list(h[:, j]); T += [t[:3]] * len(rx); R += [r[:3] for r in rx]
            print(f"{tag} {end} x {xs[a]:.1f} paths {m} {time.time() - t0:.0f} s", flush=True)
    np.savez(os.path.join(O.DATA, f"left_{tag}.npz"), H=(np.array(H) * W.ELEMENT_SCALE).astype(np.complex64), tx=np.array(T), rx=np.array(R), freqs=W.FREQS)
    print(f"{tag} done {len(H)} pairs {n} paths {time.time() - t0:.0f} s", flush=True)


def trace_line(tag, noside):
    """Every standing place: transmitter each STEP m along the walk, receivers walking away to the right with both
    antennas turned 40 degrees right, then away to the left with both turned left. Only then does a side wall's path shorten."""
    import walk as W
    if noside:
        V.WALLS[:] = [w for w in V.WALLS if w["axis"] == "x" or w["name"] in ("west", "east")]
        os.environ["VILLA"] = os.environ.get("VILLA", "A") + "_noside"
    if "bricked" in sys.argv[3:]:                                  # control: same villa, doors in its side walls filled with block
        V.WALLS[:] = [dict(w, doors=[]) if w["axis"] == "y" else w for w in V.WALLS]; os.environ["VILLA"] = os.environ.get("VILLA", "A") + "_bricked"
    W.PANEL_W, W.COUPLING_RESIDUAL_DB = 99.0, -20.0
    step, far = float(os.environ.get("STEP", "1.0")), float(os.environ.get("FAR", "14")); k = int(os.environ.get("NRX", "30"))
    xml, objs = W.build("A_bnd"); H, T, R, Y = [], [], [], []; t0 = time.time()
    places = [float(q) for q in os.environ["SITES"].split(",")] if os.environ.get("SITES") else np.arange(-3.0, 17.01, step)
    low = [float(q) for q in os.environ["RXROWS"].split(",")] if os.environ.get("RXROWS") else ROWS     # walker's heights, if not the same
    for xt in places:
        tx = [(xt, float(os.environ.get("TX_Y", V.WALK_Y)), z, "p") for z in ROWS]
        for yaw in (40.0, -40.0):                                  # walk right looking right, then walk left looking left
            W.YAW_DEG = yaw; xs = np.arange(xt + DX, min(xt + far, 18.0), DX) if yaw > 0 else np.arange(xt - DX, max(xt - far, -3.0), -DX)[::-1]
            for a in range(0, len(xs), k):
                rx = [(x, V.WALK_Y, z, "p") for x in xs[a:a + k] for z in low]; h, m = W.run_window(xml, objs, tx, rx, 8, int(os.environ.get("RAYS", "200000")))
                for j, t in enumerate(tx):
                    H += list(h[:, j]); T += [t[:3]] * len(rx); R += [r[:3] for r in rx]; Y += [yaw] * len(rx)
        print(f"{tag} standing at {xt:.1f}: {len(H)} pairs {time.time() - t0:.0f} s", flush=True)
    np.savez(os.path.join(O.DATA, f"line_{tag}.npz"), H=(np.array(H) * W.ELEMENT_SCALE).astype(np.complex64), tx=np.array(T), rx=np.array(R), yaw=np.array(Y), freqs=W.FREQS)
    print(f"{tag} LINE DONE {time.time() - t0:.0f} s", flush=True)


def predict(c, yw, tx, rx, walls):
    """Path length for each pair and the touched spot s (m in front of the corner) on the side wall at x = c, by mirror
    images: two walls at a right angle turn the transmitter into an image at (2c - x, 2yw - y). Works for any two places."""
    near = np.abs(rx[:, 0] - c) < np.abs(tx[:, 0] - c); a = np.where(near[:, None], tx, rx); b = np.where(near[:, None], rx, tx)   # b is the unit nearer the side wall
    im = np.stack([2 * c - a[:, 0], 2 * yw - a[:, 1], a[:, 2]], 1); u = im - b; L = np.linalg.norm(u, axis=1)
    k = (c - b[:, 0]) / np.where(np.abs(u[:, 0]) > 1e-9, u[:, 0], 1e-9); q = (yw - b[:, 1]) / u[:, 1]      # shares of the path at the side wall and at the facing wall
    P = b + k[:, None] * u; s = yw - P[:, 1]; F = b + q[:, None] * u; F = np.stack([2 * c - F[:, 0], F[:, 1], F[:, 2]], 1)
    return L + O.wall_extra(a, F, walls) + O.wall_extra(P, b, walls), s, np.abs(u[:, 0] / u[:, 1])


def approaching(H, f, tx, rx, lo=0.25, hi=0.97, soft=0.06):
    """Keep only echoes whose path gets shorter as the receiver walks away from the standing transmitter (seismic dip or
    f-k filter). An echo has phase -2 pi f L / C0, so over the walk its wavenumber is -f/C0 dL/dx: side walls have
    dL/dx = -sin(theta) toward them, facing walls and the direct path have the other sign."""
    out = np.zeros_like(H, dtype=np.complex64); key = np.round(np.c_[tx[:, 0] * 100, tx[:, 2] * 100, rx[:, 2] * 100]).astype(int)
    for k in np.unique(key, axis=0):
        i = np.flatnonzero((key == k).all(1)); i = i[np.argsort(rx[i, 0])]; n = len(i); pad = 1 << int(np.ceil(np.log2(2 * n)))
        away = 1 if tx[i[0], 0] < rx[i, 0].mean() else -1           # walking direction away from this transmitter
        F = np.fft.fft(H[i], pad, axis=0); kx = np.fft.fftfreq(pad, DX)[:, None]
        slope = -kx * away / (f[None] / O.C0)                       # dL/dx along the direction away from the transmitter
        g = 1 / (1 + np.exp((slope + lo) / (soft / 4))) * 1 / (1 + np.exp(-(slope + hi) / (soft / 4)))
        out[i] = np.fft.ifft(F * g, axis=0)[:n]
    return out


def image(P, dL, f0, tx, rx, yw, walls, cs, win=0.5, step=0.25, ang=(0.36, 2.2)):
    """Power and coherence per side-wall place: rows (c, centre s, dB-ready power, coherence, pairs)."""
    out = []
    for xt in np.unique(tx[:, 0]):
        e = tx[:, 0] == xt; t, r, p = tx[e], rx[e], P[e]; grp = np.round(t[:, 2] * 10 + r[:, 2] * 1000).astype(int); us, gi = np.unique(grp, return_inverse=True)
        for c in cs:
            L, s, tan = predict(c, yw, t, r, walls); ok = (s < yw - 0.1) & (tan > ang[0]) & (tan < ang[1])
            if ok.sum() < 8: continue
            v = np.where(ok, O.sample(p, dL, f0, L[:, None])[:, 0], 0)
            for x0 in np.arange(r[:, 0].min(), r[:, 0].max(), step):
                w = ok & (np.abs(r[:, 0] - x0) <= win)
                if w.sum() < 0.6 * (2 * win / DX) * len(us): continue
                a = np.bincount(gi[w], v[w].real, len(us)) + 1j * np.bincount(gi[w], v[w].imag, len(us)); nn = np.bincount(gi[w], minlength=len(us))
                out.append((c, s[w].mean(), (np.abs(a) ** 2).sum() / w.sum(), (np.abs(a) ** 2).sum() / (nn * np.bincount(gi[w], np.abs(v[w]) ** 2, len(us))).sum(), w.sum(), xt))
    return np.array(out)


def run_image(tag, yws):
    d = np.load(os.path.join(O.DATA, f"left_{tag}.npz")); f = d["freqs"]; tx, rx = d["tx"].astype(float), d["rx"].astype(float)
    H, sig = O.add_noise(d["H"], f, T_PAIR, np.random.default_rng(1)); N = H - d["H"]
    if os.environ.get("DIP", "1") == "1":
        H, N = approaching(H, f, tx, rx), approaching(N, f, tx, rx)
    P, dL = O.profiles(H, f); N, _ = O.profiles(N, f); floor = (np.abs(N[:, 200:-200]) ** 2).mean()
    walls = O.walls_known("A_bnd"); cs = np.arange(0.5, 14.51, 0.05); truth = O.perp_truth(ROWS[0]); res = {}
    for yw in yws:
        I = image(P, dL, f[0], tx, rx, yw, walls, cs); db = 10 * np.log10(I[:, 2] / floor); y = yw - I[:, 1]
        on = np.array([any(abs(c - a) <= 0.10 and s0 + .1 <= q <= s1 - .1 for a, s0, s1 in truth) for c, q in zip(I[:, 0], y)])
        line = np.array([any(abs(c - a) <= 0.10 for a, *_ in truth) for c in I[:, 0]]); off = ~np.array([any(abs(c - a) <= 0.3 for a, *_ in truth) for c in I[:, 0]])
        q = lambda m: np.round(np.percentile(db[m], (25, 50, 75, 95)), 1).tolist() if m.any() else None
        print(f"{tag} wall y {yw}: {len(I)} places; dB over noise, quartiles and 95%: on side wall {q(on)} ({on.sum()}), in its doors or past its end {q(line & ~on)}, elsewhere {q(off)}", flush=True)
        res[str(yw)] = np.c_[I, db, on]
    np.savez(os.path.join(O.DATA, f"left_{tag}_img.npz"), **{f"y{k}": v for k, v in res.items()})


if __name__ == "__main__":
    if sys.argv[1] == "trace":
        trace(sys.argv[2], "noside" in sys.argv[3:])
    elif sys.argv[1] == "line":
        trace_line(sys.argv[2], "noside" in sys.argv[3:])
    elif sys.argv[1] == "image":
        run_image(sys.argv[2], [float(q) for q in sys.argv[3].split(",")])
    else:                                                          # a mirror-traced ray must agree with the formula
        t, r, c, yw = np.array([[-2., -3, 3]]), np.array([[2., -3, 3]]), 6.0, 5.0
        L, s, _ = predict(c, yw, t, r, []); F = np.array([c - 2.0, yw]); Q = np.array([c, yw - s[0]])
        legs = np.hypot(*(F - t[0, :2])) + np.hypot(*(Q - F)) + np.hypot(*(r[0, :2] - Q)); assert abs(legs - L[0]) < 1e-6, (legs, L)
        f = np.linspace(1.6e9, 4.8e9, 401); rx = np.array([[x, -3., 3] for x in np.arange(-1, 4, .05)]); tx = np.repeat(t, len(rx), 0)
        L, s, _ = predict(c, yw, tx, rx, []); assert (np.diff(L) < 0).all()      # the path shortens as the receiver walks away
        P, dL = O.profiles(np.exp(-2j * np.pi * f[None] * L[:, None] / O.C0), f); I = image(P, dL, f[0], tx, rx, yw, [], np.arange(4, 8, .05))
        Hf = np.exp(-2j * np.pi * f[None] * L[:, None] / O.C0); keep = approaching(Hf, f, tx, rx); mid = slice(25, -25)
        L2 = np.sqrt((rx[:, 0] + 2) ** 2 + 36); away = approaching(np.exp(-2j * np.pi * f[None] * L2[:, None] / O.C0), f, tx, rx)     # facade echo
        r1, r2 = [10 * np.log10((np.abs(q[mid]) ** 2).mean()) for q in (keep, away)]; assert r1 > -1.5 and r2 < -15, (r1, r2); print(f"filter keeps the side wall at {r1:.1f} dB and the facade at {r2:.1f} dB")
        b = I[I[:, 2].argmax()]; assert abs(b[0] - c) < 0.06, b; print("left_behind selftest ok: side wall found at x", round(b[0], 2))
