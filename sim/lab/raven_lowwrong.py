"""First low band file (G503 street, 1.2 and 1.6 m), Gemini's frozen reading with d = 0.40 m taken off: what are the wrong lines? Simulated, seen house, one side. Also the double-bounce level from the block tables (calculated).
  slot.sh python sim/lab/raven_lowwrong.py"""
import sys, io, contextlib, os; sys.path[:0] = ["sim", "sim/lab"]; import numpy as np
import neon_uhf_score as N
V_, R, d0 = N.V, N.R, .40
f = "results/neon/raw_hollow_G503_front_far20_pole_back10_lf_z12_16.npz"
with contextlib.redirect_stdout(io.StringIO()): ok = V_.heard(f)[0]; q = R.load(f); q["heard"] = ok
g = q["gap"]; every = R.places(q); seen = [[z for z in m if not N.unseen_uhf(q, V_.from_face(q, z))] for m in every]
raw = R.lines(q, "C", -19.); M = []
for k, p in raw:
    D = V_.from_face(q, p - d0)
    if D >= N.NEAR and not N.unseen_uhf(q, D): M.append((k, D, float(q["Az"][k][np.abs(q["v"] - p) <= .1].max())))
bad = [e for e in M if not any(abs(V_.from_face(q, z) - e[1]) <= .3 for z in every[e[0]])]
print(f"g {g:.2f}; drawn {len(M) * .1:.1f} m, wrong {len(bad) * .1:.1f} m")
rng = np.random.default_rng(1); hi = max(e[1] for e in M)
def tests(k, D, lev):
    t = {}; walls = [V_.from_face(q, z) for z in every[k]]
    s = [l for j, x, l in M if abs(j - k) <= 1 and abs(D - 2 * x) <= .3]
    t["twice a drawn line"] = bool(s); t["twice a drawn line that is stronger"] = any(l > lev for l in s)
    t["twice a true wall"] = any(abs(D - 2 * w) <= .3 for w in walls)
    t["wall + g or + 2g"] = any(min(abs(D - w - g), abs(D - w - 2 * g)) <= .3 for w in walls)
    t["wall 0.3 to 0.5 m nearer (line too deep)"] = any(.3 < D - w <= .5 for w in walls); t["wall 0.3 to 0.5 m farther (too shallow)"] = any(.3 < w - D <= .5 for w in walls)
    t["beside a wall end (within 0.5 m along)"] = any(abs(V_.from_face(q, z) - D) <= .3 for j in range(max(0, k - 5), min(len(every), k + 6)) for z in every[j])
    return t
T = {}; L = {}; left = 0
for k, D, lev in bad:
    t = tests(k, D, lev)
    for n, v in t.items(): T[n] = T.get(n, 0) + v
    left += not any(v for n, v in t.items() if n != "twice a drawn line")
    for y in rng.uniform(N.NEAR, hi, 40):
        for n, v in tests(k, float(y), lev).items(): L[n] = L.get(n, 0) + v / 40
for n in T: print(f"  {n}: {T[n] * .1:.1f} m, chance {L.get(n, 0) * .1:.1f} m")
print(f"  none of these: {left * .1:.1f} m")
by = {}
for k, D, lev in bad: by.setdefault(round(D / .2) * .2, []).append((k, lev))
print("wrong lines by depth (m): depth, metres, from x to x, level dB, walls of the lane set nearest")
for D, v in sorted(by.items()):
    if len(v) >= 4:
        near = [min((V_.from_face(q, z) for z in every[k]), key=lambda w: abs(w - D), default=np.nan) for k, l in v]
        print(f"  {D:5.1f}: {len(v) * .1:4.1f} m, x {q['u'][min(k for k, l in v)]:.1f}-{q['u'][max(k for k, l in v)]:.1f}, {np.median([l for k, l in v]):+.0f} dB, nearest wall {np.nanmedian(near):.1f}")
# double bounce against single, from the block tables: wall echo x inside face of the front wall x the longer way
os.environ.update(VILLA="G503", HARD="1"); import importlib, villa as Vi; importlib.reload(Vi); import hollow as H, block_shape as B
fr = np.arange(.5e9, 1.501e9, .05e9); a = float(np.load(f)["dist"])
for kind in ("out", "in"):
    Lr, p = H.draw(kind, "G503", Vi.HARD_INFO.get("damp_db", 0.)); r, t = H.layers_many(Lr, fr, p["period"], [0.], 6)
    globals()["r_" + kind] = 10 * np.log10(np.mean(abs(r[:, 0]) ** 2)); globals()["t_" + kind] = 10 * np.log10(np.mean(abs(t[:, 0]) ** 2))
for y in (2.5, 5.0):
    spread = 20 * np.log10((a + y) / (a + 2 * y))
    print(f"wall at {y} m: double bounce is {-(r_out + r_in + spread):.1f} dB under the single echo; a REAL inner wall behind it at {2 * y} m is {-(2 * t_in + spread):.1f} dB under (calculated, tone power means; reflections out {r_out:.1f}, in {r_in:.1f}, passage in {t_in:.1f} dB)")
dif = []
for k, D, lev in bad:
    s = [l for j, x, l in M if abs(j - k) <= 1 and abs(D - 2 * x) <= .3 and l > lev]
    if s: dif.append(max(s) - lev)
print(f"wrong lines at twice a stronger line: weaker than it by {np.percentile(dif, [10, 50, 90]).round(1).tolist()} dB (10th, middle, 90th); weaker by 12 dB or more: {sum(x >= 12 for x in dif) * .1:.1f} m of {len(dif) * .1:.1f} m")
