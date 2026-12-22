"""Per wall and per side, both-sides-agree rule, and whether yard copies from opposite sides can land together. G502, simulated."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_controls as C
v, u = C.v, C.u
for name, A in (("west", C.marks_A(sides=("west",))), ("east", C.marks_A(sides=("east",)))):
    sh, T, d, w = C.best(A, C.WL); on = C.on_at(A, T); W, at, has, _ = C.truth(C.WL)
    print(name, f"shown {sh:.2f}", {W[n]["name"]: f"{sum((np.abs(v[on[k]]-at[n])<=.2).any() for k in np.flatnonzero(has[n]))*.1:.1f} of {has[n].sum()*.1:.1f} m" for n in range(len(W))})
B = []
import neon_hood_reconstruct as H
for s in ("west", "east"):
    _, x, d, M, _ = H.focus_side_fullband(f"results/neon/raw_hollow_G502_{s}_d100_noext_fb40.npz", "G502", s)
    A = np.array([np.interp(15. - v if s == "east" else v, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan) for q in u]); B.append(np.nan_to_num(A - np.nanmedian(A), nan=-999.))
print("both sides must agree (weaker of the two): 0.20/0.01", f"{C.best(np.minimum(*B), C.WL)[0]:.2f}/{C.best(np.minimum(*B), C.WL, .01)[0]:.2f}")
C.plan("G502"); import villa as V
dO = V.EXT_T*(np.sqrt(V.HB_EPS*V.EPSF.get("out",1.))-1)
g = V.OUT["gap"]; n = V.OUT["neighbours"]
w_ = sorted([g["west"], n["west"]["d"], g["west"]+n["west"]["d"]]); e_ = sorted(15-x for x in (g["east"], n["east"]["d"], g["east"]+n["east"]["d"]))
print("yard copy depths in west coordinates: from west", np.round(w_,2), "from east", np.round(e_,2), "closest pair", round(min(abs(a-b) for a in w_ for b in e_),2), "m")
ws = [w for w in V.WALLS if w.get("grp") == "in"]; up = [w for w in ws if w["z"][0] > 1]; low = [w for w in ws if w["z"][0] < 1]
share = [(a["name"], b["name"]) for a in up for b in low if a["axis"] == b["axis"] and abs(a["at"]-b["at"]) < .15 and min(a["b"],b["b"])-max(a["a"],b["a"]) > .5]
print(f"upper walls {len(up)}, standing over a lower wall within 0.15 m: {len(share)} {share}")
for h in (4.0, 5.9, 6.3):
    for a in (1.0, 1.57):
        for z in (3.5, 7.0): print(f"radar {h} m, {a} m out: slab edge at {z} m shows as a false depth of {np.hypot(h-z,a)-a:.2f} m")
for z in (.5, 1.5, 2.0, 2.3): print(f"row {z} m, 1.0 m out: ground straight below lands at depth {z-1.0:.2f} m")
