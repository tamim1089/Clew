"""Why rule C missed walls on a street scan: a diagnosis that uses the true plan. Never a score. Simulated. One house per run.
  python sim/lab/crane_far_why.py <far20 front file>"""
import sys, contextlib, io, re; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_v4 as F
from scipy.ndimage import maximum_filter1d
V, R = F.V, F.R; f = sys.argv[1]
with contextlib.redirect_stdout(io.StringIO()): q = R.load(f); ok, level, out, law = V.heard(f); M = R.lines(q, "C")
import villa as H
u, v, A, lim = q["u"], q["v"], q["Az"], q["lim"]; s = -1 if q["flip"] else 1; pk = A == maximum_filter1d(A, 17, axis=1)
got = {}
for k, p in M:
    if not V.unseen_depth(q, V.from_face(q, p)): got.setdefault(k, []).append(p)
metal = [(x["name"], x["box"]) for x in H.FURNITURE if x["mat"] == "itu_metal"]
def window(k, at): 
    j = np.flatnonzero((s * (v - at) >= -.05) & (s * (v - at) <= .35)); return j
def front_of(x, depth): return [n for n, b in metal if b[0] < x < b[1] and -0.1 < b[2] < depth - .1 and b[4] < 3.5]
C = {}; dname = {}; ctl = [0, 0]
def add(c, n=1): C[c] = C.get(c, 0) + n * .1
stand = {0.: [], 1.: [], 2.5: []}
for w in q["W"]:
    up = w["z"][0] > 3
    lanes = [k for k, x in enumerate(u) if w["a"] < x < w["b"] and not any(a <= x <= b for a, b in w["doors"])]
    for shift in stand:
        yes = 0
        for k in lanes:
            j = window(k, w["at"] + shift)
            if not len(j): continue
            i = j[np.argmax(A[k, j])]; d = np.abs(v - v[i]); sides = [A[k, (d >= .3) & (d <= .6) & (sg * (v - v[i]) > 0)] for sg in (-1, 1)]
            yes += all(len(n) and A[k, i] - n.max() >= 6 for n in sides)
        stand[shift].append((yes >= .5 * len(lanes) > 0, len(lanes) * .1, up))
    for k in lanes:
        depth = float(V.from_face(q, w["at"])); front = front_of(u[k], depth)
        if any(abs(p - w["at"]) <= .2 for p in got.get(k, [])): add("shown"); ctl[0] += bool(front); ctl[1] += 1; continue
        if up: add("e upstairs, pole too low"); continue
        if V.unseen_depth(q, depth): add("strip not looked at"); continue
        if depth < 1.2: add("nearer than 1.2 m"); continue
        j = window(k, w["at"]); j = j[pk[k, j] & (A[k, j] > -900)] if len(j) else j
        cause = "a no echo peak" if not len(j) else ("b peak under limit" if A[k, j].max() <= lim else "c over limit, too few lanes or placed off")
        if front and cause[0] in "ab":
            add("d behind metal (" + cause[0] + ")")
            for n in front: dname[n] = dname.get(n, 0) + .1
        else: add(cause)
total = sum(C.values())
print(f"{q['h']} {q['side']}: limit {lim:.1f} dB, face {level:.1f} dB, {law:+.1f} dB against mirror law, gate {'passed' if ok else 'FAILED (causes below are as if it had passed)'}; garden gap {q['gap']:.2f} m, garden wall {H.BOUNDARY_H} m")
print("  metres of inner wall, both floors:", f"total {total:.1f} |", " | ".join(f"{k} {n:.1f}" for k, n in sorted(C.items())))
print("  named metal in front (m):", {k: round(n, 1) for k, n in sorted(dname.items(), key=lambda x: -x[1])[:6]}, f"| control: {ctl[0]} of {ctl[1]} shown places also have metal in front")
for shift, L in stand.items():
    print(f"  ceiling (6 dB above both sides in half the lanes), walls moved {shift} m: {sum(n for y, n, up in L if y):.1f} of {sum(n for y, n, up in L):.1f} m (ground {sum(n for y, n, up in L if y and not up):.1f}, upstairs {sum(n for y, n, up in L if y and up):.1f})")
d = np.load(f); Hx = d["H_hollow"].astype(complex); tx, rx, fr = d["tx"].astype(float), d["rx"].astype(float), d["freqs"].astype(float); a = float(d["dist"])
c = np.abs(rx[:, 0] - tx[:, 0]) < .15; n = 8192; dL = 299792458. / (n * (fr[1] - fr[0])); bl = np.blackman(len(fr))
P = np.abs(np.fft.ifft(Hx[c] * bl, n=n, axis=1)) / bl.mean(); L0 = np.sqrt(((rx[c] - tx[c])**2)[:, [0, 2]].sum(1) + (2 * a)**2)
D = np.arange(-.5, .501, .01); at = ((L0[:, None] + 2 * D[None, :]) / dL) % n; i = at.astype(int); t = at - i
val = ((1 - t) * np.take_along_axis(P, i % n, 1) + t * np.take_along_axis(P, (i + 1) % n, 1)); rel = 20 * np.log10(val.max(1) + 1e-30) - (-107.7 - 20 * np.log10(a / 22.49)); x = (tx[c, 0] + rx[c, 0]) / 2; best = D[val.argmax(1)]
fac = next(w for w in H.WALLS if w["name"] == "facade")
print("  face, per 2 m of walk (x: dB against mirror law, echo offset m):", " ".join(f"{int(e)}:{np.median(rel[(x >= e) & (x < e + 2)]):+.0f}/{np.median(best[(x >= e) & (x < e + 2)]):+.2f}" for e in np.arange(np.floor(x.min()), x.max(), 2) if ((x >= e) & (x < e + 2)).any()))
print("  face doors", [(round(a_, 1), round(b_, 1)) for a_, b_ in fac["doors"]], "windows", [(round(w_[0], 1), round(w_[1], 1), w_[2], w_[3], w_[4]) for w_ in fac.get("windows", [])])
print("  in front of the face:", [(f_["name"], [round(float(z), 1) for z in f_["box"]]) for f_ in H.FURNITURE if f_["box"][3] <= 0.02 and f_["box"][2] > -q["gap"] - .2], "| antennas z", sorted(set(np.round(tx[:, 2], 1))), "x", round(x.min(), 1), "to", round(x.max(), 1), "| house", {k: H.HARD_INFO[k] for k in ("block_db", "damp_db") if k in H.HARD_INFO}, "eps", H.EPSF)
for z in (2.3, 2.8):
    k = (np.round(tx[c, 2], 1) == z) & (np.round(rx[c, 2], 1) == z)
    if k.any(): print(f"  row {z} m: face {np.median(rel[k]):+.1f} dB against mirror law, offset {np.median(best[k]):+.2f} m; top of garden wall is {H.BOUNDARY_H - z:+.2f} m above this row")
