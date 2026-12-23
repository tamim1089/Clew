"""Wolf: people from 20 m without dice. SIMULATED (card), nothing measured.
  python3 -u sim/lab/wolf_exact.py       card, from the repo root, one process at a time, under 10 min: writes results/neon/wolf_people/exact.txt as it goes
  python3 sim/lab/wolf_exact.py dry      laptop: villas, points and the report on made-up straight paths, no trace
One-way paths from each antenna position to body points in the empty furnished house (no body mesh). By reciprocity the echo of a point is G*G. Movement is
calculated on the traced paths. Point receivers were already used when two seeds disagreed, so here the SET of paths is cut until two seeds can find all of it:
no diffraction, 6 bounces, or 4 if 6 fails. What the cut drops is printed against one trace with diffraction and 8 bounces. Gate 1: two seeds within 1 dB in 0.95 of the tones."""
import os, sys, subprocess, time, inspect, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SIM = os.path.dirname(HERE); sys.path[:0] = [SIM, HERE]
import wolf_far_people as M
WORK = f"{M.WORK}/exact"; C0, F, F1 = M.C0, M.F, M.F1
BIG = dict(WOLF_RAYS="32000000", WOLF_SPEC_TABLE="268435456", WOLF_MAX_PATHS="9000000", WOLF_ANTS="1", WOLF_TOP="1000000")
CUTS = [("6 bounces, no diffraction", dict(WOLF_DEPTH="6", WOLF_DIFFRACTION="0", EDGE_TONES="0")), ("4 bounces, no diffraction", dict(WOLF_DEPTH="4", WOLF_DIFFRACTION="0", EDGE_TONES="0"))]          # order fixed before any result
FULL = dict(WOLF_DEPTH="8", WOLF_DIFFRACTION="1", EDGE_TONES="1")
SPOTS = {0: 3, 1: 2}          # 5 spots a house: 3 on the ground floor, 2 upstairs
BODY = (("head", 1.65, .1), ("chest", 1.30, .4), ("belly", 1.05, .3), ("thighs", .70, .2))          # height m, share of the body's echo (shares made up)
CAT_Z, STEP, SHIFT, BREATH = .25, .5, .05, .0025          # m; BREATH = half of the 5 mm chest movement
PERSON_DB, CAT_DB = -11.0, -15.0          # dBsm. Person: -10.9, Piuzzi's one person as given in Cavagnaro 2015 (sim/lab/people_v4_run.py). Cat: assumed
PH = np.sin(2 * np.pi * np.arange(8) / 8)
# displacements each point is read at: still, shift along x, shift along y, breathing facing x (8 instants), breathing facing y (8 instants)
MOVES = np.array([(0, 0, 0), (SHIFT, 0, 0), (0, SHIFT, 0)] + [(BREATH * s, 0, 0) for s in PH] + [(0, BREATH * s, 0) for s in PH])


def step_to(V, x, y, z0):
    """First of four slanting 0.5 m steps that crosses no wall (slanting, so that a step is not by chance along a circle round the antenna)."""
    s = STEP / 2 ** .5
    for dx, dy in ((s, s), (-s, s), (s, -s), (-s, -s)):
        hit = any(w["z"][0] < z0 + 1 < w["z"][1] and (lambda a, d, o, e: abs(d) > 1e-9 and 0 <= (w["at"] - a) / d <= 1 and w["a"] <= o + (w["at"] - a) / d * e <= w["b"])(*((x, dx, y, dy) if w["axis"] == "y" else (y, dy, x, dx))) for w in V.WALLS)
        if not hit: return x + dx, y + dy
    return x + s, y + s


def points(P, V, fl):
    """[spot, position 0 or 1, part 0..4 (4 = cat), xyz] flattened to [points, 3]."""
    z0 = fl * F1
    return np.array([(*xy, z0 + z) for x, y in P for xy in ((x, y), step_to(V, x, y, z0)) for z in [q[1] for q in BODY] + [CAT_Z]])


def fields(a, tau, fac, fac_tones, u):
    """G[move, tone] of one point from its paths. a carries the phase at FC; moving the point by d lengthens a path by u.d."""
    w = (F - 2.4e9) / .2e9
    if fac.shape[1] == 1: fac = np.repeat(fac, len(fac_tones), 1)          # no edge factor kept when diffraction is off
    f0, f1 = fac[:, int(np.argmin(abs(fac_tones - 2.4e9))), None], fac[:, int(np.argmin(abs(fac_tones - 2.6e9))), None]
    base = a[:, None] * np.exp(-2j * np.pi * tau[:, None] * (F - M.FC)[None]) * (f0 * (1 - w) + f1 * w) * (M.FC / F)[None]
    G = np.zeros((len(MOVES), len(F)), complex)
    for k in np.array_split(np.arange(len(a)), max(len(a) // 2000, 1)):
        G += np.einsum("mpf,pf->mf", np.exp(-2j * np.pi * (u[k] @ MOVES.T).T[:, :, None] * F[None, None] / C0), base[k])
    return G


def piece(fl, seed, places, rows, nspot, out):
    """One process: trace one floor with one seed and save G[antenna position, point, move, tone]."""
    fl, seed, nspot = int(fl), int(seed), int(nspot); places = [int(q) for q in places.split(",")]; rows = [float(q) for q in rows.split(",")]
    os.environ["WOLF_NSPOT"] = str(nspot); M.ENV["NSPOT"] = str(nspot); PP, stops = M.house(fl, seed)
    import sionna.rt as R, aim_rays, wolf_far_aim, walk as K, resource
    path = f"{M.WORK}/rw_{os.getpid()}.py"; open(path, "w").write(wolf_far_aim.patched(inspect.getsource(K.run_window))); exec(compile(open(path).read(), path, "exec"), K.__dict__); PP.fits = lambda *a: None
    W, V, PA = PP.W, PP.V, PP.PA; P = PP.few(PP.spots(fl)); Q = points(P, V, fl)
    W.short_bounces(True); PP.patch(W, PP.store); os.environ["VILLA"] += f"_wfx{fl}{seed}"; h = V.HARD_INFO["garden_wall_m"]; xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0
    keep, cnt = R.PlanarArray, [0]
    def arr(**k): cnt[0] += 1; return keep(**(dict(k, pattern="iso", polarization="V") if cnt[0] % 2 == 0 else k))
    R.PlanarArray = arr; B = [(x, y, z, "p") for x, y, z in Q]; G, A = [], []
    for p in places:
        side, q = stops[p]; W.YAW_DEG = PA.A.YAW[side]
        for z in rows:
            an = [(*a, "p") for a in PP.ants(side, q, z + fl * F1)][PP.ANTS[0]]; got = {}; A.append(an[:3])
            for b0 in range(0, len(B), PP.NB):
                PP.KEEP.clear(); PP.window(xml, objs, [an], B[b0:b0 + PP.NB], cnt)
                for j, i, a, t, vv, nn, sh, fa in PP.KEEP:
                    pt = b0 + i; vv = np.moveaxis(vv, 0, 1); last = np.where((nn > 0)[:, None], vv[np.arange(len(a)), np.maximum(nn - 1, 0)], np.array(an[:3]))
                    u = Q[pt] - last; u /= np.maximum(np.linalg.norm(u, axis=1)[:, None], 1e-9); got[pt] = fields(a, t, fa, PP.TONES, u)
            G.append([got.get(i, np.zeros((len(MOVES), len(F)), complex)) for i in range(len(Q))])
            print(f"place {p} row {z} done", flush=True)
    os.remove(path); np.savez(out, G=np.array(G), A=np.array(A), P=P, main_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20)


def gate(A, B):
    """Share of (antenna position, point, tone) where the one-way power of two seeds is within 1 dB, among those either seed reaches."""
    x, y = np.abs(A[:, :, 0]) ** 2, np.abs(B[:, :, 0]) ** 2; any_ = (x > 0) | (y > 0); both = (x > 0) & (y > 0)
    d = np.abs(10 * np.log10(x[both] / y[both]))
    return float((d <= 1).sum() / max(any_.sum(), 1)), float(np.median(d)) if len(d) else float("nan")


def snr(G, spot):
    """dB over the noise at 1 microwatt and 10 s, one antenna pair, of the part of the echo that changes. [case, antenna position]"""
    am = 10 ** (-14 / 20) * np.sqrt(4 * np.pi) * F / C0          # the project's antenna term (-14 dB), as in every other people number here
    noise = 1.380649e-23 * 290 * 10 ** .6 / ((10 / len(F)) * 1e-6 * 10 ** .6)
    g = G[:, spot * 10:(spot + 1) * 10].reshape(len(G), 2, 5, len(MOVES), len(F)); e = g * g * am          # [antpos, position, part, move, tone]
    w = np.sqrt(np.array([q[2] for q in BODY]) * 10 ** (PERSON_DB / 10))[None, None, :, None, None]; man = e[:, :, :4] * w; cat = e[:, :, 4] * np.sqrt(10 ** (CAT_DB / 10))
    changing = lambda x, ax: (np.abs(x - x.mean(ax, keepdims=True)) ** 2).mean(ax).sum(-1)          # variance in time, summed over tones
    walk = changing(man.sum(2)[:, :, 0], 1); shift = sum(changing(man.sum(2)[:, 0][:, [0, m]], 1) for m in (1, 2)) / 2
    br = 0
    for first in (3, 11):          # only chest and belly move
        still = man[:, 0, [0, 3], 0].sum(1)[:, None]; br = br + changing(still + man[:, 0, [1, 2]][:, :, first:first + 8].sum(1), 1) / 2
    cwalk = changing(cat[:, :, 0], 1); cstill = sum(changing(cat[:, 0, f:f + 8], 1) for f in (3, 11)) / 2
    return 10 * np.log10(np.array([walk, shift, br, cwalk, cstill]) / noise + 1e-30)


CASES = ("person walking", "person shifting 5 cm once", "person still, breathing", "cat walking", "cat still, breathing 5 mm")


def report(villa, fl, A, B, say):
    share, mid = gate(A["G"], B["G"]); ok = share >= .95
    say(f"{villa} floor {fl} GATE 1: {share:.2f} of tones within 1 dB between seeds (need 0.95), middle {mid:.2f} dB, no path {int((np.abs(A['G'][:, :, 0]).sum(-1) == 0).sum())} of {A['G'].shape[0] * A['G'].shape[1]}: {'PASS' if ok else 'FAIL, quote nothing of this floor'}")
    tot = {}
    for spot in range(len(A["P"])):
        a, b = snr(A["G"], spot), snr(B["G"], spot); x, y = A["P"][spot]
        stands = (a >= 10) & (b >= 10)          # both seeds, antenna position by position
        for c, nm in enumerate(CASES): tot[nm] = tot.get(nm, 0) + int(stands[c].any())
        say(f"{villa} floor {fl} spot ({x:.1f}, {y:.1f}) best of 4 antenna positions, dB over noise (positions that reach 10): " + " | ".join(f"{nm} {np.minimum(a[c], b[c]).max():.0f} ({int(stands[c].sum())}){'' if stands[c].any() else ' CANNOT BE FOUND'}" for c, nm in enumerate(CASES)))
    return ok, tot


def run_piece(tag, seed, villa, fl, places, rows, nspot, env, say):
    out = f"{WORK}/{tag}_{villa}_{fl}_{seed}.npz"; t0 = time.time(); log = out + ".log"
    r = subprocess.run([sys.executable, "-u", "-W", "ignore", __file__, "piece", str(fl), str(seed), places, rows, str(nspot), out], env=dict(os.environ, **BIG, **env, WOLF_VILLA=villa), stdout=open(log, "w"), stderr=subprocess.STDOUT)
    if r.returncode or not os.path.exists(out): say(f"{tag} {villa} floor {fl} seed {seed} FAILED, {time.time() - t0:.0f} s: " + " / ".join(open(log).read().strip().splitlines()[-3:])[-300:]); return None
    Z = np.load(out); say(f"{tag} {villa} floor {fl} seed {seed} traced, {time.time() - t0:.0f} s, main memory {float(Z['main_gib']):.1f} GiB"); return Z


def main():
    os.makedirs(WORK, exist_ok=True); log = open(f"{M.WORK}/exact.txt", "w"); t0 = time.time()
    def say(x): print(x, flush=True); log.write(x + "\n"); log.flush()
    say("The 2.4 GHz strength test was run at 25 mW and 8 minutes per place. SIMULATED, G501 and G503 (both seen houses). Two places 20 m outside the garden wall (front and back middle), antennas 2.3 and 4.5 m, one antenna pair, 1 microwatt, 10 s a position. No walls echo, leak, clutter, shake or false mark: this says what stands over the noise, it is no detector.")
    say("Antenna term -14 dB and 6 dB noise are the project's. Plain 8 dBi antennas with a 6 dB noise figure would give 8 dB more. A CANNOT BE FOUND within 8 dB of the line depends on that. dB in proportion to power times time.")
    chosen = None
    for k, (label, env) in enumerate(CUTS):
        A, B = (run_piece(f"test{k}", s, "G501", 0, "1", "4.5", 2, env, say) for s in (42, 43))
        if A is None or B is None: continue
        share, mid = gate(A["G"], B["G"]); say(f"TEST {label}: {share:.2f} of tones within 1 dB (need 0.95), middle {mid:.2f} dB: {'PASS' if share >= .95 else 'FAIL'}")
        if share >= .95: chosen = (label, env, A); break
    if not chosen: say("GATE 1 not passed by either cut (failed or crashed, see the lines above): no people number from 20 m. Stop."); return
    label, env, A = chosen; R = run_piece("full", 42, "G501", 0, "1", "4.5", 2, FULL, say)
    if R is not None:
        x, y = ((np.abs(Z["G"][:, :, 0]) ** 2).sum(-1) for Z in (A, R)); seen = (x > 0) & (y > 0); d = 10 * np.log10(x[seen] / y[seen])
        say(f"WHAT THE CUT DROPS ({label} against 8 bounces with diffraction, one-way level per point, {int(seen.sum())} points): middle {np.median(d):.1f} dB, from {d.min():.1f} to {d.max():.1f} dB; no path with the cut but one with all: {int(((x == 0) & (y > 0)).sum())}")
    last, sums, spots = 90.0, {}, 0
    for fl in (0, 1):
        for villa in ("G501", "G503"):
            if time.time() - t0 + 2 * last > 560: say(f"NOT DONE for time: {villa} floor {fl}"); continue
            got = []
            for s in (42, 43):
                t1 = time.time(); got.append(run_piece("main", s, villa, fl, "1,4", "2.3,4.5", SPOTS[fl], env, say)); last = time.time() - t1
            if any(g is None for g in got): continue
            ok, tot = report(villa, fl, *got, say)
            if ok:
                spots += SPOTS[fl]
                for nm, v in tot.items(): sums[nm] = sums.get(nm, 0) + v
    say(f"SUM over {spots} spots whose floor passed gate 1 (10 dB at one antenna position or more, in both seeds): " + ", ".join(f"{nm} {sums.get(nm, 0)} of {spots}" for nm in CASES) + f" | {time.time() - t0:.0f} s")


def dry():
    """Laptop: both villas, both floors, points; then the report on straight paths with a made-up second trace. No ray tracing."""
    import tempfile, shutil
    w = tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp"))
    assert gate(np.ones((1, 2, 1, 13)), np.ones((1, 2, 1, 13)))[0] == 1.0
    assert fields(np.ones(3, complex), np.zeros(3), np.ones((3, 1)), np.linspace(1.6e9, 4.8e9, 17), np.zeros((3, 3))).shape == (len(MOVES), len(F))
    for villa in ("G501", "G503"):
        for fl in (0, 1):
            r = subprocess.run([sys.executable, "-W", "ignore", __file__, "drypiece", str(fl), f"{w}/{villa}_{fl}.npz"], env=dict(os.environ, WOLF_VILLA=villa), capture_output=True, text=True, check=True); print(r.stdout.strip())
            Z = np.load(f"{w}/{villa}_{fl}.npz"); report(villa, fl, Z, Z, print)
    shutil.rmtree(w)


def drypiece(fl, out):
    """Real spots and points of a villa, one straight path to each from the four antenna positions."""
    fl = int(fl); M.ENV["NSPOT"] = str(SPOTS[fl]); PP, stops = M.house(fl, 42); P = PP.few(PP.spots(fl)); Q = points(P, PP.V, fl); G = []
    for p in (1, 4):
        side, q = stops[p]
        for z in (2.3, 4.5):
            an = np.array(PP.ants(side, q, z + fl * F1)[1][:3]); row = []
            for pt in Q:
                d = pt - an; r = np.linalg.norm(d); row.append(fields(np.array([C0 / M.FC / (4 * np.pi * r) * np.exp(-2j * np.pi * M.FC * r / C0)]), np.array([r / C0]), np.ones((1, 17)), np.linspace(1.6e9, 4.8e9, 17), (d / r)[None]))
            G.append(row)
    np.savez(out, G=np.array(G), P=P)
    print(f"{PP.PA.NAME} floor {fl}: spots {np.round(P, 1).tolist()}, {len(Q)} points, stops {stops[1]} {stops[4]}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "piece": piece(*sys.argv[2:])
    elif mode == "dry": dry()
    elif mode == "drypiece": drypiece(*sys.argv[2:])
    else: main()
