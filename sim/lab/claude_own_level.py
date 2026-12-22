"""The limit taken from the house itself: R = a high percentile of the loudest inner echo per lane, limit = R - D, never under FLOOR. Drawn depth: Crane's peak or Badger's leading edge.
Why: the outer wall echoes alike in all houses (-0.1 to -0.4 dB) but lets through 6 to 13 dB more or less, so a limit against the outer wall can't carry over (claude_level_ref.txt). Simulated.
Practice: G502, G503, G504 (all three were scored before with frozen rules). Next unseen: G501, G505."""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, os, proof_edge_rule as E, crane_controls as C
S = os.environ.get("MAPS", "/tmp/claude-1000/s/314614984985/scratchpad")
def maps(h):
    p = f"{S}/AwAe_{h}.npz"
    if not os.path.exists(p): u, v, (a, b) = E.sides(h); np.savez(p, u=u, v=v, Aw=a, Ae=b)
    q = np.load(p); return q["u"], q["v"], q["Aw"], q["Ae"]
def ref(Aw, Ae, pc): m = np.maximum(Aw, Ae).max(1); return float(np.percentile(m[m > -900], pc))
def marks(u, v, Aw, Ae, edge, lim): old = E.LIMIT; E.LIMIT = lim; M = E.marks(u, v, Aw, Ae, edge); E.LIMIT = old; return M
if __name__ == "__main__":
    T = {}
    for h in sys.argv[1:]:
        u, v, Aw, Ae = maps(h); W = C.plan(h); print(h, "loudest inner echo per lane, percentiles 50/75/90:", [round(ref(Aw, Ae, p), 1) for p in (50, 75, 90)], flush=True)
        for pc in (50, 75, 90):
            for D in (4, 6, 8, 10, 12, 14, 16):
                lim = max(ref(Aw, Ae, pc) - D, -46.)
                for edge in (0, 1):
                    M = marks(u, v, Aw, Ae, edge, lim); s, w, d = E.score(u, W, M); T[h, pc, D, edge] = (s, w, d, E.score(u, W, M, 2.5)[0], E.score(u, W, M, 1.)[0], lim)
    for edge in (1, 0):
        for pc in (50, 75, 90):
            for D in (4, 6, 8, 10, 12, 14, 16): print(("edge" if edge else "peak"), pc, f"D {D:2d}:", " | ".join(f"{h} lim {T[h,pc,D,edge][5]:.1f} {T[h,pc,D,edge][0]:.2f}/{T[h,pc,D,edge][1]:.2f} moved {T[h,pc,D,edge][4]:.2f},{T[h,pc,D,edge][3]:.2f}" for h in sys.argv[1:]))
