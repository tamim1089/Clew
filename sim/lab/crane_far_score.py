"""Wall scoring for the scans from 20 m outside the garden wall (FAR.md). Simulated. Truth only scores.
  python sim/lab/crane_far_score.py made                      made-up scan with walls placed here
  python sim/lab/crane_far_score.py results/neon/raw_hollow_G502_west_far20_pole.npz [more]   (a west and east pair of one height is also scored together)
Depth is metres in from the scanned house face. Tones repeat every 18.74 m, so the range is read modulo that.
Rule A: claude_wall_rule.draw, unchanged (7 dB under the 75th percentile of the loudest echo per lane, floor -46 dB, drawn 15 cm nearer).
Rule B, the far rule, nothing in it set on any far file:
  zero of depth = the house face's own echo (raw close pairs), so delay in the garden wall drops out
  one fixed limit, -34 dB against the face: outer block 25 dB two ways + inner wall -10 dB - the face's own reflection 7 dB = -28, less 6 dB margin
  the garden wall's echo gives the garden depth g; marks within 0.25 m of g or 2g behind the face are dropped as ping-pong between garden wall and house
  drawn 15 cm nearer (hollow block delay), as in A
A wall is shown within 0.20 m, a mark is wrong with no wall within 0.30 m, doorway lanes are not counted as wall. Control: walls moved 1.0 and 2.5 m, and the wall echoes cut out of the map (house with no inner walls)."""
import sys, os, inspect, importlib, hashlib, re; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, warnings, neon_hood_reconstruct as H, claude_wall_rule as R, claude_wall_rule_fb as FB, crane_controls as C
warnings.filterwarnings("ignore")
assert hashlib.sha256(open("sim/lab/claude_wall_rule.py", "rb").read()).hexdigest()[:16] == "93b795336bb97c44"
B_LIMIT, B_GHOST, B_SHIFT = -34., .25, .15
src = inspect.getsource(H.focus_side_fullband)
def put(a, b, n=1):
    global src; assert src.count(a) == n, (a, src.count(a)); src = src.replace(a, b)
put("ds = np.arange(0.45, L_depth - 0.55, DG)", "ds = np.arange(-4.0, L_depth - 0.55, DG)")
put("- cos_th)\n", "- cos_th) * (Dj[None, :] > 0)\n")
put("idx = L_mat / dL\n", "idx = (L_mat / dL) % nfft\n")                                   # unfold: the range profile repeats
put("i0 = np.clip(np.floor(idx).astype(np.int64), 0, nfft - 2)", "i0 = np.floor(idx).astype(np.int64) % nfft", 2)
put("np.take_along_axis(P, i0 + 1, 1)", "np.take_along_axis(P, (i0 + 1) % nfft, 1)")
put("ok = (idx >= 0) & (idx < nfft - 1)\n", "ok = True\n")
put("idx = L_tot / dL\n", "idx = (L_tot / dL) % nfft\n")
put("np.take_along_axis(P_k, i0 + 1, 1)", "np.take_along_axis(P_k, (i0 + 1) % nfft, 1)")
put("* ((idx >= 0) & (idx < nfft - 1))", "")
ns = dict(H.__dict__); exec(src, ns)

def face_delay(path):
    """metres of depth by which the house face's echo comes late (garden wall, if the line goes through it), from the close pairs' own echo"""
    q = np.load(path); H_ = q["H_hollow"].astype(complex); tx, rx, f = q["tx"].astype(float), q["rx"].astype(float), q["freqs"].astype(float); a = float(q["dist"])
    close = np.abs(rx[:, 0] - tx[:, 0]) < .15; n = 8192; C0 = 299792458.; dL = C0 / (n * (f[1] - f[0]))
    P = np.abs(np.fft.ifft(H_[close] * np.blackman(len(f)), n=n, axis=1))
    L0 = np.sqrt((rx[close, 0] - tx[close, 0])**2 + (rx[close, 2] - tx[close, 2])**2 + (2 * a)**2); off = np.arange(-.9, .9, .01)
    at = ((L0[:, None] + off[None, :]) / dL) % n; i = at.astype(int); w = at - i
    val = (1 - w) * np.take_along_axis(P, i % n, 1) + w * np.take_along_axis(P, (i + 1) % n, 1)
    return float(np.median(off[val.argmax(1)])) / 2

def one(path, villa, side):
    """maps of one side: u along the wall, v from the west (or front) face, dB against the face. A0 as the file says, Az with the face's own delay added to the distance (rule B)"""
    z0 = face_delay(path)
    q = dict(np.load(path)); q["dist"] = float(q["dist"]) + z0
    late = f"/tmp/claude-1000/s/314614984985/scratchpad/late_{os.path.basename(path)}"; np.savez(late, **q)
    out = []
    for f in (path, late):
        _, x, d, M, a = ns["focus_side_fullband"](f, villa, side)
        import villa as V
        Dp = float(V.OUT["depth"]); W_ = 15.; along, deep = (W_, Dp) if side in ("front", "back") else (Dp, W_)
        u = np.arange(.5, along - .5, .1); dv = np.arange(.6, deep - .6, .03); flip = side in ("east", "back")
        I = [int(np.argmin(np.abs(x - p))) for p in u]; col = lambda i, g: np.interp(g, d, M[i], left=np.nan, right=np.nan)
        wall = np.array([np.nanmax(col(i, np.arange(-.15, .25, .03))) for i in I])
        out.append(np.nan_to_num(np.array([col(i, deep - dv if flip else dv) for i in I]) - wall[:, None], nan=-999.))
    j = (d >= -4.) & (d <= -1.4); g = -float(np.median([d[j][np.argmax(M[i, j])] for i in I if np.isfinite(M[i, j]).all()]))
    return u, dv, deep, flip, out[0], out[1], z0, g

def draw(rule, u, v, Fw, Ea, ghosts):
    if rule == "A": return R.draw(u, v, Fw, Ea)
    A = np.maximum(Fw, Ea); on = C.on_at(A, B_LIMIT); M = []
    for k, j in zip(*np.nonzero(on)):
        near_side = Fw[k, j] >= Ea[k, j]; g, deep = ghosts[0 if near_side else 1]; depth = v[j] if near_side else deep - v[j]
        if g and min(abs(depth - g), abs(depth - 2 * g)) <= B_GHOST: continue
        M.append((k, v[j] + (-B_SHIFT if near_side else B_SHIFT)))
    return B_LIMIT, M

def walls_of(villa, side, upper=False):
    W = C.plan(villa)
    if upper:
        import villa as V; W = [w for w in V.WALLS if w.get("grp") == "in" and w["z"][0] > 3]
    return [w for w in W if w["axis"] == ("x" if side in ("front", "back") else "y")]

def score(label, u, v, Fw, Ea, ghosts, W):
    for rule in "AB":
        lim, M = draw(rule, u, v, Fw[rule], Ea[rule], ghosts); s, w, t, d, _ = FB.score(u, W, M); m = [FB.score(u, W, M, z)[0] for z in (1., 2.5)]
        cut = np.zeros(Fw[rule].shape, bool)
        for q in W: cut |= ((u > q["a"]) & (u < q["b"]))[:, None] & (np.abs(v - q["at"]) <= .4)[None, :]
        _, E = draw(rule, u, v, np.where(cut, -999., Fw[rule]), np.where(cut, -999., Ea[rule]), ghosts)
        print(f"{label} {rule}: limit {lim:.1f} dB | shown {s:.2f} of {t:.1f} m, wrong {w:.2f} of {d:.1f} m drawn | walls moved 1.0 m {m[0]:.2f}, 2.5 m {m[1]:.2f} | no inner walls (cut): {len(E)*.1:.1f} m drawn", flush=True)

def run(files, W_fixed=None):
    got = {}
    for f in files:
        villa, side, kind = re.search(r"raw_hollow_(\w+?)_(west|east|front|back)_far20_(\w+)\.npz", f).groups()
        u, v, deep, flip, A0, Az, z0, g = one(f, villa, side); none = np.full(A0.shape, -999.)
        print(f"{villa} {side} {kind}: face echo late by {z0:+.2f} m of depth, garden wall echo {g:.2f} m in front of it")
        got[villa, kind, side] = (u, v, deep, A0, Az, g)
        W = W_fixed or walls_of(villa, side)
        args = lambda a: (none, a) if flip else (a, none)
        Fw, Ea = {}, {}
        Fw["A"], Ea["A"] = args(A0); Fw["B"], Ea["B"] = args(Az)
        gh = [(0, deep), (g, deep)] if flip else [(g, deep), (0, deep)]
        score(f"  {side} {kind} ground floor", u, v, Fw, Ea, gh, W)
        if kind == "drone" and not W_fixed: score(f"  {side} {kind} UPPER floor", u, v, Fw, Ea, gh, walls_of(villa, side, True))
    for (villa, kind, side), q in got.items():
        for near, far in (("west", "east"), ("front", "back")):
            if side == near and (villa, kind, far) in got:
                u, v, deep, A0, Az, g = q; _, _, _, B0, Bz, g2 = got[villa, kind, far]
                score(f"{villa} {near}+{far} {kind}", u, v, dict(A=A0, B=Az), dict(A=B0, B=Bz), [(g, deep), (g2, deep)], walls_of(villa, near))

def made(late=.2):
    """walls I place: face at 0, garden wall 2.1 m in front, three inner walls at 3.2, 6.0, 9.0 m, one ping-pong copy at 2.1 m, all delayed 0.10 m by the garden wall"""
    os.environ.update(HARD="1", VILLA="G502", SIDE="west"); import villa as V; importlib.reload(V)
    eps = V.HB_EPS * V.EPSF.get("out", 1.); t = V.EXT_T; a = 22.3; lam = .094
    f = np.linspace(1.6e9, 4.8e9, 401); Dp = float(V.OUT["depth"]); tx, rx = [], []
    for x0 in np.arange(-.5, Dp + .5, .4):
        for z in (2.3, 2.8):
            for z2 in (2.3, 2.8):
                for x1 in np.arange(x0 - .425, x0 + .45, .05): tx.append((x0, -a, z)); rx.append((x1, -a, z2))
    tx, rx = np.array(tx), np.array(rx); xm = (tx[:, 0] + rx[:, 0]) / 2; h = np.zeros((len(tx), 401), complex)
    walls = [(0., -.5, 20., 0.), (-2.1, -.5, 20., -3.), (3.2, 1., 6., -22.), (6.0, 7., 11., -26.), (9.0, 2., 5., -28.), (2.1, -.5, 20., -18.)]
    for D, lo, hi, db in walls:
        y2 = 2 * (a + D); L = np.sqrt((rx[:, 0] - tx[:, 0])**2 + (rx[:, 2] - tx[:, 2])**2 + y2**2); c = y2 / L
        L = L + (2 * t * (np.sqrt(eps - (1 - c**2)) - c) if D > 0 else 0) + late
        h += ((xm > lo) & (xm < hi))[:, None] * (10**(db / 20) * .45 * 6 * lam / (4 * np.pi * L))[:, None] * np.exp(-2j * np.pi * L[:, None] * f / 299792458.)
    os.makedirs("/tmp/claude-1000/s/314614984985/scratchpad/made", exist_ok=True)
    p = "/tmp/claude-1000/s/314614984985/scratchpad/made/raw_hollow_G502_west_far20_pole.npz"
    np.savez(p, H_hollow=h.astype(np.complex64), tx=tx.astype(np.float32), rx=rx.astype(np.float32), freqs=f, dist=a)
    W = [dict(name=f"made{D}", axis="y", at=D, a=lo, b=hi, doors=[]) for D, lo, hi, _ in walls[2:5]]
    run([p], W)

if __name__ == "__main__":
    [made(z) for z in (0., .2, .4)] if sys.argv[1] == "made" else run(sys.argv[1:])
