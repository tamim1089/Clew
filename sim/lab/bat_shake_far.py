"""Bat: faults put into the stored far scans, walls rescored with Crane's frozen rule C (sim/lab/crane_far_c.py). Simulated; truth only scores, walls under 6 m deep.
One fault kind per run, levels in turn until the score has dropped by 0.05 (or wrong rose by 0.05). Usage: python bat_shake_far.py <kind> [seed]"""
import os, sys, io, contextlib, hashlib, numpy as np
assert hashlib.sha256(open("sim/lab/crane_far_c.py", "rb").read()).hexdigest().startswith("09fa4ab3")
sys.path[:0] = ["sim", "sim/lab"]; import crane_far_c as R
SP = "/tmp/claude-1000/s/314614984985/scratchpad"; c = 299792458.0
FILES = [f"results/neon/raw_hollow_G502_{s}_far20_pole.npz" for s in ("west", "front")]
LEVELS = {"none": [0], "sway": [1, 2, 4, 6, 10, 16], "tilt": [.02, .05, .1, .2, .4, .8], "drift": [5, 10, 25, 50, 100, 200], "pos": [10, 25, 50, 100, 200, 400],
          "phase": [5, 10, 15, 20, 30, 60, 90, 130], "jitter": [5, 10, 20, 40, 80, 160], "gain": [1, 3, 6, 10, 16], "cable": [10, 20, 40, 60, 90, 130]}
UNIT = dict(none="", sway="mm rms per place", tilt="deg rms per place", drift="mm from start to end of walk", pos="mm rms along the wall per place", phase="deg rms per tone and reading", jitter="ps rms per reading", gain="dB rms per place", cable="deg rms per channel")
def fault(d, kind, a, r):
    H, tx, rx, F = d["H_hollow"], d["tx"].copy(), d["rx"].copy(), d["freqs"]
    x0, ip = np.unique(np.round(tx[:, 0], 3), return_inverse=True); _, iz = np.unique(np.round(tx[:, 2], 2), return_inverse=True); place = ip * 2 + iz; n = place.max() + 1
    path = lambda dy: H * np.exp(4j * np.pi * np.outer(dy, F) / c).astype(np.complex64)          # antennas dy m nearer the house, per reading
    if kind == "sway": H = path(r.normal(0, a / 1000, n)[place])
    if kind == "tilt": H = path((r.normal(0, np.radians(a), n) * 2.5)[place])
    if kind == "drift": H = path(a / 1000 * (tx[:, 0] - tx[:, 0].min()) / np.ptp(tx[:, 0]))
    if kind == "pos":
        e = r.normal(0, a / 1000, n)[place].astype(tx.dtype); tx[:, 0] += e; rx[:, 0] += e
    if kind == "phase": H = H * np.exp(1j * r.normal(0, np.radians(a), H.shape)).astype(np.complex64)
    if kind == "jitter": H = H * np.exp(-2j * np.pi * np.outer(r.normal(0, a * 1e-12, len(H)), F)).astype(np.complex64)
    if kind == "gain": H = H * (10 ** (r.normal(0, a, n)[place] / 20))[:, None].astype(np.float32)
    if kind == "cable":
        key = np.c_[np.round(rx[:, 0] - tx[:, 0], 3), np.round(tx[:, 2], 2), np.round(rx[:, 2], 2)]; _, ch = np.unique(key, axis=0, return_inverse=True)
        H = H * np.exp(1j * r.normal(0, np.radians(a), ch.max() + 1))[ch.ravel()][:, None].astype(np.complex64)
    return dict(d, H_hollow=H.astype(np.complex64), tx=tx, rx=rx)
def score(kind, a, seed):
    out = []
    for i, f in enumerate(FILES):
        d = dict(np.load(f)); p = f"{SP}/shake_{kind}_{seed}/bat{os.getpid()}_{os.path.basename(f)}"; os.makedirs(os.path.dirname(p), exist_ok=True)
        np.savez(p, **(fault(d, kind, a, np.random.default_rng([seed, i])) if a else d))
        with contextlib.redirect_stdout(io.StringIO()): q = R.load(p); M = R.lines(q, "C")
        os.remove(p); late = f"{SP}/late_{os.path.basename(p)}"
        if os.path.exists(late): os.remove(late)
        dep = lambda z: q["deep"] - z if q["flip"] else z
        q6 = dict(q, W=[w for w in q["W"] if dep(w["at"]) < 6]); M6 = [(k, z) for k, z in M if dep(z) < 6]
        s, w, t, dr = R.score(q6, M6); out.append((s, w, t, dr, R.score(q, M)[0]))
    return out
if __name__ == "__main__":
    kind = sys.argv[1]; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1; base = None
    for a in [0] + [x for x in LEVELS[kind] if x]:
        o = score(kind, a, seed); s = np.mean([x[0] for x in o]); w = np.mean([x[1] for x in o]); base = base or (s, w)
        print(f"{kind} {a:g} {UNIT[kind]} | shown west {o[0][0]:.2f} front {o[1][0]:.2f} mean {s:.3f} | all depths {o[0][4]:.2f} {o[1][4]:.2f} | wrong m {sum(x[1]*x[3] for x in o):.1f} | wrong mean {w:.3f} | drawn {o[0][3]:.1f} + {o[1][3]:.1f} m", flush=True)
        if a and (base[0] - s >= .05 or w - base[1] >= .05) and "full" not in sys.argv: break
