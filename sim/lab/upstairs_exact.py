"""Exact list of mirror paths for the G502 west pole window (Hawk, upstairs). No rays: every chain of 1 to 3 reflecting planes is tried
by mirror images, each bounce point must lie on a face, and every face crossed on the way is a slab passed through. Strength as the tracer
computes it: Sionna's single-slab formulas at 3.2 GHz, TE and TM on each surface, its patch antenna (40 dB front to back), 2 mm height
offsets of run_split. Simulated scene, calculated paths, nothing shot. Left out: edge echoes, scattering, 4 and more bounces, and
three-bounce chains that use a plane smaller than A3 (1 m2, small furniture faces).
  export EXACT_OUT=<scratch dir>
  tools/slot.sh .venv/bin/python sim/lab/upstairs_exact.py list <sender 0|1>
  tools/slot.sh .venv/bin/python sim/lab/upstairs_exact.py compare <sender> results/neon/badger_far_paths.npz [more.npz ...]
"""
import os, sys, time
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "sim"), os.path.join(ROOT, "sim", "lab")]
C0, FC, EPS0 = 299792458.0, 3.2e9, 8.8541878128e-12
LAM = C0 / FC
A3 = float(os.environ.get("EXACT_A3", "1.0"))
OUT = os.environ.get("EXACT_OUT", "/tmp/upstairs_exact")
DIST, WRAP, MAXP = 22.49, 18.737, 40                      # MAXP: faces passed that are written down per path
# Sionna's ITU-R P.2040 rows used here (sionna/rt/radio_materials/itu.py): eps = a f^b, sigma = c f^d, f in GHz
ITU = dict(concrete=(5.24, 0, .0462, .7822), plasterboard=(2.73, 0, .0085, .9395), wood=(1.99, 0, .0047, 1.0718), glass=(6.31, 0, .0036, 1.3394),
           chipboard=(2.58, 0, .0217, .7800), marble=(7.074, 0, .0055, .9262), metal=(1.0, 0, 1e7, 0), medium_dry_ground=(15., -.1, .035, 1.63))


def scene():
    """The far scene of claude_far_card.py G502 west, built by walk_hollow.build() with the quads caught in place of the mesh files."""
    os.environ.update(VILLA="G502", HARD="1", SIDE="west")
    import villa as V
    V.BEHIND[:] = [w for w in V.BEHIND if w["name"].startswith("plot_")]; V.FURNITURE[:] = [f for f in V.FURNITURE if f["cls"] != "car"]
    os.environ["VILLA"] = "G502_nh_west_exact"
    import walk_hollow as K
    quads = {}
    K.write_ply = lambda path, q: quads.__setitem__(os.path.basename(path)[:-4], np.array(q, float))
    K.DATA = os.path.join(OUT, "scene")
    _, objs = K.build("A_bnd")
    names = list(objs)
    mat = []                                                # eps', sigma, thickness, eps for the slab delay (0 = none)
    for n in names:
        o = objs[n]; m, t = o["mat"], o["t"]
        if m == "hollow_block":
            e, s = V.HB_EPS * V.EPSF.get(o.get("grp"), 1.0) * K.PERT[2], V.HB_SIG.get(o.get("grp"), V.hb_sigma(FC))
        elif m in V.CUSTOM:
            e, s = V.CUSTOM[m][0], V.CUSTOM[m][1]
        else:
            a, b, c, d = ITU[m.replace("itu_", "")]; e, s = a * 3.2 ** b, c * 3.2 ** d
        mat.append((e, s, t, o["eps"] if (o["eps"] is not None and o["axis"] is not None) else 0.0))
    planes = {}
    for i, n in enumerate(names):
        for q in quads[n]:
            lo, hi = q.min(0), q.max(0); ax = int(np.argmin(hi - lo)); u, v = [j for j in range(3) if j != ax]
            pri = 1 if n.startswith(("furn_", "live_")) else 0
            planes.setdefault((ax, int(round(q[:, ax].mean() * 1000))), []).append((pri, i, lo[u], hi[u], lo[v], hi[v], q[:, ax].mean()))
    keys = sorted(planes)
    P = dict(ax=np.array([k[0] for k in keys]), c=np.array([planes[k][0][6] for k in keys]),
             rect=[np.array([r[2:6] for r in sorted(planes[k])]) for k in keys], obj=[np.array([r[1] for r in sorted(planes[k])]) for k in keys],
             area=np.array([sum((r[3] - r[2]) * (r[5] - r[4]) for r in planes[k]) for k in keys]))
    return names, np.array(mat, float), P


def on_face(P, pid, pts):
    """For each point, the object of the face of plane pid that holds it (first by priority), or -1."""
    got = np.full(len(pid), -1)
    order = np.argsort(pid, kind="stable"); u_, s = np.unique(pid[order], return_index=True); e = np.r_[s[1:], len(order)]
    for p, a, b in zip(u_, s, e):
        m = order[a:b]; u, v = [j for j in range(3) if j != P["ax"][p]]; x, y = pts[m, u], pts[m, v]; left = np.arange(len(m))
        for r, o in zip(P["rect"][p], P["obj"][p]):
            hit = (x[left] >= r[0] - 1e-6) & (x[left] <= r[1] + 1e-6) & (y[left] >= r[2] - 1e-6) & (y[left] <= r[3] + 1e-6)
            got[m[left[hit]]] = o; left = left[~hit]
            if not len(left):
                break
    return got


def bounce_points(P, C, tx, rx):
    """C (chains, k) of plane ids. Returns for every chain and receiver that works: chain row, receiver, points (k, 3), face objects (k)."""
    n, k = C.shape; S = [np.tile(tx, (n, 1))]
    for i in range(k):
        s = S[-1].copy(); a = P["ax"][C[:, i]]; r = np.arange(n); s[r, a] = 2 * P["c"][C[:, i]] - s[r, a]; S.append(s)
    ci = np.repeat(np.arange(n), len(rx)); ri = np.tile(np.arange(len(rx)), n); T = rx[ri]; pts = np.zeros((len(ci), k, 3)); obj = np.zeros((len(ci), k), int)
    for i in range(k, 0, -1):
        p = C[ci, i - 1]; a = P["ax"][p]; r = np.arange(len(ci)); s = S[i][ci]; den = T[r, a] - s[r, a]
        t = np.where(np.abs(den) > 1e-12, (P["c"][p] - s[r, a]) / np.where(den == 0, 1, den), -1.0)
        ok = (t > 1e-9) & (t < 1 - 1e-9)
        hit = s[ok] + t[ok, None] * (T[ok] - s[ok]); hit[np.arange(len(hit)), a[ok]] = P["c"][p[ok]]
        o = on_face(P, p[ok], hit); good = (o >= 0) & (np.linalg.norm(hit - T[ok], axis=1) > 1e-4)
        keep = np.flatnonzero(ok)[good]
        ci, ri, pts, obj = ci[keep], ri[keep], pts[keep], obj[keep]; pts[:, i - 1] = hit[good]; obj[:, i - 1] = o[good]; T = hit[good]
    good = np.linalg.norm(T - tx, axis=1) > 1e-4
    return ci[good], ri[good], pts[good], obj[good]


def gain(k):
    """Amplitude of the patch (tr38901 with 40 dB front to back), boresight +x, toward unit vectors k."""
    th = np.arccos(np.clip(k[:, 2], -1, 1)); ph = np.arctan2(k[:, 1], k[:, 0]); b = np.radians(65)
    cut = np.minimum(12 * ((th - np.pi / 2) / b) ** 2, 40) + np.minimum(12 * (ph / b) ** 2, 40)
    return np.sqrt(10 ** ((8 - np.minimum(cut, 40)) / 10))


def theta_hat(k):
    th = np.arccos(np.clip(k[:, 2], -1, 1)); ph = np.arctan2(k[:, 1], k[:, 0])
    return np.stack([np.cos(th) * np.cos(ph), np.cos(th) * np.sin(ph), -np.sin(th)], 1)


def slab(mat, o, cos):
    """Sionna's single-layer slab: (R_te, R_tm, T_te, T_tm) for objects o at cos of the incidence angle."""
    e, s, t = mat[o, 0], mat[o, 1], mat[o, 2]; eta = e - 1j * s / (2 * np.pi * FC * EPS0)
    a = np.sqrt(eta - (1 - cos ** 2)); q = 2 * np.pi * t / LAM * a; q1 = np.exp(-1j * q); q2 = q1 * q1
    out = []
    for r in ((cos - a) / (cos + a), (eta * cos - a) / (eta * cos + a)):
        den = 1 - r * r * q2; out.append((r * (1 - q2) / den, (1 - r * r) * q1 / den))
    return out[0][0], out[1][0], out[0][1], out[1][1]


def field(P, mat, tx, rxp, pid, pts, obj):
    """Strength, delay, interaction count and faces passed for paths with bounce planes pid (m, k), points pts (m, k, 3)."""
    m, k = pid.shape; V = np.concatenate([np.tile(tx, (m, 1, 1)), pts, rxp[:, None]], 1)          # (m, k+2, 3)
    ev_path, ev_key, ev_plane, ev_obj, ev_ref = [], [], [], [], []
    for s in range(k + 1):
        A, B = V[:, s], V[:, s + 1]
        for p in range(len(P["c"])):
            a = P["ax"][p]; da, db = A[:, a] - P["c"][p], B[:, a] - P["c"][p]
            j = np.flatnonzero((da * db < 0) & (np.abs(da) > 1e-5) & (np.abs(db) > 1e-5))
            if not len(j):
                continue
            t = da[j] / (da[j] - db[j]); X = A[j] + t[:, None] * (B[j] - A[j]); o = on_face(P, np.full(len(j), p), X); h = o >= 0
            ev_path.append(j[h]); ev_key.append(s + t[h]); ev_plane.append(np.full(h.sum(), p)); ev_obj.append(o[h]); ev_ref.append(np.zeros(h.sum(), bool))
    for i in range(k):                                                                   # the bounce ends segment i
        ev_path.append(np.arange(m)); ev_key.append(np.full(m, i + 1.0)); ev_plane.append(pid[:, i]); ev_obj.append(obj[:, i]); ev_ref.append(np.ones(m, bool))
    ev_path, ev_key, ev_plane, ev_obj, ev_ref = (np.concatenate(x) for x in (ev_path, ev_key, ev_plane, ev_obj, ev_ref))
    o_ = np.lexsort((ev_key, ev_path)); ev_path, ev_plane, ev_obj, ev_ref = ev_path[o_], ev_plane[o_], ev_obj[o_], ev_ref[o_]
    count = np.bincount(ev_path, minlength=m); start = np.r_[0, np.cumsum(count)[:-1]]
    d = V[:, 1] - V[:, 0]; kd = d / np.linalg.norm(d, axis=1, keepdims=True); E = (theta_hat(kd) * gain(kd)[:, None]).astype(complex)
    extra = np.zeros(m); passed = np.full((m, MAXP), -1); npass = np.zeros(m, int)
    for r in range(count.max()):
        j = np.flatnonzero(count > r); e = start[j] + r; p, o, ref = ev_plane[e], ev_obj[e], ev_ref[e]; a = P["ax"][p]; q = np.arange(len(j))
        n = np.zeros((len(j), 3)); n[q, a] = 1; K_ = kd[j]; cos = np.clip(np.abs(K_[q, a]), 1e-9, 1)
        s = np.cross(K_, n); L = np.linalg.norm(s, axis=1); flat = L < 1e-9
        if flat.any():
            s[flat] = np.cross(K_[flat], np.where(np.abs(K_[flat][:, 2:]) < .9, [0., 0, 1], [0., 1, 0])); L[flat] = np.linalg.norm(s[flat], axis=1)
        s /= L[:, None]; pin = np.cross(K_, s); Es = (E[j] * s).sum(1); Ep = (E[j] * pin).sum(1)
        Rte, Rtm, Tte, Ttm = slab(mat, o, cos)
        Kn = K_.copy(); Kn[q[ref], a[ref]] *= -1; pout = np.cross(Kn, s)
        E[j] = np.where(ref, Rte, Tte)[:, None] * Es[:, None] * s + np.where(ref, Rtm, Ttm)[:, None] * Ep[:, None] * pout
        kd[j] = Kn
        thr = ~ref; dly = thr & (mat[o, 3] > 0)
        extra[j[dly]] += mat[o[dly], 2] * (np.sqrt(np.maximum(mat[o[dly], 3] - (1 - cos[dly] ** 2), 1e-6)) - cos[dly])
        w = j[thr]; fit = npass[w] < MAXP; passed[w[fit], npass[w[fit]]] = o[thr][fit]; npass[w] += 1
    L = sum(np.linalg.norm(V[:, s + 1] - V[:, s], axis=1) for s in range(k + 1))
    a = LAM / (4 * np.pi * L) * gain(-kd) * (theta_hat(kd) * E).sum(1) * np.exp(-2j * np.pi * FC * L / C0)
    return a, (L + extra) / C0, count, passed


def make_list(sender):
    t0 = time.time(); os.makedirs(OUT, exist_ok=True); names, mat, P = scene()
    tx = np.array([-DIST, 6.7, (2.3, 2.8)[sender] - .002])
    rx = np.array([[-DIST, 6.275 + .05 * i, z + .002] for z in (2.3, 2.8) for i in range(18)])
    n = len(P["c"]); big = np.flatnonzero(P["area"] >= A3)
    print(f"{len(names)} objects, {n} planes, {len(big)} of at least {A3} m2", flush=True)
    two = np.array([(i, j) for i in range(n) for j in range(n) if i != j])
    b = big; three = np.stack(np.meshgrid(b, b, b, indexing="ij"), -1).reshape(-1, 3); three = three[(three[:, 0] != three[:, 1]) & (three[:, 1] != three[:, 2])]
    rec = []
    for k, C in ((1, np.arange(n)[:, None]), (2, two), (3, three)):
        got = []
        for s in range(0, len(C), 40000):
            ci, ri, pts, obj = bounce_points(P, C[s:s + 40000], tx, rx); got.append((C[s:s + 40000][ci], ri, pts, obj))
        pid, ri, pts, obj = (np.concatenate(x) for x in zip(*got))
        print(f"{k} bounce: {len(C):,} chains, {len(ri):,} paths with all points on faces, {time.time() - t0:.0f} s", flush=True)
        for s in range(0, len(ri), 100000):
            u = slice(s, s + 100000)
            a, tau, count, passed = field(P, mat, tx, rx[ri[u]], pid[u], pts[u], obj[u])
            pad = lambda x, fill: np.concatenate([x, np.full((len(x), 3 - k) + x.shape[2:], fill, x.dtype)], 1)
            rec.append(dict(rx=ri[u], nr=np.full(len(a), k), obj=pad(obj[u], -1), pts=pad(pts[u], 0.0), pid=pad(pid[u], -1), a=a, tau=tau, count=count, passed=passed))
        print(f"{k} bounce strengths done, {time.time() - t0:.0f} s", flush=True)
    d = {q: np.concatenate([r[q] for r in rec]) for q in rec[0]}
    np.savez(os.path.join(OUT, f"list_{sender}.npz"), names=np.array(names), rx0=rx, tx0=tx, plane_ax=P["ax"], plane_c=P["c"], **d)
    print(f"{len(d['a']):,} paths in the list, {int((d['count'] > 8).sum()):,} with more than 8 interactions; {time.time() - t0:.0f} s")


BINS = [(-.3, .6)] + [(.6, 1.)] + [(float(i), float(i + 1)) for i in range(1, 14)] + [(14., 14.45)]
LABEL = ["face", ".6-1"] + [f"{i}-{i + 1}" for i in range(1, 14)] + ["14+"]


def depth(tau, tx, rxp):
    d0 = np.sqrt((2 * DIST) ** 2 + (rxp[:, 1] - tx[1]) ** 2 + (rxp[:, 2] - tx[2]) ** 2)
    return ((C0 * tau - d0) / 2 + .3) % WRAP - .3


def profile(a, tau, rx_id, f, tx, rx):
    """badger_far_paths.band(): per receiver the sum of its paths at every tone, Blackman-Harris range profile, mean power; returns (depth grid, power)"""
    from scipy.signal.windows import blackmanharris
    w = blackmanharris(len(f)); w = w / w.mean(); H = np.zeros((len(rx), len(f)), complex)
    for s in range(0, len(a), 2000):
        u = slice(s, s + 2000); np.add.at(H, rx_id[u], a[u, None] * np.exp(-2j * np.pi * (f[None] - FC) * tau[u, None]))
    n = 8192; dL = C0 / (n * (f[1] - f[0])); P = np.abs(np.fft.ifft(H * w, n=n, axis=1)) ** 2; grid = np.arange(-.3, 14.45, .02)
    d0 = np.sqrt((2 * DIST) ** 2 + (rx[:, 1] - tx[1]) ** 2 + (rx[:, 2] - tx[2]) ** 2)
    i = ((d0[:, None] + 2 * grid[None]) / dL) % n; i0 = i.astype(int) % n; q = i - np.floor(i)
    return grid, ((1 - q) * np.take_along_axis(P, i0, 1) + q * np.take_along_axis(P, (i0 + 1) % n, 1)).mean(0)


def compare(sender, files):
    from scipy.spatial import cKDTree
    L = np.load(os.path.join(OUT, f"list_{sender}.npz")); names = [str(x) for x in L["names"]]; rx = L["rx0"]; tx = L["tx0"]
    tx_nom = tx + [0, 0, .002]; rx_nom = rx - [0, 0, .002]
    a, tau, nr, pts, obj, count, passed, ri = (L[q] for q in ("a", "tau", "nr", "pts", "obj", "count", "passed", "rx"))
    ax_, c_ = L["plane_ax"], L["plane_c"]; P2 = scene()[2]
    z = depth(tau, tx_nom, rx_nom[ri]); pw = np.abs(a) ** 2
    lines = []
    def say(x=""):
        print(x, flush=True); lines.append(x)
    say(f"exact list, sender {sender} (z = {tx_nom[2]:.1f} m), 36 receivers: {len(a):,} paths, {(count > 8).sum():,} need more than 8 interactions "
        f"({pw[count > 8].sum() / pw.sum():.1%} of all listed power)")
    trees = {}
    for k in (1, 2, 3):
        for i in range(len(rx)):
            m = np.flatnonzero((nr == k) & (ri == i))
            if len(m):
                trees[k, i] = (cKDTree(pts[m, :k].reshape(len(m), -1)), m)
    found = {}
    for f_ in files:
        d = np.load(f_); order = [str(x) for x in d["order"]]; tn = [str(x) for x in d["names"]]
        assert np.abs(d["rx"] - rx_nom).max() < 1e-3 and abs(d["tx"][sender][2] - tx_nom[2]) < 1e-3, "other antennas"
        for run in order:
            key = run if len(files) == 1 or run not in found else f"{os.path.basename(f_)}:{run}"
            s = d[f"{run}|tx"] == sender
            K_, o_, v_, at, tt, rt = (d[f"{run}|{q}"][s] for q in ("k", "o", "v", "a", "tau", "rx"))
            R = K_ == 1; nR = R.sum(1); cls = np.isin(K_, (0, 1, 4)).all(1) & (nR >= 1) & (nR <= 3)
            small = np.zeros(len(at), bool); hit = np.full(len(at), -1)
            for k in (1, 2, 3):
                m = np.flatnonzero(cls & (nR == k))
                if not len(m):
                    continue
                Q = v_[m][R[m]].reshape(len(m), k, 3).astype(float)
                if k == 3:                                   # a bounce on a plane under A3 puts a triple outside the listed class
                    for q in range(3):
                        area = np.full(len(m), 0.0)
                        for p in range(len(c_)):
                            on = np.abs(Q[:, q, ax_[p]] - c_[p]) < 2e-3
                            if on.any():
                                j = np.flatnonzero(on); got = on_face(P2, np.full(len(j), p), Q[j, q]); area[j[got >= 0]] = np.maximum(area[j[got >= 0]], P2["area"][p])
                        small[m[area < A3]] = True
                for i in range(len(rx)):
                    mm = np.flatnonzero(rt[m] == i)
                    if len(mm) and (k, i) in trees:
                        t, ids = trees[k, i]; dist, j = t.query(Q[mm].reshape(len(mm), -1), distance_upper_bound=.03); ok = np.isfinite(dist)
                        hit[m[mm[ok]]] = ids[j[ok]]
            cls_in = cls & ~small; got = cls_in & (hit >= 0); miss = cls_in & (hit < 0)
            seen = np.zeros(len(a), bool); seen[hit[hit >= 0]] = True
            dA = 20 * np.log10(np.abs(at[got]) / np.abs(a[hit[got]])); dT = (tt[got] - tau[hit[got]]) * C0 * 1000
            pt = np.abs(at) ** 2
            say(f"\n{key}: {len(at):,} traced paths of this sender; {cls_in.sum():,} are of the listed class, {got.sum():,} of them in the list "
                f"({got.sum() / max(cls_in.sum(), 1):.2%} by count, {pt[got].sum() / max(pt[cls_in].sum(), 1e-30):.2%} by power). Strength traced/listed: median "
                f"{np.median(dA):+.2f} dB, 5-95 % {np.percentile(dA, 5):+.2f} to {np.percentile(dA, 95):+.2f}; path length difference median {np.median(dT):+.1f} mm, 95 % {np.percentile(np.abs(dT), 95):.1f} mm")
            if miss.any():
                say(f"  traced paths of the class that the list lacks: {miss.sum()}, strongest {10 * np.log10(pt[miss].max()):.0f} dB, e.g.")
                for i in np.flatnonzero(miss)[np.argsort(-pt[miss])][:4]:
                    say(f"    rx {rt[i]} " + " ".join(f"{'R' if c == 1 else 'T'}:{tn[n]}" for c, n in zip(K_[i], o_[i]) if c) + f"  points {np.round(v_[i][K_[i] == 1], 2).tolist()}  {10 * np.log10(pt[i]):.0f} dB")
            found[key] = dict(seen=seen, out=(~cls_in), pt=pt, z=depth(tt, tx_nom, rx_nom[rt]), rt=rt, k=K_, v=v_)
    return dict(a=a, tau=tau, nr=nr, pts=pts, obj=obj, count=count, passed=passed, ri=ri, z=z, pw=pw, names=names, tx=tx_nom, rx=rx_nom, f=d["freqs"],
                found=found, say=say, lines=lines)


def tables(r, pair):
    """pair = the two runs whose union is 'the old runs'."""
    a, tau, pw, z, count, ri, say = (r[q] for q in ("a", "tau", "pw", "z", "count", "ri", "say")); F = r["found"]
    A, B = pair; miss_a, miss_b = ~F[A]["seen"], ~F[B]["seen"]; both = miss_a & miss_b
    row = lambda name, v: say(f"  {name:34s}" + " ".join(f"{x:>5s}" for x in v))
    share = lambda pick: [f"{100 * pw[pick & (z >= lo) & (z < hi)].sum() / max(pw[(z >= lo) & (z < hi)].sum(), 1e-30):.0f}" for lo, hi in BINS]
    say(f"\nshare of the listed echo power, per cent, per metre of depth (sum of |a|^2), missed by the runs '{A}' and '{B}'")
    row("depth m", LABEL)
    top = max(pw[(z >= lo) & (z < hi)].sum() for lo, hi in BINS[1:])
    row("listed power, dB under best metre", [f"{10 * np.log10(pw[(z >= lo) & (z < hi)].sum() / top + 1e-30):.0f}" for lo, hi in BINS])
    row(f"missed by {A}", share(miss_a)); row(f"missed by {B}", share(miss_b)); row("missed by both", share(both))
    row("  of which over 8 interactions", share(both & (count > 8))); row("  of which 8 or fewer (ray luck)", share(both & (count <= 8)))
    g, Pall = profile(a, tau, ri, r["f"], r["tx"], r["rx"]); ref = Pall[(g >= .6) & (g < 14.4)].max()
    lev = lambda pick: [f"{10 * np.log10(profile(a[pick], tau[pick], ri[pick], r['f'], r['tx'], r['rx'])[1][(g >= lo) & (g < hi)].max() / ref + 1e-30):.0f}" for lo, hi in BINS]
    say(f"\ncoherent range profile, dB under the loudest listed inner echo (at {g[(g >= .6) & (g < 14.4)][Pall[(g >= .6) & (g < 14.4)].argmax()]:.2f} m); the drawing limit is -7")
    row("depth m", LABEL); row("all listed paths", lev(np.ones(len(a), bool))); row("missed by both", lev(both)); row("missed by both, 8 or fewer", lev(both & (count <= 8)))


def kinds(r, pick, lo, hi, n=8):
    """Which chains hold the picked power in depth lo..hi: bounce surfaces (either direction) and number of faces passed."""
    a, pw, z, nr, obj, count, names, say = (r[q] for q in ("a", "pw", "z", "nr", "obj", "count", "names", "say"))
    m = np.flatnonzero(pick & (z >= lo) & (z < hi)); total = pw[m].sum(); d = {}
    for i in m:
        seq = tuple(names[o] for o in obj[i, :nr[i]]); seq = min(seq, seq[::-1]); key = (seq, count[i] - nr[i])
        e = d.setdefault(key, [0.0, 0, 0.0]); e[0] += pw[i]; e[1] += 1; e[2] = max(e[2], pw[i])
    say(f"  {lo:g}-{hi:g} m: {len(m):,} paths, {len(d):,} chain kinds; the strongest:")
    for (seq, t), (p, c, best) in sorted(d.items(), key=lambda kv: -kv[1][0])[:n]:
        say(f"    {100 * p / max(total, 1e-30):4.0f} %  {' > '.join(seq):70s} {t:2d} faces passed, {c:3d} paths, best {10 * np.log10(best + 1e-30):.0f} dB")


if __name__ == "__main__":
    if sys.argv[1] == "list":
        make_list(int(sys.argv[2]))
    else:
        sender = int(sys.argv[2]); r = compare(sender, sys.argv[3:]); F = r["found"]
        pairs = [p for p in (("aim 42", "aim 43"), ("42", "43")) if p[0] in F and p[1] in F] or [tuple(list(F)[:2])]
        for p in pairs:
            tables(r, p)
        both = ~F[pairs[0][0]]["seen"] & ~F[pairs[0][1]]["seen"]
        r["say"](f"\nchains missed by both '{pairs[0][0]}' and '{pairs[0][1]}', by share of the missed power")
        for lo, hi in ((.6, 4.), (6., 10.), (10., 14.45)):
            kinds(r, both, lo, hi)
        r["say"]("\nthe same, only paths with 8 interactions or fewer (ray luck)")
        kinds(r, both & (r["count"] <= 8), 6., 10.)
        z, pw, nr, obj, names = (r[q] for q in ("z", "pw", "nr", "obj", "names"))
        corner = [i for i in np.flatnonzero((nr == 3) & (z > 6.6) & (z < 7.1))
                  if {n.split("_0.")[0] for n in (names[o] for o in obj[i, :3])} >= {"ceilings"} and any(names[o].startswith("wall_in") for o in obj[i, :3])
                  and any(names[o].startswith(("wall_out", "rc_out")) for o in obj[i, :3])]
        r["say"](f"\nknown case, the upstairs corner near 6.84 m (inner wall, ceiling, outer wall): {len(corner)} listed paths")
        if corner:
            c = np.array(corner); kinds(r, np.isin(np.arange(len(z)), c), 6.6, 7.1, 4)
            r["say"](f"    depth {z[c].min():.2f} to {z[c].max():.2f} m, strength {10 * np.log10(np.median(pw[c])):.0f} dB per path at the median "
                     f"({10 * np.log10(pw[c].min()):.0f} to {10 * np.log10(pw[c].max()):.0f}); found by " + ", ".join(f"'{n}' for {int(F[n]['seen'][c].sum())}" for n in F))
        A = pairs[0][0]; o = F[A]["out"]; zt, pt = F[A]["z"], F[A]["pt"]
        r["say"](f"\nleft out of the list, share of the traced power of '{A}' (edges, scatter, 4 and more bounces, triples on small furniture), per cent per metre")
        r["say"]("  " + " ".join(f"{x:>5s}" for x in LABEL))
        r["say"]("  " + " ".join(f"{100 * pt[o & (zt >= lo) & (zt < hi)].sum() / max(pt[(zt >= lo) & (zt < hi)].sum(), 1e-30):5.0f}" for lo, hi in BINS))
        open(os.path.join(ROOT, f"docs/debate/agents/upstairs/exact_out_{sender}.txt"), "w").write("\n".join(r["lines"]) + "\n")
