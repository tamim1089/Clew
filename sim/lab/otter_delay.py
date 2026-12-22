"""How deep does a wall's echo land? From the simulator's own G502 block models (hollow.draw), straight on, then compared with the yard-free 1.0 m maps. Simulated.
Run: ... otter_delay.py"""
import os, sys; sys.path[:0] = ["sim", "sim/lab"]
os.environ.update(HARD="1", VILLA="G502", SIDE="west")
import numpy as np, villa as V, hollow, block_shape as B
from scipy.signal.windows import blackmanharris
C0 = 299792458.0; F = np.linspace(1.6e9, 4.8e9, 401); fs = F[::4]; win = blackmanharris(401); L = np.arange(-.3, 1.0, .001); E = np.exp(2j * np.pi * np.outer(L, F) / C0)
peak = lambda x: L[np.argmax(np.abs(E @ (win * x)))]
def block(kind):
    layers, p = hollow.draw(kind, "G502", float(V.HARD_INFO.get("damp_db", 0.0))); tt = p["t"] + 2 * p["plaster"]
    r = np.array([B.layers([(t, [(w, e(q)) for w, e in cc]) for t, cc in layers], q, p["period"], 0.0, N=6) for q in fs]).conj()
    r[:, 1] *= np.exp(2j * np.pi * fs * tt / C0)                      # passage: only what is longer than the same way in air
    up = lambda c: np.interp(F, fs, c.real) + 1j * np.interp(F, fs, c.imag)
    return up(r[:, 0]), up(r[:, 1]), p
R_o, T_o, p_o = block("out"); R_i, T_i, p_i = block("in")
removed = V.EXT_T * (np.sqrt(V.HB_EPS * V.EPSF.get("out", 1.0)) - 1)
echo_in, echo_out, pass_out, pass_in = peak(R_i) / 2, peak(R_o) / 2, peak(T_o), peak(T_i)
print(f"eps the code assumes {V.HB_EPS * V.EPSF.get('out', 1.0):.2f}; drawn blocks: outer {p_o['t']*100:.0f} cm eps {p_o['eps']:.2f} share {p_o['share']:.2f}, inner {p_i['t']*100:.0f} cm eps {p_i['eps']:.2f} share {p_i['share']:.2f}")
print(f"outer wall, one passage: {pass_out*100:.1f} cm longer than air; the code removes {removed*100:.1f} cm; left over {100*(pass_out-removed):+.1f} cm of depth per side")
print(f"one inner wall crossed: {pass_in*100:+.1f} cm of depth (not removed by the code)")
print(f"inner block's own echo lands {echo_in*100:+.1f} cm behind its sheet; outer block's own echo {echo_out*100:+.1f} cm")
TOTAL = echo_in + pass_out - removed
print(f"TOTAL calculated offset of a first inner wall, per side: {TOTAL*100:+.1f} cm (+ {pass_in*100:.1f} cm per inner wall in front)")

if __name__ == "__main__":
    import otter_farwall as O
    from scipy.ndimage import maximum_filter1d
    C, u, v = O.C, O.u, O.v; W, at, has, hd = C.truth(O.WL); g = np.arange(-.35, .351, .01); meds = []
    for s in ("west", "east"):
        a = np.load(O.F % (s, "noext")); _, x, d, M, _ = O.ns["focus_side_fullband"](O.F % (s, "noext"), "G502", s)
        col = lambda q, grid: np.interp(grid, d, M[np.argmin(np.abs(x - q))], left=np.nan, right=np.nan)
        def offsets(cols, depth):
            out = []
            for q in cols:
                y = col(q, depth + g); pk = np.flatnonzero((y[1:-1] >= y[:-2]) & (y[1:-1] > y[2:])) + 1
                if len(pk): out.append(g[pk[np.argmax(y[pk])]])
            return np.array(out)
        o = offsets(u, 0.0); print(f"{s}: outer wall's own echo measured at {np.median(o)*100:+.0f} cm (calculated {echo_out*100:+.1f})")
        for n in range(len(W)):
            depth = 15 - at[n] if s == "east" else at[n]; o = offsets(u[has[n]], depth); meds.append(np.median(o))
            print(f"  {W[n]['name']:12s} {s}: median offset {np.median(o)*100:+.0f} cm (quarters {np.percentile(o,25)*100:+.0f} to {np.percentile(o,75)*100:+.0f}), {len(o)} columns")
    print(f"middle of the six wall-side medians: {np.median(meds)*100:+.1f} cm; calculated {TOTAL*100:+.1f} cm; outer-delay guess alone {100*(pass_out-removed):+.1f} cm")
    # the whole chain as one pulse: out through the outer block, off the inner block, back (and through n inner blocks); peaks are not added
    rem = 2 * removed
    for n in (0, 1):
        ch = T_o ** 2 * R_i * T_i ** (2 * n) * np.exp(2j * np.pi * F * rem / C0)
        print(f"whole chain, {n} inner wall(s) in front: echo lands {peak(ch)/2*100:+.1f} cm past its sheet")
