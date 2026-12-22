"""One wall rule for every house, west and east. Simulated. Frozen before any 1.0 m wall scan of G501 or G505 exists.
  limit: 7 dB under the house's own loudest inner echoes (75th percentile over the lanes), never under -46 dB against the outer wall
  depth: drawn 15 cm nearer to the side it was heard from than the echo's peak (hollow block delays it 7 to 26 cm on the three practice houses)
Both numbers are the middle of a flat range: 4 to 8 dB and 8 to 22 cm change the practice scores by 0.03 or less.
Practice, shown / wrong: G502 0.74/0.13, G503 0.50/0.11, G504 0.80/0.28 (each house had failed or passed an older frozen rule before).
Lines for each unseen house: alive at 0.50 shown or more and 0.30 wrong or less, walls moved 1.0 and 2.5 m under half the score.
Prediction: shown 0.60 (0.40 to 0.80), wrong 0.22 (0.10 to 0.40), both houses alive 45 %. Known leaks: the focusing takes the outer wall's thickness and permittivity from the house file, and the garden is removed.
  python sim/lab/claude_wall_rule.py G501 G505      once each"""
import sys; sys.path[:0] = ["sim", "sim/lab"]
import numpy as np, claude_own_level as O, proof_edge_rule as E, crane_controls as C
DROP, SHIFT, FLOOR, PC = 7., .15, -46., 75
def draw(u, v, Aw, Ae):
    A = np.maximum(Aw, Ae); lim = max(O.ref(Aw, Ae, PC) - DROP, FLOOR); on = C.on_at(A, lim)
    return lim, [(k, v[j] + (-SHIFT if Aw[k, j] >= Ae[k, j] else SHIFT)) for k, j in zip(*np.nonzero(on))]
if __name__ == "__main__":
    for h in sys.argv[1:]:
        u, v, Aw, Ae = O.maps(h); W = C.plan(h); lim, M = draw(u, v, Aw, Ae); s, w, d = E.score(u, W, M); a, b = (E.score(u, W, M, m)[0] for m in (1., 2.5))
        print(f"{h}: limit {lim:.1f} dB, shown {s:.2f} wrong {w:.2f}, {d:.1f} m drawn; walls moved 1.0 m {a:.2f}, 2.5 m {b:.2f}: {'ALIVE' if s >= .5 and w <= .3 and max(a, b) < s / 2 else 'DEAD'}", flush=True)
