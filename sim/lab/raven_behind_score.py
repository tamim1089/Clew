"""Raven: scoring of the street scan, frozen before any street file exists. Simulated. Front side of G502, maps by Crane's far focusing (crane_far_score.one, delay-corrected map).
Window: 2.25 to 2.85 m behind the face for a man at 20 m (copy placed at 2.5, hollow block adds up to 0.2), 1.25 to 1.85 m at 20.5 m. No true wall stands within 2 m of it.
Printed per file: level = median over lanes of the loudest sample in the window, dB against the house face; drawn = metres of lane with a mark in the window at Crane's far limit (-34 dB).
Keep-both: a mark of the first file stays only if the second file has one in the same lane within 0.2 m of depth.
  python sim/lab/raven_behind_score.py street.npz [control.npz]                 one distance
  python sim/lab/raven_behind_score.py street20.npz control.npz street205.npz   two distances
Expected (hand sum, written now):
  front to back 20 dB: level -41 dB (-46 to -36), at least 6 dB over the control; drawn under 1 m of 14 m, because -41 is under the -34 limit: no false line.
  front to back 10 dB: level -21 dB (-26 to -16); drawn 7 m or more. Keep-both with the 20.5 m file leaves under 1 m in the window.
Wrong if: at 20 dB more than 3 m are drawn, or at 10 dB keep-both leaves more than 2 m."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, crane_far_score as F, crane_controls as C
def maps(p):
    u, v, deep, flip, A0, Az, z0, g = F.one(p, "G502", "front"); return u, v, Az
def marks(u, v, A, lo, hi):
    on = C.on_at(A, F.B_LIMIT); m = (v >= lo) & (v <= hi); return {(k, v[j]) for k, j in zip(*np.nonzero(on)) if m[j]}
def level(v, A, lo, hi):
    m = (v >= lo) & (v <= hi); q = A[:, m].max(1); return float(np.median(q[q > -900]))
if __name__ == "__main__":
    u, v, A = maps(sys.argv[1]); M = marks(u, v, A, 2.25, 2.85); print(f"street  : level {level(v, A, 2.25, 2.85):.1f} dB, drawn {len({k for k, _ in M}) * .1:.1f} of {len(u) * .1:.1f} m")
    if len(sys.argv) > 2:
        _, _, B = maps(sys.argv[2]); print(f"control : level {level(v, B, 2.25, 2.85):.1f} dB, drawn {len({k for k, _ in marks(u, v, B, 2.25, 2.85)}) * .1:.1f} m")
    if len(sys.argv) > 3:
        _, _, D = maps(sys.argv[3]); O = marks(u, v, D, -9, 99); kept = {k for k, z in M if any(k2 == k and abs(z2 - z) <= .2 for k2, z2 in O)}
        print(f"20.5 m  : level at its own window 1.25 to 1.85 m {level(v, D, 1.25, 1.85):.1f} dB | after keep-both {len(kept) * .1:.1f} m left in the 2.5 m window")
