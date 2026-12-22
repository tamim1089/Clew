"""One-way paths from many standing places to body spots on both floors, kept path by path, so body size, body movement, radar movement and one body shading another can all be computed later without a new trace. Simulated.
32 places (9 front, 9 back, 7 west, 7 east; 0.25 m in front of the garden wall of that side), 8 antennas in each of two rows: 2.0 and 0.6 m for the ground floor, the same 3.5 m higher for the upper floor. Body points at 1.2 m and 0.2 m above the floor.
Usage: VILLA=G41 HARD=1 NOPEOPLE=1 ELEMENT=tr38901 DIFFRACTION=1 FB_DB=20 FLOOR=0|1 python people_v4_paths.py   -> /content/p4/paths_<villa>_<floor>.npz"""
import os, sys, inspect, time
import numpy as np, people_around as PA
W, V, D = PA.W, PA.V, PA.D; FL = int(os.environ.get("FLOOR", 0)); F1 = 3.5; TOP = int(os.environ.get("TOP", 100)); NB = int(os.environ.get("NB", 16)); NA = int(os.environ.get("NA", 1))          # 1 sender with 16 receivers held 3.3 GB on the card at 8 million rays (22 Dec); 1 x 41 and 2 x 16 went over 5 GB
STOPS = [(s, float(q)) for s, L, n in (("front", 15.0, 9), ("back", 15.0, 9), ("west", D, 7), ("east", D, 7)) for q in np.linspace(1.2, L - 1.2, n)]
KEEP = []; CUT = []; NOW = {}; EDGE = os.environ.get("EDGE_TONES", "1") == "1"; RAYS = int(os.environ.get("RAYS", 200000)); DEPTH = int(os.environ.get("DEPTH", 6)); OUTDIR = os.environ.get("OUTDIR", "/content/p4")


ANTS = [int(q) for q in os.environ.get("ANTS", "1,5").split(",")]          # antennas of a row that are traced; the others follow from the mirror point of each path (people_v4.Field, test: people_v4_shift.py)
NSPOT = int(os.environ.get("NSPOT", 8))                                    # body spots of a floor that are traced, spread over the floor; 0 = all


def few(P):
    """NSPOT spots far from each other (each new one is the one farthest from those already taken), start drawn per villa."""
    if not NSPOT or NSPOT >= len(P): return P
    k = [int(np.random.default_rng([31, int(PA.NAME[1:]), FL]).integers(len(P)))]
    while len(k) < NSPOT: k.append(int(np.argmax(np.min([np.hypot(*(P - P[q]).T) for q in k], 0))))
    return P[sorted(k)]


def ants(side, q, z):
    """The 8 antennas at one place; the walker stands 0.25 m in front of the garden wall of that side (V.DISTS), older villas have one distance for all sides."""
    d = V.DISTS[side]; return PA.A.to_house(side, [(q + a, -d, z) for a in PA.ANT])


def switches():
    """What the simulator was set to, written into every file, so that files of different states cannot be mixed."""
    import json, hashlib; here = os.path.dirname(os.path.abspath(W.__file__)); g = os.environ.get; code = open(f"{here}/walk.py").read(); miss = [m for m in ("s_fix", "edge_mix", "joints", "rim_pairs") if f"import {m}" not in code]; assert not miss, f"this sim/walk.py misses repairs: {miss}"
    return json.dumps(dict(edge_fix=g("EDGE_FIX", "1"), s_fix=g("S_FIX", "1"), edge_mix=g("EDGE_MIX", "2"), joints=g("JOINTS", "1"), rim_pairs=g("RIM_PAIRS", "1"), edge_tones=int(EDGE), short_bounces=int(W.SHORT[0]), ntone=NT, seams=g("SEAMS", "1"), seam_rays=g("SEAM_RAYS", "1"), ray_share=g("RAY_SHARE", "1"), ray_gamma=g("RAY_GAMMA", "0"), rays=RAYS, top=TOP, ants=ANTS, nspot=NSPOT, seed=W.SEED, dist=dict(V.DISTS), depth=DEPTH, spec_table=int(W.SPEC_TABLE), ray_pass=g("RAY_PASS", "0.5"), element=g("ELEMENT"), diffraction=g("DIFFRACTION"), code={f: hashlib.md5(open(f"{here}/{f}", "rb").read()).hexdigest()[:8] for f in ("walk.py", "villa.py", "villa_real.py", "edge_fix.py", "s_fix.py", "edge_mix.py", "joints.py", "rim_pairs.py", "hollow_rims.py", "seams.py", "seam_rays.py", "ray_share.py")}), sort_keys=True)


def spots(fl):
    """As people_around.spots, for either floor (furniture and walls of that floor)."""
    P = []; rng = np.random.default_rng([2026, 12, 23, int(PA.NAME[1:]), fl]); z0 = fl * F1
    for y0 in np.arange(0.5, D - 0.5, 2.0):
        for x0 in np.arange(0.5, 14.5, 2.0):
            for _ in range(20):
                x, y = x0 + 1.5 * rng.random(), y0 + 1.5 * rng.random()
                if y > D - 0.4 or x > 14.6: continue
                wall = any(w["z"][0] < z0 + 1 < w["z"][1] and abs((y if w["axis"] == "x" else x) - w["at"]) < 0.35 and w["a"] - 0.35 < (x if w["axis"] == "x" else y) < w["b"] + 0.35 for w in V.WALLS)
                if not wall and not any(b[0] - .25 < x < b[1] + .25 and b[2] - .25 < y < b[3] + .25 and z0 - .1 < b[4] < z0 + 1.8 for b in (f["box"] for f in V.FURNITURE)): P.append((x, y)); break
    return np.array(P)


NT = int(os.environ.get("NTONE", 17)); TONES = np.linspace(1.6e9, 4.8e9, NT)          # tones at which the edge factor of a path is kept


def edge_factor(tones=TONES):
    """Factor of every path of the present call at the given tones, 1 without an edge: the same sum as in hollow_rims.edge_tones, path by path. (path, tone)"""
    import hollow_rims as X; H = X._H; Q = X.Q; inter, objects, verts, start = H["paths"]; n = H["pair"]; TT = []; mode = (Q.MODE, X.DELAY[0]); Q.MODE, X.DELAY[0] = "solid", True
    try: got = X.factors(W, H["sc"], H["objs"], H["xml"], n, None, inter, objects, verts, start, TT)
    finally: Q.MODE, X.DELAY[0] = mode
    r = np.ones((len(n), len(tones)), np.complex64)
    if not got: return r
    p, d, T, (an, a2, a3), C = got; assert not np.abs(C[5]).any(), "corners are on: not built in here"; F = np.asarray(W.FREQS); fi = np.interp(tones, F, np.arange(len(F))); f0 = np.minimum(fi.astype(int), len(F) - 2); fw = fi - f0; y = np.repeat(C[0][:, None], len(tones), 1)
    for h in range(4):
        x = np.clip((an if h < 2 else a3) / (Q.ANG[1] - Q.ANG[0]), 0, len(Q.ANG) - 1.001); i = x.astype(int); w = (x - i)[:, None]
        for t in np.unique(T[h]): m = T[h] == t; q = TT[t][:, f0] * (1 - fw) + TT[t][:, f0 + 1] * fw; y[m] += C[h + 1][m, None] * (q[i[m]] * (1 - w[m]) + q[i[m] + 1] * w[m])
    r[p] = y * np.minimum(1, X.CAP / np.maximum(np.abs(y), 1e-9)); return r


def store(j, i, a, t, vv, nn):
    """antenna j, body i: strongest TOP paths."""
    k = np.argsort(-np.abs(a))[:TOP]; q = np.cumsum(np.sort(np.abs(a) ** 2)[::-1]); CUT.append([len(a)] + [q[min(m, len(q)) - 1] / q[-1] for m in (100, 300, 1000)]); KEEP.append((j, i, a[k], t[k], vv[:, k], nn[k], float((np.abs(a[k]) ** 2).sum() / (np.abs(a) ** 2).sum()), NOW["fac"][k]))


def patch(W, fn, names=False):
    """Let run_window hand every path to fn(antenna, body, a, delay, corner points, number of corners) instead of summing the tones. sim/walk.py has a fast branch (default since 22 Dec 07:45) and a slow one; the fast one is used here."""
    assert W.FAST; s = inspect.getsource(W.run_window); old = "u, h = fast_sum.tone_sums(n, a[i, j, :, k], tau[i, j, k] + dtau[i, j, k], FREQS, FC); H[rows[u], cols[u]] = h"; assert s.count(old) == 1, "sim/walk.py changed again"
    def every(n, i, j, k, a, t, v, c, h):
        if EDGE: import hollow_rims as X; X._H["pair"] = n; X._S["geo_key"] = None; fac = edge_factor()
        else: fac = np.ones((len(n), 1), np.complex64)
        for q in np.split(np.arange(len(n)), np.flatnonzero(np.diff(n)) + 1) if len(n) else (): NOW["fac"] = fac[q]; fn(j[q[0]], i[q[0]], a[q], t[q], v[:, q], c[q], *((h[q],) if names else ()))
    def chain(I, O, sc):
        """One number for the order of surfaces and kinds of touch (by name, so it is the same in every run)."""
        import zlib; ids = {int(o.object_id): zlib.crc32(nm.encode()) for nm, o in sc.objects.items()}; O = O.astype(np.int64); u, back = np.unique(O, return_inverse=True); c = np.array([ids.get(int(x), 1) for x in u], np.uint64)[back.reshape(O.shape)]; h = np.zeros(I.shape[1], np.uint64)
        for d in range(len(I)): h = np.where(I[d] != 0, h * np.uint64(1000003) + c[d] * np.uint64(16) + I[d].astype(np.uint64), h)
        return h
    W.CHAIN, W.NAMED = chain, names; W.STORE = every; exec(compile(s.replace(old, "STORE(n, i, j, k, a[i, j, 0, k], tau[i, j, k] + dtau[i, j, k], verts[:, i, j, k], (inter[:, i, j, k] != 0).sum(0), CHAIN(inter[:, i, j, k], objects[:, i, j, k], sc) if NAMED else n)"), "run_window_paths", "exec"), W.__dict__)
    if EDGE: import hollow_rims as X; X.switch_H(W, True)          # after the line above, because it puts itself around run_window; its own summing is not used, only what it keeps


def card_free():
    """Free memory of the card in MiB; None without a card (laptop)."""
    import subprocess
    try: return int(subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout.split()[0])
    except (OSError, IndexError, ValueError, subprocess.TimeoutExpired): return None


def own():
    """Card memory this process already holds, MiB: it is used again by the next call, so it counts as room."""
    import subprocess
    r = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout
    return sum(int(q.split(",")[1]) for q in r.splitlines() if q.split(",")[0].strip() == str(os.getpid()) and q.split(",")[1].strip().isdigit())


def need():
    """Room asked for before a call, MiB: 4608, or what the file ROOM_FILE says now (a guard beside the run can raise it again at any time)."""
    try: return max(3584, int(open(os.environ.get("ROOM_FILE", "/content/p4r/room_mib")).read()))
    except (OSError, ValueError): return 4608


def fits(na, nq):
    """Card rule: never more than the size that was measured, and need() of room (free, or already held by this process) right before each call."""
    f = card_free()
    if f is None:
        if os.path.exists("/dev/nvidia0") and os.path.isdir("/content"): raise SystemExit("cannot read the free memory of the card: no call is made")
        return
    if na * nq > 16 or RAYS > 8e6: raise SystemExit(f"call too large for the shared card: {na} senders x {nq} receivers, {RAYS} rays")
    t = 0; f += own()
    while f is None or f < need():
        print(f"only {f} MiB of room on the card, waiting", flush=True) if t % 10 == 0 else None; t += 1; time.sleep(6); f = card_free(); f = None if f is None else f + own()
        if t > int(os.environ.get("ROOM_TRIES", 200)): raise SystemExit("FAILED: not enough room for too long")


def timed(xml, objs, a, q):
    """One call; KH=1 also prints how long the card's program was built and run."""
    if os.environ.get("KH") != "1": return W.run_window(xml, objs, a, q, DEPTH, RAYS)[0]
    import drjit as dr; dr.set_flag(dr.JitFlag.KernelHistory, True); dr.kernel_history_clear(); t = time.time(); r = W.run_window(xml, objs, a, q, DEPTH, RAYS)[0]; t = time.time() - t; h = dr.kernel_history(); g = lambda k: sum((x.get(k) or 0) for x in h) / 1e3
    print(f"KH call {t:5.2f} s | programs {len(h)}, new {sum(x.get('cache_hit') is False for x in h)} | written {g('codegen_time'):.2f} built {g('backend_time'):.2f} run {g('execution_time'):.2f} s", flush=True); return r


def window(xml, objs, a, q, n):
    """As people_around.window, with the number of rays from RAYS."""
    for k in range(6):                                             # first try and five more
        fits(len(a), len(q))
        try: return timed(xml, objs, a, q)
        except RuntimeError as e: print("call failed, waiting 30 s:", str(e)[:120], flush=True); n[0] += n[0] % 2; KEEP.clear(); PA.free(); time.sleep(30)
        finally: PA.free()
    raise SystemExit("FAILED: the call did not run after 6 tries")


def main():
    import sionna.rt as R
    W.short_bounces(os.environ.get("SHORT_BOUNCES", "1") != "0")          # run_window is called directly here, so the switch in walk.run_split is not reached
    patch(W, store)
    h = V.HARD_INFO["garden_wall_m"]; base = dict(z=(0, h), t=0.2, mat="hollow_block", doors=[], windows=[], grp="bnd", rc_s=[], rc_z=[])
    if getattr(V, "OUT", None) is None: V.BEHIND += [dict(base, name="plot_w", axis="y", at=-2.0, a=-1.9, b=D + 2), dict(base, name="plot_e", axis="y", at=17.0, a=-1.9, b=D + 2), dict(base, name="plot_b", axis="x", at=D + 2, a=-2.0, b=17.0)]
    P = few(spots(FL)); os.environ["VILLA"] += f"_v4paths{FL}"; xml, objs = W.build("A_bnd"); W.PANEL_W = 99.0; W.COUPLING_RESIDUAL_DB = -400.0; keep, n = R.PlanarArray, [0]
    def arr(**k): n[0] += 1; return keep(**(dict(k, pattern="iso", polarization="V") if n[0] % 2 == 0 else k))
    R.PlanarArray = arr; t0 = time.time(); I, A_, T_, VV, NN, share, FA = [], [], [], [], [], [], []; B = [(x, y, z + FL * F1, "p") for z in (1.2, 0.2) for x, y in P]; stops = [STOPS[k] for k in {"2": (13,), "3": (21,)}.get(os.environ["ONE"], (4, 13, 21, 28))] if os.environ.get("ONE") else STOPS
    for st, (side, q) in enumerate(stops):
        W.YAW_DEG = PA.A.YAW[side]
        for r, z in enumerate(PA.ZA):
            an = [(*p, "p") for p in ants(side, q, z + FL * F1)]
            for a0 in range(0, len(ANTS), NA):
                for b0 in range(0, len(B), NB):
                    KEEP.clear(); window(xml, objs, [an[q_] for q_ in ANTS[a0:a0 + NA]], B[b0:b0 + NB], n)
                    for j, i, a, t, vv, nn, sh, fa in KEEP: m = len(a); FA.append(fa); I.append(np.c_[np.full(m, st), np.full(m, r * 8 + ANTS[a0 + j]), np.full(m, b0 + i)].astype(np.int16)); A_.append(a.astype(np.complex64)); T_.append(t.astype(np.complex128)); VV.append(np.moveaxis(vv, 0, 1).astype(np.float32)); NN.append(nn.astype(np.int8)); share.append(sh)
        got = sum(int((x[0, 0] == st) * len(x)) for x in I if len(x)); assert got, f"no path at all from {side} {q}"
        print("  paths a link (middle)", int(np.median([c[0] for c in CUT])), "| power share in the strongest 100, 300, 1000: worst 1 %, 10 %, middle", np.round(np.quantile(np.array(CUT)[:, 1:], [.01, .1, .5], axis=0).T, 3).tolist()); CUT.clear()
        print(PA.NAME, FL, side, round(q, 1), got, "here,", sum(map(len, A_)), "paths, kept share", np.round(np.quantile(share, [0.01, 0.1, 0.5]), 3), f"{time.time() - t0:.0f} s", flush=True)
    os.makedirs(OUTDIR, exist_ok=True); out = f"{OUTDIR}/paths_{PA.NAME}_{FL}.npz" if len(stops) == len(STOPS) else f"{OUTDIR}/smoke.npz"; np.savez(out + ".tmp.npz", P=P, ant=np.array([np.concatenate([ants(s_, q, z + FL * F1) for z in PA.ZA]) for s_, q in stops]), switches=switches(), paths_wanted=np.array(W.PATH_COUNT), stops=np.array([(("front", "back", "west", "east").index(s_), q) for s_, q in stops]), I=np.concatenate(I), a=np.concatenate(A_), tau=np.concatenate(T_), verts=np.concatenate(VV), n=np.concatenate(NN), fac=np.concatenate(FA), tones=TONES); os.replace(out + ".tmp.npz", out); print("saved", out, flush=True)          # I: place, antenna (0-7 high row, 8-15 low row), body point (first half chest, second half floor)


if __name__ == "__main__": main()
