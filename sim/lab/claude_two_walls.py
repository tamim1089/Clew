"""What is left of a wave after the garden wall and the house wall, in the old band and in a lower one? Calculated with the block solver of sim/hollow.py (straight on, hollow blocks drawn per villa, damp share included).
Printed per villa and band: one way loss of garden wall, of house wall; there and back through both; the share sent sideways is part of the loss. And the echo of a 10 cm inner block wall behind both.
  python sim/lab/claude_two_walls.py"""
import os, sys, subprocess, numpy as np
if len(sys.argv) < 2:
    for v in ("G501", "G502", "G503", "G504"): print(subprocess.run([sys.executable, __file__, v], env=dict(os.environ, VILLA=v, HARD="1"), capture_output=True, text=True).stdout, end="", flush=True)
    sys.exit()
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import hollow as H, villa as V
v = sys.argv[1]; damp = V.HARD_INFO.get("damp_db", 0.); f = np.arange(.4e9, 4.81e9, .05e9); T = {}
for k in ("bnd", "out", "in"):
    L, p = H.draw(k, v, damp); r, t = H.layers_many(L, f, p["period"], [0.], 6); T[k] = (20 * np.log10(abs(r[:, 0])), 20 * np.log10(abs(t[:, 0])), p)
print(f"{v}: damp {damp:.1f} dB, garden wall {V.HARD_INFO['garden_wall_m']} m, webs every {T['bnd'][2]['period'] * 100:.1f} and {T['out'][2]['period'] * 100:.1f} cm")
for name, a, b in (("0.5 to 1.5", .5e9, 1.5e9), ("1.6 to 2.4", 1.6e9, 2.4e9), ("1.6 to 4.8", 1.6e9, 4.8e9)):
    I = (f >= a - 1) & (f <= b + 1); m = lambda x: 10 * np.log10(np.mean(10 ** (x[I] / 10)))
    print(f"   {name} GHz: garden {m(T['bnd'][1]):.1f}, house {m(T['out'][1]):.1f} dB one way; both, there and back {m(2 * T['bnd'][1] + 2 * T['out'][1]):.1f} (median over the tones {np.median((2 * T['bnd'][1] + 2 * T['out'][1])[I]):.1f}); inner wall echo {m(T['in'][0]):.1f}; inner wall seen from the street {m(2 * T['bnd'][1] + 2 * T['out'][1] + T['in'][0]):.1f}, house front {m(2 * T['bnd'][1] + T['out'][0]):.1f}")
