"""Live replay for the iPad view: simulated data, update timing measured on this laptop's CPU.

The recorded walk is fed in walking order, one 2.5 m stretch at a time (about 2.1 s of walking at 1.2 m/s).
After each stretch:
  1. the facade map, the wall map and the ghost-mask map get the new stretch only. Each stretch's echo energy
     adds to the map, so with the same facade statics the end result equals the whole-walk map (`check` mode);
  2. walls are detected, masked (plan_map.filter_runs) and the plan search runs on the walked part;
  3. when the walker passes a 10 s stop, that stop's motion image is added and people are re-detected on a
     0.3 m grid, then refined on a 0.1 m grid near each peak (coarse to fine, as in MIT's RF-Capture);
  4. the scene goes to app/data/scene.json (and app/data/frames/) for the iPad page.
Path-length tables for the people image are built once at start-up: a braced panel has the same geometry at
every stop, so a real system builds one table at calibration (MIT Lincoln Lab precomputes its tables the same way).

Usage: python sim/live.py check | run [realtime]
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], "A", "nomult"] + sys.argv[1:]           # plan_map reads its villa and rule from argv
sys.path[:0] = [HERE, os.path.join(HERE, "lab")]
import numpy as np, oneside as O, villa as V
import plan_map as PM

ROOT = os.path.dirname(HERE); APP = os.path.join(ROOT, "app", "data")
FULL, EXT = "A_bnd_dir", "A_bnd_dir_extpert"
YS = np.arange(-2.6, 12.6, 0.02); XE = np.arange(-1.0, 16.0 + 1e-9, O.XBIN); XC = (XE[:-1] + XE[1:]) / 2
YS_FAC = np.array([-0.04, -0.02, 0.0, 0.02, 0.04]); YGRID = np.round(np.arange(-0.5, 12.6, 0.05), 2)
SPEED = 1.2


def statics_from(Mfac, x_lim):
    """oneside.facade_statics on the walked part: bins not yet walked count as block."""
    lvl = Mfac.max(1); seen = (XC > 0) & (XC < min(15.0, x_lim))
    ref = np.median(lvl[seen]) if seen.any() else 1.0
    db = 10 * np.log10(lvl / ref + 1e-30)
    solid = np.where(XC <= x_lim, ((db > -10.0) & (db < 3.0)).astype(float), 1.0)
    state = np.where(XC > x_lim, "unseen", np.where(db >= 3.0, "glass", np.where(db <= -10.0, "open", "block")))
    return (lambda x: np.interp(x, XC, solid, left=1.0, right=1.0)), state


class Walls:
    def __init__(s, noise=True, fixed_statics=None):
        s.H, s.tx, s.rx, s.f = O.load(FULL); s.He = O.load(EXT)[0]
        assert np.allclose(s.tx, O.load(EXT)[1])
        s.sid = O.stretch_ids(s.tx, s.rx); s.passes = O.passes_of(s.tx)
        s.pm = {z: O.pass_mask(s.tx, s.rx, z) for z in s.passes}
        s.teq = {z: O.t_eq(s.tx, s.pm[z]) for z in s.passes}
        s.noise, s.fixed = noise, fixed_statics
        s.Mfac = np.zeros((len(XC), len(YS_FAC))); s.M = {FULL: 0.0, EXT: 0.0}; s.state = None

    def add_stretch(s, k, x_lim):
        new = s.sid == k
        for z in s.passes:                                          # facade echo, noise-free as in facade_statics
            m = new & s.pm[z]
            if m.sum():
                P, dL = O.profiles(s.H[m], s.f)
                s.Mfac += O.mirror_map(P, dL, s.f[0], s.tx[m], s.rx[m], YS_FAC, XE, O.walls_known(FULL), win=0.25)
        solid, s.state = (s.fixed, None) if s.fixed else statics_from(s.Mfac, x_lim)
        for case, H in ((FULL, s.H), (EXT, s.He)):
            O.STATICS[case] = solid
            for z in s.passes:
                m = new & s.pm[z]
                if not m.sum():
                    continue
                Hm = H[m]
                if s.noise:
                    rng = np.random.default_rng(np.random.SeedSequence([int(k), int(z * 10), case == EXT]))
                    Hm = O.add_noise(Hm, s.f, s.teq[z], rng)[0]
                P, dL = O.profiles(Hm, s.f)
                s.M[case] = s.M[case] + O.mirror_map(P, dL, s.f[0], s.tx[m], s.rx[m], YS, XE, O.walls_known(case))

    def plan(s, x_lim):
        w, o, _ = O.clean_walls(O.detect(s.M[FULL], YS), XC, rev_gap=2.0)
        we, oe, _ = O.clean_walls(O.detect(s.M[EXT], YS), XC, rev_gap=2.0)
        xc, w, o = PM.filter_runs(XC, w, o, we, oe)
        keep = xc <= x_lim
        clip = lambda r: (r[0], r[1], min(r[2], x_lim)) + tuple(r[3:])
        runs = [clip(r) for r in w + o if r[1] <= x_lim]
        ranked = PM.search(PM.Scorer([(xc[keep], runs)], YGRID))
        return ranked[0][1], runs


class People:
    """Motion images of the 10 s stops (frames A and B of villa A, iso-element walks), coarse then fine."""
    def __init__(s, jit=0.3e-3, step=0.3):
        s.HA, s.tx, s.rx, s.f = O.load("A_bnd"); s.HB = O.load("B_bnd")[0]
        xs = np.arange(0.1, 15.0, step); ys = np.arange(0.2, 11.9, step); zs = np.arange(0.15, 6.9, 0.35)
        X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
        s.pts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); s.shape = (len(xs), len(ys), len(zs)); s.axes = (xs, ys, zs)
        s.walls = O.walls_known("A_bnd"); s.jit = jit
        t0 = time.time(); s.tab = {}
        for zlo in (1.1, 1.8):
            for x0 in O.STOPS:
                m = O.pass_mask(s.tx, s.rx, zlo) & O.stop_pairs(s.tx, s.rx, x0)
                if m.sum() >= 4:
                    s.tab[(zlo, float(x0))] = (m, s.lengths(m, s.pts))
        s.table_s = time.time() - t0
        s.thr = s.calibrate()
        s.img = np.zeros(len(s.pts)); s.per = []

    def lengths(s, m, pts):
        p = pts[None]; t = s.tx[m][:, None]; r = s.rx[m][:, None]
        return (np.linalg.norm(p - t, axis=-1) + np.linalg.norm(p - r, axis=-1) + O.wall_extra(t, p, s.walls)
                + O.wall_extra(p, r, s.walls) + O.slab_extra(t, p) + O.slab_extra(p, r))

    def stop_image(s, zlo, x0, kind, t):
        m, L = s.tab[(zlo, x0)]
        rng = np.random.default_rng(np.random.SeedSequence([int(s.jit * 1e7), kind, t, int(zlo * 10), int(x0 * 10), 7]))
        tp = O.STOP_S / 2 * 128 / 8 / m.sum()
        A = O.add_noise(s.HA[m], s.f, tp, rng)[0]; B = O.add_noise((s.HA if kind == 0 else s.HB)[m], s.f, tp, rng)[0]
        B = B * np.exp(-2j * np.pi * s.f[None, :] * 2 * rng.standard_normal() * s.jit / O.C0)
        B = O.shake_fix(A, B, s.f)[0]                                 # undo the panel shift using the static echo
        P, dL = O.profiles(A - B, s.f)
        return O.sample(P, dL, s.f[0], L).sum(0), (P, dL, m)

    def calibrate(s, n=6):
        """Detection threshold from empty-house runs (no one moves), as in oneside.m4: 95th percentile of maxima."""
        mx = [sum(np.abs(s.stop_image(z, x, 0, t)[0]) ** 2 for z, x in s.tab).max() for t in range(n)]
        return float(np.percentile(mx, 95))

    def add_stop(s, x0):
        for zlo in (1.1, 1.8):
            if (zlo, x0) in s.tab:
                v, prof = s.stop_image(zlo, x0, 1, 0)
                s.img += np.abs(v) ** 2; s.per.append((x0, zlo, s.tab[(zlo, x0)][0].sum(), v, prof))

    def detect(s, dets_y):
        out = []
        for ijk in O.local_peaks(s.img, s.shape, s.thr, step=(0.3, 0.3, 0.35)):
            x, y, z = (s.axes[i][ijk[i]] for i in range(3))
            g = np.array([(x + dx, y + dy, z) for dx in np.arange(-0.3, 0.31, 0.1) for dy in np.arange(-0.3, 0.31, 0.1)])
            fine = sum(np.abs(O.sample(P, dL, s.f[0], s.lengths(m, g)).sum(0)) ** 2 for *_, (P, dL, m) in s.per)
            bx, by, _ = g[int(np.argmax(fine))]
            r = O.rcs_est([p[:4] for p in s.per], ijk, s.axes, s.f) + O.wall_loss_db(x, y, z, "A_bnd", dets_y)
            out.append(dict(x=round(float(bx), 2), y=round(float(by), 2), z=round(float(z), 2),
                            cls=O.classify(r, z), rcs_db=round(float(r), 1), floor=1 if z > 3.5 else 0))
        return out


def scene_of(x_lim, t, plan, runs, state, people, timing, side=None, done_stops=(), done=False):
    walls = [dict(x0=0.0, y0=0.0, x1=15.0, y1=0.0, kind="facade")]
    walls += [dict(x0=a, y0=y, x1=b, y1=y, kind="facing") for y, a, b in plan["walls"]]
    walls += [dict(x0=0.0, y0=plan["depth"], x1=15.0, y1=plan["depth"], kind="back"),
              dict(x0=0.0, y0=0.0, x1=0.0, y1=plan["depth"], kind="end"), dict(x0=15.0, y0=0.0, x1=15.0, y1=plan["depth"], kind="end")]
    walls += [dict(x0=x, y0=y0, x1=x, y1=y1, kind="side") for x, y0, y1 in (side or [])]
    fac = [] if state is None else [dict(x0=round(float(XC[i]) - O.XBIN / 2, 3), x1=round(float(XC[i]) + O.XBIN / 2, 3), state=str(state[i]))
                                     for i in range(len(XC)) if 0 <= XC[i] <= 15 and state[i] in ("glass", "open")]
    return dict(status="simulated replay of villa A; timing measured on a laptop CPU", t_s=round(t, 2),
                walker=dict(x=round(x_lim, 2), y=V.WALK_Y), scanned_to_x=round(min(x_lim, 15.0), 2), floor_h=3.5,
                walls=walls, facade_openings=fac, wall_runs=[dict(y=r[0], x0=r[1], x1=r[2]) for r in runs],
                people=people, timing_ms=timing, done=done,
                next_stop_x=next((float(x0) for x0 in O.STOPS if float(x0) not in done_stops and x0 + 0.6 >= x_lim), None))


def write(scene, n):
    os.makedirs(os.path.join(APP, "frames"), exist_ok=True)
    for p in (os.path.join(APP, "scene.json"), os.path.join(APP, "frames", f"{n:03d}.json")):
        tmp = p + ".tmp"; json.dump(scene, open(tmp, "w")); os.replace(tmp, p)  # readers never see half a file


def check():
    """Incremental map equals the whole-walk map (no noise, final statics for both)."""
    H, tx, rx, f = O.load(FULL); st, _ = O.facade_statics(H, tx, rx, f, FULL)
    W = Walls(noise=False, fixed_statics=st)
    for k in np.unique(W.sid):
        W.add_stretch(k, 99.0)
    O.STATICS[FULL] = st; Mw, _, _ = O.wall_map(FULL, noise=False)
    d = np.abs(W.M[FULL] - Mw).max() / Mw.max()
    print(f"incremental against whole-walk map: max difference / peak = {d:.1e}")
    assert d < 1e-6; print("PASS")


def run(realtime=False):
    t0 = time.time(); W = Walls(); P = People()
    print(f"start-up: people tables {P.table_s:.1f} s, threshold calibration done, total {time.time() - t0:.1f} s", flush=True)
    upd = []; n = 0; done_stops = set(); people = []
    for k in np.unique(W.sid):
        xs = (W.tx[W.sid == k, 0] + W.rx[W.sid == k, 0]) / 2; x_lim = float(xs.max())
        if realtime:
            time.sleep(max(0.0, 2.5 / SPEED - (upd[-1]["total"] / 1000 if upd else 0)))
        tm = {}; a = time.time()
        W.add_stretch(k, x_lim); tm["maps"] = (time.time() - a) * 1000
        a = time.time(); plan, runs = W.plan(x_lim); tm["plan"] = (time.time() - a) * 1000
        a = time.time()
        new_stops = [float(x0) for x0 in O.STOPS if x0 + 0.25 <= x_lim and float(x0) not in done_stops]
        for x0 in new_stops:
            P.add_stop(x0); done_stops.add(x0)
        if new_stops:
            dets_y = {}
            for y, a_, b_ in plan["walls"]:
                for xb in np.arange(round(a_ * 2) / 2, b_ + 1e-9, 0.5):
                    dets_y.setdefault(round(xb * 2) / 2, []).append(y)
            people = P.detect(dets_y)
        tm["people"] = (time.time() - a) * 1000; tm["total"] = sum(tm.values())
        tm = {key: round(v, 1) for key, v in tm.items()}
        upd.append(tm); write(scene_of(x_lim, x_lim / SPEED, plan, runs, W.state, people, tm, done_stops=done_stops), n); n += 1
        print(f"stretch {k}: walker x {x_lim:5.1f} m, plan {plan}, people {len(people)}, {tm}", flush=True)
    side = json.load(open(os.path.join(O.RES, "pauli_A.json")))["side_walls"]   # corners: after the walk (dual-pol walk, offline run)
    write(scene_of(x_lim, x_lim / SPEED, plan, runs, W.state, people, tm, side, done_stops, done=True), n)
    tot = np.array([u["total"] for u in upd]) / 1000
    res = dict(status="measured on this laptop's CPU (Intel, 8 cores), simulated villa A data", updates=len(upd),
               update_s_p50=round(float(np.median(tot)), 2), update_s_p95=round(float(np.percentile(tot, 95)), 2),
               update_s_max=round(float(tot.max()), 2), walking_s_per_update=round(2.5 / SPEED, 2),
               startup_s=round(P.table_s, 1), people_final=people, plan_final=plan,
               note="side walls come from the dual-pol corner run after the walk (pauli_A.json), not live")
    json.dump(res, open(os.path.join(O.RES, "m6.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in res.items() if k.startswith("update")}))


if __name__ == "__main__":
    {"check": check, "run": lambda: run("realtime" in sys.argv)}[sys.argv[3]]()
