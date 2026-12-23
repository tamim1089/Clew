"""Fast (<10s) Q2 forensics on G503's 10.0 m empty-air lines."""
import sys, io, contextlib, warnings
sys.path[:0] = ["sim", "sim/lab"]
warnings.filterwarnings("ignore")
import numpy as np, crane_over as O

R = O.R; h = "G503"
S = []
for s in ("front", "back"):
    q = O.load(h, s); M = O.lines(q)
    print(f"G503 {s}: type={q['type']} lim={q['lim']:.1f} dB, gap={q['gap']:.2f} m, law={q['law']:+.1f} dB, n_lines={len(M)*0.1:.1f} m", flush=True)
    S.append((s, q, M))

print("\n-- G503 threshold sensitivity (lim = -44.6 solid vs -32.0 hollow) --", flush=True)
for lim_override in (-44.6, -40.0, -36.0, -32.0):
    S_ov = [(dict(q, lim=lim_override), O.lines(dict(q, lim=lim_override))) for _, q, _ in S]
    a = O.union(S_ov)
    print(f"  lim={lim_override:5.1f} dB: shown {a[0]/a[1]:.2f} of {a[1]*.1:.1f} m, wrong {a[2]/max(a[3],1):.2f} of {a[3]*.1:.1f} m (bad {a[2]*.1:.1f} m)", flush=True)

import villa as V
print(f"\nG503 true block: EPSF={V.EPSF}, HB_SIG={V.HB_SIG}", flush=True)
q0 = S[0][1]; All = R.places(q0, 0.); U = q0["u"]
def is_door(k, p):
    for w in q0["W"]:
        for a, b in w["doors"]:
            if a <= U[k] <= b and w["a"] < U[k] < w["b"] and abs(w["at"] - p) <= 0.30:
                return True
    return False

for s, q, M in S:
    bad_pts = []
    for k, p in M:
        if any(abs(z - p) <= 0.30 for z in All[k]) or is_door(k, p):
            continue
        d_face = O.V.from_face(q, p)
        nearest_w = min([(abs(w["at"] - p), w["name"], w["at"], w["a"], w["b"]) for w in q0["W"]], key=lambda x: x[0])
        end_match = [w["name"] for w in q0["W"] if abs(w["at"] - p) <= 0.30]
        furn_hits = [f["name"] for f in V.FURNITURE if f["box"][0]-0.2 <= U[k] <= f["box"][1]+0.2 and f["box"][2]-0.3 <= p <= f["box"][3]+0.3]
        mult_hits = []
        if abs(d_face - 2 * q["gap"]) <= 0.35: mult_hits.append(f"2*gap({2*q['gap']:.2f})")
        for w in q0["W"]:
            dw = O.V.from_face(q, w["at"])
            if abs(d_face - 2 * dw) <= 0.35 and dw > 1.0: mult_hits.append(f"2*{w['name']}")
            if abs(d_face - (dw + q["gap"])) <= 0.35 and dw > 1.0: mult_hits.append(f"{w['name']}+gap")
        bad_pts.append((round(U[k],2), round(p,2), round(d_face,2), end_match, furn_hits[:3], mult_hits[:2], (nearest_w[1], round(nearest_w[0],2))))
    by_y = {}
    for pt in bad_pts:
        by_y.setdefault(round(round(pt[1]/0.3)*0.3, 1), []).append(pt)
    print(f"\nSide {s}: {len(bad_pts)*0.1:.1f} m empty-air lines:", flush=True)
    for yb, pts in sorted(by_y.items()):
        xs = [pt[0] for pt in pts]
        print(f"  y~{yb:4.1f}m (d_face={np.median([pt[2] for pt in pts]):4.2f}m), len={len(pts)*0.1:.1f}m, x={min(xs):.1f}..{max(xs):.1f} | past_end={sorted({e for pt in pts for e in pt[3]})} | furn={sorted({f for pt in pts for f in pt[4]})} | mult={sorted({m for pt in pts for m in pt[5]})} | near_w={pts[0][6]}", flush=True)
